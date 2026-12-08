# -*- coding: utf-8 -*-
"""
서비스 리뷰 통합 대시보드 — 빌드 스크립트 (결정론적 집계 엔진)

매달 실행:
  1) data/reviews/ 의 최신 CSV(네이버·캐치테이블) + data/voc/ 의 최신 xls(SL&C 고객의 소리)를 읽고
  2) 정제(BOM 병합·브랜드 매핑·날짜 정규화) + 감성분류(캐치테이블=평점, 네이버=사전기반) + 토픽 태깅
  3) 모든 수치 집계 → data.js (window.REVIEW_DATA)
  4) Claude가 질적 분석할 추출본 → ai_input.json

수치는 이 스크립트가, 질적 요약(TOP3 요약·토픽·인사이트)은 Claude가 ai_notes.js 에 작성한다.
"""
import csv, json, glob, os, re, datetime, collections, statistics, subprocess, tempfile, hashlib, sys

# 예약 작업(콘솔 cp949)에서 '—' 등 출력 시 UnicodeEncodeError로 build 전체가 죽던 문제 방지
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
REVIEW_DIR = os.path.join(HERE, "data", "reviews")
VOC_DIR = os.path.join(HERE, "data", "voc")

BRAND_MAP = {"C": "Chai", "H": "호우섬", "S": "서리재", "I": "이타마에", "J": "정육점",
             "A": "어온가",            # 어온가 = 2026-10 신규 브랜드 (A. 접두어)
             "SR": "상림숯집"}       # 상림숯집 = 2026-12 신규 브랜드 (SR. 접두어, 잠실롯데캐슬점)
# 접두어 없이 매장명만 기입되는 신규 브랜드 → 매장명 키워드로 브랜드 판정 (스위트에디션 3개 매장)
NOPREFIX_BRAND = [("콘디토리", "스위트에디션"), ("카라멜리", "스위트에디션"), ("차차이테", "스위트에디션")]
BRANDS = ["Chai", "호우섬", "서리재", "이타마에", "정육점", "어온가", "상림숯집", "스위트에디션"]

# 월별 리뷰 파일의 사전분류 감성 → 대시보드 용어
SENT_MAP = {"긍정": "칭찬", "부정": "불만", "중립": "중립", "GOOD": "칭찬", "BAD": "불만", "기타": "중립"}
SRC_MAP = {"네이버": "naver", "naver": "naver", "캐치테이블": "catchtable",
           "catchtable": "catchtable", "고객의 소리": "voc"}

# 월별 키워드 TOP (칭찬/불만) — (표시명, 매칭어 목록). 리뷰 본문에 매칭어 포함 시 카운트.
PRAISE_KW = [
    ("맛있다", ["맛있", "맛잇", "맛나", "존맛", "맛집"]), ("친절", ["친절"]),
    ("깔끔/청결", ["깔끔", "깨끗", "청결", "정갈"]), ("분위기", ["분위기"]),
    ("신선", ["신선", "싱싱"]), ("가성비", ["가성비", "합리적", "가격 대비 좋"]),
    ("재방문", ["재방문", "또 가", "또 방문", "또 오", "자주"]),
    ("양 많음", ["푸짐", "넉넉", "양 많", "양이 많"]),
    ("응대 좋음", ["서비스 좋", "응대 좋", "응대가 좋", "친절하게"]),
    ("최고/만족", ["최고", "훌륭", "만족", "대만족", "강추", "추천"]),
    ("부드러움", ["부드럽", "촉촉", "쫄깃"]),
]
COMPLAINT_KW = [
    ("짜다", ["짜다", "짜고", "짜서", "너무 짜", "짜요", "짭짤"]),
    ("불친절", ["불친절", "무뚝뚝", "퉁명", "불쾌", "싸가지", "무표정"]),
    ("비싸다", ["비싸", "비쌈", "돈 아깝", "가격이 비"]),
    ("위생", ["위생", "머리카락", "이물", "더럽", "벌레", "지저분"]),
    ("느끼/비림", ["느끼", "비린", "비려"]),
    ("식감", ["딱딱", "질기", "불어", "눅", "퍽퍽"]),
    ("미지근/식음", ["미지근", "식어서", "차갑", "식었"]),
    ("대기/지연", ["오래", "지연", "느림", "느려", "웨이팅", "한참", "기다"]),
    ("양 적음", ["양 적", "양이 적", "양도 적", "부실"]),
    ("맛없음", ["맛없", "맛 없", "맛이 없", "밍밍", "맹탕"]),
    ("단맛", ["너무 달", "달아", "달고", "달다"]),
]


def keyword_counts(rows, groups):
    """그룹별로 본문에 매칭어가 든 리뷰 수 카운트 → 비어있지 않은 것만 내림차순."""
    out = []
    for name, terms in groups:
        c = sum(1 for r in rows if any(t in (r.get("text") or "") for t in terms))
        if c:
            out.append([name, c])
    out.sort(key=lambda x: -x[1])
    return out


def parse_date(v):
    """방문일자 정규화. 1월 파일은 엑셀 시리얼(46053), 2·3월은 'YYYY-MM-DD' 문자열."""
    v = (v or "").strip()
    if not v:
        return None
    if "-" not in v and v.replace(".", "").isdigit():   # 엑셀 시리얼
        try:
            return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v)))).isoformat()
        except ValueError:
            return None
    return v[:10]

# ── 한국어 외식 리뷰 감성 사전 (네이버 리뷰는 평점이 없어 텍스트로 추정) ──
# 주의: '웨이팅','기다'는 긍정 맥락("웨이팅 없이","기다린 보람")이 많아 NEG에서 제외.
NEG = ["별로", "별루", "실망", "불친절", "최악", "짜증", "다신", "다시는", "안 가요", "안 갈",
       "비싸", "비쌈", "비쌌", "아쉽", "아쉬", "맛없", "맛 없", "맛이 없", "노맛", "불쾌", "위생",
       "더럽", "지저분", "머리카락", "벌레", "이물", "느끼", "짜다", "짜고", "짜서", "싱겁", "식었",
       "차갑게", "불만", "화나", "환불", "오래 걸", "오래걸", "한참 기다", "한참을", "너무 오래",
       "느림", "느려", "느렸", "무뚝뚝", "퉁명", "그닥", "글쎄", "비추", "돈 아깝", "돈아깝",
       "별로에요", "별로예요", "최악이", "다신 안", "재방문 안", "위생적이지", "불결", "엉망",
       "형편없", "최하", "기대 이하", "기대이하", "별로였", "안 좋", "안좋", "별로임", "실망스"]
POS = ["맛있", "맛잇", "존맛", "꿀맛", "친절", "최고", "추천", "만족", "좋았", "좋아요", "좋네",
       "좋습니", "재방문", "또 가", "또가", "또 올", "또 방문", "깔끔", "신선", "훌륭", "분위기 좋",
       "멋지", "완벽", "감동", "정성", "푸짐", "가성비 좋", "합리적", "즐거", "행복", "사랑",
       "좋은", "맛집", "강추", "넉넉", "친절하", "분위기가 좋", "분위기도 좋", "맛도 좋"]

# 불만 토픽 카테고리 (불만 리뷰에만 태깅)
TOPIC_KW = {
    "서비스/응대": ["불친절", "친절", "응대", "직원", "서비스", "무뚝뚝", "퉁명", "태도", "불쾌", "사장", "알바", "종업원"],
    "맛/품질":   ["맛없", "맛 없", "맛이 없", "노맛", "싱겁", "짜다", "짜고", "느끼", "비린", "퀄리티", "신선하지", "재료", "품질", "맛이"],
    "대기/속도":  ["오래 걸", "오래걸", "한참", "기다", "웨이팅", "느림", "느려", "느렸", "늦게", "지연", "텀"],
    "가격":     ["비싸", "비쌈", "비쌌", "가성비", "가격", "돈 아깝", "돈아깝", "양 대비", "양에 비해"],
    "위생":     ["위생", "더럽", "지저분", "머리카락", "벌레", "이물", "불결", "청결", "화장실"],
    "예약/주문":  ["예약", "주문", "웨이팅", "자리", "포장", "오더", "키오스크", "라스트오더"],
}

