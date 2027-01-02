# -*- coding: utf-8 -*-
"""어온가 도곡점 — 고양점(EONGA) 덱을 그대로 복사하고 매장 정보만 바꿔 EONGA_DOGOK 으로 넣는다.

  python build/eonga_dogok.py     # src/data.json · quiz.json 만 고친다 (원본 PPTX 불필요, 여러 번 돌려도 같다)

eonga.py(고양점)를 다시 돌린 뒤에는 이 스크립트도 다시 돌린다.
도곡점만의 내용은 고양점을 건드리지 말고 여기에 더한다. 사진은 고양점 것을 함께 쓰고, 배치도는 eonga_dogok_floor.py 로 따로 그린다.
"""
import copy, io, json, os, sys

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
BASE, BRAND, STORE = "EONGA", "EONGA_DOGOK", "어온가 도곡점"

FACTS = [
    ("매장명", STORE),
    ("영업시간", "11:00 ~ 22:00 / LAST ORDER 21:00"),
    ("점장님", "고진희 점장님"),
    ("주방실장", "구혜자 실장님"),
    ("객단가", "22,000원"),
    ("주차 안내", "“지하주차장 이용하시면 됩니다.” (2시간)"),
    ("화장실 위치", "“카운터 나가서 왼편으로 돌아서 직진하면 왼편에 위치합니다.”"),
    ("유모차 / 휠체어", "유모차는 매장 통유리창으로 매장 밖에 보관합니다. / 휠체어 고객은 통로 넓은 좌석으로 안내"),
    ("매장 이용", "1인 1메인메뉴 주문, 미취학 아동은 키즈메뉴 주문"),
    ("한상차림 기준", "2인 이상 주문 가능 (시그니처 中 2인 / 大 3인)"),
]
# 매장 정보와 어긋나는 본문 문구 (고양점 → 도곡점)
TEXT = [
    ("유모차는 대기 공간에 주차하시면 됩니다.", "유모차는 매장 통유리창으로 매장 밖에 보관합니다."),
    ("무료 주차 가능합니다.", "지하주차장 이용하시면 됩니다. 2시간 이용 가능합니다."),
    # 시그니처 기준 인원 中 2인 · 大 3인 (점장 요청 2027-01-01)
    ("시그니처 中 2~3인 / 大 3~4인", "시그니처 中 2인 / 大 3인"),
    ("시그니처 한상차림은 中 2~3인, 大 3~4인 기준입니다.", "시그니처 한상차림은 中 2인, 大 3인 기준입니다."),
]
# 반찬 운영 — 도곡점은 정식·차림 모두 기본 3찬만 세팅, 나머지는 반찬바 셀프 (사용자 지시 2026-12-28)
# 기본 3찬은 매일 바뀌므로 반찬 이름을 적지 않는다 (사용자 지시 2026-12-28). 응대 멘트는 업무연락 '1/5 어온가 판매가 조정 및 메뉴·운영 변경'(2026-12-18) ③
SET3 = "기본 3찬(매일 변경)"
SAY3 = "“어온가는 남도식으로 반찬을 넉넉하게 차려드려요. 기본 반찬 외에 반찬바에 준비된 찬도 마음껏 가져다드세요.”"
OLD_SAY = "“반찬은 저쪽 반찬바에 준비되어 있습니다. 원하시는 만큼 무한으로 남도식 반찬을 즐기시면 됩니다.”"
SELF = SET3 + "만 세팅 — 나머지 반찬은 반찬바 셀프 이용 안내"
# (고양점 문구, 도곡점 문구, 매뉴얼에 나오는 횟수)
BANCHAN = [
    ("1인 정식은 반찬 제공 X — 고객님께 사전 멘트", SELF, 1),
    (OLD_SAY, SAY3, 1),
    ("된장찌개 + 계란찜 + 남도식 반찬 12종 (+반찬바 이용 가능)", "된장찌개 + 계란찜 + 기본 3찬 (나머지 반찬은 반찬바 셀프 이용)", 1),
    ("메인 + 솥밥 + 된장찌개 + 계란찜 + 남도식 반찬", "메인 + 솥밥 + 된장찌개 + 계란찜 + 기본 3찬", 1),
    ("반찬 10찬은 반찬기 사용 — 나무 트레이 사용 X", SET3 + "만 반찬기에 세팅 — 나무 트레이 사용 X", 1),
    ("스페셜 반찬 2찬은 스페셜 반찬기 사용", "나머지 반찬은 세팅하지 않고 반찬바 셀프 이용 안내", 1),
    ("반찬 12 — 좌우 배치", SET3 + "만 세팅 — 나머지 반찬은 반찬바 셀프 이용", 2),
    ("직원 · 반찬은 반찬바에서 직접 골라 담아 드시면 됩니다. 그릇은 반찬바 하단에 있습니다.",
     "직원 · (기본 3찬을 놓으며) " + SAY3[1:-1] + " 그릇은 반찬바 오른쪽 파티션 옆에 있습니다.", 1),
    ("제철 재료로 준비한 남도식 반찬 12종을 직접 골라 담아 드시면 됩니다.",
     "기본 반찬 3가지는 테이블에 준비해 드리고, 나머지 남도식 반찬은 반찬바에서 직접 골라 담아 드시면 됩니다.", 1),
    ("1인 정식은 반찬을 테이블에 내지 않습니다 — 주문 시 반찬바 이용을 먼저 안내",
     "정식 · 차림 모두 " + SET3 + "만 테이블에 세팅합니다", 1),
    # 빈 그릇 위치 = 반찬바 오른쪽 파티션 옆 (사용자 지시 2026-12-31)
    ("고객용 그릇은 반찬바 하단에 상시 보충", "고객용 빈 그릇은 반찬바 오른쪽 파티션 옆에 상시 보충", 1),
    ("그릇은 반찬바 하단에 있으며,", "그릇은 반찬바 오른쪽 파티션 옆에 있으며,", 1),
    # 착석 전 기본 세팅 = 매장 사진(2026-12-31) 기준
    ("테이블 세팅 《 온수 – 앞접시 – 물컵 – 냉수 순서 》", "기본 세팅 (고객 착석 전) — 2인 · 4인", 1),
    ("[기본 세팅] 온수 (테이블 왼쪽) · 냉수 (테이블 오른쪽)",
     "[주전자] 온수 · 냉수는 테이블 안쪽 태블릿 옆 — 4인석은 온수 왼쪽 · 냉수 오른쪽, 2인석은 태블릿 왼쪽에 함께", 1),
    ("국 그릇, 조개 접시, 물컵 8개 (왼쪽 → 오른쪽)", "[좌석마다] 앞접시 1개 + 그 위에 물컵을 엎어서 1개 — 2인석 2세트, 4인석 3세트", 1),
]
MENU_TEXT = [
    (OLD_SAY, SAY3),
    ("1인 정식은 반찬 제공 X — 반찬바 이용을 사전 안내", SELF),
    ("반찬 10찬은 반찬기(나무 트레이 X), 스페셜 2찬은 스페셜 반찬기", SELF),
    ("반찬 : 찬기 10 + 스페셜 반찬기 2 + ", "반찬 : 찬기 3 (기본 3찬) + "),
    ("+ 반찬 12종", "+ 기본 3찬"),
    ("中 2~3인 기준", "中 2인 기준"),
    ("大 3~4인 기준", "大 3인 기준"),
    ("3~4인 기준 모둠", "3인 기준 모둠"),
]
# 고양점 문제 → 도곡점 문제 (첫 보기가 정답)
QUIZ = {
    "시그니처 한상차림 (中)의 기준 인원은?": ("시그니처 한상차림 (中)의 기준 인원은?", ["2인", "1인", "3인", "4인"]),
    # 식사시간 2시간 제한은 도곡점에서 삭제 (점장 요청 2027-01-01) → 주문 기준 문제로 교체
    "어온가의 식사시간 운영 기준은?": (
        "어온가 도곡점의 매장 이용(주문) 기준은?",
        ["1인 1메인메뉴 주문, 미취학 아동은 키즈메뉴", "테이블당 메인메뉴 1개 주문", "2인당 메인메뉴 1개 주문", "주문 기준 없음"]),
    "유모차를 가지고 오신 고객께 드리는 안내는?": (
        "유모차를 가지고 오신 고객께 드리는 안내는?",
        ["매장 밖(통유리창 쪽)에 보관하도록 안내", "테이블 옆에 두시도록 안내", "화장실 앞에 두시도록 안내", "반입이 안 된다고 안내"]),
    "어온가 스타필드 고양점의 주차 안내는?": (
        "어온가 도곡점의 주차 안내는?",
        ["지하주차장 이용 (2시간)", "지상 주차장 이용 (1시간)", "매장 앞 노상 주차", "주차 불가"]),
    "1인 정식을 주문한 고객의 반찬은?": (
        "정식 · 차림을 주문한 고객의 반찬은?",
        ["기본 3찬만 세팅하고 나머지는 반찬바 셀프 이용을 안내한다", "테이블에 12찬을 모두 차려 드린다",
         "반찬을 내지 않고 반찬바만 안내한다", "반찬이 없다고 안내한다"]),
    "남도식 모둠 생선조림 차림에 함께 나가지 않는 것은?": (
        "남도식 모둠 생선조림 차림에 함께 나가지 않는 것은?", ["된장찌개", "계란찜", "흑미 솥밥", "기본 3찬"]),
}