CRITICAL_KW = ["식중독", "식재료", "위생", "벌레", "머리카락", "이물", "배탈", "복통", "비린",
               "상한", "변질", "알레르기", "탈났", "병원", "토했", "설사"]


def latest(globpat):
    files = glob.glob(globpat)
    if not files:
        return None
    return max(files, key=os.path.getmtime)


# 같은 매장이 수집 프로그램에 다른 이름으로 중복 등록된 경우 → 기존 이름으로 통합 (중복 리뷰는 dedupe 가 제거)
STORE_NAME_ALIAS = {
    ("이타마에", "롯데월드몰점"): "잠실롯데월드몰점",   # 2026-10 'I.롯데월드몰점' 추가 등록 — 리뷰 248/250 동일
    # 2026-09 수집 프로그램이 '점'·'역점'을 뺀 이름으로 바뀜 → 기존 이름으로 통합 (매장 리스트 시트 대조 확인)
    ("Chai", "롯데군산"): "롯데군산점",
    ("서리재", "왕십리"): "왕십리역점",
    ("호우섬", "왕십리"): "왕십리역점",
    ("서리재", "창원"): "롯데창원점",
    ("정육점", "을지로"): "을지로점",
}


# 폐점 매장 — 대시보드 전 탭에서 삭제 (리뷰·VOC·2025 불만). (브랜드, 지점명) — '점' 유무 무관
CLOSED_STORES = {
    ("정육점", "을지로점"),   # 2026-12-07 폐점 (사용자 지시)
}


def is_closed_store(brand, store):
    s = re.sub(r"\s", "", store or "")
    for b, n in CLOSED_STORES:
        if brand == b and (s.endswith(n) or s.endswith(n.rstrip("점"))):
            return True
    return False


def clean_store(raw):
    s = (raw or "").replace("﻿", "").strip()
    if "." in s:
        code, _, name = s.partition(".")
        brand = BRAND_MAP.get(code.strip(), code.strip())
        name = name.strip()
        return brand, STORE_NAME_ALIAS.get((brand, name), name)
    for kw, b in NOPREFIX_BRAND:
        if kw in s:
            return b, s
    return "(미상)", s


def has_content(text):
    """실질적 내용이 있는 리뷰인지. 공백·문장부호만 있으면(별점만 남긴 리뷰) 내용 없음.
       불만 집계는 실제 불만 텍스트가 있는 리뷰만 인정 — 네이버·캐치테이블 공통 적용."""
    return bool(re.search(r"[^\W_]", text or "", re.UNICODE))


def classify_review(text, rating, source):
    """캐치테이블은 평점 우선, 그 외(네이버)는 사전 기반."""
    if source == "catchtable" and rating not in (None, ""):
        try:
            r = float(rating)
            if r <= 2.5:
                return "불만"
            if r >= 4.0:
                return "칭찬"
            return "중립"
        except ValueError:
            pass
    t = text or ""
    neg = sum(t.count(w) for w in NEG)
    pos = sum(t.count(w) for w in POS)
    if neg > pos:
        return "불만"
    if pos > neg:
        return "칭찬"
    return "중립"


# 긍정 문맥에 쓰인 부정 단어("위생적이라 좋다", "냄새까지 좋은") — NEG 계산 전에 지운다
NEG_POS_CONTEXT = ["위생적이", "위생도 좋", "위생 좋", "비위생적이지 않", "냄새까지 좋", "냄새도 좋",
                   "냄새가 좋", "좋은 냄새", "잡내 없", "잡내가 없", "비린내 없", "비린내가 없",
                   "냄새 없", "냄새가 없", "자극적이지 않", "짜지 않", "느끼하지 않", "비리지 않",
                   "아쉬운 점 없", "아쉬운 게 없", "아쉬움 없", "아쉬움이 없", "불만 없", "별로 없",
                   "실망 없", "실망시키지 않", "기대이상", "기대 이상", "나쁘지 않"]
# 한 번만 나와도 불만으로 보는 강한 표현 (칭찬 단어가 섞여 있어도 우선)
STRONG_NEG = ["다시 안 가", "다시는 안", "다신 안", "안 가고 싶", "안 갈 것", "재방문 안", "재방문 의사 없",
              "재방문은 안", "유쾌하지 못", "유쾌하지 않", "불쾌", "최악", "비추", "돈 아깝", "돈아깝",
              "실망", "형편없", "엉망", "기분 나쁘", "기분이 나쁘", "환불", "식중독", "배탈", "머리카락",
              "벌레", "이물"]


def _strip_pos_context(t):
    for w in NEG_POS_CONTEXT:
        t = t.replace(w, " ")
    return t


def rule_sentiment(text):
    """규칙 v2: 긍정 문맥 부정어 제거 → 강한 부정 표현 우선 → 단어 수 비교."""
    t = text or ""
    tn = _strip_pos_context(t)
    tns = tn.replace(" ", "")
    if any(w in tn or w.replace(" ", "") in tns for w in STRONG_NEG):
        return "불만"
    neg = sum(tn.count(w) for w in NEG)
    pos = sum(t.count(w) for w in POS) + sum(1 for w in NEG_POS_CONTEXT if w in t)
    if neg > pos:
        return "불만"
    if pos > neg:
        return "칭찬"
    return "중립"


def neg_signal(text):
    """부정 신호가 하나라도 있으면 AI 판정 후보."""
    t = text or ""
    tns = t.replace(" ", "")
    return (any(w in t for w in NEG) or any(w in t or w.replace(" ", "") in tns for w in STRONG_NEG)
            or any(w in t for w in ["않았", "못함", "못했", "싫", "안 가", "안가", "그닥", "글쎄"]))


# AI 전수 판정 구간 — 이 기간은 출처·기존 라벨과 무관하게 내용 있는 모든 리뷰를 Claude 가 판정한다.
# 기초 데이터(월별 프로그램 파일)가 확정된 달까지 FULL_AI_UNTIL 을 늘린다. 그 밖의 달은 후보만 판정.
FULL_AI_FROM, FULL_AI_UNTIL = "2026-01", "2026-11"


def ai_targets(rows):
    """AI 판정 대상: ① 전수 구간의 내용 있는 리뷰 전부 ② 그 밖의 달은 키워드 라벨 중 불만 가능성 후보."""
    out = []
    for r in rows:
        if not has_content(r.get("text")):
            continue
        if r.get("_gem"):          # 프로그램 분석표(Gemini) 감성이 있는 리뷰는 재판정하지 않는다
            continue
        if FULL_AI_FROM <= r["month"] <= FULL_AI_UNTIL:
            out.append(r)
        elif r.get("_kw") and (r["sentiment"] == "불만" or rule_sentiment(r["text"]) == "불만"
                               or neg_signal(r["text"])):
            out.append(r)
    return out


def refine_sentiment(rows):
    """리뷰 감성 교차 판정 → 판정 반영된 rows 반환('제외'(매장 무관) 판정은 중립으로 센다).
       최종 = AI 판정(칭찬/불만/중립/제외) 있으면 AI, 없으면 규칙 v2. 대상이 아니면 기존 라벨 유지.
       기존 라벨과 달라졌거나 제외된 건은 data/sentiment_crosscheck.csv 로 남긴다."""
    import sentiment_ai
    cands = ai_targets(rows)
    ai = sentiment_ai.judge([(r["store"], r["text"]) for r in cands]) if cands else {}
    changed, n_ai = [], 0
    for r in cands:
        rule = rule_sentiment(r["text"])
        a = ai.get(sentiment_ai.key_of(r["text"]))
        n_ai += bool(a)
        final = a["label"] if a else rule
        if final != r["sentiment"]:
            changed.append([r["date"], r["store"], r["source"], r["sentiment"], rule,
                            a["label"] if a else "", a["reason"] if a else "", final, r["text"]])
        r["collector_sentiment"] = r["sentiment"]
        r["sentiment"] = final
        r["sent_by"] = "AI" if a else "규칙"
        r["ai_reason"] = a["reason"] if a else ""
    with open(os.path.join(HERE, "data", "sentiment_crosscheck.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["방문일", "매장", "출처", "기존라벨", "규칙v2", "AI", "AI근거", "최종", "리뷰내용"])
        w.writerows(sorted(changed, reverse=True))
    excluded = [r for r in rows if r["sentiment"] == "제외"]
    print(f"[감성교차] 대상 {len(cands)} · AI판정 {n_ai} · 라벨변경 {len(changed)} · 매장 무관→중립 {len(excluded)}")
    # 데이터 파일 건수와 맞추기 위해 빼지 않고 중립으로 센다(칭찬·불만에는 반영 안 됨)
    for r in excluded:
        r["sentiment"] = "중립"
    return rows


def tag_topics(text):
    t = text or ""
    hits = [topic for topic, kws in TOPIC_KW.items() if any(k in t for k in kws)]
    return hits or ["기타"]


def pct(part, whole):
    return round(part / whole * 100, 1) if whole else 0.0


# ─────────────────────────────  리뷰  ─────────────────────────────
def normalize_reviews_file(path):
    """월별 리뷰 CSV 한 개를 표준 행으로 변환. 두 가지 양식 자동 인식.
       양식A(1·2월): 브랜드|매장명|방문일자|리뷰내용|리뷰유형|카테고리|채널
       양식B(3월~): 생성시각|매장명|브랜드명|...|방문일자|평점|출처|...|리뷰내용|리뷰감성(Gemini)|...
       감성은 파일에 사전분류돼 있으므로 그대로 사용(긍정/부정/중립)."""
    out = []
    # 자동수집 파일(naver_collected_YYYYMMDD_*.csv)은 파일명이 곧 수집일 → 일별 유입(첫 수집일) 산출용
    m = re.search(r"(\d{8})", os.path.basename(path))
    collected = None
    if os.path.basename(path).startswith("naver_collected") and m:
        collected = f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:]}"
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        hdr = rd.fieldnames or []
        fixed_source = None
        wc = ac = gc = None                  # 작성일자 · 작성자 · 카테고리 컬럼
        if "닉네임" in hdr and "작성일자" in hdr:   # 양식 C: 캐치테이블 통합(방문일자 없음, 작성일자 사용)
            sc, tc, mc, dc, cc = "리뷰유형", "리뷰내용", "매장명", "작성일자", None
            wc, ac = "작성일자", "닉네임"
            gc = None
            fixed_source = "catchtable"
        elif "리뷰유형" in hdr:               # 양식 A (네이버+캐치테이블, 채널 구분)
            sc, tc, mc, dc, cc = "리뷰유형", "리뷰내용", "매장명", "방문일자", "채널"
            wc, ac, gc = "작성일자", "작성자", "카테고리"
        elif "리뷰감성(Gemini)" in hdr:      # 양식 B
            sc, tc, mc, dc, cc = "리뷰감성(Gemini)", "리뷰내용", "매장명", "방문일자", "출처"
        else:
            return []                        # (구) merged 등 미지원 양식 → 건너뜀
        for r in rd:
            brand, store = clean_store(r.get(mc, ""))
            date = parse_date(r.get(dc, ""))
            if not date:
                continue
            src = fixed_source or SRC_MAP.get((r.get(cc) or "").strip(), (r.get(cc) or "").strip() or "기타")
            out.append({
                "brand": brand, "store": f"{brand}·{store}", "store_short": store,
                "month": date[:7], "date": date, "text": r.get(tc, "") or "",
                "source": src,
                "sentiment": SENT_MAP.get((r.get(sc) or "").strip(), "중립"),
                "_kw": sc == "리뷰유형",       # 수집기 키워드 라벨(문맥 미반영) → 재검증 대상
                "wdate": parse_date(r.get(wc, "")) if wc else None,
                "author": (r.get(ac, "") or "").strip() if ac else "",
                "cat": (r.get(gc, "") or "").strip() if gc else "",
                "collected": collected,
            })
    return out


def load_program_xlsx(path):
    """네이버 프로그램(매크로) 원본 NaverReviews_*.xlsx — review_26.MM월.csv 와 같은 양식A(채널 컬럼만 없음).
       예전엔 사람이 CSV로 바꿔 넣어야 반영됐다(10월분 누락 원인). 읽을 수 없는 파일(DRM)은 건너뜀."""
    # DRM 재암호화 대비: 한 번 읽은 파일은 평문 캐시(data/reviews/_xlsx_cache/<이름>.csv)로 남겨 재사용.
    #   (11/1 페이지20 재수집본이 DRM 재암호화돼 skip → 10월이 250건 상한 파일로 되돌아간 사고, 2026-11-16)
    cache_dir = os.path.join(REVIEW_DIR, "_xlsx_cache")
    cache = os.path.join(cache_dir, os.path.splitext(os.path.basename(path))[0] + ".csv")
    try:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    except Exception:
        wb = None
    if wb is None:
        if not os.path.exists(cache):            # Excel COM(Fasoo 에이전트 복호화)으로 1회 추출 시도
            os.makedirs(cache_dir, exist_ok=True)
            ps1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extract_active_sheet.ps1")
            try:
                subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1,
                                os.path.abspath(path), os.path.abspath(cache)],
                               capture_output=True, timeout=300)
            except Exception:
                pass
        if not os.path.exists(cache) or os.path.getsize(cache) < 100:
            print(f"[skip] {os.path.basename(path)} — 열 수 없음(DRM?)")
            return []
        with open(cache, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        hdr = [str(h or "").strip() for h in (rows[0] if rows else [])]
        if "리뷰유형" not in hdr or "매장명" not in hdr:
            return []
        print(f"[cache] {os.path.basename(path)} — DRM 평문 캐시 사용 ({len(rows)-1}행)")
        it = iter(rows[1:])
        wb = None
    else:
        it = wb.active.iter_rows(values_only=True)
        hdr = None
    if hdr is not None:
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8-sig", newline="") as f:
            tmp = f.name
            w = csv.writer(f)
            w.writerow(hdr + ["채널"])
            for row in it:
                w.writerow(list(row) + ["네이버"])
        try:
            return normalize_reviews_file(tmp)
        finally:
            os.remove(tmp)
    hdr = [str(h or "").strip() for h in next(it, [])]
    if "리뷰유형" not in hdr or "매장명" not in hdr:
        return []
    body = [["" if v is None else (v.strftime("%Y-%m-%d") if hasattr(v, "strftime") else v) for v in row]
            for row in it]
    wb.close()
    try:                                          # 평문일 때 캐시 저장(나중에 DRM 재암호화돼도 반영 유지)
        os.makedirs(cache_dir, exist_ok=True)
        with open(cache, "w", encoding="utf-8-sig", newline="") as cf:
            cw = csv.writer(cf); cw.writerow(hdr); cw.writerows(body)
    except Exception:
        pass
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8-sig", newline="") as f:
        tmp = f.name
        w = csv.writer(f)
        w.writerow(hdr + ["채널"])
        for row in body:
            w.writerow(row + ["네이버"])
    try:
        return normalize_reviews_file(tmp)
    finally:
        os.remove(tmp)


def load_merged_catchtable(path, skip_months):
    """프로그램 파일에 캐치테이블이 빠진 월(4~6월)을 merged 파일의 캐치테이블로 보충.
       이미 캐치테이블이 있는 월(skip_months)은 건너뜀(중복 방지). 감성은 평점 기반."""
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("source") or "").strip() != "catchtable":
                continue
            date = (r.get("review_date") or "").strip()[:10]
            if not date or date[:7] in skip_months:
                continue
            brand, store = clean_store(r.get("store_name", ""))
            out.append({
                "brand": brand, "store": f"{brand}·{store}", "store_short": store,
                "month": date[:7], "date": date, "text": r.get("review_text", "") or "",
                "source": "catchtable",
                "sentiment": classify_review(r.get("review_text", ""), r.get("rating", ""), "catchtable"),
                "wdate": date, "author": "", "collected": None,
            })
    return out