def load(name):
    return json.load(io.open(os.path.join(SRC, name), encoding="utf-8"))


def main():
    data = [d for d in load("data.json") if d["brand"] != BRAND]
    decks = copy.deepcopy([d for d in data if d["brand"] == BASE])
    for d in decks:
        d["brand"] = BRAND
        d["id"] = d["id"].replace("eonga-", "eonga-dogok-")
        if d["kind"] != "manual":
            s = json.dumps(d["items"], ensure_ascii=False)
            for a, b in MENU_TEXT:
                assert a in s, "고양점 문구가 바뀜: " + a
                s = s.replace(a, b)
            d["items"] = json.loads(s)
            continue
        d["sub"] = STORE
        info = next(p for p in d["pages"] if p["title"] == "우리 매장 정보")
        info["blocks"] = [dict(head=k, lines=[v], kind="meta", x=0, w=6.7, y=i / 10.0) for i, (k, v) in enumerate(FACTS)]
        plan = next(im for im in info["images"] if im.get("plan"))
        plan.update(src="img/eonga-dogok-floorplan.jpg", h=4.24)   # build/eonga_dogok_floor.py
        bar = next(p for p in d["pages"] if p["title"] == "반찬 바")
        bar["images"][0] = dict(src="img/eonga-dogok-banchan-map.jpg", y=0.0, x=0, w=6.0, h=2.78, plan=True,
                                hd="반찬 스테이션 배치", cap="고객이 홀에서 이용")   # build/eonga_dogok_banchan.py
        # 매장 촬영본 (build/eonga_dogok_photo.py) — 고양점 반찬 사진 자리에 도곡점 반찬바 사진
        bar["images"][1:] = [
            dict(src="img/eonga-dogok-bar-1.jpg", y=0.4, x=0, w=6.0, h=2.94, full=True,
                 cap="반찬바 전체 — 왼쪽부터 반찬 12종 · 소스 3종 · 파티션 · 빈 그릇 자리"),
            dict(src="img/eonga-dogok-bar-2.jpg", y=0.7, x=0, w=6.0, h=2.03, full=True,
                 cap="쇼케이스 한 칸에 반찬 6종 일렬 — 그릇마다 뒤에 집게통 1개")]
        bar["blocks"].insert(0, dict(head="반찬바 배치 순서 (왼쪽 → 오른쪽)", kind="normal", x=0, w=6.7, y=0.2, lines=[
            "반찬 12종 — 일렬로 배치, 쇼케이스 한 칸에 6종씩", "비빔밥 소스 3종 — 반찬 오른쪽 (김자반 · 어간장 · 비빔소스)",
            "파티션 — 소스와 빈 그릇 사이", "빈 그릇 — 파티션 옆 (비빔밥 그릇 · 반찬 그릇)"]))
        # 2인·4인 세팅 사진은 12찬 차림이라 3찬 합성 예시로 바꾼다 (build/eonga_dogok_table.py)
        table = next(p for p in d["pages"] if p["title"] == "기본 세팅")
        table["images"][:] = [im for im in table["images"] if im["src"] != "img/eonga-set-table.jpg"] + [
            dict(src="img/eonga-dogok-base-2p.jpg", y=0.4, x=0, w=6.0, h=4.58, full=True, cap="2인 기본 세팅 — 앞접시 + 물컵 2세트"),
            dict(src="img/eonga-dogok-base-4p.jpg", y=0.8, x=0, w=6.0, h=5.22, full=True,
                 cap="4인 기본 세팅 — 앞접시 + 물컵 3세트")]
        for im in table["images"]:
            for k, h in (("2p", 5.35), ("4p", 3.75)):
                if im["src"] == "img/eonga-set-%s.jpg" % k:
                    im.update(src="img/eonga-dogok-set-%s.jpg" % k, h=h, full=True,
                              cap="%s인 한상차림 세팅 예시 (합성 사진) — 기본 3찬은 매일 바뀝니다" % k[0])
        assert sum("dogok-set" in im["src"] for im in table["images"]) == 2
        use = next(b for b in bar["blocks"] if b["head"] == "반찬바 이용 기준")
        use["lines"].insert(1, "나머지 반찬은 고객이 반찬바에서 셀프로 이용 — 첫 세팅 때 모든 테이블에 안내")
        say = next(b for b in bar["blocks"] if b["head"] == "반찬바 응대")
        say["lines"].insert(0, SAY3)
        # 식사시간 2시간 제한 삭제 (점장 요청 2027-01-01) → '장시간 식사 고객' 응대도 빼고 번호를 당긴다
        wait = next(p for p in d["pages"] if any(b.get("head") == "③ 장시간 식사 고객" for b in p["blocks"]))
        wait["blocks"] = [b for b in wait["blocks"] if b.get("head") != "③ 장시간 식사 고객"]
        for b in wait["blocks"]:
            b["head"] = b["head"].replace("④", "③").replace("⑤", "④")
        s = json.dumps(d["pages"], ensure_ascii=False)
        for a, b, n in BANCHAN:
            assert s.count(a) == n, "고양점 문구가 바뀜: " + a
            s = s.replace(a, b)
        for a, b in TEXT:
            assert s.count(a) == 1, "고양점 문구가 바뀜: " + a
            s = s.replace(a, b)
        assert "고양" not in s
        d["pages"] = json.loads(s)
    at = max(i for i, d in enumerate(data) if d["brand"] == BASE) + 1
    data[at:at] = decks
    io.open(os.path.join(SRC, "data.json"), "w", encoding="utf-8", newline="").write(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")))

    quiz = load("quiz.json")
    mc, hit = copy.deepcopy(quiz[BASE]["mc"]), 0
    for m in mc:
        if m["q"][1] in QUIZ:
            q, o = QUIZ[m["q"][1]]
            m["q"], m["o"], hit = ["", q], [["", x] for x in o], hit + 1
    assert hit == len(QUIZ), "고양점 문제 문구가 바뀜"
    quiz[BRAND] = dict(mc=mc)
    io.open(os.path.join(SRC, "quiz.json"), "w", encoding="utf-8", newline="\r\n").write(
        json.dumps(quiz, ensure_ascii=False, indent=1))
    print("[OK] 어온가 도곡점 덱 %d개 · 지식 문제 %d" % (len(decks), len(mc)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