def load_merged_naver(path):
    """merged_reviews_*.csv (collect.py 대량수집 양식: store_name/review_text/rating/review_date/visit_date/source)
       의 네이버 행. 양식A(naver_collected_*.csv)와 달리 사전분류 감성이 없어 키워드 분류를 쓰므로
       prio 를 낮게(0.5) 주고, 같은 리뷰가 양식A에도 있으면 양식A의 사전분류 감성을 채택한다.
       날짜는 양식A의 '방문일자'와 맞추기 위해 visit_date 우선(없으면 review_date)."""
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("source") or "").strip() != "naver":
                continue
            date = parse_date((r.get("visit_date") or "").strip()[:10]
                              or (r.get("review_date") or "").strip()[:10])
            if not date:
                continue
            brand, store = clean_store(r.get("store_name", ""))
            out.append({
                "brand": brand, "store": f"{brand}·{store}", "store_short": store,
                "month": date[:7], "date": date, "text": r.get("review_text", "") or "",
                "source": "naver",
                "sentiment": classify_review(r.get("review_text", ""), r.get("rating", ""), "naver"),
                "_kw": True,
                "wdate": parse_date((r.get("review_date") or "").strip()[:10]) or date,
                "author": "", "collected": None,
            })
    return out


# ─────────────────────── 2025 월별 집계 (팀 월간 분석 워크북) ───────────────────────
# 2025년은 raw 리뷰 CSV 가 없고, 팀이 만든 월별 분석 엑셀(온라인 리뷰_25.MM월.xlsx)만 있다.
# 각 파일 TOTAL 시트의 '매장유형별 총건수/BAD/GOOD' 를 브랜드로 집계해 월·브랜드 추이에 주입.
# (매장 단위·리뷰 원문·출처분해는 워크북에 없으므로 2025는 추이/브랜드 집계까지만 — 매장 드릴다운은 2026+.)
WB_BRANDS = ["Chai", "호우섬", "서리재", "이타마에", "정육점"]


def _wb_brand(sub):
    s = str(sub).replace(" ", "")
    if "정육" in s or "바른고기" in s:
        return "정육점"
    if "서리재" in s:
        return "서리재"
    if "이타" in s:
        return "이타마에"
    if "호우섬" in s:          # 살롱드호우섬 포함
        return "호우섬"
    return "Chai"              # CHAI797 Black/Dining/UCD/JUCD/CD


def build_2025():
    """`_2025_cache.json`(extract_2025.py 가 Excel COM 으로 DRM 복호화 후 덤프한 캐시)를 읽어
    (months, by_month_total, by_month_brand, complaints) 반환. 캐시 없으면 ([],{},{},[]).
    워크북이 Fasoo DRM 으로 수시 재암호화돼 자동실행 때 못 읽으므로, 대화형에서 extract_2025.py 로 캐시 생성."""
    cache_path = os.path.join(REVIEW_DIR, "_2025_cache.json")
    if not os.path.exists(cache_path):
        print("[!] _2025_cache.json 없음 → 2025 미포함. 대화형에서 `python extract_2025.py` 실행 필요.")
        return [], {}, {}, []
    with open(cache_path, encoding="utf-8") as f:
        cache = json.load(f)
    sm_path = os.path.join(REVIEW_DIR, "_2025_summaries.json")
    summaries = {}
    if os.path.exists(sm_path):
        try:
            with open(sm_path, encoding="utf-8") as f:
                summaries = json.load(f)
        except Exception:
            summaries = {}

    months, bmt, bmb = [], {}, {}
    for m in sorted(cache.get("months", {})):
        mm = cache["months"][m]
        tot, bad, good = mm["total"], mm["bad"], mm["good"]
        months.append(m)
        bmt[m] = {"total": tot, "칭찬": good, "불만": bad, "중립": max(0, tot - bad - good),
                  "불만율": pct(bad, tot), "칭찬율": pct(good, tot)}
        bmb[m] = {}
        for b in WB_BRANDS:
            o = mm.get("brand", {}).get(b, {"total": 0, "칭찬": 0, "불만": 0})
            ot = o["total"]
            bmb[m][b] = {"total": ot, "칭찬": o["칭찬"], "불만": o["불만"],
                         "중립": max(0, ot - o["칭찬"] - o["불만"]),
                         "불만율": pct(o["불만"], ot), "칭찬율": pct(o["칭찬"], ot)}

    complaints = []
    for i, c in enumerate(cache.get("complaints", [])):
        if is_closed_store(c["brand"], c["store_short"]):
            continue
        summ = (summaries.get(str(i)) or c.get("team_summary") or "").strip()
        complaints.append({
            "brand": c["brand"], "store_short": c["store_short"],
            "month": c["month"], "date": c["date"], "type": c.get("type", ""),
            "summary": summ, "detail": (c.get("opinion") or "").strip(),
        })
    return months, bmt, bmb, complaints


# ───────────────────── 일별 리서치 (전일 유입 리뷰 일자별 확인) ─────────────────────
# 월별 집계와 달리 "언제 올라온 리뷰인가"를 본다. 기준일 = 작성일자(없으면 방문일자).
# 자동수집(naver_collected_YYYYMMDD)은 파일명이 수집일이라, 같은 리뷰의 최초 등장 파일 =
# 우리가 그 리뷰를 처음 인지한 날(first_seen) → "전일 새로 들어온 리뷰" 판별에 쓴다.
# 원문(records)은 용량 때문에 최근 REC_WINDOW 일만, 일별 건수(by_day)는 AGG_WINDOW 일까지.
# 원문(records)만 담는다 — UI가 추이·집계 없이 원문 목록만 보여주므로 by_day/by_seen 불필요.
# 기간(from~to)을 사용자가 정해 조회하므로 WINDOW 안의 리뷰를 전문(全文, 자르지 않음)으로 싣는다.
DAILY_WINDOW = 120       # 원문 보관 기간(일). 이 안이면 어느 날짜든 전문 조회 가능.
DAILY_COLS = ["d", "vd", "si", "s", "src", "cat", "author", "seen", "text"]


def build_daily(rows, window=DAILY_WINDOW):
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    end = today.isoformat()
    start = (today - datetime.timedelta(days=window - 1)).isoformat()

    sel = []
    for r in rows:
        d = r.get("wdate") or r.get("date")     # 올라온 날(작성일) 우선, 없으면 방문일
        if not d or d < start or d > end:
            continue
        sel.append((d, r))
    sel.sort(key=lambda x: (x[0], x[1]["store"], x[1].get("author") or ""), reverse=True)

    # 원문 목록. 매장명은 인덱스로 접어 용량을 줄인다. 텍스트는 자르지 않는다(줄바꿈만 정리).
    store_idx, stores, store_brand = {}, [], {}
    records = []
    for d, r in sel:
        st = r["store"]
        if st not in store_idx:
            store_idx[st] = len(stores)
            stores.append(st)
            store_brand[st] = r["brand"]
        txt = (r.get("text") or "").replace(chr(10), " ").replace(chr(13), " ").strip()
        records.append([d, r.get("date"), store_idx[st], r["sentiment"], r["source"],
                        r.get("cat") or "", r.get("author") or "", r.get("first_seen") or "",
                        txt])

    days = sorted({d for d, _ in sel}, reverse=True)                              # 작성일 기준 날짜
    collected_days = sorted({r.get("first_seen") for _, r in sel if r.get("first_seen")}, reverse=True)
    # 데이터 파일(프로그램 xlsx)로 채운 구간은 수집일이 없으므로 파일 저장일도 '최신 수집'으로 본다
    prog_dates = [datetime.date.fromtimestamp(os.path.getmtime(r["_file"])).isoformat()
                  for _, r in sel if r.get("_prio", 0) >= 2 and r.get("_file") and os.path.exists(r["_file"])]
    last_collected = max([d for d in collected_days[:1] + prog_dates if d], default=None)
    return {
        "from": start, "to": end, "window": window,
        "days": days, "collected_days": collected_days,
        "cols": DAILY_COLS, "stores": stores, "store_brand": store_brand,
        "records": records,
        "last_collected": last_collected,
        "n": len(records),
    }


def apply_program_analysis(rows):
    """프로그램 분석표(review_analysis_tables_*.xlsx '업로드리뷰원본')와 결과를 똑같이 맞춘다 (2026-12-07 사용자 지시).
       가장 최근 분석표가 월초(1~3일)부터 덮는 달은
       ① 네이버 감성 = 분석표 '리뷰감성(Gemini)'(긍정/부정/중립) — 우리 AI 재판정 안 함
       ② 네이버 건수 = 분석표와 같게 내용 없는 리뷰(별점만)는 뺀다 (분석표는 내용 있는 리뷰만 분석).
       분석표가 DRM 재암호화돼도 유지되게 평문일 때 data/reviews/_xlsx_cache/<이름>_gemini.csv 로 캐시."""
    files = sorted(glob.glob(os.path.join(REVIEW_DIR, "review_analysis_tables_*.xlsx")))
    if not files:
        return rows
    f = files[-1]
    cache = os.path.join(REVIEW_DIR, "_xlsx_cache", os.path.splitext(os.path.basename(f))[0] + "_gemini.csv")
    recs = None
    try:
        import pandas as pd
        u = pd.read_excel(f, sheet_name="업로드리뷰원본", dtype=str).fillna("")
        recs = [[a, b[:10], c, d] for a, b, c, d in
                zip(u["매장명"], u["방문일자"], u["리뷰내용"], u["리뷰감성(Gemini)"])]
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        with open(cache, "w", encoding="utf-8-sig", newline="") as cf:
            csv.writer(cf).writerows(recs)
    except Exception:
        if os.path.exists(cache):
            with open(cache, encoding="utf-8-sig", newline="") as cf:
                recs = list(csv.reader(cf))
    if not recs:
        print(f"[분석표] {os.path.basename(f)} 열 수 없음 — 건너뜀")
        return rows
    gem, days = {}, collections.defaultdict(set)
    for store, d, text, lab in recs:
        b, st = clean_store(store)
        d = parse_date(d)
        if not d or lab not in SENT_MAP:
            continue
        gem[(f"{b}·{st}", d, text.strip())] = SENT_MAP[lab]
        days[d[:7]].add(d)
    months = {m for m, ds in days.items() if min(ds)[8:10] <= "03"}
    out, hit, drop = [], 0, 0
    for r in rows:
        if r["source"] == "naver" and r["month"] in months:
            t = (r.get("text") or "").strip()
            if not t:
                drop += 1
                continue
            lab = gem.get((r["store"], r["date"], t))
            if lab:
                r["sentiment"], r["_gem"], r["sent_by"] = lab, True, "Gemini(분석표)"
                hit += 1
        out.append(r)
    print(f"[분석표] {os.path.basename(f)} → {sorted(months)} Gemini 감성 {hit}건 적용 · 내용 없는 리뷰 {drop}건 제외")
    return out


def dedupe_key(r):
    """중복 리뷰 판정 키. 캐치테이블은 출처마다 날짜 컬럼이 달라(방문↔작성) 내용 기준,
       네이버는 (매장·날짜·내용) 기준."""
    t = (r["text"] or "").strip()
    if r["source"] == "catchtable":
        return ("ct", r["store"], t) if t else ("ct", r["store"], r["date"], r["sentiment"])
    return (r["store"], r["date"], t)


FLOOR_PROG = 15


def build_reviews():
    files = [f for f in sorted(glob.glob(os.path.join(REVIEW_DIR, "*.csv")))
             if not os.path.basename(f).startswith("_")]
    if not files:
        raise SystemExit("data/reviews/ 에 CSV가 없습니다. 월별 리뷰 파일을 넣어주세요.")
    # prio: 프로그램(매크로) 파일 = 2(감성 신뢰: Gemini/사전분류), 자동수집·merged = 1.
    # 같은 리뷰가 양쪽에 있으면 prio 높은(프로그램) 감성을 채택 — 자동수집 키워드 감성이 덮어쓰지 않게.
    rows, used = [], []
    first_seen, wdate_map = {}, {}      # 중복 제거 키 → 최초 수집일 / 작성일자
    for p in files:
        rs = normalize_reviews_file(p)
        if rs:
            bn = os.path.basename(p)
            prio = 1 if (bn.startswith("naver_collected") or "merged" in bn.lower()) else 2
            for r in rs:
                r["_prio"] = prio
                r["_file"] = p
            rows.extend(rs)
            used.append(bn)
    for p in sorted(glob.glob(os.path.join(REVIEW_DIR, "NaverReviews_*.xlsx"))):
        rs = load_program_xlsx(p)
        if rs:
            for r in rs:
                r["_prio"] = 2
                r["_file"] = p
            rows.extend(rs)
            used.append(os.path.basename(p))
    if not rows:
        raise SystemExit("인식 가능한 월별 리뷰 양식(리뷰유형/리뷰감성)이 없습니다.")
    # 캐치테이블 보충: 프로그램 파일에 캐치테이블이 없는 월을 merged 파일에서 채움.
    # merged 파일은 여러 개 쌓이므로 전부 훑는다(예전엔 merged[0] 1개만 봐서 최신 수집분이 누락됐음).
    merged = sorted(f for f in glob.glob(os.path.join(REVIEW_DIR, "*.csv"))
                    if "merged" in os.path.basename(f).lower())
    ct_months = {r["month"] for r in rows if r["source"] == "catchtable"}
    for mp in merged:
        add = load_merged_catchtable(mp, ct_months)
        if add:
            for r in add:
                r["_prio"] = 1
            rows.extend(add)
            used.append(os.path.basename(mp) + " (catchtable 보충)")
    # 네이버 보충: merged 파일(collect.py 대량수집)의 네이버 행. 양식A(naver_collected)에는
    # 수집 실패·부분수집으로 빠진 리뷰가 많아(예: 2026-07) 여기서 채운다. 중복은 아래 dedup 이 제거.
    for mp in merged:
        add = load_merged_naver(mp)
        if add:
            for r in add:
                r["_prio"] = 0.5      # 양식A(1) < merged(0.5) — 사전분류 감성이 있는 양식A 우선
            rows.extend(add)
            used.append(os.path.basename(mp) + " (naver 보충)")
    # 대시보드 대상 브랜드(BRANDS)만 집계 — 미등록 브랜드·접두어 없는 미상 매장은 제외
    rows = [r for r in rows if r["brand"] in BRANDS and not is_closed_store(r["brand"], r["store"])]
    # 프로그램(매크로)이 그 달 네이버의 주력 소스면(프로그램 건수 ≥ 자동 건수) 프로그램 100% 사용 →
    # 그 달의 자동수집 네이버 제외. 프로그램이 spillover 수준(자동보다 적음)인 달은 자동수집 유지(당월 등).
    prog_n = collections.Counter(r["month"] for r in rows if r.get("_prio", 0) >= 2 and r["source"] == "naver")
    auto_n = collections.Counter(r["month"] for r in rows if r.get("_prio", 0) < 2 and r["source"] == "naver")
    drop_naver_months = {m for m in prog_n if prog_n[m] >= auto_n.get(m, 0)}
    # 데이터 파일(프로그램)이 기준: 그 달 1~3일부터 시작하는 프로그램 파일이 있으면(=당월 주력 파일)
    # 프로그램 마지막 날짜까지는 자동수집 네이버를 버리고 프로그램 값만 쓴다. 이후 날짜만 자동수집 보충.
    # (auto_n 은 여러 수집 파일의 중복까지 세므로 건수 비교만으론 당월이 자동수집으로 남는 문제가 있었음)
    # 그 달의 주력 데이터 파일 = 그 달 네이버 행이 가장 많은 프로그램 파일. 주력 파일 범위(마지막 날짜까지)는
    # 자동수집뿐 아니라 '더 오래된' 프로그램 파일의 넘침분(예: 9월 파일의 10/1 방문분)도 버린다 —
    # 최신 데이터 파일에서 수정·삭제된 리뷰가 옛 파일 값으로 남지 않게.
    per_file = collections.defaultdict(list)
    for r in rows:
        if r.get("_prio", 0) >= 2 and r["source"] == "naver" and r.get("date") and r.get("_file"):
            per_file[(r["month"], r["_file"])].append(r["date"])
    main_file = {}
    for (m, f), ds in per_file.items():
        if m not in main_file or len(ds) > len(per_file[(m, main_file[m])]):
            main_file[m] = f
    # 적용 대상은 가장 최근에 넣은 데이터 파일이 주력인 달(=진행 중인 당월)뿐. 확정된 과거 월은 기존 집계 유지.
    newest = max(main_file.values(), key=os.path.getmtime) if main_file else None
    prog_until = {}
    for m, f in main_file.items():
        ds = per_file[(m, f)]
        if f == newest and len(ds) >= FLOOR_PROG and min(ds)[8:10] <= "03":
            prog_until[m] = (max(ds), f, os.path.getmtime(f))

    def overridden(r):
        m = r["month"]
        if r["source"] != "naver" or m not in prog_until or (r.get("date") or "") > prog_until[m][0]:
            return False
        if r.get("_prio", 0) < 2:
            return True
        f = r.get("_file")
        return bool(f) and f != prog_until[m][1] and os.path.getmtime(f) < prog_until[m][2]
    rows = [r for r in rows
            if not ((r.get("_prio", 0) < 2 and r["source"] == "naver" and r["month"] in drop_naver_months)
                    or overridden(r))]
    # 중복 제거(우선순위 반영). 캐치테이블은 출처마다 날짜 컬럼이 달라(방문↔작성) 내용 기준,
    # 네이버는 (매장·날짜·내용) 기준. 동일 리뷰면 prio 높은(프로그램 감성) 행을 채택.
    best = {}
    # 같은 키(매장·날짜·내용)라도 한 파일 안에서 작성자가 다르면 서로 다른 리뷰(주로 별점만 남긴 빈 리뷰).
    # 키별로 '한 파일 안의 서로 다른 작성자 수'의 최댓값만큼 살린다 — 파일 간 중복·같은 작성자 중복 행은 1건.
    by_author = {}      # (키, 파일) → {작성자: 행}
    for r in rows:
        k = dedupe_key(r)
        if r.get("author") and (r["source"] == "naver" or not (r["text"] or "").strip()):
            by_author.setdefault((k, r.get("_file") or "merged"), {}).setdefault(r["author"], r)
        ex = best.get(k)
        if ex is None or r.get("_prio", 0) > ex.get("_prio", 0):
            best[k] = r
        # 일별 유입: 같은 리뷰가 여러 수집분에 있으면 가장 이른 수집일 = 우리가 처음 인지한 날
        if r.get("collected"):
            cur_seen = first_seen.get(k)
            if cur_seen is None or r["collected"] < cur_seen:
                first_seen[k] = r["collected"]
        # 작성일자는 자동수집분에만 있으므로(프로그램 파일엔 없음) 키 단위로 따로 보존
        if r.get("wdate") and k not in wdate_map:
            wdate_map[k] = r["wdate"]
    for k, r in best.items():
        if first_seen.get(k):
            r["first_seen"] = first_seen[k]
        if not r.get("wdate") and wdate_map.get(k):
            r["wdate"] = wdate_map[k]
    extra, widest = [], {}
    for (k, f), au in by_author.items():
        if len(au) > len(widest.get(k, {})):
            widest[k] = au
    for k, au in widest.items():
        if len(au) < 2 or k not in best:
            continue
        keep = best[k]
        others = [(a, r) for a, r in au.items() if a != keep.get("author")]
        # 대표 행의 작성자가 그 파일에 없으면(다른 파일에서 채택) 대표 행이 그중 1명 몫 → 하나 덜 더한다
        if keep.get("author") not in au:
            others = others[1:]
        for a, r in others:
            extra.append(dict(keep, author=a, wdate=keep.get("wdate") or r.get("wdate")))
    rows = apply_program_analysis(list(best.values()) + extra)
    rows = refine_sentiment(rows)
    # 별점만 있고 내용 없는 리뷰는 불만으로 세지 않음 → 중립 처리(전체 건수는 유지).
    # 네이버·캐치테이블 공통. 실제 불만 텍스트가 있는 리뷰만 불만 건수·불만 상세에 반영.
    for r in rows:
        if r["sentiment"] == "불만" and not has_content(r.get("text")):
            r["sentiment"] = "중립"
    # raw 리뷰 파이프라인은 2026-01~ 만 담당(월별 CSV 존재). 2025년은 raw 리뷰가 없고
    # 팀 월간 분석 워크북(온라인 리뷰_25.MM월.xlsx)만 있어 build_2025()가 집계로 별도 주입한다.
    # (여기서 2025를 포함하면 캐치테이블 과거분·네이버 방문일자 잔여만 잡혀 실제보다 훨씬 적게 나옴.)
    START_MONTH = "2026-01"
    FLOOR = 15
    mcount = collections.Counter(r["month"] for r in rows)
    cand = [m for m in sorted(mcount) if m >= START_MONTH and mcount[m] >= FLOOR]
    # 부분 월(수집 중인 당월·파일 경계 잔여)은 제외 — 중앙값의 25% 미만이면 월 비교를 왜곡한다.
    # 당월이 25%를 넘길 만큼 쌓이면 자동으로 다시 포함된다.
    if len(cand) >= 3:
        med = statistics.median(mcount[m] for m in cand)
        partial = [m for m in cand if mcount[m] < med * 0.25]
        if partial:
            print(f"[skip] 부분 월 제외(중앙값 {med:,.0f}의 25% 미만): "
                  + ", ".join(f"{m}({mcount[m]:,}건)" for m in partial))
        cand = [m for m in cand if m not in set(partial)]
    months = cand
    rowset = [r for r in rows if r["month"] in months]
    cur = months[-1]
    prev = months[-2] if len(months) > 1 else None
    brands = BRANDS

    def agg(subset):
        c = collections.Counter(r["sentiment"] for r in subset)
        tot = len(subset)
        return {"total": tot, "칭찬": c["칭찬"], "불만": c["불만"], "중립": c["중립"],
                "불만율": pct(c["불만"], tot), "칭찬율": pct(c["칭찬"], tot)}

    by_month_total = {m: agg([r for r in rowset if r["month"] == m]) for m in months}
    by_month_brand = {m: {b: agg([r for r in rowset if r["month"] == m and r["brand"] == b]) for b in brands}
                      for m in months}

    # 매장 랭킹 (현재월, 불만율 내림차순; 표본 10건 이상만 신뢰)
    cur_rows = [r for r in rowset if r["month"] == cur]
    prev_rows = [r for r in rowset if r["month"] == prev] if prev else []
    stores = sorted({r["store"] for r in cur_rows})
    store_rank = []
    for s in stores:
        sub = [r for r in cur_rows if r["store"] == s]
        a = agg(sub)
        psub = [r for r in prev_rows if r["store"] == s]
        pa = agg(psub) if psub else None
        store_rank.append({
            "store": s, "brand": sub[0]["brand"], "total": a["total"],
            "불만": a["불만"], "불만율": a["불만율"],
            "prev_불만율": pa["불만율"] if pa else None,
            "delta": round(a["불만율"] - pa["불만율"], 1) if pa else None,
        })
    store_rank.sort(key=lambda x: x["store"])                       # 동률 시 가나다순(결정론적)
    store_rank.sort(key=lambda x: (x["불만율"], x["불만"]), reverse=True)

    # TOP3 불만 매장 (불만 건수 많은 순, 표본 10건 이상)
    top3 = sorted([s for s in store_rank if s["total"] >= 10],
                  key=lambda x: (x["불만"], x["불만율"]), reverse=True)[:3]

    # 토픽 빈도 (현재월 불만 리뷰)
    cur_complaints = [r for r in cur_rows if r["sentiment"] == "불만"]
    topic_freq = collections.Counter()
    topic_brand = collections.defaultdict(lambda: collections.Counter())
    for r in cur_complaints:
        for tp in tag_topics(r["text"]):
            topic_freq[tp] += 1
            topic_brand[tp][r["brand"]] += 1

    source_split = collections.Counter(r["source"] for r in cur_rows)
    by_month_source = {m: dict(collections.Counter(r["source"] for r in rowset if r["month"] == m)) for m in months}
    # 월별 칭찬/불만 키워드 TOP (전체 비어있지 않은 것 저장 → 프런트가 기간 합산 후 TOP3)
    by_month_keywords = {}
    for m in months:
        pr = [r for r in rowset if r["month"] == m and r["sentiment"] == "칭찬"]
        cm = [r for r in rowset if r["month"] == m and r["sentiment"] == "불만"]
        by_month_keywords[m] = {"praise": keyword_counts(pr, PRAISE_KW),
                                "complaint": keyword_counts(cm, COMPLAINT_KW)}

    # 매장×월 집계 (전 매장 — 검색·기간별 TOP3용). 매달 신규 오픈 매장도 자동 포함.
    store_month = {}
    store_brand = {}
    for r in rowset:
        store_brand[r["store"]] = r["brand"]
        mm = store_month.setdefault(r["store"], {}).setdefault(
            r["month"], {"total": 0, "칭찬": 0, "불만": 0, "중립": 0})
        mm["total"] += 1
        mm[r["sentiment"]] += 1
    # 불만 리뷰 상세 (매장 검색 드릴다운 / 기간 TOP3 근거). 텍스트 포함.
    complaints = [{"store": r["store"], "brand": r["brand"], "month": r["month"],
                   "date": r["date"], "text": r["text"].replace("\n", " ").strip(),
                   "src": r["source"], "by": r.get("sent_by", ""), "why": r.get("ai_reason", ""),
                   "prev": r.get("collector_sentiment", "")}
                  for r in rowset if r["sentiment"] == "불만"]
    complaints.sort(key=lambda x: x["date"], reverse=True)

    data = {
        "months": months, "brands": brands, "current_month": cur, "prev_month": prev,
        "by_month_total": by_month_total, "by_month_brand": by_month_brand,
        "store_rank": store_rank, "top3_stores": top3,
        "topic_freq": dict(topic_freq.most_common()),
        "topic_brand": {k: dict(v) for k, v in topic_brand.items()},
        "source_split": dict(source_split),
        "by_month_source": by_month_source,
        "by_month_keywords": by_month_keywords,
        "store_month": store_month, "store_brand": store_brand,
        "stores": sorted(store_brand.keys()), "complaints": complaints,
        "source_file": ", ".join(used),
        "n_reviews": len(rowset),
        "daily": build_daily(rows),
    }

    # 2025년 팀 월간 분석 워크북(집계) 주입 — 추이/브랜드 차트를 2025-01 까지 확장.
    # 매장 단위·원문·출처는 워크북에 없어 by_month_total/by_month_brand 만 채운다(프런트는 그 외 월별 구조를 ||{} 로 방어).
    try:
        m25, bmt25, bmb25, cmp25 = build_2025()
    except Exception as e:
        m25, bmt25, bmb25, cmp25 = [], {}, {}, []
        print(f"[!] 2025 집계 실패({type(e).__name__}: {e}) — 2025 없이 진행")
    if m25:
        add_months = [m for m in m25 if m not in data["months"]]
        data["months"] = sorted(add_months + data["months"])
        data["by_month_total"].update(bmt25)
        data["by_month_brand"].update(bmb25)
        n25 = sum(bmt25[m]["total"] for m in bmt25)
        data["n_reviews"] += n25
        data["_n2025"] = n25
        data["_months2025"] = add_months
        # 2025 불만 상세를 complaints 에 주입 — 매장명을 2026 매장키에 정합(표기 흔들림 흡수).
        def _nk(s):
            return re.sub(r"[\s점·]", "", s or "")
        idx = {_nk(st): st for st in store_brand}
        for c in cmp25:
            cand = f"{c['brand']}·{c['store_short']}"
            store = idx.get(_nk(cand), cand)
            if store not in store_brand:
                store_brand[store] = c["brand"]        # 2025 전용 매장(2026 미존재)도 검색 가능하게 등록
                idx[_nk(cand)] = store
            data["complaints"].append({
                "store": store, "brand": c["brand"], "month": c["month"],
                "date": c["date"], "text": c["summary"] or "(요약 없음)",
                "detail": c["detail"], "type": c["type"], "src2025": True,
            })
        data["complaints"].sort(key=lambda x: x["date"], reverse=True)
        data["store_brand"] = store_brand
        data["stores"] = sorted(store_brand.keys())
        data["_n2025_complaints"] = len(cmp25)

    # Claude용 추출본 (TOP3 매장 불만 텍스트 + 토픽 샘플)
    def sample_complaints(store, n=25):
        txts = [r["text"].replace("\n", " ").strip()
                for r in cur_rows if r["store"] == store and r["sentiment"] == "불만"]
        return txts[:n]

    ai_top3 = [{"store": s["store"], "brand": s["brand"], "불만율": s["불만율"],
                "불만건수": s["불만"], "total": s["total"],
                "prev_불만율": s["prev_불만율"],
                "complaints": sample_complaints(s["store"])} for s in top3]
    topic_pool = [r["text"].replace("\n", " ").strip() for r in cur_complaints]
    return data, {"current_month": cur, "top3_stores": ai_top3,
                  "topic_sample": topic_pool[:80], "topic_freq": dict(topic_freq.most_common())}


# ─────────────────────────────  SL&C VOC  ─────────────────────────────
CAT_MAP = {"불만족": "불만", "불만": "불만", "칭찬": "칭찬", "의견": "기타", "문의": "문의"}
COLS = ["NO", "매장명", "등록일", "구분", "문의유형", "작성자", "연락처", "이메일",
        "답변유형", "제목", "내용", "등록일시", "답변", "답변여부", "답변일"]


def voc_brand(name):
    n = name or ""
    if "Chai" in n or "차이" in n:
        return "Chai"
    if "호우섬" in n:
        return "호우섬"
    if "서리재" in n:
        return "서리재"
    if "이타마에" in n:
        return "이타마에"
    if "정육" in n:
        return "정육점"
    if "어온가" in n:
        return "어온가"
    if "상림" in n:
        return "상림숯집"
    for kw, b in NOPREFIX_BRAND:
        if kw in n:
            return b
    return "(미상)"


def mask_name(s):
    s = (s or "").strip()
    if len(s) <= 1:
        return s or "익명"
    return s[0] + "○" * (len(s) - 1)


def parse_dt(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def _prev_voc():
    """직전 data.js 의 voc 블록 복원 (VOC 원본 DRM 잠김 시 보존용)."""
    p = os.path.join(HERE, "data.js")
    if not os.path.exists(p):
        return None
    try:
        txt = open(p, encoding="utf-8").read()
        i, j = txt.find("{"), txt.rfind("}")
        return json.loads(txt[i:j + 1]).get("voc")
    except Exception:
        return None


# ── Fasoo DRM 복호화 폴백 (eck/eck_build.py 와 동일 원리) ─────────────
# 이 PC의 VOC(고객의 소리) xls 내보내기는 사내 Fasoo DRM 으로 재암호화되어
# pandas.read_html 이 직접 못 읽는다. Fasoo 에이전트가 살아있는 대화형 세션에서는
# Excel COM 으로 열면 복호화되므로, PowerShell 로 첫 시트 값을 평문 CSV 로 덤프해 파싱한다.
_PS_DUMP = r'''
$ErrorActionPreference='Stop'; $xl=$null
try{
  $xl=New-Object -ComObject Excel.Application
  $xl.Visible=$false; $xl.DisplayAlerts=$false
  $wb=$xl.Workbooks.Open("__PATH__",0,$true)
  $ws=$wb.Sheets.Item(1); $u=$ws.UsedRange; $d=$u.Value2
  $rows=$u.Rows.Count; $cols=$u.Columns.Count
  $sw=New-Object System.IO.StreamWriter("__OUT__",$false,(New-Object System.Text.UTF8Encoding($true)))
  for($r=1;$r -le $rows;$r++){ $line=New-Object System.Collections.Generic.List[string]
    for($c=1;$c -le $cols;$c++){ $v=$d.GetValue($r,$c); if($null -eq $v){$v=''}; $v=[string]$v
      if($v -match '[",\n]'){ $v='"'+($v -replace '"','""')+'"' }; $line.Add($v) }
    $sw.WriteLine([string]::Join(',',$line)) }
  $sw.Close(); $wb.Close($false); $xl.Quit()
}finally{ if($xl){[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)} }
'''


def _voc_df_via_excel(path):
    """DRM 잠긴 VOC xls → Excel COM 으로 첫 시트를 평문 CSV 덤프 후 header=None DataFrame 반환.
    비대화형(작업 스케줄러)에서 Excel COM 이 안 뜨면 None (상위에서 이전값 폴백)."""
    import pandas as pd
    key = hashlib.md5(os.path.abspath(path).encode("utf-8")).hexdigest()[:12]
    out = os.path.join(tempfile.gettempdir(), f"voc_drm_{key}.csv")
    if not (os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path)):
        ps = _PS_DUMP.replace("__PATH__", os.path.abspath(path)).replace("__OUT__", out)
        try:
            subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                           check=True, capture_output=True, timeout=180)
        except Exception:
            return None
    if not (os.path.exists(out) and os.path.getsize(out) > 0):
        return None
    df = pd.read_csv(out, header=None, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    # Excel COM(Value2)은 날짜셀을 시리얼 숫자(예: 46222.85)로 준다 → 날짜 문자열로 복원.
    # 헤더행(row0)에서 날짜 컬럼을 찾아 그 열만 변환.
    epoch = datetime.datetime(1899, 12, 30)
    if len(df):
        hdr = list(df.iloc[0])
        date_cols = [i for i, h in enumerate(hdr)
                     if any(k in str(h) for k in ("일자", "등록일", "답변일", "방문"))]
        for c in date_cols:
            for r in range(1, len(df)):
                v = str(df.iat[r, c]).strip()
                try:
                    fv = float(v)
                except (ValueError, TypeError):
                    continue
                if fv > 1:  # 유효 시리얼(1899-12-31 이후)
                    dt = epoch + datetime.timedelta(days=fv)
                    df.iat[r, c] = dt.strftime("%Y-%m-%d %H:%M:%S")
    return df


def build_voc():
    import pandas as pd
    path = latest(os.path.join(VOC_DIR, "*.xls")) or latest(os.path.join(VOC_DIR, "*.xlsx"))
    if not path:
        return None, None
    try:
        tables = pd.read_html(path)
        df = max(tables, key=lambda d: d.shape[0])
    except Exception as e:
        df = _voc_df_via_excel(path)  # DRM → Excel COM 복호화 CSV
        if df is None:
            prev = _prev_voc()
            print(f"[!] VOC 원본 읽기 실패({type(e).__name__}) - DRM 잠김·Excel COM 실패. "
                  f"기존 data.js 의 VOC {('유지' if prev else '없음')}. "
                  f"VOC 갱신하려면 DRM 해제 환경(대화형)에서 build.py 재실행.")
            return prev, None
    df = df.iloc[1:]  # 첫 행은 헤더(웹 내보내기라 <th>가 없음)
    df.columns = COLS[:df.shape[1]]
    recs = []
    for _, row in df.iterrows():
        name = str(row.get("매장명", "")).strip()
        cat = CAT_MAP.get(str(row.get("구분", "")).strip(), "기타")
        reg = parse_dt(str(row.get("등록일시", "")) if str(row.get("등록일시", "")).strip() not in ("", "nan") else str(row.get("등록일", "")))
        rep = parse_dt(str(row.get("답변일", "")))
        content = str(row.get("내용", "")).strip()
        status = str(row.get("답변여부", "")).strip()
        resp_h = round((rep - reg).total_seconds() / 3600, 1) if (reg and rep) else None
        recs.append({
            "store": name, "brand": voc_brand(name), "category": cat,
            "inquiry_type": str(row.get("문의유형", "")).strip(),
            "title": str(row.get("제목", "")).strip(),
            "content": content,
            "author": mask_name(str(row.get("작성자", ""))),
            "reg": reg.strftime("%Y-%m-%d") if reg else "", "month": reg.strftime("%Y-%m") if reg else "",
            "status": status,
            "reply": str(row.get("답변", "")).strip() if str(row.get("답변", "")).strip() not in ("nan", "") else "",
            "resp_h": resp_h,
            "critical": any(k in content for k in CRITICAL_KW),
        })
    recs = [r for r in recs if not is_closed_store(r["brand"], r["store"])]
    months = sorted({r["month"] for r in recs if r["month"]})
    # VOC는 소표본(월 누적 스냅샷)이므로 전체 접수분을 현황으로 집계 — 미답변/크리티컬 누락 방지
    cur = f"{months[0]}~{months[-1]}" if months else ""
    cur_recs = recs

    cat_c = collections.Counter(r["category"] for r in cur_recs)
    status_c = collections.Counter(r["status"] for r in cur_recs)
    resp_times = [r["resp_h"] for r in cur_recs if r["resp_h"] is not None]
    inquiry = collections.Counter((r["inquiry_type"], r["category"]) for r in cur_recs)
    store_c = collections.Counter(r["store"] for r in cur_recs)

    voc = {
        "current_month": cur, "months": months, "n": len(cur_recs),
        "kpi": {
            "불만": cat_c.get("불만", 0),
            "총접수": len(cur_recs), "칭찬": cat_c.get("칭찬", 0),
            "문의": cat_c.get("문의", 0), "기타": cat_c.get("기타", 0),
        },
        "by_inquiry": {f"{it}/{ct}": n for (it, ct), n in inquiry.most_common()},
        "inquiry_type_count": dict(collections.Counter(r["inquiry_type"] for r in cur_recs)),
        "store_rank": [{"store": s, "n": n} for s, n in store_c.most_common(15)],
        "by_month": {m: collections.Counter(r["category"] for r in recs if r["month"] == m) for m in months},
        # 전체 레코드 — 프런트에서 기간(월별·구간)으로 필터해 KPI·문의유형·크리티컬 재집계
        "records": [
            {"store": r["store"], "brand": r["brand"], "category": r["category"],
             "inquiry_type": r["inquiry_type"], "title": r["title"], "content": r["content"],
             "reply": r["reply"], "author": r["author"], "reg": r["reg"],
             "month": r["month"], "critical": r["critical"]}
            for r in cur_recs],
        "source_file": os.path.basename(path),
    }
    # by_month Counter → dict
    voc["by_month"] = {m: dict(c) for m, c in voc["by_month"].items()}

    ai_voc = [{"store": r["store"], "category": r["category"], "inquiry_type": r["inquiry_type"],
               "content": r["content"], "status": r["status"], "reply": r["reply"]}
              for r in cur_recs if r["critical"] or r["category"] == "불만"][:30]
    return voc, ai_voc


def main():
    reviews, ai_rev = build_reviews()
    voc, ai_voc = build_voc()
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M")
    payload = {"generated_at": now, "reviews": reviews, "voc": voc}

    with open(os.path.join(HERE, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.REVIEW_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n")

    ai_input = {"generated_at": now, "reviews": ai_rev, "voc": ai_voc}
    with open(os.path.join(HERE, "ai_input.json"), "w", encoding="utf-8") as f:
        json.dump(ai_input, f, ensure_ascii=False, indent=1)

    print(f"[OK] data.js 생성  (리뷰 {reviews['n_reviews']}건, 현재월 {reviews['current_month']})")
    if voc:
        print(f"[OK] VOC {voc['n']}건 (기간 {voc['current_month']})")
    print(f"[OK] ai_input.json 생성 → Claude가 읽고 ai_notes.js를 작성합니다.")
    print(f"     TOP3 불만 매장: {[s['store'] for s in reviews['top3_stores']]}")


if __name__ == "__main__":
    main()
