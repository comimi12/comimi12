/* 삼천리 SL&C SOP — 개인 스마트폰용 교육 앱
 *
 * 저장은 전부 기기 안(localStorage). 로그인도 서버도 없다.
 * 직원이 자기 폰에서 학습을 체크하고, 마지막에 트레이너 서명을 받아
 * 6자리 수료코드를 만들어 매니저에게 보내는 구조. */
(function () {
  'use strict';

  var DATA = [], BRANDS = [], INDEX = [];
  var $rail = document.getElementById('rail');
  var $hd = document.getElementById('hd');
  var $main = document.getElementById('main');
  var $sheet = document.getElementById('sheet');
  var $sheetBody = document.getElementById('sheetBody');

  var BRAND_META = {
    KSC: { name: 'KALBI SOCIAL CLUB', kr: '칼비 소셜 클럽 · 코리안 바비큐',
           mark: 'KALBI', tag: '코리안 바비큐' },
    WASA: { name: 'IZAKAYA WASA', kr: '이자카야 와사 · 스시 · 로바타',
            mark: 'WASA', tag: '이자카야 · 스시' },
    // 한국 매장 — 화면 문구·본문 모두 한글만 쓴다(ko). 원본 구성이 달라 과정·포지션을 따로 둔다.
    EONGA: { name: '어온가-고양점', kr: '어온가-고양점 · 남도 직화 정찬', mark: '어온가-고양점', tag: '남도 생선구이',
             store: '어온가 스타필드 고양점', ko: true,
             positions: [
               { id: 'hall', label: '홀 서버', group: 'FOH' },
               { id: 'cashier', label: '캐셔 · 안내', group: 'FOH' },
               { id: 'kitchen', label: '주방', group: 'BOH' },
               { id: 'manager', label: '점장 · 매니저', group: 'MGMT' }
             ],
             course: [
               { g: '브랜드 · 매장', t: 'SL&C · 포지셔닝 · 경험 3요소', m: '브랜드 소개' },
               { g: '브랜드 · 매장', t: '영업시간 · 주차 · 테이블 배치도', m: '우리 매장 정보' },
               { g: '기본 기준', t: '두발 · 유니폼 · 공통 사항', m: '용모 복장 가이드' },
               { g: '기본 기준', t: '손 씻기 · 근무 전 준비 · 안전', m: '위생과 안전관리' },
               { g: '매장 운영', t: '기물 16종과 쓰임새', m: '기물 명칭 및 용도' },
               { g: '매장 운영', t: '테이블 · 한상차림 세팅 기준', m: '기본 세팅' },
               { g: '매장 운영', t: '반찬 12종 · 이용 기준', m: '반찬 바' },
               { g: '메뉴 제공', t: '정식 · 차림 · 일품 · 곁들임 · 주류', m: '메뉴별 제공 기준' },
               { g: '메뉴 제공', t: '일품요리 · 모둠 생선구이 멘트', m: '시그니처 랜딩 서비스' },
               { g: '서비스', t: '입점부터 퇴점까지', m: '고객 응대 스크립트' },
               { g: '서비스', t: '첫인사 ~ 고급 서비스', m: '서비스 포인트 10' },
               { g: '서비스', t: '대기 Q&A · 상황별 멘트', m: '대기 고객 · 현장 상황별 응대' },
               { g: '서비스', t: '잘못된 응대어 → 올바른 응대어', m: '고객불만 예방 멘트' },
               { g: '서비스', t: '고객이 자주 묻는 10가지', m: '자주 묻는 질문' }
             ] },
    // 한국 매장 — 어온가와 같은 한글 전용. 원본(11/19)에 있는 것만 과정으로 둔다(build/sanglim.py).
    SANGLIM: { name: '상림숯집', kr: '상림숯집 · 참숯 갈비', mark: '상림숯집', tag: '참숯 갈비',
               store: '상림숯집', ko: true,
               positions: [
                 { id: 'hall', label: '홀 직원', group: 'FOH' },
                 { id: 'kitchen', label: '주방', group: 'BOH' },
                 { id: 'manager', label: '매니저', group: 'MGMT' },
                 { id: 'gm', label: '점장 · 실장', group: 'MGMT' }
               ],
               course: [
                 { g: '브랜드 · 매장', t: '상림(桑林) · 핵심 가치 · 무드', m: '브랜드 소개' },
                 { g: '브랜드 · 매장', t: '점장 · 실장 · 테이블 배치도', m: '우리 매장 정보' },
                 { g: '기본 기준', t: '점장 · 매니저 · 홀 직원 유니폼', m: '용모 복장 가이드' },
                 { g: '기본 기준', t: '손 씻기 · 참숯 그릴 안전', m: '위생과 안전관리' },
                 { g: '매장 운영', t: '테이블 · 고기 · 식사 기물', m: '기물 명칭 및 용도' },
                 { g: '매장 운영', t: '고기 테이블 세팅 7가지', m: '기본 세팅' },
                 { g: '매장 운영', t: '착화 → 석쇠 예열 → 고기 올리기 8단계', m: '숯 착화 및 고기 제공 타이밍' },
                 { g: '매장 운영', t: '메뉴별 반찬 · 부위별 소스', m: '반찬 · 소스' },
                 { g: '서비스', t: '입점부터 퇴점까지 · 상황별 메뉴 추천', m: '고객 응대 스크립트' },
                 { g: '서비스', t: '첫 방문 · 가족 · 기념일 · 모임 · 점심', m: '상황별 추천 판매 멘트' },
                 { g: '서비스', t: '음료 · 주류 · 와인 · 위스키 가격과 서빙', m: '음료 · 주류 안내' },
                 { g: '서비스', t: '고객이 자주 묻는 12가지', m: '자주 묻는 질문' }
               ] },
    // 한국 매장 — 어온가와 같은 입문 매뉴얼 양식(영업지원팀 2026.04). build/seorijae.py
    SEORIJAE: { name: '서리재 직화-청주점', kr: '서리재 직화 · 청주점', mark: '서리재 직화-청주점', tag: '직화한식',
                store: '서리재 직화 청주점', ko: true,
                positions: [
                  { id: 'hall', label: '홀 직원', group: 'FOH' },
                  { id: 'kitchen', label: '주방', group: 'BOH' },
                  { id: 'manager', label: '선임매니저', group: 'MGMT' },
                  { id: 'gm', label: '점장', group: 'MGMT' }
                ],
                course: [
                  { g: '브랜드 · 매장', t: '서리풀의 정취를 담은 집 · 직화 한식', m: '브랜드 소개' },
                  { g: '브랜드 · 매장', t: '영업시간 · 주차 · 화장실 · 이용 기준', m: '우리 매장 정보' },
                  { g: '기본 기준', t: '두발 · FOH · BOH 유니폼', m: '용모 복장 가이드' },
                  { g: '기본 기준', t: '손 씻기 · 근무 전 준비', m: '위생과 안전관리' },
                  { g: '매장 운영', t: '기물 14종과 쓰임새', m: '기물 명칭 및 용도' },
                  { g: '매장 운영', t: '테이블 · 서랍 · 비빔밥 코너', m: '기본 세팅' },
                  { g: '메뉴 제공', t: '특선 4인 · LA 갈비 · 주꾸미 · 제육 · 생선', m: '차림 메뉴 응대 멘트' },
                  { g: '메뉴 제공', t: '1인 정찬 4종 · 일상한식 6종', m: '직화구이 정찬' },
                  { g: '메뉴 제공', t: '직화구이 추가 · 솥밥 · 곁들임', m: '추가 · 곁들임 응대 멘트' },
                  { g: '서비스', t: '입점부터 퇴점까지', m: '고객 응대 스크립트' },
                  { g: '서비스', t: '첫인사 ~ 고급 서비스', m: '서비스 포인트 10' },
                  { g: '서비스', t: '대기 Q&A · 상황별 멘트 · 비빔밥 코너', m: '대기 고객 · 현장 상황별 응대' },
                  { g: '서비스', t: '잘못된 응대어 → 올바른 응대어', m: '고객불만 예방 멘트' },
                  { g: '서비스', t: '고객이 자주 묻는 11가지', m: '자주 묻는 질문' }
                ] }
  };
  // 어온가 도곡점 — 고양점과 과정·포지션이 같다. 진도·시험은 따로 쌓인다. build/eonga_dogok.py
  BRAND_META.EONGA_DOGOK = {
    name: '어온가-도곡점', kr: '어온가-도곡점 · 남도 직화 정찬', mark: '어온가-도곡점', tag: '남도 생선구이',
    store: '어온가 도곡점', ko: true,
    positions: BRAND_META.EONGA.positions, course: BRAND_META.EONGA.course
  };
  // 매장 선택 화면·상단 매장 표시줄 — br: 매장(지점), area: 묶음, ini: 색 타일 글자
  var STORE_META = {
    EONGA: { nm: '어온가', br: '고양점', area: 'KR', ini: '어' },
    EONGA_DOGOK: { nm: '어온가', br: '도곡점', area: 'KR', ini: '어' },
    SANGLIM: { nm: '상림숯집', br: '', area: 'KR', ini: '상' },
    SEORIJAE: { nm: '서리재 직화', br: '청주점', area: 'KR', ini: '서' },
    KSC: { nm: 'KALBI SOCIAL CLUB', br: 'BREA', area: 'US', ini: 'K' },
    WASA: { nm: 'IZAKAYA WASA', br: 'BREA', area: 'US', ini: 'W' }
  };
  function storeOf(b) { return STORE_META[b] || { nm: (BRAND_META[b] || {}).name || b, br: '', area: 'KR', ini: b.charAt(0) }; }
  function isKo(b) { return !!(BRAND_META[b] || {}).ko; }
  function KO() { return isKo(S.brand); }
  /** 한글 전용 브랜드면 국문만, 아니면 "영문 · 국문" */
  function T(en, kr, sep) { return KO() ? kr : en + (sep == null ? ' · ' : sep) + kr; }
  function courseOf(b) { return (BRAND_META[b] || {}).course || COURSE; }

  /* ── 저장소 ───────────────────────────────────────── */
  var KEY = 'slnc-sop-v1';
  var S = {
    brand: 'KSC', theme: '',
    picked: 0,     // 매장을 직접 고른 적이 있는가 — 없으면 첫 화면에서 매장 선택부터 보여준다
    me: { name: '', phone: '', pos: '', posLabel: '', start: '' },
    done: {},      // "deckId:n" | "menu:deckId:chip"  ->  ISO 날짜
    study: {},     // 같은 키 -> { s: 머문 초, d: 스크롤 도달 % }
    daily: {},     // "YYYY-MM-DD|deckId:n|g|i"        ->  true
    sign: null,    // { img, by, at }
    team: [],      // 관리자 기기에 모인 팀 수료 보고
    quiz: {},      // 브랜드 -> { best, last, at, tries }  (메뉴 시험)
    qseen: {},     // 브랜드 -> 직전 시험에 나온 문항 키 (재시험 때 다른 문제를 먼저 낸다)
    adminOn: 0,
    q: ''
  };
  try {
    var raw = localStorage.getItem(KEY);
    if (raw) {
      var o = JSON.parse(raw);
      Object.keys(o || {}).forEach(function (k) { S[k] = o[k]; });
      // 이 화면이 생기기 전부터 쓰던 기기 — 쓰던 매장을 그대로 이어 간다
      if (o && o.picked == null) S.picked = (S.brand !== 'KSC' || (S.me && S.me.name) || Object.keys(S.done || {}).length) ? 1 : 0;
    }
  } catch (e) { /* 시크릿 모드 등 — 기본값으로 진행 */ }

  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify({
        brand: S.brand, picked: S.picked, theme: S.theme, me: S.me,
        done: S.done, study: S.study, daily: S.daily, sign: S.sign,
        team: S.team, adminOn: S.adminOn, dv: S.dv, quiz: S.quiz, qseen: S.qseen
      }));
    } catch (e) { /* 저장 불가여도 화면은 계속 동작 */ }
  }

  /* ── 유틸 ─────────────────────────────────────────── */
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  var HANGUL = /[가-힣]/;
  function splitEnKr(t) {
    var i = t.search(HANGUL);
    if (i < 25) return [t, ''];
    var en = t.slice(0, i).trim(), kr = t.slice(i).trim();
    if (!kr || en.split(/\s+/).length < 4) return [t, ''];
    return [en, kr];
  }
  /** 화면 문구는 영문 위 / 국문 아래로 함께 보여준다 */
  function L(en, kr) {
    // 한글 전용 브랜드(어온가)는 국문 한 줄만
    if (KO()) return '<span class="l"><span class="l-en">' + esc(kr || en) + '</span></span>';
    return '<span class="l"><span class="l-en">' + esc(en) + '</span>'
      + '<span class="l-kr">' + esc(kr) + '</span></span>';
  }
  /** 한 줄로 붙여 쓸 때 */
  function Li(en, kr) { return KO() ? esc(kr) : esc(en) + ' · ' + esc(kr); }
  /** 메뉴 카드용 축소본 (build/thumbs.py 산출물) */
  function thumb(src) { return src.replace(/^img\/(.+)\.[a-z]+$/, 'img/t/$1.jpg'); }

  function titleMain(t) { return String(t).split('|')[0].trim(); }
  function titleKr(t) { return String(t).split('|').slice(1).join(' · ').trim(); }
  function today() {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0')
      + '-' + String(d.getDate()).padStart(2, '0');
  }
  function ico(p) { return '<svg viewBox="0 0 24 24">' + p + '</svg>'; }
  var I = {
    home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.6V21h14V9.6"/>',
    book: '<path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v18H6.5A2.5 2.5 0 0 0 4 22z"/><path d="M4 17.5A2.5 2.5 0 0 1 6.5 15H20"/>',
    dish: '<path d="M3 11h18"/><path d="M12 11a7 7 0 0 1 7-7"/><path d="M4 11a8 8 0 0 0 16 0"/><path d="M5 20h14"/>',
    check: '<rect x="3" y="4" width="18" height="17" rx="3"/><path d="m8 12 3 3 5-6"/>',
    award: '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 7 5-2.5 5 2.5-1.5-7"/>',
    right: '<path d="m9 18 6-6-6-6"/>',
    left: '<path d="m15 18-6-6 6-6"/>',
    tick: '<path d="m5 12 5 5 9-10"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.2-3.2"/>',
    moon: '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/>',
    share: '<path d="M12 15V3"/><path d="m8 7 4-4 4 4"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/>',
    copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
    reset: '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
    play: '<path d="M4.5 5.5a2 2 0 0 1 3-1.7l10 6.5a2 2 0 0 1 0 3.4l-10 6.5a2 2 0 0 1-3-1.7z"/>',
    pen: '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/><path d="m8.5 15 2 2 4-4.5"/>',
    team: '<circle cx="9" cy="8" r="3.4"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16.5 5.2a3.4 3.4 0 0 1 0 5.6"/><path d="M18 14.4a6.5 6.5 0 0 1 3.5 5.6"/>'
  };

  /* ── 데이터 헬퍼 ───────────────────────────────────── */
  function decksOf(b) { return DATA.filter(function (d) { return d.brand === b; }); }
  function deckById(id) {
    for (var i = 0; i < DATA.length; i++) if (DATA[i].id === id) return DATA[i];
    return null;
  }
  function mainManual(b) {
    return decksOf(b).filter(function (d) {
      return d.kind === 'manual' && d.id.indexOf('lite') < 0;
    })[0];
  }
  function menuDeck(b) {
    return decksOf(b).filter(function (d) { return d.kind === 'menu'; })[0];
  }
  function pageOf(deck, n) {
    var r = null;
    (deck.pages || []).forEach(function (p) { if (p.n === n) r = p; });
    return r;
  }
  function chaptersOf(deck) {
    var out = [], cur = null;
    (deck.pages || []).forEach(function (p) {
      if (p.divider) { cur = { ch: p.ch, name: p.title, sub: p.sub || '', pages: [] }; out.push(cur); return; }
      if (!cur) { cur = { ch: '00', name: '시작하기', sub: '표지 · 목차', pages: [] }; out.push(cur); }
      cur.pages.push(p);
    });
    return out.filter(function (c) { return c.pages.length; });
  }
  /** 포지션 = CH.03/04/05 안의 직급별 SOP 페이지 */
  function positionsOf(b) {
    var deck = mainManual(b), out = [];
    if (!deck) return out;
    // 어온가 매뉴얼에는 직급별 SOP 장이 없다 — 포지션은 이름표로만 쓴다(과정에 추가되는 장 없음)
    var fixed = (BRAND_META[b] || {}).positions;
    if (fixed) {
      return fixed.map(function (x) {
        return { id: deck.id + ':' + x.id, n: 0, label: x.label, kr: '', group: x.group };
      });
    }
    chaptersOf(deck).forEach(function (c) {
      if (['03', '04', '05'].indexOf(c.ch) < 0) return;
      c.pages.forEach(function (p) {
        out.push({ id: deck.id + ':' + p.n, n: p.n, label: titleMain(p.title), kr: titleKr(p.title),
                   group: c.ch === '05' ? 'MGMT' : (c.ch === '03' ? 'FOH' : 'BOH') });
      });
    });
    return out;
  }
  function catsOf(deck) {
    var out = [];
    (deck.items || []).forEach(function (it) { if (it.chip && out.indexOf(it.chip) < 0) out.push(it.chip); });
    return out;
  }

  /* ── 입문 매뉴얼 (간소화) ─────────────────────────────
   * 휴대폰으로 훑는 교육용이라 전체 매뉴얼 대신 꼭 필요한 장만 순서대로 남긴다.
   * 남길 페이지는 원본 제목 앞부분으로 집는다 — 두 브랜드가 같은 생성기 산출물이라 제목이 같다. */
  var COURSE = [
    { g: 'BRAND & STORE', gk: '브랜드 · 매장', t: '브랜드 소개', m: 'THE BRAND' },
    { g: 'BRAND & STORE', gk: '브랜드 · 매장', t: '우리 매장 정보', m: 'STORE FACT SHEET' },
    { g: 'STANDARDS', gk: '기본 기준', t: '용모 · 복장 기준', m: 'GROOMING & UNIFORM' },
    { g: 'STANDARDS', gk: '기본 기준', t: '직급별 역할', m: 'POSITION MAP' },
    { g: 'STANDARDS', gk: '기본 기준', t: '클락인 · 클락아웃 규정', m: 'CLOCK-IN & CLOCK-OUT' },  // extra_pages.py
    { g: 'MY POSITION', gk: '내 포지션', t: '내 포지션 표준 절차', role: true },
    { g: 'SERVICE', gk: '서비스', t: '서비스 10단계', m: 'STEPS OF SERVICE' },
    { g: 'SERVICE', gk: '서비스', t: '고급 사케 제공', m: 'PREMIUM SAKE SERVICE' },  // extra_pages.py, WASA만 (KSC는 페이지 없어 자동 건너뜀)
    { g: 'SERVICE', gk: '서비스', t: '안전교육', m: 'RESTAURANT SAFETY CALL-OUTS' },  // build/extra_pages.py 추가 페이지
    { g: 'SERVICE', gk: '서비스', t: '86 (품절) 처리', m: '86 ITEM' },  // extra_pages.py
    { g: 'SERVICE', gk: '서비스', t: '상황별 응대', m: 'SITUATIONAL PLAYBOOK' },
    { g: 'SERVICE', gk: '서비스', t: '컴플레인 응대', m: 'RECOVERY & COMPLAINT' }
    // 안전·법규(주류/알러지/위생/비상/근로)와 참고 자료(알러지 표·메뉴 지식)는
    // 사용자 요청으로 과정에서 제외. 오픈·마감 체크리스트는 '체크리스트' 탭에 있다.
  ];

  /** 간소화 과정의 페이지 목록 (순서 = COURSE 순서) */
  function coursePages(b) {
    var deck = mainManual(b), out = [], used = {};
    if (!deck) return out;
    courseOf(b).forEach(function (c) {
      if (c.role) {
        if (!S.me.pos || S.me.pos.indexOf(deck.id) !== 0) return;
        var rn = parseInt(S.me.pos.split(':')[1], 10), rp = pageOf(deck, rn);
        if (rp) out.push({ k: S.me.pos, kind: 'page', g: c.g, gk: c.gk,
                           label: titleMain(rp.title), sub: titleKr(rp.title),
                           deck: deck.id, n: rn });
        return;
      }
      var hit = null;
      deck.pages.forEach(function (p) {
        if (hit || p.divider || used[p.n]) return;
        if (titleMain(p.title).toUpperCase().indexOf(c.m.toUpperCase()) === 0) hit = p;
      });
      if (hit) {
        used[hit.n] = 1;
        // 어디서든 영문 먼저, 국문 번역이 그 아래
        out.push({ k: deck.id + ':' + hit.n, kind: 'page', g: c.g, gk: c.gk,
                   label: titleMain(hit.title), sub: c.t, deck: deck.id, n: hit.n });
      }
    });
    return out;
  }

  /** 필수 항목: 간소화 과정 페이지 + 메뉴 카테고리 전부 */
  function course(b) {
    var out = coursePages(b).map(function (x) {
      return { k: x.k, kind: 'page', ch: x.g, chName: x.gk || x.g,
               label: x.label, deck: x.deck, n: x.n };
    });
    var md = menuDeck(b);
    if (md) {
      catsOf(md).forEach(function (c) {
        out.push({ k: 'menu:' + md.id + ':' + c, kind: 'menu', ch: 'MENU', chName: '메뉴 SOP',
                   label: c, deck: md.id, cat: c });
      });
      // 메뉴 시험 80점 이상이어야 이수 — 통과하면 'quiz:브랜드'가 완료로 찍힌다
      out.push({ k: 'quiz:' + b, kind: 'quiz', ch: 'TEST', chName: '메뉴 시험',
                 label: isKo(b) ? '메뉴 시험 · ' + QUIZ_PASS + '점 이상' : 'MENU TEST · ' + QUIZ_PASS + '+' });
    }
    return out;
  }
  function progress(b) {
    var c = course(b), n = 0;
    c.forEach(function (x) { if (S.done[x.k]) n++; });
    return { done: n, total: c.length, pct: c.length ? Math.round(n / c.length * 100) : 0, items: c };
  }
  function isDone(k) { return !!S.done[k]; }
  function toggleDone(k) {
    if (S.done[k]) delete S.done[k];
    else S.done[k] = new Date().toISOString();
    if (S.sign) S.sign.stale = true;   // 서명 후 내용이 바뀌면 표시
    save();
  }

  /* ── 학습 시간 ────────────────────────────────────────
   *  스크롤만 내리고 완료를 눌러 버리면 이수 기록이 아무 뜻이 없다.
   *  화면에 머문 시간과 스크롤 도달률을 재고, 분량에 맞는 최소 시간을
   *  채우기 전에는 완료 버튼을 열어 주지 않는다.
   *  시간은 화면이 보이는 동안만, 그리고 1분 넘게 손이 멈추면 세지 않는다
   *  (켜 두고 자리를 뜬 시간까지 학습으로 잡히면 숫자가 의미를 잃는다). */
  var IDLE_MS = 60000, DEPTH_OK = 80;
  var TR = { items: [], act: Date.now(), timer: null, n: 0 };

  function studyOf(k) { var x = S.study[k]; return { s: (x && x.s) || 0, d: (x && x.d) || 0 }; }
  function studyTotal(b) {
    var n = 0;
    course(b).forEach(function (x) { n += studyOf(x.k).s; });
    return n;
  }
  function mmss(s) {
    s = Math.max(0, Math.round(s));
    return s >= 60 ? (Math.floor(s / 60) + '분' + (s % 60 ? ' ' + (s % 60) + '초' : '')) : (s + '초');
  }
  function mins(s) { return Math.max(s > 0 ? 1 : 0, Math.round(s / 60)) + '분'; }

  /** 실제로 그려진 분량으로 최소 학습 시간을 정한다.
   *  영문·국문이 함께 나오므로 글자 수는 넉넉히 나누고, 사진은 한 장에 4초로 친다.
   *  한 항목 2분을 넘기지 않는다 — 전 과정을 다 채워도 20분 남짓이다. */
  function needOf(el) {
    var txt = ((el.innerText || '').replace(/\s+/g, ' ').trim()).length;
    var imgs = el.querySelectorAll('img').length;
    return Math.max(20, Math.min(120, Math.round(txt / 14) + imgs * 4));
  }

  function gateOf(k, need) {
    var st = studyOf(k);
    return { sec: st.s, dep: st.d, left: Math.max(0, need - st.s),
             ok: st.s >= need && st.d >= DEPTH_OK };
  }
  function gateHtml(g, need) {
    if (g.ok) return '';
    var msg = g.left > 0 ? '조금만 더 읽어 주세요 · ' + mmss(g.left) + ' 남음'
                         : '끝까지 내려 주세요';
    return '<div class="bar"><i style="width:'
      + Math.round(Math.min(100, need ? g.sec / need * 100 : 0)) + '%"></i></div>'
      + '<div class="gatetx">' + esc(msg) + '</div>';
  }

  /** 화면을 그린 뒤에 호출 — 완료 버튼마다 제 분량만큼 최소 시간을 매긴다 */
  function mountStudy() {
    TR.items = [];
    var btns = $main.querySelectorAll('[data-done]');
    for (var i = 0; i < btns.length; i++) {
      var b = btns[i], sec = b.closest('[data-study]') || $main;
      var need = needOf(sec);
      b.dataset.need = need;
      TR.items.push({ k: b.dataset.done, need: need, el: sec === $main ? null : sec });
    }
    save();          // 화면을 옮길 때마다 여기까지 쌓인 시간을 확정해 둔다
    paintGate();
  }

  /** 여러 분류가 한 화면에 있으면, 지금 화면 한가운데 있는 분류에 시간을 준다 */
  function pickItem() {
    if (TR.items.length <= 1) return TR.items[0] || null;
    var mid = window.innerHeight / 2, best = null, bd = 1e9;
    TR.items.forEach(function (it) {
      if (!it.el) return;
      var r = it.el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > window.innerHeight) return;
      var d = Math.abs((r.top + r.bottom) / 2 - mid);
      if (d < bd) { bd = d; best = it; }
    });
    return best;
  }
  function depthOf(it) {
    if (!it.el) {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      return h <= 8 ? 100 : Math.min(100, Math.round(window.scrollY / h * 100));
    }
    var r = it.el.getBoundingClientRect();
    if (r.height <= 0) return 0;
    return Math.max(0, Math.min(100, Math.round((window.innerHeight - r.top) / r.height * 100)));
  }

  function paintGate() {
    var btns = $main.querySelectorAll('[data-done][data-need]');
    for (var i = 0; i < btns.length; i++) {
      var b = btns[i], k = b.dataset.done;
      var tip = b.parentNode.querySelector('.gate');
      if (isDone(k)) { b.disabled = false; if (tip) tip.innerHTML = ''; continue; }
      var g = gateOf(k, +b.dataset.need);
      b.disabled = !g.ok;
      if (tip) tip.innerHTML = gateHtml(g, +b.dataset.need);
    }
  }

  function trackTick() {
    if (document.hidden || !TR.items.length) return;
    if (Date.now() - TR.act > IDLE_MS) return;          // 자리 비움
    var it = pickItem();
    if (!it) return;
    var st = S.study[it.k] || (S.study[it.k] = { s: 0, d: 0 });
    st.s++;
    var d = depthOf(it);
    if (d > st.d) st.d = d;
    if (++TR.n % 5 === 0) save();                      // 매초 저장하지는 않는다
    paintGate();
  }
  function trackPing() { TR.act = Date.now(); }

  TR.timer = setInterval(trackTick, 1000);
  ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart', 'scroll']
    .forEach(function (ev) { window.addEventListener(ev, trackPing, { passive: true }); });
  document.addEventListener('visibilitychange', function () { trackPing(); save(); });
  window.addEventListener('pagehide', save);

  /** 이름·포지션·진도·서명일로 만드는 6자리 대조코드.
   *  씨앗을 전부 보고서 본문에 싣기 때문에, 관리자 화면에서 코드를 다시 계산해
   *  위·변조 여부를 확인할 수 있다. */
  function codeFrom(name, posLabel, brand, done, total, at) {
    var seed = [name, posLabel, brand, done + '/' + total, at].join('|');
    var h = 5381;
    for (var i = 0; i < seed.length; i++) h = ((h * 33) ^ seed.charCodeAt(i)) >>> 0;
    var A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', out = '';
    for (var j = 0; j < 6; j++) { out += A[h % 32]; h = Math.floor(h / 32) + 7919; }
    return out;
  }
  function certCode(b) {
    var p = progress(b);
    return codeFrom(S.me.name, S.me.posLabel, b, p.done, p.total, S.sign ? S.sign.at : '');
  }

  /* ── 라우팅 ───────────────────────────────────────── */
  function route() {
    var h = location.hash.replace(/^#\/?/, '');
    var parts = h.split('/').filter(Boolean).map(decodeURIComponent);
    return { t: parts[0] || 'sop', a: parts[1] || '', b: parts[2] || '', c: parts[3] || '' };
  }
  function go(p) { location.hash = '#/' + p; }

  var TABS = [
    { id: 'sop', en: 'SOP', kr: '매뉴얼', ic: I.book },
    { id: 'menu', en: 'MENU', kr: '메뉴', ic: I.dish },
    { id: 'test', en: 'TEST', kr: '메뉴시험', ic: I.pen },
    { id: 'grill', en: 'GRILL', kr: '그릴영상', ic: I.play, only: 'KSC' },
    { id: 'check', en: 'CHECK', kr: '체크리스트', ic: I.check },
    { id: 'cert', en: 'CERT', kr: '수료', ic: I.award },
    { id: 'admin', en: 'TEAM', kr: '이수확인', ic: I.team }
  ];

  /* ── 레일 / 헤더 ──────────────────────────────────── */
  function renderRail(active) {
    var p = progress(S.brand);
    // 그릴 영상은 KSC 전용 탭이라 다른 브랜드에서는 숨긴다
    var tabs = TABS.filter(function (t) { return !t.only || t.only === S.brand; });
    $rail.innerHTML =
      '<div class="mark">SL&amp;C</div>'
      + tabs.map(function (t) {
        var badge = '';
        if (t.id === 'cert' && p.total && p.done < p.total) badge = '<span class="dot">' + (p.total - p.done) + '</span>';
        if (t.id === 'test' && isDone('quiz:' + S.brand)) badge = '<span class="dot">✓</span>';
        if (t.id === 'admin' && (S.team || []).length) badge = '<span class="dot">' + S.team.length + '</span>';
        return '<a class="nv" href="#/' + t.id + '"' + (active === t.id ? ' aria-current="true"' : '') + '>'
          + ico(t.ic) + '<span class="n-en">' + t.en + '</span>'
          + '<span class="n-kr">' + t.kr + '</span>' + badge + '</a>';
      }).join('')
      + '<div class="sp"></div>'
      + '<button class="tog" id="themeTog" aria-label="화면 모드 전환">' + ico(I.moon) + '</button>';
  }

  function renderHead(title, opts) {
    opts = opts || {};
    var h = '<div class="hd-row">';
    if (opts.back) h += '<a class="back" href="#/' + opts.back + '" aria-label="뒤로">' + ico(I.left) + '</a>';
    h += '<div class="ti"><b>' + esc(title) + '</b>'
      + (opts.kicker ? '<span>' + esc(opts.kicker) + '</span>' : '') + '</div>';
    h += '<a class="ic" href="#/search" aria-label="검색">' + ico(I.search) + '</a></div>';
    if (opts.brands !== false) {
      h += '<div class="hd-sub">';
      var st = storeOf(S.brand);
      h += '<a class="sbar b-' + S.brand + '" href="#/store" aria-label="매장 변경, 현재 ' + esc(st.nm + ' ' + st.br) + '">'
        + '<i class="tile">' + esc(st.ini) + '</i>'
        + '<span class="nm"><b>' + esc(st.nm) + '</b>' + (st.br ? '<em>' + esc(st.br) + '</em>' : '') + '</span>'
        + '<span class="chg">매장 변경' + ico(I.right) + '</span></a></div>';
    }
    $hd.innerHTML = h;
  }

  /** 매장 선택 — 처음 열었을 때, 그리고 '매장 변경'을 눌렀을 때.
   *  브랜드를 누르면 그 아래로 매장이 펼쳐진다. 매장이 하나뿐인 브랜드는 바로 들어간다. */
  var openNm = null;   // 펼쳐 둔 브랜드 이름 (null = 아직 안 건드림 → 현재 매장의 브랜드를 펼친다)
  function viewStores() {
    var open = openNm == null ? (S.picked ? storeOf(S.brand).nm : '') : openNm;
    var h = '<div class="stores"><h2>브랜드를 선택하세요</h2><p>Choose your brand &amp; store</p>';
    [['KR', '한국 매장', 'KOREA'], ['US', '미국 매장', 'USA']].forEach(function (g) {
      var names = [], by = {};
      BRANDS.forEach(function (b) {
        var st = storeOf(b);
        if (st.area !== g[0]) return;
        if (!by[st.nm]) { by[st.nm] = []; names.push(st.nm); }
        by[st.nm].push(b);
      });
      if (!names.length) return;
      h += '<h3>' + g[1] + ' <span>' + g[2] + '</span></h3>';
      names.forEach(function (nm) {
        var list = by[nm], b = list[0], st = storeOf(b), many = list.length > 1;
        var on = S.picked && list.indexOf(S.brand) >= 0, op = many && open === nm;
        h += '<div class="bg b-' + b + (op ? ' op' : '') + '"' + (on ? ' data-on' : '') + '>'
          + '<button class="br" ' + (many ? 'data-openbrand="' + esc(nm) + '" aria-expanded="' + op + '"' : 'data-setbrand="' + b + '"') + '>'
          + '<i class="tile">' + esc(st.ini) + '</i>'
          + '<span class="nm"><b>' + esc(nm) + '</b><small>'
          + esc([(BRAND_META[b] || {}).tag, many ? '매장 ' + list.length + '곳' : st.br].filter(Boolean).join(' · ')) + '</small></span>'
          + ico(!many && on ? I.check : I.right) + '</button>';
        if (op) {
          h += '<div class="brs"><p>매장을 선택하세요</p>' + list.map(function (x) {
            var cur = S.picked && x === S.brand;
            return '<button data-setbrand="' + x + '"' + (cur ? ' aria-current="true"' : '') + '><b>' + esc(storeOf(x).br) + '</b>'
              + (cur ? '<small>현재 매장</small>' : '') + '</button>';
          }).join('') + '</div>';
        }
        h += '</div>';
      });
    });
    return h + '</div>';
  }

  /* ── 공통 조각 ────────────────────────────────────── */
  function ring(pct) {
    var r = 33, c = 2 * Math.PI * r;
    return '<div class="ring"><svg viewBox="0 0 74 74">'
      + '<circle class="bg" cx="37" cy="37" r="' + r + '"/>'
      + '<circle class="fg" cx="37" cy="37" r="' + r + '" stroke-dasharray="' + c.toFixed(1)
      + '" stroke-dashoffset="' + (c * (1 - pct / 100)).toFixed(1) + '"/>'
      + '</svg><b>' + pct + '%</b></div>';
  }
  function rowHtml(href, n, on, title, sub) {
    return '<a class="row" href="' + href + '">'
      + '<span class="n' + (on ? ' on' : '') + '">' + (on ? ico(I.tick) : n) + '</span>'
      + '<span class="tx"><b>' + esc(title) + '</b>'
      + (sub ? '<span>' + esc(sub) + '</span>' : '') + '</span>'
      + '<span class="go">' + ico(I.right) + '</span></a>';
  }

  /* ── 홈 ───────────────────────────────────────────── */
  function hrefOf(x) {
    if (x.kind === 'quiz') return '#/test';
    return x.kind === 'menu'
      ? '#/menu/' + x.deck + '/' + encodeURIComponent(x.cat)
      : '#/p/' + x.deck + '/' + x.n;
  }

  /* ── SOP ──────────────────────────────────────────── */
  /** SOP = 시작 화면. 내 정보·진도와 학습 목록을 한 화면에 함께 보여준다. */
  function viewSopList() {
    var pages = coursePages(S.brand), h = '', g = '', i = 0;
    if (!pages.length) return '<div class="empty">Could not load the course · 과정을 불러오지 못했습니다.</div>';

    var p = progress(S.brand), next = null;
    p.items.forEach(function (x) { if (!next && !S.done[x.k]) next = x; });

    h += '<div class="card pad"><div class="prog">' + ring(p.pct)
      + '<div class="meta"><b>'
      + (S.me.name ? esc(S.me.name) : L('Register your name', '이름을 등록해 주세요')) + '</b>'
      + '<span>' + esc(S.me.posLabel || T('No position set', '포지션 미설정'))
      + (S.me.phone ? ' · ' + esc(S.me.phone) : '') + '</span>'
      + '<span>' + esc(BRAND_META[S.brand].name) + ' · ' + p.done + ' / ' + p.total
      + (KO() ? ' 항목 완료' : ' done · 항목 완료') + '</span></div></div>';
    if (!S.me.name || !S.me.pos) {
      h += '<a class="btn" href="#/cert" style="margin-top:14px">'
        + L('Register name & position', '이름 · 포지션 등록하기') + '</a>';
    } else if (next) {
      h += '<a class="btn" href="' + hrefOf(next) + '" style="margin-top:14px">'
        + L('Continue · ' + next.label, KO() ? '이어서 학습 · ' + next.label : '이어서 학습') + '</a>';
    } else {
      h += '<a class="btn" href="#/cert" style="margin-top:14px">'
        + L('View certificate', '수료 확인서 보기') + '</a>';
    }
    h += '</div>';

    var dn = 0;
    pages.forEach(function (x) { if (isDone(x.k)) dn++; });
    h += '<h2 class="sect">' + T('ONBOARDING MANUAL', '입문 매뉴얼') + ' &nbsp;' + dn + '/' + pages.length + '</h2>';

    pages.forEach(function (x) {
      if (x.g !== g) {
        g = x.g;
        h += (i ? '</div>' : '') + '<h2 class="sect">' + esc(x.g)
          + (x.gk ? ' · ' + esc(x.gk) : '') + '</h2><div class="list">';
      }
      i++;
      h += rowHtml('#/p/' + x.deck + '/' + x.n, String(i), isDone(x.k), x.label, x.sub);
    });
    return h + '</div>';
  }

  function viewChapter(deckId, ch) {
    var deck = deckById(deckId);
    if (!deck) return '<div class="empty">문서를 찾을 수 없습니다.</div>';
    var chs = chaptersOf(deck), cur = null;
    chs.forEach(function (c) { if (c.ch === ch) cur = c; });
    if (!cur) cur = chs[0];
    var h = '';
    if (cur.sub) h += '<div class="card pad"><div class="note">' + esc(cur.sub) + '</div></div>';
    h += '<div class="list" style="margin-top:12px">';
    cur.pages.forEach(function (p, i) {
      h += rowHtml('#/p/' + deck.id + '/' + p.n, String(i + 1), isDone(deck.id + ':' + p.n),
        titleMain(p.title), titleKr(p.title));
    });
    return h + '</div>';
  }

  /** 원본은 영문·국문을 한 문단에 붙여 쓰기도 하고, 문단을 나눠 쓰기도 한다.
   *  어느 쪽이든 [영문, 국문] 한 쌍으로 묶어 영문 위 / 국문 아래로 보여준다. */
  var PAIR_KO = false;   // 지금 그리는 페이지가 한글 전용 브랜드인지 (viewPage가 정한다)
  function pairLines(lines) {
    // 한글 전용 본문은 나누지 않는다 — "10:30 ~ 22:00 / LAST ORDER 21:00 (브레이크…" 같은 줄이 영/국으로 쪼개진다
    if (PAIR_KO) return lines.map(function (t) { return ['', t]; });
    var out = [];
    for (var i = 0; i < lines.length; i++) {
      var t = lines[i];
      var sp = splitEnKr(t);
      if (sp[1]) { out.push(sp); continue; }
      var next = lines[i + 1];
      if (!HANGUL.test(t) && next && HANGUL.test(next) && next.search(HANGUL) < 12) {
        out.push([t, next]); i++; continue;
      }
      out.push(HANGUL.test(t) ? ['', t] : [t, '']);
    }
    return out;
  }

  /** 영문 위 / 국문 아래로 항상 함께 보여준다 */
  function itemHtml(pair, step, forceInk) {
    var en = pair[0], kr = pair[1];
    var inner = '';
    if (en) inner += '<span class="en">' + esc(en) + '</span>';
    if (kr) inner += '<span class="' + (en && !forceInk ? 'kr' : 'en') + '">' + esc(kr) + '</span>';
    if (!inner) return '';
    return step ? '<li><div>' + inner + '</div></li>' : '<li>' + inner + '</li>';
  }

  var STEP_RX = /^[①②③④⑤⑥⑦⑧⑨]|^\d\s*[).]/;

  /** 서버 4대 행동강령 (build/extra_pages.py SERVER_CODE) — 서버 페이지 맨 위 강조 카드 */
  function codeHtml(b) {
    var hd = b.head.split('|');
    var h = '<section class="blk code"><div class="code-hd"><span class="code-tag">'
      + 'MUST KNOW · 필수 숙지</span><h3>' + esc(hd[0].trim()) + '</h3>'
      + '<div class="code-kr">' + esc((hd[1] || '').trim()) + '</div>'
      + '<p class="en">' + esc(b.lines[0]) + '</p><p class="kr">' + esc(b.lines[1]) + '</p></div>';
    // 한눈에 보기: 고객 동선 4단계
    h += '<ol class="code-flow">' + b.steps.map(function (s, i) {
      return '<li><b>' + (i + 1) + '</b><div><span class="en">' + esc(s.t[0]) + '</span>'
        + '<span class="kr">' + esc(s.t[1]) + '</span></div></li>';
    }).join('') + '</ol>';
    h += b.steps.map(function (s, i) {
      return '<div class="code-step"><div class="code-n">' + (i + 1) + '</div><div class="code-bd">'
        + '<div class="code-t">' + esc(s.t[0]) + ' <em>' + esc(s.t[1]) + '</em></div>'
        + '<div class="code-sum">' + esc(s.sum[0]) + '<span>' + esc(s.sum[1]) + '</span></div>'
        + '<ul>' + pairLines(s.lines).map(function (p) { return itemHtml(p); }).join('') + '</ul>'
        + s.say.map(function (t) { return '<div class="code-say">' + esc(t) + '</div>'; }).join('')
        + '</div></div>';
    }).join('');
    if (b.note) h += '<div class="code-note">' + esc(b.note[0]) + '<span>' + esc(b.note[1]) + '</span></div>';
    return h + '</section>';
  }

  /** 사진 + 이름 + 설명 카드 묶음 (어온가 기물 16종 · 브랜드 경험 3요소 등) */
  function gridHtml(b) {
    return '<section class="blk grid' + (b.small ? ' small' : '') + (b.wide ? ' wide' : '') + '">'
      + (b.head ? '<h3>' + esc(b.head) + '</h3>' : '')
      + '<div class="gcells">' + b.cells.map(function (c) {
        return '<figure class="gcell"><div class="gimg"><img src="' + esc(c.img) + '" alt="" loading="lazy"></div>'
          + '<figcaption><b>' + esc(c.t) + '</b>' + (c.s ? '<span>' + esc(c.s) + '</span>' : '')
          + '</figcaption></figure>';
      }).join('') + '</div></section>';
  }

  function blockHtml(b) {
    if (b.kind === 'code') return codeHtml(b);
    if (b.kind === 'grid') return gridHtml(b);
    if (b.kind === 'kv') return kvHtml(b);
    if (b.kind === 'timeline') return tlHtml(b);
    // 제목 없는 긴 도입 문단은 현장에서 쓸 내용이 아니라 간소화 화면에서 뺀다
    if (!b.head && b.lines.join(' ').length > 60) return '';
    var cls = 'blk' + (b.kind && b.kind !== 'normal' ? ' ' + b.kind : '');
    if (b.lines.length === 1) cls += ' one';
    if (!b.head) cls += ' lead';
    // ① 오픈 · ② 영업 중 처럼 순서가 있는 절차는 번호를 달아 보여준다
    var step = !!b.head && STEP_RX.test(b.head) && b.lines.length > 1;
    if (step) cls += ' step';
    var meta = b.kind === 'meta';
    var h = '<section class="' + cls + '">';
    if (b.head) h += '<h3>' + esc(b.head) + '</h3>';
    if (b.lines.length) {
      h += '<ul>' + pairLines(b.lines).map(function (p) {
        return itemHtml(p, step, meta);
      }).join('') + '</ul>';
    }
    return h + '</section>';
  }
  /** 시간순 단계 카드 (상림 숯 착화 타이밍) — 폰 한 화면에 한 단계씩 읽히도록 세로로 쌓는다.
   *  tl = [{t:시간, name:단계, dot:k|o|h|r|g, color:숯 색깔, img?, act:[조치...], tone?:warn|go|end}] */
  function tlHtml(b) {
    var h = '<section class="blk tl">' + (b.head ? '<h3>' + esc(b.head) + '</h3>' : '') + '<ol class="tl-list">';
    b.tl.forEach(function (s, i) {
      h += '<li class="tl-step' + (s.tone ? ' ' + s.tone : '') + (s.img ? '' : ' noimg') + '">'
        + '<div class="tl-rail"><b>' + (i + 1) + '</b></div><div class="tl-card">'
        + '<div class="tl-top"><span class="tl-time">' + esc(s.t) + '</span><span class="tl-name">' + esc(s.name) + '</span></div>'
        + (s.color ? '<div class="tl-color"><i class="dot ' + esc(s.dot || 'k') + '"></i>' + esc(s.color) + '</div>' : '')
        + (s.img ? '<div class="tl-img"><img src="' + esc(s.img) + '" alt="" loading="lazy"></div>' : '')
        + '<ul class="tl-act">' + s.act.map(function (a) { return '<li>' + esc(a) + '</li>'; }).join('') + '</ul>'
        + '</div></li>';
    });
    return h + '</ol></section>';
  }
  /** 항목 | 내용 2열 표 (우리 매장 정보 등) — rows = [[항목, 내용], ...] */
  function kvHtml(b) {
    return '<section class="blk kvt">' + (b.head ? '<h3>' + esc(b.head) + '</h3>' : '')
      + '<div class="tbl"><table class="kv' + (b.price ? ' price' : '') + '"><tbody>' + b.rows.map(function (r) {
        return '<tr><th scope="row">' + esc(r[0]) + '</th><td>' + esc(r[1]) + '</td></tr>';
      }).join('') + '</tbody></table></div></section>';
  }
  function tableHtml(rows) {
    if (!rows || !rows.length) return '';
    var wide = 0;
    rows.forEach(function (r) { wide = Math.max(wide, r.length); });
    var hi = -1;
    rows.forEach(function (r, i) { if (r.length === wide && hi < 0) hi = i; });
    if (hi < 0) hi = 0;
    return '<div class="tbl"><table><thead><tr>'
      + rows[hi].map(function (c) { return '<th>' + esc(c) + '</th>'; }).join('')
      + '</tr></thead><tbody>'
      + rows.slice(hi + 1).map(function (r) {
        if (r.length === 1 && wide > 1) {
          return '<tr class="sep"><td colspan="' + wide + '">' + esc(r[0]) + '</td></tr>';
        }
        return '<tr>' + r.map(function (c) { return '<td>' + esc(c) + '</td>'; }).join('') + '</tr>';
      }).join('') + '</tbody></table></div>';
  }
  /** 체크리스트 — 날짜가 바뀌면 자동으로 초기화된다 */
  function clHtml(deckId, n, list) {
    var d = today();
    return list.map(function (c, gi) {
      var done = 0;
      c.items.forEach(function (_, ii) { if (S.daily[d + '|' + deckId + ':' + n + '|' + gi + '|' + ii]) done++; });
      return '<div class="grp card"><h3>' + esc(c.title)
        + '<span>' + done + '/' + c.items.length + '</span></h3>'
        + c.items.map(function (lines, ii) {
          var key = d + '|' + deckId + ':' + n + '|' + gi + '|' + ii;
          var on = !!S.daily[key];
          return '<button class="ck" data-daily="' + esc(key) + '" aria-pressed="' + on + '">'
            + '<span class="box">' + ico(I.tick) + '</span>'
            + '<span class="tx"><b>' + esc(lines[0] || '') + '</b>'
            + (lines[1] ? '<span>' + esc(lines.slice(1).join(' ')) + '</span>' : '') + '</span></button>';
        }).join('') + '</div>';
    }).join('');
  }

  function viewPage(deckId, n) {
    var deck = deckById(deckId);
    if (!deck) return '<div class="empty">문서를 찾을 수 없습니다.</div>';
    var p = pageOf(deck, n);
    if (!p) return '<div class="empty">페이지를 찾을 수 없습니다.</div>';
    if (p.divider) return '<div class="empty">' + esc(p.title) + '</div>';
    PAIR_KO = isKo(deck.brand);

    var list = coursePages(S.brand), at = -1;
    list.forEach(function (x, i) { if (x.deck === deck.id && x.n === p.n) at = i; });
    var chName = at >= 0 ? (list[at].g + ' · ' + (at + 1) + '/' + list.length) : '';

    var h = '<div class="eyebrow">' + esc(chName) + '</div>'
      + '<h2 class="ph">' + esc(titleMain(p.title))
      + (titleKr(p.title) ? '<span class="kr">' + esc(titleKr(p.title)) + '</span>' : '') + '</h2>'
      + (p.badge ? '<div class="pb">' + esc(p.badge) + '</div>' : '');

    // 원본 세로 순서를 그대로 따라간다 (같은 줄은 좌→우)
    var items = [];
    (p.blocks || []).forEach(function (b) { items.push({ y: b.y, x: b.x, html: blockHtml(b) }); });
    (p.images || []).forEach(function (im) {
      // 가로로 긴 큰 이미지(브랜드 소개 띠 등)는 잘라내지 않고 좌우 스크롤로 전부 보여준다.
      // 원본에서 작게 들어간 로고류는 잘리지 않게 통째로 담는다.
      var r = im.h ? im.w / im.h : 1.6, fig;
      if (im.full) {
        // 글씨가 들어간 안내 그림(로고 묶음 · 아이콘 · 배치도)은 자르지 않고 폭에 맞춰 통째로
        fig = '<figure class="shot full"><img src="' + esc(im.src) + '" alt="" loading="lazy">'
          + (im.cap ? '<figcaption>' + esc(im.cap) + '</figcaption>' : '') + '</figure>';
      } else if (im.plan) {
        // 테이블 배치도: 자르지 않고 통째로, 눌러서 원본 크기로 확대
        fig = '<figure class="shot plan"><div class="plan-hd">' + (im.hd ? esc(im.hd) : L('Table Layout', '테이블 배치도')) + '</div>'
          + '<a href="plan.html?src=' + encodeURIComponent(im.src) + '&amp;t=' + encodeURIComponent(storeOf(S.brand).nm + ' ' + storeOf(S.brand).br + ' ' + (im.hd || '테이블 배치도')) + '"><img src="' + esc(im.src)
          + '" alt="Table layout" loading="lazy"></a><figcaption>'
          + (im.cap ? esc(im.cap) + ' · ' : '') + L('Tap to enlarge · print A4', '눌러서 크게 보기 · A4 인쇄') + '</figcaption></figure>';
      } else if (im.w >= 3 && r > 1.7) {
        fig = '<figure class="shot pan"><div class="pan-in"><img src="' + esc(im.src)
          + '" alt="" loading="lazy"></div><figcaption>' + L('Swipe ← → to read it all', '좌우로 밀어서 전체 보기')
          + '</figcaption></figure>';
      } else {
        fig = '<figure class="shot' + (im.w < 3 || im.fit ? ' fit' : '') + '"><img src="' + esc(im.src)
          + '" alt="" loading="lazy"></figure>';
      }
      items.push({ y: im.y, x: im.x, html: fig });
    });
    items.sort(function (a, b) { return a.y - b.y; });
    var rows = [];
    items.forEach(function (it) {
      var last = rows[rows.length - 1];
      if (last && it.y - last[0].y < 0.25) last.push(it); else rows.push([it]);
    });
    var out = [];
    rows.forEach(function (r) {
      r.sort(function (a, b) { return a.x - b.x; });
      out = out.concat(r);
    });
    h += '<div class="blocks">' + out.map(function (i) { return i.html; }).join('') + '</div>';

    if ((p.checklist || []).length) h += '<div style="margin-top:12px">' + clHtml(deck.id, p.n, p.checklist) + '</div>';
    (p.tables || []).forEach(function (t) { h += '<div class="ptbl" style="margin-top:10px">' + tableHtml(t) + '</div>'; });

    var key = deck.id + ':' + p.n, on = isDone(key);
    h += '<div class="donewrap"><button class="done" data-done="' + esc(key) + '" aria-pressed="' + on + '">'
      + ico(on ? I.tick : I.check)
      + (on ? L('Completed · ' + S.done[key].slice(0, 10), KO() ? '학습 완료 · ' + S.done[key].slice(0, 10) : '학습 완료')
            : L('I have studied this', '이 내용을 학습했습니다')) + '</button>'
      + '<div class="gate"></div></div>';

    var nx = at >= 0 ? list[at + 1] : null;
    if (nx) h += '<a class="btn sec2" style="margin-top:10px" href="#/p/' + nx.deck + '/' + nx.n + '">'
      + L('Next · ' + nx.label, KO() ? '다음 · ' + nx.label : '다음') + '</a>';
    else if (at >= 0) h += '<a class="btn sec2" style="margin-top:10px" href="#/cert">'
      + L('Course complete · go to certificate', '과정 끝 · 수료 확인으로') + '</a>';
    return h;
  }

  /* ── 메뉴 ─────────────────────────────────────────── */
  var CAT_KR = {
    'SET': '세트', 'SOUP': '탕 · 찌개', 'NOODLES': '면', 'RICE': '밥',
    'SIDES': '사이드', 'EXPERIENCES (COMBO)': '코스 세트', 'SPECIAL FAMILY SET': '가족 세트',
    'SHAREABLES': '함께 나눔', 'HOUSE-MADE KIMCHI': '수제 김치', 'ART OF KALBI': '갈비',
    'A LA CARTE': '단품', 'KOREAN CLASSICS · RICE': '한식 · 밥',
    'KOREAN CLASSICS · NOODLES': '한식 · 면', 'KOREAN CLASSICS · SOUP': '한식 · 탕',
    'DESSERT': '디저트', 'KID’S MENU': '아이 메뉴', 'KIDS MENU': '아이 메뉴',
    'COLD STARTERS': '차가운 전채', 'HOT STARTERS': '따뜻한 전채', 'ROBATA': '로바타 구이',
    'ROLLS': '롤', 'SPECIALTY ROLLS': '스페셜 롤', 'NIGIRI': '초밥', 'SASHIMI': '회',
    'WASA SASHIMI': '와사 시그니처 회', 'ENTREE': '식사', 'SETS': '세트'
  };

  function cardHtml(deck, it, i) {
    return '<button class="mc" data-item="' + i + '">'
      + '<span class="im">' + (it.img
        ? '<img src="' + esc(thumb(it.img)) + '" alt="' + esc(it.en)
          + '" loading="lazy" decoding="async" data-full="' + esc(it.img)
          + '" onerror="if(this.dataset.full&&this.src.indexOf(this.dataset.full)<0)this.src=this.dataset.full">'
        : it.video ? '<span class="no vid">' + ico(I.play) + 'VIDEO<br>영상 보기</span>'
        : '<span class="no">' + (isKo(deck.brand) ? '사진' : 'PHOTO') + '<br>준비 중</span>') + '</span>'
      + '<span class="bd"><b>' + esc(it.en) + '</b>'
      + (it.kr ? '<span>' + esc(it.kr) + '</span>' : '')
      + (it.price ? '<i>' + esc(it.price) + '</i>' : '') + '</span></button>';
  }

  /** 메뉴 탭 첫 화면 — 사진이 바로 보이도록 전 분류를 한 페이지에 펼친다.
   *  대신 완료 버튼을 각 분류 카드 바로 아래에 두어 무엇에 대한 이수인지 분명하게. */
  function viewMenuAll() {
    var deck = menuDeck(S.brand);
    if (!deck) return '<div class="empty">No menu data · 메뉴 자료가 없습니다.</div>';
    var cats = catsOf(deck), dn = 0;
    cats.forEach(function (c) { if (isDone('menu:' + deck.id + ':' + c)) dn++; });

    // 사진이 첫 화면에 바로 들어오도록 진도는 얇은 한 줄로
    var pct = cats.length ? Math.round(dn / cats.length * 100) : 0;
    var h = '<div class="mprog"><div class="t">'
      + '<b>' + dn + ' / ' + cats.length + '</b> ' + T('categories done', '분류 완료')
      + '<i>' + deck.items.length + '종</i></div>'
      + '<div class="bar"><i style="width:' + pct + '%"></i></div></div>';

    // 칩을 누르면 해당 분류로 바로 내려간다
    h += '<div class="chips">' + (deck.guide ? '<button data-jump="guide">' + esc(deck.guide.chip || deck.guide.title) + '</button>' : '') + cats.map(function (c, i) {
      var n = deck.items.filter(function (it) { return it.chip === c; }).length;
      return '<button data-jump="cat' + i + '">'
        + (isDone('menu:' + deck.id + ':' + c) ? '✓ ' : '') + esc(c) + ' ' + n + '</button>';
    }).join('') + '</div>';

    if (deck.guide) h += guideHtml(deck.guide);

    cats.forEach(function (c, i) {
      var list = [];
      deck.items.forEach(function (it, idx) { if (it.chip === c) list.push({ it: it, i: idx }); });
      var k = 'menu:' + deck.id + ':' + c, on = isDone(k);
      // 분류마다 제 구역을 갖는다 — 학습 시간도 지금 보고 있는 분류에만 쌓인다
      h += '<section data-study id="cat' + i + '">'
        + '<h2 class="sect">' + esc(c)
        + (CAT_KR[c] ? ' · ' + esc(CAT_KR[c]) : '') + ' &nbsp;' + list.length + '종</h2>'
        + '<div class="mg">'
        + list.map(function (x) { return cardHtml(deck, x.it, x.i); }).join('')
        + '</div>'
        + '<div class="donewrap sm"><button class="done sm" data-done="' + esc(k) + '" aria-pressed="' + on + '">'
        + ico(on ? I.tick : I.check)
        + (on ? L(c + ' completed', '학습 완료') : L('I have studied ' + c, '이 분류를 학습했습니다'))
        + '</button><div class="gate"></div></div></section>';
    });
    return h;
  }

  /** 메뉴 목록 위 안내 구역 (상림 음료 매뉴얼) — 단계별 사진(폭 맞춤, 눌러서 확대) + 설명, 끝에 원본 전체 */
  function guideHtml(g) {
    var h = '<section class="mguide" id="guide"><h2 class="sect">' + esc(g.title) + '</h2>';
    (g.parts || []).forEach(function (p) {
      if (p.img) {
        h += '<figure class="shot full"><a href="' + esc(p.img) + '" target="_blank" rel="noopener">'
          + '<img src="' + esc(p.img) + '" alt="" loading="lazy"></a>'
          + (p.cap ? '<figcaption>' + esc(p.cap) + '</figcaption>' : '') + '</figure>';
      }
      if (p.lines && p.lines.length) h += blockHtml({ head: p.head || '', lines: p.lines, kind: p.kind || 'do' });
    });
    if (g.full) {
      h += '<figure class="shot plan"><div class="plan-hd">' + esc(g.fullHd || '원본') + '</div>'
        + '<a href="' + esc(g.full) + '" target="_blank" rel="noopener"><img src="' + esc(g.full)
        + '" alt="" loading="lazy"></a><figcaption>' + L('Tap to enlarge', '눌러서 크게 보기') + '</figcaption></figure>';
    }
    return h + '</section>';
  }

  function viewMenu(cat) {
    var deck = menuDeck(S.brand);
    if (!deck) return '<div class="empty">No menu data · 메뉴 자료가 없습니다.</div>';
    var all = cat === '__all';
    var cats = catsOf(deck);
    var items = deck.items.map(function (it, i) { return { it: it, i: i }; });
    if (!all) items = items.filter(function (x) { return x.it.chip === cat; });

    // 분류 사이를 바로 옮겨 다닐 수 있게 칩은 남긴다
    var h = '<div class="chips">'
      + cats.map(function (c) {
        var n = deck.items.filter(function (it) { return it.chip === c; }).length;
        var ok = isDone('menu:' + deck.id + ':' + c);
        return '<button data-cat="' + esc(c) + '"' + (cat === c ? ' aria-pressed="true"' : '') + '>'
          + (ok ? '✓ ' : '') + esc(c) + ' ' + n + '</button>';
      }).join('') + '</div>';

    h += '<div class="mg">'
      + items.map(function (x) { return cardHtml(deck, x.it, x.i); }).join('') + '</div>';

    if (all) {
      h += '<a class="btn sec2" style="margin-top:18px" href="#/menu">'
        + L('Back to categories', '분류 목록으로') + '</a>';
      return h;
    }

    var k = 'menu:' + deck.id + ':' + cat, on = isDone(k);
    h += '<div class="donewrap"><button class="done" data-done="' + esc(k) + '" aria-pressed="' + on + '">'
      + ico(on ? I.tick : I.check)
      + (on ? L(cat + ' completed', '학습 완료') : L('I have studied ' + cat, '이 분류를 학습했습니다'))
      + '</button><div class="gate"></div></div>';

    // 아직 안 끝낸 다음 분류로 이어서
    var nx = null;
    cats.forEach(function (c) { if (!nx && c !== cat && !isDone('menu:' + deck.id + ':' + c)) nx = c; });
    if (nx) h += '<a class="btn sec2" style="margin-top:10px" href="#/menu/' + deck.id + '/'
      + encodeURIComponent(nx) + '">' + L('Next · ' + nx, '다음 분류') + '</a>';
    else h += '<a class="btn sec2" style="margin-top:10px" href="#/menu">'
      + L('All categories done', '분류 목록으로') + '</a>';
    return h;
  }

  function openSheet(i) {
    var deck = menuDeck(S.brand), it = deck.items[i];
    if (!it) return;
    var h = it.img ? '<div class="hero"><img src="' + esc(it.img) + '" alt=""></div>' : '';
    // 외부 영상(인스타그램 릴스)은 파일을 받아 올리지 않고 공식 임베드로만 보여준다(원작자 표시 유지)
    if (it.video && it.video.ig) {
      h += '<div class="igv"><iframe src="https://www.instagram.com/reel/' + encodeURIComponent(it.video.ig)
        + '/embed/" loading="lazy" allowfullscreen scrolling="no" title="Instagram video"></iframe></div>';
    }
    h += '<div style="padding:20px 20px 6px">'
      + (it.chip ? '<div class="eyebrow">' + esc(it.chip) + '</div>' : '')
      + '<h2 class="ph" style="font-size:24px">' + esc(it.en)
      + (it.kr ? '<span class="kr">' + esc(it.kr) + '</span>' : '') + '</h2>'
      + (it.price ? '<div style="margin-top:12px;font-size:23px;font-weight:800;color:var(--pri-t);'
        + 'font-family:Archivo,sans-serif">' + esc(it.price) + '</div>' : '')
      + '</div>';
    var ko = isKo(deck.brand);
    it.sections.forEach(function (s) {
      var cls = s.en === 'SUGGESTIVE SELLING' || s.en === 'SERVICE SCRIPT' ? ' sell'
        : (s.en === 'ALLERGENS' ? ' alg' : s.en === 'NOTE' ? ' memo' : '');
      h += '<div class="sec' + cls + '"><h4>' + (ko ? esc(s.kr) : esc(s.en) + ' · ' + esc(s.kr)) + '</h4>'
        + s.lines.map(function (l) {
          // 한글 전용 브랜드는 본문이 전부 국문이므로 흐린 번역 글씨(kr)가 아니라 본문 글씨로
          return '<p class="' + (HANGUL.test(l) && !ko ? 'kr' : 'en') + '">' + esc(l) + '</p>';
        }).join('') + '</div>';
    });
    showSheet(h);
  }
  function showSheet(h) {
    $sheetBody.innerHTML = h;
    $sheet.hidden = false;
    document.body.style.overflow = 'hidden';
  }
  function closeSheet() {
    $sheet.hidden = true; $sheetBody.innerHTML = ''; document.body.style.overflow = '';
  }

  /* ── 그릴 영상 (KSC 전용) ─────────────────────────── */
  var VIDEOS = null;   // video/index.json 을 처음 열 때 한 번 읽는다

  function viewGrill() {
    if (S.brand !== 'KSC') {
      return '<div class="empty">Grill videos are for KSC only<br>그릴 영상은 KSC 전용입니다.</div>';
    }
    if (!VIDEOS) return '<div class="empty">Loading · 불러오는 중…</div>';
    if (!VIDEOS.length) return '<div class="empty">No videos · 영상이 없습니다.</div>';

    var h = '<div class="card pad"><div class="note">'
      + 'How each cut is grilled. Watch before your first shift, and again at the table.<br>'
      + '부위별 굽는 방법입니다. 첫 근무 전에 보고, 테이블에서 다시 확인하세요.</div></div>';

    h += '<div class="vids">' + VIDEOS.map(function (v) {
      return '<figure class="vid">'
        + '<video controls playsinline preload="none" poster="video/' + esc(v.id) + '.jpg">'
        + '<source src="video/' + esc(v.id) + '.mp4" type="video/mp4">'
        + '</video>'
        + '<figcaption><b>' + esc(v.en) + '</b><span>' + esc(v.kr) + '</span>'
        + '<p>' + esc(v.note) + '</p></figcaption></figure>';
    }).join('') + '</div>';
    return h;
  }

  /* ── 메뉴 시험 ────────────────────────────────────────
   *  전부 객관식. 직원 대부분이 미국인이라 주관식(타자)은 두지 않는다(사용자 지시).
   *  메뉴 사진을 보고 이름을 고르는 문제, 추천 멘트(SUGGESTIVE SELLING)가 어떤 메뉴 것인지 고르는 문제가
   *  중심이고, 문제은행(quiz.json)의 메뉴 지식 문제를 조금 섞는다. 점수는 100점 만점 환산. 80점 이상이면 'quiz:브랜드'를 완료로 찍어 수료 조건을 채운다.
   *  풀던 시험은 메모리에만 둔다 — 다른 탭에 다녀와도 이어지지만, 앱을 새로 열면 처음부터. */
  var QUIZ = null, QZ = null;
  var QUIZ_PASS = 80, QUIZ_N = { photo: 15, sell: 10, mc: 5 };

  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  /** 사진 문제 — 이름에 같은 단어가 들어간 메뉴(갈비·연어 등)는 보기에서 뺀다.
   *  다른 문항이 묻는 메뉴(used)는 보기 이름(특히 한글명)이 답을 알려 주므로 아예 쓰지 않는다. */
  function photoQs(b, n, used) {
    var deck = menuDeck(b);
    if (!deck) return [];
    // 같은 메뉴가 두 분류에 실린 경우(이름·사진 동일, É처럼 표기만 다른 경우 포함)는 한 번만
    var seen = {}, pool = [], imgsOf = {};
    deck.items.forEach(function (it) {
      // NFD\ub85c \uc545\uc13c\ud2b8\ub9cc \ub5bc\uace0 NFC\ub85c \ub418\ub3cc\ub9b0\ub2e4 \u2014 \ud55c\uae00\uc740 NFD\uc5d0\uc11c \uc790\ubaa8\ub85c \ud480\ub824 \uba54\ub274 \uc9c0\uc2dd \ubb38\ud56d(ref)\uacfc \ube44\uad50\uac00 \uc5b4\uae0b\ub09c\ub2e4
      var k = it.en.normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').toUpperCase();
      // \uc790\ub8cc\uc5d0 \uac19\uc740 \uc0ac\uc9c4\uc744 \uc4f0\ub294 \ub2e4\ub978 \uba54\ub274\uac00 \uc788\ub2e4(\uc608: WASA \ub2c8\uae30\ub9ac) \u2014 \uc774\ub984\ubcc4\ub85c \uc4f0\uc778 \uc0ac\uc9c4\uc744 \ubaa8\ub450 \ubaa8\uc544 \ub454\ub2e4
      if (it.img) (imgsOf[k] = imgsOf[k] || []).push(it.img);
      if (!it.img || seen[k] || seen[it.img]) return;
      if (used.some(function (r) { return k.indexOf(r) === 0; })) return;
      seen[k] = seen[it.img] = 1; pool.push(it);
    });
    function keyOf(it) { return it.en.normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').toUpperCase(); }
    function words(s) { return s.toUpperCase().split(/[^A-Z]+/).filter(function (w) { return w.length >= 4; }); }
    return fresh(pool, function (it) { return 'p:' + it.en; }).slice(0, n).map(function (it) {
      var ws = words(it.en), tags = it.grp || [];
      var others = shuffle(pool.filter(function (x) {
        return x !== it && !words(x.en).some(function (w) { return ws.indexOf(w) >= 0; })
          // \ud55c\uae00 \uba54\ub274\uba85\uc740 words()\ub85c \ubabb \uac70\ub978\ub2e4 \u2014 \uac19\uc740 \uc0dd\uc120\u00b7\uace0\uae30 \ubb36\uc74c(grp)\uc740 \uc11c\ub85c \ubcf4\uae30\ub85c \uc4f0\uc9c0 \uc54a\ub294\ub2e4
          && !(x.grp || []).some(function (t) { return tags.indexOf(t) >= 0; })
          && imgsOf[keyOf(x)].indexOf(it.img) < 0;   // \uc774 \uc0ac\uc9c4\uc744 \uc4f0\ub294 \ub2e4\ub978 \uba54\ub274\ub294 \ubcf4\uae30\uc5d0\uc11c \ube80\ub2e4
      })).slice(0, 3);
      var opts = [it].concat(others).map(function (x, i) { return { en: x.en, kr: krOf(x), ok: i === 0 }; });
      return { t: 'mc', img: thumb(it.img), q: ['What is the dish in this photo?', '사진 속 메뉴는 무엇인가요?'],
               opts: shuffle(opts), ref: it.en };
    });
  }

  /** 추천 멘트 문제 — 멘트 속 메뉴 이름(영문 단어·한글 토큰)은 ____ 로 가린다 */
  // 메뉴 자료에 한글 메뉴명이 비어 있는 메뉴 — 보기의 국문 표기와 국문 멘트 가리기에 쓴다
  var SELL_KR = {
    'STARTER EXPERIENCE (For2)': '스타터 익스피리언스 (2인)',
    'SIGNATURE EXPERIENCE (For2‑3)': '시그니처 익스피리언스 (2~3인)',
    "CHEF'S EXPERIENCE (For3‑4)": '셰프스 익스피리언스 (3~4인)',
    'KALBI SELECTION EXPERIENCE (For5‑6)': '갈비 셀렉션 익스피리언스 (5~6인)',
    'PREMIUM EXPERIENCE (For5‑6)': '프리미엄 익스피리언스 (5~6인)',
    'KOREAN FRIED CHICKEN WINGS (w. Sauce)': '코리안 치킨윙 (소스)', 'WHITE CUCUMBER': '화이트 오이',
    'ORANDA ICE CREAM': '오란다 아이스크림', 'HOTTEOK': '호떡',
    'TTEOKKALBI + RICEBALL + BANCHAN': '떡갈비 키즈 세트'
  };
  function krOf(it) { return it.kr || SELL_KR[it.en] || ''; }

  /* 추천 멘트 보기 고르기 — 오답 보기가 같은 멘트에 들어맞으면 영어로만 읽는 직원은 풀 수 없다.
   * 그래서 (1) 비슷한 분류(전채끼리·롤끼리·사이드끼리 등)와 (2) 멘트의 핵심 상황어(아이·채식·맥주·
   * 처음 방문·맵지 않은·디저트 …)가 겹치는 메뉴는 오답 보기로 쓰지 않는다. */
  function sellGroup(chip) {
    var c = String(chip || '').toUpperCase(), m = /KOREAN CLASSICS\s*·\s*(\w+)/.exec(c);
    if (m) return m[1];
    if (/SIDES|SHAREABLES|KIMCHI/.test(c)) return 'SIDES';
    if (/^SETS?$|EXPERIENCE|FAMILY/.test(c)) return 'SETS';
    if (/KALBI|A LA CARTE/.test(c)) return 'GRILL';
    if (/STARTERS/.test(c)) return 'STARTERS';
    if (/ROLLS/.test(c)) return 'ROLLS';
    if (/^NIGIRI$|^SASHIMI$/.test(c)) return 'FISH';
    if (/KID/.test(c)) return 'KIDS';
    return c;
  }
  var SELL_CUES = [/\bkids?\b|child/i, /vegetarian/i, /\bbeer|drinks?\b/i, /first[- ]?(visit|time|bite)|\bnew to\b|start(er)?\b|begin/i,
    /not spicy|isn't spicy|mild|gentle|spice isn't/i, /\bspic(y|e)\b|\bheat\b|\bkick\b/i, /dessert|sweet finish|finish\b/i,
    /\braw\b|cooked/i, /lunch|quick/i, /premium|special occasion|richest|richer/i, /\bshar(e|ing)\b|whole table/i,
    /broth|soup/i, /light\b|lighter/i, /family|group/i];
  function cuesOf(line) { return SELL_CUES.filter(function (r) { return r.test(line); }); }

  /** 한글 전용 브랜드(어온가)의 둘째 유형 — 메뉴 자료의 '메뉴 설명'을 보고 메뉴 고르기.
   *  설명 속 생선·고기 이름(grp)과 메뉴명은 ____ 로 가리고, 같은 묶음(grp) 메뉴는 보기에서 뺀다. */
  function descQs(b, n, used) {
    var deck = menuDeck(b);
    if (!deck) return [];
    var seen = {}, pool = [];
    deck.items.forEach(function (it) {
      var sec = (it.sections || []).filter(function (x) { return x.en === 'DESCRIPTION'; })[0];
      var d = sec && sec.lines[0];
      // 구성표를 그대로 옮긴 설명(어린이 정식)은 메뉴명과 거의 같아 문제가 되지 않는다
      if (!d || seen[d] || /^미니 /.test(d)) return;
      seen[d] = 1;
      pool.push({ it: it, d: d, ask: !used.some(function (r) { return it.en.toUpperCase().indexOf(r) === 0; }) });
    });
    function mask(line, it) {
      var toks = [];
      // 묶음 이름은 붙여 쓴 꼴(모둠생선구이)과 띄어 쓴 꼴(모둠 생선구이)이 섞여 있다
      // '#'으로 시작하는 묶음(#육류 · #시그니처)은 보기에서만 빼고 가리지는 않는다
      (it.grp || []).forEach(function (g) { if (g[0] !== '#') toks.push(g, g.replace(/^(모둠)(생선)/, '$1 $2')); });
      it.en.replace(/\(.*?\)/g, ' ').split(/\s+/).forEach(function (t) {
        t = t.replace(/(와|과)$/, '');
        if (t.length >= 2 && ['솥밥', '차림', '정식', '어온가', '구이'].indexOf(t) < 0) toks.push(t);
      });
      toks.sort(function (a, c) { return c.length - a.length; }).forEach(function (t) { line = line.split(t).join('____'); });
      return line.replace(/____(\s*____)+/g, '____');
    }
    // 가리고 나면 남는 말이 거의 없는 설명("매콤 새콤한 ____")은 묻지 않는다 — 다른 보기에도 들어맞는다
    var asks = pool.filter(function (p) {
      return p.ask && mask(p.d, p.it).replace(/____|\s/g, '').length >= 8;
    });
    return fresh(asks, function (p) { return 's:' + p.it.en; }).slice(0, n).map(function (p) {
      var tags = p.it.grp || [];
      var others = shuffle(pool.filter(function (x) {
        return x !== p && !(x.it.grp || []).some(function (t) { return tags.indexOf(t) >= 0; });
      })).slice(0, 3);
      var opts = [p].concat(others).map(function (x, i) { return { en: x.it.en, kr: '', ok: i === 0 }; });
      return { t: 'mc', sell: true, q: ['', '다음 설명에 해당하는 메뉴는 무엇인가요?'],
               quote: ['', mask(p.d, p.it)], opts: shuffle(opts), ref: p.it.en };
    });
  }

  function sellQs(b, n, used) {
    used = used || [];
    if (isKo(b)) return descQs(b, n, used);
    var deck = menuDeck(b);
    if (!deck) return [];
    var seen = {}, pool = [];
    deck.items.forEach(function (it) {
      var sec = (it.sections || []).filter(function (x) { return x.en === 'SUGGESTIVE SELLING'; })[0];
      if (!sec) return;
      var en = sec.lines.filter(function (l) { return !HANGUL.test(l); })[0] || '';
      var kr = sec.lines.filter(function (l) { return HANGUL.test(l); })[0] || '';
      var k = it.en.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase();
      if (!en || seen[k] || seen[en]) return;
      seen[k] = seen[en] = 1;
      // 메뉴 지식 문항이 이미 묻는 메뉴는 답으로 내지 않는다(그 문항이 답을 알려 준다) — 보기로는 쓴다
      pool.push({ it: it, en: en, kr: kr, ask: !used.some(function (r) { return k.indexOf(r) === 0; }) });
    });
    var STOP = ['AND', 'THE', 'WITH', 'FOR', 'SET'];
    // 'WOO-DAE'처럼 붙은 이름은 통째(WOODAE)로도 본다. OX·LA 같은 두 글자 단어도 가린다.
    function words(s) {
      var u = s.toUpperCase(), out = u.split(/[^A-Z0-9]+/);
      u.split(/\s+/).forEach(function (t) { out.push(t.replace(/[^A-Z0-9]/g, '')); });
      return out.filter(function (w) { return w.length >= 2 && STOP.indexOf(w) < 0; });
    }
    function hit(core, w) {
      return core === w || core === w + 'S' || (w.length >= 4 && core.indexOf(w) >= 0)
        || (w.length >= 5 && oneIns(core, w));   // TTEOKBOKI / tteokbokki 처럼 한 글자만 다른 철자
    }
    // 한쪽에 한 글자만 더 들어간 철자인지 — VEGETABLE/VEGETARIAN처럼 앞만 같은 다른 낱말은 가리지 않는다
    function oneIns(a, b) {
      if (Math.abs(a.length - b.length) !== 1) return false;
      var l = a.length > b.length ? a : b, s = a.length > b.length ? b : a;
      for (var i = 0; i < l.length; i++) if (l.slice(0, i) + l.slice(i + 1) === s) return true;
      return false;
    }
    function maskEn(line, name) {
      var ws = words(name);
      // 이름 단어가 이어지는 구간을 통째로 ____ 하나로
      return line.replace(/[A-Za-z0-9][A-Za-z0-9'’\-]*(?:\s+[A-Za-z0-9][A-Za-z0-9'’\-]*)*/g, function (run) {
        return run.split(/(\s+)/).map(function (t) {
          var core = t.toUpperCase().replace(/[^A-Z0-9]/g, '');
          return core && ws.some(function (w) { return hit(core, w); }) ? '\u0000' : t;
        }).join('').replace(/\u0000(?:\s+\u0000)*/g, '____');
      });
    }
    function maskKr(line, kr) {
      var out = line;
      String(kr || '').replace(/\(.*?\)/g, ' ').split(/\s+/).filter(function (t) { return t.length >= 2 && HANGUL.test(t); })
        .sort(function (a, c) { return c.length - a.length; })
        .forEach(function (t) { out = out.split(t).join('____'); });
      return out.replace(/____(\s*____)+/g, '____');
    }
    var wsOf = function (x) { return words(x.it.en).filter(function (w) { return w.length >= 4; }); };
    var asks = pool.filter(function (p) { return p.ask; });
    return fresh(asks, function (p) { return 's:' + p.it.en; }).slice(0, n).map(function (p) {
      var ws = wsOf(p), g = sellGroup(p.it.chip), cs = cuesOf(p.en);
      var base = pool.filter(function (x) {
        return x !== p && !wsOf(x).some(function (w) { return ws.indexOf(w) >= 0; });
      });
      var safe = base.filter(function (x) {
        return sellGroup(x.it.chip) !== g && !cuesOf(x.en).some(function (r) { return cs.indexOf(r) >= 0; });
      });
      // 조건을 다 맞추는 보기가 모자라면 분류만 다른 것, 그래도 모자라면 나머지에서 채운다
      var others = shuffle(safe);
      if (others.length < 3) others = others.concat(shuffle(base.filter(function (x) {
        return others.indexOf(x) < 0 && sellGroup(x.it.chip) !== g;
      })));
      if (others.length < 3) others = others.concat(shuffle(base.filter(function (x) { return others.indexOf(x) < 0; })));
      others = others.slice(0, 3);
      var opts = [p].concat(others).map(function (x, i) { return { en: x.it.en, kr: krOf(x.it), ok: i === 0 }; });
      return { t: 'mc', sell: true,
               q: ['Which menu item is this recommendation for?', '다음 추천 멘트는 어떤 메뉴를 추천하는 말인가요?'],
               quote: [maskEn(p.en, p.it.en), maskEn(maskKr(p.kr, p.it.kr || SELL_KR[p.it.en] || ''), p.it.en)], opts: shuffle(opts), ref: p.it.en };
    });
  }

  /** 섞되, 직전 시험에 안 나온 문항을 앞에 둔다 — 재시험마다 최대한 다른 문제가 나오게 */
  function fresh(list, key) {
    var seen = (S.qseen || {})[S.brand] || [];
    var a = shuffle(list);
    return a.filter(function (x) { return seen.indexOf(key(x)) < 0; })
      .concat(a.filter(function (x) { return seen.indexOf(key(x)) >= 0; }));
  }

  function startQuiz(b) {
    var bank = (QUIZ || {})[b];
    if (!bank) return;
    // 같은 메뉴(ref)를 묻는 문항은 한 시험에 하나만 — 한 문항의 보기가 다른 문항의 답이 되지 않게
    var used = [];
    function take(q) {
      var r = String(q.ref || '').toUpperCase();
      if (r && used.indexOf(r) >= 0) return false;
      if (r) used.push(r);
      return true;
    }
    var mc = fresh(bank.mc, function (q) { return 'm:' + q.q[0]; }).filter(take).slice(0, QUIZ_N.mc);
    used = mc.map(function (q) { return String(q.ref || '').toUpperCase(); }).filter(Boolean);
    mc = mc.map(function (q) {
      return { t: 'mc', q: q.q, ref: q.ref,
               opts: shuffle(q.o.map(function (o, i) { return { en: o[0], kr: o[1], ok: i === 0 }; })) };
    });
    // 사진 문항이 모자라면(사진 있는 메뉴를 지식 문항이 이미 물은 경우) 그만큼 설명 · 멘트 문항으로 채운다
    var ph = photoQs(b, QUIZ_N.photo, used);
    var sl = sellQs(b, QUIZ_N.sell + QUIZ_N.photo - ph.length, used);
    QZ = { b: b, qs: shuffle(mc.concat(ph, sl)),
           i: 0, ans: [], end: false };
    S.qseen = S.qseen || {};
    S.qseen[b] = QZ.qs.map(function (q) { return (q.img ? 'p:' : q.sell ? 's:' : 'm:') + (q.img || q.sell ? q.ref : q.q[0]); });
    save();
  }
  function quizRight(q, a) {
    return a != null && !!(q.opts[a] && q.opts[a].ok);
  }
  function finishQuiz() {
    var n = 0;
    QZ.qs.forEach(function (q, i) { if (quizRight(q, QZ.ans[i])) n++; });
    var score = Math.round(n / QZ.qs.length * 100);
    var r = S.quiz[QZ.b] || { best: 0, tries: 0 };
    r.tries = (r.tries || 0) + 1; r.last = score; r.at = today();
    if (score > (r.best || 0)) r.best = score;
    S.quiz[QZ.b] = r;
    QZ.end = true; QZ.score = score; QZ.right = n;
    var k = 'quiz:' + QZ.b;
    if (score >= QUIZ_PASS && !S.done[k]) {
      S.done[k] = new Date().toISOString();
      if (S.sign) S.sign.stale = true;
    }
    save();
  }

  function viewTest() {
    if (!QUIZ) return '<div class="empty">Loading · 불러오는 중…</div>';
    var b = S.brand, bank = QUIZ[b], rec = S.quiz[b] || null, passed = isDone('quiz:' + b);
    if (!bank) return '<div class="empty">No test for this brand · 이 브랜드는 시험이 없습니다.</div>';
    if (QZ && QZ.b !== b) QZ = null;
    if (QZ && QZ.end) return quizResult();
    if (QZ) return quizQuestion();

    var total = QUIZ_N.mc + QUIZ_N.photo + QUIZ_N.sell;
    var md = menuDeck(b), cats = md ? catsOf(md) : [], dn = 0;
    cats.forEach(function (c) { if (isDone('menu:' + md.id + ':' + c)) dn++; });

    if (isKo(b)) return testIntroKo(b, total, rec, passed, cats, dn);
    var h = '<div class="card pad qintro">'
      + '<div class="eyebrow">' + esc(BRAND_META[b].name) + '</div>'
      + '<h2 class="ph">MENU TEST<span class="kr">메뉴 시험</span></h2>'
      + '<div class="kv"><span>Questions · 문항</span><b>' + total + ' · scored out of 100<br>100점 만점 환산</b></div>'
      + '<div class="kv"><span>Type · 유형</span><b>All multiple choice<br>Photo ' + QUIZ_N.photo
      + ' · Suggestive selling ' + QUIZ_N.sell + ' · Menu ' + QUIZ_N.mc
      + '<br>전부 객관식 · 사진 ' + QUIZ_N.photo + ' · 추천 멘트 ' + QUIZ_N.sell + ' · 메뉴 지식 ' + QUIZ_N.mc + '</b></div>'
      + '<div class="kv"><span>Pass · 이수 기준</span><b>' + QUIZ_PASS + ' pts or more · ' + QUIZ_PASS + '점 이상</b></div>'
      + (rec ? '<div class="kv"><span>My record · 내 기록</span><b>Best ' + rec.best + ' · Last ' + rec.last
        + '<br>최고 ' + rec.best + '점 · 최근 ' + rec.last + '점 · ' + rec.tries + '회 응시</b></div>' : '')
      + '</div>';
    if (passed) {
      h += '<div class="qpass">' + ico(I.award)
        + L('Passed — menu test complete', '합격 · 메뉴 시험 이수 완료') + '</div>';
    }
    if (cats.length && dn < cats.length) {
      h += '<div class="card pad" style="margin-top:12px"><div class="note">'
        + 'Study the MENU tab first (' + dn + ' / ' + cats.length + ' categories done). Questions come from the menu training material.<br>'
        + '메뉴 탭을 먼저 학습하세요 (' + dn + ' / ' + cats.length + ' 분류 완료). 문제는 메뉴 교육자료에서 나옵니다.</div></div>';
    }
    h += '<div class="card pad" style="margin-top:12px"><div class="note">'
      + 'Pick the dish in each photo, and match each suggestive-selling line to its menu item. '
      + 'Questions are drawn at random each time, so you can retake as often as you need.<br>'
      + '사진 속 메뉴를 고르고, 추천 멘트가 어떤 메뉴의 것인지 맞히세요. 응시할 때마다 문제가 새로 뽑혀 몇 번이든 다시 볼 수 있습니다.</div></div>';
    h += '<button class="btn" style="margin-top:16px" data-qstart>' + ico(I.pen)
      + L(rec ? 'Take the test again' : 'Start the test', rec ? '다시 응시하기' : '시험 시작') + '</button>';
    return h;
  }

  function testIntroKo(b, total, rec, passed, cats, dn) {
    var h = '<div class="card pad qintro">'
      + '<div class="eyebrow">' + esc(BRAND_META[b].name) + '</div>'
      + '<h2 class="ph">메뉴 시험</h2>'
      + '<div class="kv"><span>문항</span><b>' + total + '문항 · 100점 만점 환산</b></div>'
      + '<div class="kv"><span>유형</span><b>전부 객관식 · 사진 ' + QUIZ_N.photo + ' · 메뉴 설명 ' + QUIZ_N.sell
      + ' · 메뉴 지식 ' + QUIZ_N.mc + '</b></div>'
      + '<div class="kv"><span>이수 기준</span><b>' + QUIZ_PASS + '점 이상</b></div>'
      + (rec ? '<div class="kv"><span>내 기록</span><b>최고 ' + rec.best + '점 · 최근 ' + rec.last + '점 · '
        + rec.tries + '회 응시</b></div>' : '')
      + '</div>';
    if (passed) h += '<div class="qpass">' + ico(I.award) + L('', '합격 · 메뉴 시험 이수 완료') + '</div>';
    if (cats.length && dn < cats.length) {
      h += '<div class="card pad" style="margin-top:12px"><div class="note">메뉴 탭을 먼저 학습하세요 ('
        + dn + ' / ' + cats.length + ' 분류 완료). 문제는 메뉴 교육자료에서 나옵니다.</div></div>';
    }
    h += '<div class="card pad" style="margin-top:12px"><div class="note">사진 속 메뉴를 고르고, 메뉴 설명이 어떤 메뉴의 것인지 맞히세요. '
      + '응시할 때마다 문제가 새로 뽑혀 몇 번이든 다시 볼 수 있습니다.</div></div>';
    h += '<button class="btn" style="margin-top:16px" data-qstart>' + ico(I.pen)
      + L('', rec ? '다시 응시하기' : '시험 시작') + '</button>';
    return h;
  }

  function quoteHtml(q) {
    return q.quote ? '<blockquote class="qquote">' + L(q.quote[0], q.quote[1]) + '</blockquote>' : '';
  }

  function quizQuestion() {
    var q = QZ.qs[QZ.i], a = QZ.ans[QZ.i], n = QZ.qs.length;
    var ko = isKo(QZ.b);
    var h = '<div class="qtop"><span>Q ' + (QZ.i + 1) + ' / ' + n + '</span>'
      + '<span class="qtype">' + (ko ? (q.img ? '사진 문제' : q.sell ? '메뉴 설명' : '메뉴 지식')
        : (q.img ? 'PHOTO · 사진 문제' : q.sell ? 'SUGGESTIVE SELLING · 추천 멘트' : 'MENU · 메뉴 지식')) + '</span></div>'
      + '<div class="bar"><i style="width:' + Math.round(QZ.i / n * 100) + '%"></i></div>'
      + '<div class="card pad qcard"><div class="qq">' + L(q.q[0], q.q[1]) + '</div>'
      + (q.img ? '<div class="qimg"><img src="' + esc(q.img) + '" alt=""></div>' : '')
      + quoteHtml(q) + '</div>';
    h += '<div class="qopts">' + q.opts.map(function (o, i) {
      return '<button class="qo" data-qopt="' + i + '" aria-pressed="' + (a === i) + '">'
        + '<span class="qk">' + 'ABCD'[i] + '</span>' + L(o.en, o.kr) + '</button>';
    }).join('') + '</div>';
    var last = QZ.i === n - 1;
    h += '<button class="btn" style="margin-top:16px" data-qnext' + (a == null ? ' disabled' : '') + '>'
      + L(last ? 'Submit' : 'Next', last ? '제출하고 채점' : '다음 문제') + '</button>'
      + '<div class="qnav">'
      + (QZ.i ? '<button class="btn sec2" data-qprev>' + L('Back', '이전') + '</button>' : '')
      + '<button class="btn sec2" data-qquit>' + L('Quit', '그만두기') + '</button></div>';
    return h;
  }

  function quizResult() {
    var ok = QZ.score >= QUIZ_PASS, n = QZ.qs.length;
    var h = '<div class="qres' + (ok ? ' ok' : '') + '">'
      + '<div class="qsc">' + QZ.score + '<small>점</small></div>'
      + '<b>' + (ok ? T('PASSED', '합격') : T('NOT PASSED', '불합격')) + '</b>'
      + '<span>' + QZ.right + ' / ' + n + (KO() ? ' 정답' : ' correct · 정답 ' + QZ.right + '개') + '</span>'
      + '<span>' + (KO() ? '' : 'Pass ' + QUIZ_PASS + '+ · ') + QUIZ_PASS + '점 이상 이수</span></div>';
    var wrong = [];
    QZ.qs.forEach(function (q, i) { if (!quizRight(q, QZ.ans[i])) wrong.push({ q: q, a: QZ.ans[i] }); });
    if (wrong.length) {
      h += '<h2 class="sect">' + T('REVIEW', '틀린 문제') + (KO() ? ' ' : ' · 틀린 문제 ') + wrong.length + '</h2><div class="qrev">'
        + wrong.map(function (w) {
          function nm(o) { return KO() ? (o.kr || o.en) : o.en + (o.kr ? ' · ' + o.kr : ''); }
          var mine = w.q.opts[w.a] ? nm(w.q.opts[w.a]) : '-';
          var right = nm(w.q.opts.filter(function (o) { return o.ok; })[0]);
          return '<div class="card pad">'
            + (w.q.img ? '<img class="qrimg" src="' + esc(w.q.img) + '" alt="">' : '')
            + '<div class="qq sm">' + L(w.q.q[0], w.q.q[1]) + '</div>' + quoteHtml(w.q)
            + '<div class="qmine">✕ ' + esc(mine) + '</div>'
            + '<div class="qright">✓ ' + esc(right) + '</div></div>';
        }).join('') + '</div>';
    }
    h += '<button class="btn" style="margin-top:16px" data-qstart>' + ico(I.reset)
      + L('Retake with new questions', '새 문제로 다시 응시') + '</button>';
    if (ok) h += '<a class="btn sec2" style="margin-top:8px" href="#/cert">'
      + L('Go to my certificate', '수료 확인으로') + '</a>';
    else h += '<a class="btn sec2" style="margin-top:8px" href="#/menu">'
      + L('Review the menu', '메뉴 다시 공부하기') + '</a>';
    return h;
  }

  /* ── 체크리스트 탭 ─────────────────────────────────── */
  function viewCheck() {
    var deck = mainManual(S.brand);
    var pages = (deck.pages || []).filter(function (p) { return (p.checklist || []).length; });
    if (!pages.length) return '<div class="empty">No checklist · 체크리스트가 없습니다.</div>';
    var h = '<div class="card pad"><div class="note">'
      + (KO() ? '' : 'For today (' + today() + '). Resets automatically when the date changes.<br>')
      + '오늘(' + today() + ') 기준입니다. 날짜가 바뀌면 자동으로 초기화됩니다.</div></div>';
    pages.forEach(function (p) {
      h += '<h2 class="sect">' + esc(titleMain(p.title)) + '</h2>' + clHtml(deck.id, p.n, p.checklist);
    });
    return h;
  }

  /* ── 수료 ─────────────────────────────────────────── */
  function viewCert() {
    var p = progress(S.brand), full = p.total && p.done === p.total;
    var poss = positionsOf(S.brand);
    var h = '<div class="card pad">'
      + '<div class="fg"><label class="fl" for="nm">' + T('NAME', '이름') + '</label>'
      + '<input class="fi" id="nm" data-me="name" value="' + esc(S.me.name) + '" placeholder="홍길동"></div>'
      + '<div class="fg"><label class="fl" for="ph">' + T('LAST 4 DIGITS', '연락처 뒤 4자리') + '</label>'
      + '<input class="fi" id="ph" data-me="phone" inputmode="numeric" maxlength="4" value="'
      + esc(S.me.phone || '') + '" placeholder="동명이인 구분용"></div>'
      + '<div class="fg"><label class="fl" for="ps">' + T('POSITION', '포지션') + '</label>'
      + '<select class="fi" id="ps" data-me="pos">'
      + '<option value="">' + T('Select', '선택하세요') + '</option>';
    ['FOH', 'BOH', 'MGMT'].forEach(function (g) {
      var sub = poss.filter(function (x) { return x.group === g; });
      if (!sub.length) return;
      h += '<optgroup label="' + (KO() ? { FOH: '홀', BOH: '주방', MGMT: '관리자' }[g] : g) + '">' + sub.map(function (x) {
        return '<option value="' + esc(x.id) + '"' + (S.me.pos === x.id ? ' selected' : '') + '>'
          + esc(x.label) + (x.kr ? ' · ' + esc(x.kr) : '') + '</option>';
      }).join('') + '</optgroup>';
    });
    h += '</select></div>'
      + '<div class="fg" style="margin-bottom:0"><label class="fl">' + T('PROGRESS', '진도') + '</label>'
      + '<div style="display:flex;justify-content:space-between;font-size:13px">'
      + '<span>' + p.done + ' / ' + p.total + T(' items', ' 항목', ' · ') + '</span><b>' + p.pct + '%</b></div>'
      + '<div class="bar"><i style="width:' + p.pct + '%"></i></div></div></div>';

    h += '<h2 class="sect">' + T('REMAINING', '남은 항목') + '</h2>';
    var left = p.items.filter(function (x) { return !S.done[x.k]; });
    if (!left.length) {
      h += '<div class="card pad"><div class="note">' + (KO() ? '' : 'All required items are complete. '
        + 'Get your trainer signature below.<br>') + '모든 필수 항목을 완료했습니다. '
        + '아래에서 트레이너 서명을 받으세요.</div></div>';
    } else {
      h += '<div class="list">' + left.slice(0, 40).map(function (x, i) {
        // 한글 묶음 이름(브랜드 · 매장 등)은 번호 칸에 안 들어간다 — 순번으로
        return rowHtml(hrefOf(x), KO() ? String(i + 1) : x.ch, false, x.label, x.chName);
      }).join('') + '</div>';
      if (left.length > 40) h += '<div class="note" style="margin-top:8px">외 ' + (left.length - 40) + '개</div>';
    }

    h += studyTableHtml(S.brand);

    h += '<h2 class="sect">' + T('TRAINER SIGN-OFF', '트레이너 확인') + '</h2><div class="card pad">';
    if (S.sign && !S.sign.stale) {
      h += '<img src="' + esc(S.sign.img) + '" alt="서명" style="width:100%;border-radius:10px;background:#fff">'
        + '<div class="note" style="margin-top:8px"><b>' + esc(S.sign.by) + '</b> · ' + esc(S.sign.at) + '</div>'
        + '<button class="btn sec2" style="margin-top:12px" data-sigclear>'
        + L('Sign again', '서명 다시 받기') + '</button>';
    } else {
      if (S.sign && S.sign.stale) {
        h += '<div class="note" style="color:var(--crit);margin-bottom:10px">'
          + (KO() ? '' : 'Items changed after signing, so the signature was voided. Please sign again.<br>')
          + '서명 이후 학습 항목이 변경되어 서명이 무효 처리되었습니다. 다시 받아주세요.</div>';
      }
      h += '<div class="fg"><label class="fl" for="tn">' + T('TRAINER NAME', '트레이너 이름') + '</label>'
        + '<input class="fi" id="tn" placeholder="' + T('Trainer', '교육 담당자') + '"></div>'
        + '<div class="sigw"><canvas class="sig" id="sig"></canvas>'
        + '<div class="hint" id="sigHint">' + T('Sign here with your finger', '여기에 손가락으로 서명') + '</div></div>'
        + '<div style="display:flex;gap:8px;margin-top:10px">'
        + '<button class="btn sec2" data-sigreset>' + L('Clear', '지우기') + '</button>'
        + '<button class="btn" data-sigsave' + (full ? '' : ' disabled') + '>'
        + L('Save signature', '서명 저장') + '</button></div>'
        + (full ? '' : '<div class="note" style="margin-top:8px">' + (KO() ? '' : 'Complete every item before signing.<br>')
          + '모든 항목을 완료해야 서명할 수 있습니다.</div>');
    }
    h += '</div>';

    if (S.sign && !S.sign.stale && full && S.me.name) {
      var code = certCode(S.brand);
      h += '<h2 class="sect">' + T('CERTIFICATE', '수료 확인서') + '</h2>'
        + '<div class="cert"><div class="ey">삼천리 SL&amp;C · ' + esc(BRAND_META[S.brand].store || S.brand + ' BREA') + '</div>'
        + '<h3>' + esc(S.me.name) + '</h3>'
        + '<div class="who">' + esc(S.me.posLabel || '') + ' · ' + p.done + T(' items', ' 항목 이수', ' · ') + '</div>'
        + '<div class="code">' + code + '</div>'
        + '<div class="cl">' + T('VERIFICATION CODE', '확인 코드') + ' — 매니저에게 전달</div></div>'
        + '<div class="note" style="margin-top:12px">보내면 <b>등록 링크</b>가 같이 갑니다. '
        + '매니저가 카톡에서 그 링크를 누르면 팀 현황에 바로 등록돼요 — 복사·붙여넣기가 필요 없습니다.</div>'
        + '<button class="btn" style="margin-top:10px" data-share>' + ico(I.share)
        + L('Send to my manager', '매니저에게 보내기') + '</button>'
        + '<button class="btn sec2" style="margin-top:8px" data-copy>' + ico(I.copy)
        + L('Copy as text', '텍스트만 복사') + '</button>';
    }

    h += '<h2 class="sect">' + T('RECORD', '기록') + '</h2><div class="card pad">'
      + '<div class="note">' + (KO() ? '' : 'Your record is stored only on this phone. Clearing browser data erases it, '
      + 'so always send your completion to the manager when you finish.<br>')
      + '학습 기록은 이 휴대폰에만 저장됩니다. 브라우저 데이터를 지우면 사라지니, '
      + '완료 후에는 반드시 수료 내용을 매니저에게 전달하세요.</div>'
      + '<button class="btn sec2" style="margin-top:12px" data-reset>' + ico(I.reset)
      + L('Reset my record', '내 기록 초기화') + '</button></div>';

    return h;
  }

  /** 항목별로 얼마나 붙들고 있었는지. 묶음(챕터)별 합계 아래 항목을 펼쳐 보여준다. */
  function studyTableHtml(b) {
    var items = course(b), tot = 0, any = false;
    items.forEach(function (x) { var s = studyOf(x.k).s; tot += s; if (s) any = true; });
    if (!any) {
      return '<h2 class="sect">' + T('TIME SPENT', '학습 시간') + '</h2>'
        + '<div class="card pad"><div class="note">아직 기록이 없습니다. '
        + '각 항목을 열어 읽으면 머문 시간이 자동으로 쌓입니다.</div></div>';
    }
    var groups = [], byCh = {};
    items.forEach(function (x) {
      var g = byCh[x.ch];
      if (!g) { g = byCh[x.ch] = { ch: x.ch, name: x.chName, rows: [], s: 0 }; groups.push(g); }
      var st = studyOf(x.k);
      g.rows.push({ x: x, st: st });
      g.s += st.s;
    });
    var h = '<h2 class="sect">' + T('TIME SPENT', '학습 시간') + '</h2>'
      + '<div class="card pad"><div class="prog"><div class="meta" style="margin:0">'
      + '<b>' + mins(tot) + '</b><span>' + items.length + '개 항목 합계 · 이 휴대폰 기준</span>'
      + '</div></div></div>'
      + '<div class="tbl" style="margin-top:10px"><table><thead><tr>'
      + '<th>항목</th><th style="text-align:right">시간</th><th></th></tr></thead><tbody>';
    groups.forEach(function (g) {
      h += '<tr class="gr"><td><b>' + esc(g.name) + '</b></td>'
        + '<td style="text-align:right"><b>' + mins(g.s) + '</b></td><td></td></tr>';
      g.rows.forEach(function (r) {
        var on = isDone(r.x.k);
        h += '<tr><td style="padding-left:18px">' + esc(r.x.label) + '</td>'
          + '<td style="text-align:right;white-space:nowrap">'
          + (r.st.s ? mmss(r.st.s) : '<span style="color:var(--mut2)">-</span>') + '</td>'
          + '<td style="white-space:nowrap">'
          + (on ? '<b style="color:var(--good)">완료</b>' : '<span style="color:var(--mut2)">미완</span>')
          + '</td></tr>';
      });
    });
    h += '</tbody></table></div>'
      + '<div class="note" style="margin-top:8px">화면이 보이는 동안만, 1분 넘게 손이 멈추면 세지 않습니다.</div>';
    return h;
  }

  /* ── 관리자(트레이너) — 팀 수료 현황 ─────────────── */
  function viewAdmin() {
    var team = S.team || [];
    // 코드가 검증된 보고만 수료로 센다
    var full = team.filter(function (r) { return r.ok && r.total && r.done >= r.total; }).length;
    var bad = team.filter(function (r) { return !r.ok; }).length;

    var h = '<div class="card pad"><div class="prog">'
      + ring(team.length ? Math.round(full / team.length * 100) : 0)
      + '<div class="meta"><b>' + full + ' / ' + team.length + '명 수료</b>'
      + '<span>' + esc(BRAND_META[S.brand].name) + '</span>'
      + (bad ? '<span style="color:var(--crit)">확인코드 불일치 ' + bad + '건</span>'
             : '<span>모든 코드 정상</span>') + '</div></div></div>';

    h += '<h2 class="sect">COLLECT REPORTS · 수료 보고 받기</h2><div class="card pad">'
      + '<div class="note"><b>가장 빠른 방법 —</b> 직원이 보낸 카톡 메시지의 <b>등록 링크</b>를 그냥 누르세요. '
      + '이 화면이 열리면서 등록 확인만 하면 끝입니다(복사·붙여넣기 없음).</div></div>'
      + '<div class="card pad" style="margin-top:10px">'
      + '<div class="note">링크가 없는 예전 보고는 아래에 붙여넣으세요. 여러 건을 한꺼번에 넣어도 '
      + '건별로 잘라 읽고, 확인코드를 다시 계산해 위·변조를 검사합니다.</div>'
      + '<textarea class="fi ta" id="paste" placeholder="#SLNC 교육 수료 보고&#10;브랜드: KSC&#10;이름: ..."></textarea>'
      + '<button class="btn" style="margin-top:10px" data-import>'
      + L('Import reports', '보고서 읽어들이기') + '</button></div>';

    h += '<h2 class="sect">TEAM STATUS · 팀 현황 (' + team.length + ')</h2>';
    if (!team.length) {
      h += '<div class="empty">No reports yet · 아직 등록된 보고가 없습니다.</div>';
    } else {
      h += '<div class="tbl"><table><thead><tr>'
        + '<th>이름</th><th>포지션</th><th>진도</th><th>학습시간</th><th>서명일</th><th>코드</th><th></th>'
        + '</tr></thead><tbody>'
        + team.map(function (r, i) {
          var done = r.total && r.done >= r.total;
          return '<tr><td>' + esc(r.name) + (r.phone ? ' <span style="color:var(--mut2)">'
              + esc(r.phone) + '</span>' : '') + '</td>'
            + '<td>' + esc(r.pos) + '</td>'
            + '<td>' + r.done + '/' + r.total + '</td>'
            + '<td style="white-space:nowrap">' + timeCell(r, i) + '</td>'
            + '<td>' + esc(r.at) + '</td>'
            + '<td style="font-family:Archivo,monospace;letter-spacing:.06em">' + esc(r.code) + '</td>'
            + '<td style="white-space:nowrap">'
            + (r.ok ? (done ? '<b style="color:var(--good)">수료</b>' : '<span>진행중</span>')
                    : '<b style="color:var(--crit)">코드 불일치</b>')
            + ' <button data-drop="' + i + '" style="color:var(--mut2);padding:0 4px">✕</button>'
            + '</td></tr>';
        }).join('') + '</tbody></table></div>';
      h += '<button class="btn sec2" style="margin-top:12px" data-teamcopy>' + ico(I.copy)
        + L('Copy table (for Excel)', '현황 표 복사') + '</button>';
    }

    h += '<h2 class="sect">NOTE · 안내</h2><div class="card pad"><div class="note">'
      + 'This status is stored <b>only on this device</b>. Sharing it live between managers '
      + 'would need a shared store.<br>'
      + '이 현황은 <b>이 기기에만</b> 저장됩니다. 여러 매니저가 실시간으로 함께 보려면 공용 저장소가 필요합니다.'
      + '</div><button class="btn sec2" style="margin-top:12px" data-teamreset>'
      + ico(I.reset) + L('Clear team status', '팀 현황 비우기') + '</button></div>';
    return h;
  }

  /** 학습 시간 칸 — 항목별 내역이 따라왔으면 눌러서 펼쳐 볼 수 있다 */
  function timeCell(r, i) {
    var s = r.secs || 0;
    if (!s) return '<span style="color:var(--mut2)">-</span>';
    // 항목당 25초도 안 붙들고 있었다면 훑고 지나간 것으로 본다
    var thin = r.total && (s / r.total) < 25;
    var txt = mins(s) + (thin ? ' <span style="color:var(--crit)">짧음</span>' : '');
    return (r.ts && r.ts.length)
      ? '<button data-tdetail="' + i + '" style="color:inherit;text-decoration:underline">' + txt + '</button>'
      : txt;
  }

  /** 등록 링크로 온 보고는 항목별 시간까지 들어 있다 — course() 순서로 다시 붙여 보여준다 */
  function timeSheet(r) {
    var items = course(r.brand || S.brand);
    var h = '<div style="padding:20px 20px 6px"><div class="eyebrow">TIME SPENT · 학습 시간</div>'
      + '<h2 class="ph" style="font-size:24px">' + esc(r.name)
      + '<span class="kr">' + esc(r.pos || '') + ' · 합계 ' + mins(r.secs || 0) + '</span></h2></div>'
      + '<div class="tbl" style="margin:0 14px 18px"><table><thead><tr>'
      + '<th>항목</th><th style="text-align:right">시간</th></tr></thead><tbody>';
    if (items.length !== r.ts.length) {
      h += '<tr><td colspan="2">자료가 바뀌어 항목을 맞출 수 없습니다 (' + r.ts.length + '개 기록).</td></tr>';
    } else {
      items.forEach(function (x, i) {
        var s = r.ts[i] || 0;
        h += '<tr><td>' + esc(x.chName) + ' · ' + esc(x.label) + '</td>'
          + '<td style="text-align:right;white-space:nowrap">'
          + (s ? mmss(s) : '<span style="color:var(--mut2)">-</span>') + '</td></tr>';
      });
    }
    return h + '</tbody></table></div>';
  }

  function teamTsv() {
    return ['이름\t연락처\t포지션\t브랜드\t진도\t학습시간(분)\t트레이너\t서명일\t확인코드\t상태']
      .concat((S.team || []).map(function (r) {
        return [r.name, r.phone || '', r.pos, r.brand, r.done + '/' + r.total,
          Math.round((r.secs || 0) / 60), r.by, r.at, r.code,
          r.ok ? (r.done >= r.total ? '수료' : '진행중') : '코드 불일치'].join('\t');
      })).join('\n');
  }

  /** 관리자 화면이 그대로 붙여넣기로 읽어들이는 보고서. 라벨 형식을 바꾸면 파서도 함께 고칠 것. */
  function certText() {
    var p = progress(S.brand);
    return ['#SLNC 교육 수료 보고',
      '브랜드: ' + S.brand,
      '이름: ' + S.me.name,
      '연락처: ' + (S.me.phone || '-'),
      '포지션: ' + (S.me.posLabel || '-'),
      '진도: ' + p.done + '/' + p.total,
      '학습시간: ' + mins(studyTotal(S.brand)),
      '메뉴시험: ' + (S.quiz[S.brand] ? S.quiz[S.brand].best + '점' : '미응시'),
      '트레이너: ' + (S.sign ? S.sign.by : '-'),
      '서명일: ' + (S.sign ? S.sign.at : '-'),
      '확인코드: ' + certCode(S.brand)].join('\n');
  }

  /* ── 링크로 제출 ──────────────────────────────────────
   *  카톡으로 온 보고를 매니저가 한 건씩 복사해 붙여넣는 것이 제일 번거롭다.
   *  수료 내용을 링크에 담아 보내면, 매니저는 카톡에서 링크를 누르기만 하면 된다
   *  (앱이 열리면서 등록 확인 화면이 뜬다). 서버도 계정도 필요 없다. */
  function b64u(s) {
    return btoa(unescape(encodeURIComponent(s)))
      .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function unb64u(s) {
    s = String(s).replace(/-/g, '+').replace(/_/g, '/');
    while (s.length % 4) s += '=';
    return decodeURIComponent(escape(atob(s)));
  }
  /** 항목별 시간은 course() 순서의 초 배열로 싣는다 — 링크를 짧게 두기 위해서다 */
  function certPack() {
    var b = S.brand, p = progress(b);
    return { v: 1, b: b, n: S.me.name, p: S.me.phone || '', ps: S.me.posLabel || '',
      d: p.done, t: p.total, by: S.sign ? S.sign.by : '', at: S.sign ? S.sign.at : '',
      q: S.quiz[b] ? S.quiz[b].best : null,
      c: certCode(b), ts: p.items.map(function (x) { return studyOf(x.k).s; }) };
  }
  function certLink() {
    return location.origin + location.pathname + '#/add/' + b64u(JSON.stringify(certPack()));
  }
  function certMsg() {
    return certText() + '\n\n[매니저용] 아래 링크를 누르면 팀 현황에 바로 등록됩니다\n' + certLink();
  }
  /** 링크(또는 붙여넣기)로 들어온 보고 한 건을 팀 현황 형식으로 */
  function recFromPack(o) {
    var secs = (o.ts || []).reduce(function (a, c) { return a + (c || 0); }, 0);
    var r = { brand: o.b, name: o.n, phone: o.p, pos: o.ps,
      done: o.d || 0, total: o.t || 0, by: o.by, at: o.at,
      code: String(o.c || '').toUpperCase(), ts: o.ts || [], secs: secs,
      quiz: o.q == null ? null : o.q };
    r.ok = codeFrom(r.name, r.pos, r.brand, r.done, r.total, r.at) === r.code;
    r.id = r.brand + '|' + r.name + '|' + r.phone + '|' + r.pos;
    return r;
  }
  /** 같은 사람(브랜드+이름+연락처+포지션)의 보고가 다시 오면 갱신한다 */
  function addReports(list) {
    S.team = S.team || [];
    var add = 0, upd = 0;
    list.forEach(function (r) {
      var at = -1;
      S.team.forEach(function (x, i) { if (x.id === r.id) at = i; });
      if (at >= 0) { S.team[at] = r; upd++; } else { S.team.push(r); add++; }
    });
    save();
    return { add: add, upd: upd };
  }

  /** 매니저가 링크를 눌렀을 때 뜨는 등록 확인 화면 (#/add/…) */
  function viewAdd(raw) {
    var o = null;
    try { o = JSON.parse(unb64u(raw)); } catch (e) { /* 잘린 링크 */ }
    if (!o || !o.n) {
      return '<div class="empty">Could not read this link · 읽을 수 없는 링크입니다.<br>'
        + '카톡에서 링크가 잘렸을 수 있습니다. 다시 받아 주세요.</div>';
    }
    var r = recFromPack(o), done = r.total && r.done >= r.total;
    var h = '<div class="card pad">'
      + '<div class="note">A completion report was sent to you. Check it and add it to the team status.<br>'
      + '직원이 보낸 <b>수료 보고</b>입니다. 확인 후 팀 현황에 등록하세요.</div></div>'
      + '<div class="card pad" style="margin-top:12px">'
      + '<div class="kv"><span>이름</span><b>' + esc(r.name) + (r.phone ? ' (' + esc(r.phone) + ')' : '') + '</b></div>'
      + '<div class="kv"><span>브랜드 · 포지션</span><b>' + esc(r.brand) + ' · ' + esc(r.pos || '-') + '</b></div>'
      + '<div class="kv"><span>진도</span><b>' + r.done + ' / ' + r.total
      + (done ? ' <span style="color:var(--good)">수료</span>' : ' <span>진행중</span>') + '</b></div>'
      + '<div class="kv"><span>학습 시간</span><b>' + mins(r.secs) + '</b></div>'
      + '<div class="kv"><span>메뉴 시험</span><b>' + (r.quiz == null ? '-' : r.quiz + '점') + '</b></div>'
      + '<div class="kv"><span>트레이너 · 서명일</span><b>' + esc(r.by || '-') + ' · ' + esc(r.at || '-') + '</b></div>'
      + '<div class="kv"><span>확인코드</span><b style="letter-spacing:.06em">' + esc(r.code) + ' '
      + (r.ok ? '<span style="color:var(--good)">정상</span>'
              : '<span style="color:var(--crit)">불일치</span>') + '</b></div></div>';
    if (!r.ok) {
      h += '<div class="card pad" style="margin-top:12px"><div class="note" style="color:var(--crit)">'
        + '확인코드가 맞지 않습니다. 내용이 고쳐졌을 수 있으니 본인에게 다시 받아 주세요.</div></div>';
    }
    h += '<button class="btn" style="margin-top:14px" data-addok="' + esc(raw) + '">'
      + ico(I.tick) + L('Add to team status', '팀 현황에 등록') + '</button>'
      + '<a class="btn sec2" style="margin-top:8px" href="#/admin">'
      + L('Cancel', '취소하고 팀 현황 보기') + '</a>';
    return h;
  }

  /** 카톡으로 받은 보고서를 한꺼번에 붙여넣어도 건별로 잘라 읽는다. */
  function parseReports(txt) {
    var out = [];
    String(txt).split(/#SLNC/).forEach(function (chunk) {
      if (!/이름\s*:/.test(chunk)) return;
      function f(label) {
        var m = new RegExp(label + '\\s*:\\s*(.+)').exec(chunk);
        return m ? m[1].trim() : '';
      }
      var prog = f('진도').split('/');
      var r = {
        brand: f('브랜드'), name: f('이름'), phone: f('연락처'), pos: f('포지션'),
        done: parseInt(prog[0], 10) || 0, total: parseInt(prog[1], 10) || 0,
        by: f('트레이너'), at: f('서명일'), code: f('확인코드').toUpperCase(),
        // 붙여넣기에는 분 단위 합계만 온다 (항목별 시간은 등록 링크로만 따라온다)
        secs: (parseInt(f('학습시간'), 10) || 0) * 60, ts: []
      };
      if (!r.name || !r.code) return;
      r.ok = codeFrom(r.name, r.pos, r.brand, r.done, r.total, r.at) === r.code;
      r.id = r.brand + '|' + r.name + '|' + r.phone + '|' + r.pos;
      out.push(r);
    });
    return out;
  }

  /* ── 검색 ─────────────────────────────────────────── */
  function buildIndex() {
    INDEX = [];
    DATA.forEach(function (deck) {
      if (deck.kind === 'menu') {
        deck.items.forEach(function (it, i) {
          var body = it.sections.map(function (s) { return s.lines.join(' '); }).join(' ');
          INDEX.push({ brand: deck.brand, kind: '메뉴 · ' + (it.chip || ''),
            title: it.en + (it.kr ? ' · ' + it.kr : ''), sub: body.slice(0, 120),
            text: (it.en + ' ' + it.kr + ' ' + it.chip + ' ' + body).toLowerCase(),
            href: '#/menu/' + deck.id + '/' + encodeURIComponent(it.chip || '') });
        });
        return;
      }
      // 간소화 과정에서 뺀 장은 검색에도 걸리지 않게 한다
      var keep = {}, role = {};
      chaptersOf(deck).forEach(function (c) {
        if (['03', '04'].indexOf(c.ch) < 0) return;
        c.pages.forEach(function (pg) { role[pg.n] = 1; });
      });
      courseOf(deck.brand).forEach(function (c) {
        if (c.role) return;
        deck.pages.forEach(function (pg) {
          if (!pg.divider && titleMain(pg.title).toUpperCase().indexOf(c.m) === 0) keep[pg.n] = 1;
        });
      });
      deck.pages.forEach(function (p) {
        if (p.divider || !(keep[p.n] || role[p.n])) return;
        var parts = [];
        (p.blocks || []).forEach(function (b) {
          parts.push(b.head, b.lines.join(' '));
          (b.rows || []).forEach(function (r) { parts.push(r.join(' ')); });
          (b.steps || []).forEach(function (s) { parts.push(s.t.join(' '), s.lines.join(' '), s.say.join(' ')); });
          (b.tl || []).forEach(function (s) { parts.push(s.t, s.name, s.color || '', s.act.join(' ')); });
        });
        (p.checklist || []).forEach(function (c) {
          parts.push(c.title);
          c.items.forEach(function (l) { parts.push(l.join(' ')); });
        });
        (p.tables || []).forEach(function (t) { t.forEach(function (r) { parts.push(r.join(' ')); }); });
        var body = parts.filter(Boolean).join(' ');
        INDEX.push({ brand: deck.brand, kind: 'SOP · p' + p.n, title: p.title,
          sub: body.slice(0, 130), text: (p.title + ' ' + p.badge + ' ' + body).toLowerCase(),
          href: '#/p/' + deck.id + '/' + p.n });
      });
    });
  }
  function hl(s, terms) {
    var out = esc(s);
    terms.forEach(function (t) {
      if (!t) return;
      out = out.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi'), '<mark>$1</mark>');
    });
    return out;
  }
  function viewSearch() {
    var h = '<div class="fg"><input class="fi" id="sq" placeholder="Search · 메뉴 · 포지션 · 규정 검색"'
      + ' value="' + esc(S.q) + '" autocomplete="off"></div>';
    var q = S.q.trim();
    if (q.length < 1) return h + '<div class="empty">찾을 내용을 입력하세요.</div>';
    var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    var hits = INDEX.filter(function (e) {
      return terms.every(function (t) { return e.text.indexOf(t) >= 0; });
    });
    hits.sort(function (a, b) { return (a.brand === S.brand ? -1 : 0) - (b.brand === S.brand ? -1 : 0); });
    if (!hits.length) return h + '<div class="empty">No matches · 일치하는 내용이 없습니다.</div>';
    return h + '<div class="res">' + hits.slice(0, 60).map(function (e) {
      return '<a href="' + e.href + '"><div class="k">' + esc((BRAND_META[e.brand] || {}).mark || e.brand) + ' · ' + esc(e.kind) + '</div>'
        + '<div class="t">' + hl(e.title, terms) + '</div>'
        + '<div class="s">' + hl(e.sub, terms) + '…</div></a>';
    }).join('') + '</div>';
  }

  /* ── 렌더 ─────────────────────────────────────────── */
  function render() {
    var r = route();
    // 매장을 고르기 전에는 첫 화면이 매장 선택이다 (본문·등록 링크로 바로 들어온 경우는 그대로 연다)
    if (!S.picked && ['p', 'menu', 'grill', 'test', 'check', 'cert', 'admin', 'add', 'search'].indexOf(r.t) < 0) r.t = 'store';
    document.body.classList.toggle('picking', r.t === 'store' && !S.picked);
    document.documentElement.dataset.brand = S.brand;
    // 한글 전용 브랜드 — CSS가 영문 줄(레일 영문 탭명 등)을 숨기고 한글 제목 글꼴로 바꾼다
    if (KO()) document.documentElement.dataset.lang = 'ko'; else delete document.documentElement.dataset.lang;
    if (S.theme) document.documentElement.dataset.theme = S.theme;
    else delete document.documentElement.dataset.theme;

    var tab = r.t, body = '', title = '', opts = {};
    if (tab === 'store') {
      body = viewStores(); title = S.picked ? '매장 변경' : '삼천리 SL&C'; opts.kicker = S.picked ? 'CHANGE STORE' : '매장 교육 SOP';
      opts.brands = false; if (S.picked) opts.back = 'sop';
    }
    else if (tab === 'sop') {
      body = viewSopList(); title = KO() ? '입문 매뉴얼' : 'ONBOARDING MANUAL'; opts.kicker = KO() ? BRAND_META[S.brand].store : '입문 매뉴얼 · 간소화';
    }
    else if (tab === 'p') {
      var d2 = deckById(r.a), p2 = d2 && pageOf(d2, parseInt(r.b, 10));
      body = viewPage(r.a, parseInt(r.b, 10));
      title = p2 ? titleMain(p2.title) : 'SOP';
      opts.back = 'sop';
      opts.kicker = KO() ? '입문 매뉴얼' : '입문 매뉴얼 · 간소화';
      opts.brands = false;   // 본문에서는 제목에 폭을 양보
    }
    else if (tab === 'menu') {
      var mc = r.b ? decodeURIComponent(r.b) : '';
      if (!mc || mc === '__all') { body = viewMenuAll(); title = KO() ? '메뉴' : 'MENU SOP'; opts.kicker = KO() ? '메뉴 학습 · 제공 방식' : '메뉴 학습'; }
      else {
        body = viewMenu(mc);
        title = mc;
        opts.kicker = CAT_KR[mc] || '메뉴';
        opts.back = 'menu';
      }
    }
    else if (tab === 'grill') {
      body = viewGrill(); title = 'GRILL VIDEO'; opts.kicker = '그릴 영상';
      if (!VIDEOS) {
        fetch('video/index.json').then(function (r) { return r.json(); })
          .then(function (j) { VIDEOS = j; render(); })
          .catch(function () { VIDEOS = []; render(); });
      }
    }
    else if (tab === 'test') {
      body = viewTest(); title = KO() ? '메뉴 시험' : 'MENU TEST'; opts.kicker = '메뉴 시험 · ' + QUIZ_PASS + '점 이상 이수';
      if (QZ && !QZ.end) opts.brands = false;   // 푸는 중에는 브랜드를 바꾸지 못하게
      if (!QUIZ) {
        fetch('quiz.json?v=' + (document.currentScript && document.currentScript.src.split('v=')[1] || '1'))
          .then(function (r) { return r.json(); })
          .then(function (j) { QUIZ = j; render(); })
          .catch(function () { QUIZ = {}; render(); });
      }
    }
    else if (tab === 'check') { body = viewCheck(); title = KO() ? '체크리스트' : 'CHECKLIST'; opts.kicker = KO() && S.brand !== 'SANGLIM' ? '근무 전 준비 사항' : (KO() ? '매장 오픈 · 마감 체크리스트' : '오픈 · 마감 체크리스트'); }
    else if (tab === 'cert') { body = viewCert(); title = KO() ? '내 교육 수료' : 'MY CERTIFICATE'; opts.kicker = KO() ? '이름 · 진도 · 서명' : '내 교육 수료'; }
    else if (tab === 'admin') {
      if (!S.adminOn) { S.adminOn = 1; save(); }
      body = viewAdmin(); title = 'TEAM STATUS'; opts.kicker = '팀 수료 현황 · 관리자';
    }
    else if (tab === 'add') {
      // 직원이 보낸 등록 링크 — 해시가 길어 route()가 자른 조각을 다시 붙인다
      if (!S.adminOn) { S.adminOn = 1; save(); }
      body = viewAdd(location.hash.replace(/^#\/?add\//, ''));
      tab = 'admin'; title = 'ADD REPORT'; opts.kicker = '수료 보고 등록';
    }
    else if (tab === 'search') {
      if (r.a) S.q = decodeURIComponent(r.a);   // #/search/갈비 처럼 바로 열 수 있게
      body = viewSearch(); title = 'SEARCH'; opts.kicker = '검색';
    }
    else { body = viewSopList(); tab = 'sop'; title = 'ONBOARDING MANUAL'; opts.kicker = '입문 매뉴얼'; }

    renderRail(tab === 'p' ? 'sop' : tab);
    renderHead(title, opts);
    $main.innerHTML = body;
    mountStudy();
    if (tab === 'cert') mountSig();
    if (tab === 'search') {
      var el = document.getElementById('sq');
      if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
    }
  }
  function keepScroll(fn) {
    var y = window.scrollY; fn(); render(); window.scrollTo(0, y);
  }

  /* ── 서명 패드 ────────────────────────────────────── */
  var sigCtx = null, sigDrawn = false;
  function mountSig() {
    var cv = document.getElementById('sig');
    if (!cv) { sigCtx = null; return; }
    var rect = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    cv.width = rect.width * dpr; cv.height = rect.height * dpr;
    sigCtx = cv.getContext('2d');
    sigCtx.scale(dpr, dpr);
    sigCtx.lineWidth = 2.2; sigCtx.lineCap = 'round'; sigCtx.lineJoin = 'round';
    sigCtx.strokeStyle = getComputedStyle(document.documentElement)
      .getPropertyValue('--ink').trim() || '#16202E';
    sigDrawn = false;
    var drawing = false;
    function pos(e) {
      var r = cv.getBoundingClientRect(), t = e.touches ? e.touches[0] : e;
      return [t.clientX - r.left, t.clientY - r.top];
    }
    function start(e) {
      e.preventDefault(); drawing = true; sigDrawn = true;
      var h = document.getElementById('sigHint'); if (h) h.hidden = true;
      var p = pos(e); sigCtx.beginPath(); sigCtx.moveTo(p[0], p[1]);
    }
    function move(e) { if (!drawing) return; e.preventDefault(); var p = pos(e); sigCtx.lineTo(p[0], p[1]); sigCtx.stroke(); }
    function end() { drawing = false; }
    cv.addEventListener('pointerdown', start);
    cv.addEventListener('pointermove', move);
    window.addEventListener('pointerup', end);
  }

  /* ── 이벤트 ───────────────────────────────────────── */
  document.addEventListener('click', function (e) {
    var t;
    if (t = e.target.closest('[data-openbrand]')) {
      openNm = t.getAttribute('aria-expanded') === 'true' ? '' : t.dataset.openbrand;
      keepScroll(function () {}); return;
    }
    // 주의: <html>에도 data-brand가 있다(CSS용). 클릭 판정은 반드시 data-setbrand로.
    if (t = e.target.closest('[data-setbrand]')) {
      S.brand = t.dataset.setbrand; S.picked = 1; openNm = null; save();
      var was = location.hash;
      go('sop');
      window.scrollTo(0, 0);
      if (location.hash === was) render();   // 이미 같은 화면이면 hashchange가 안 온다
      return;
    }
    if (e.target.closest('#themeTog')) {
      var cur = S.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
      S.theme = cur === 'dark' ? 'light' : 'dark'; save(); render(); return;
    }
    if (t = e.target.closest('[data-done]')) { keepScroll(function () { toggleDone(t.dataset.done); }); return; }
    if (t = e.target.closest('[data-daily]')) {
      var k = t.dataset.daily;
      keepScroll(function () {
        if (S.daily[k]) delete S.daily[k]; else S.daily[k] = 1;
        save();
      });
      return;
    }
    if (e.target.closest('[data-qstart]')) { startQuiz(S.brand); render(); window.scrollTo(0, 0); return; }
    if (t = e.target.closest('[data-qopt]')) {
      QZ.ans[QZ.i] = parseInt(t.dataset.qopt, 10);
      keepScroll(function () {});
      return;
    }
    if (e.target.closest('[data-qnext]')) {
      if (QZ.i < QZ.qs.length - 1) QZ.i++; else finishQuiz();
      render(); window.scrollTo(0, 0);
      return;
    }
    if (e.target.closest('[data-qprev]')) { if (QZ.i) QZ.i--; render(); window.scrollTo(0, 0); return; }
    if (e.target.closest('[data-qquit]')) {
      if (!confirm('시험을 그만두면 지금까지 푼 답이 사라집니다. 그만둘까요?')) return;
      QZ = null; render(); window.scrollTo(0, 0); return;
    }
    if (t = e.target.closest('[data-jump]')) {
      var el = document.getElementById(t.dataset.jump);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    if (t = e.target.closest('[data-cat]')) {
      var c = t.dataset.cat;
      go('menu/' + menuDeck(S.brand).id + (c ? '/' + encodeURIComponent(c) : '')); return;
    }
    if (t = e.target.closest('[data-item]')) { openSheet(parseInt(t.dataset.item, 10)); return; }
    if (e.target.closest('[data-close]')) { closeSheet(); return; }
    if (e.target.closest('[data-sigreset]')) {
      var cv = document.getElementById('sig');
      if (cv && sigCtx) { sigCtx.clearRect(0, 0, cv.width, cv.height); sigDrawn = false; }
      var hh = document.getElementById('sigHint'); if (hh) hh.hidden = false;
      return;
    }
    if (e.target.closest('[data-sigsave]')) {
      var cv2 = document.getElementById('sig');
      var by = (document.getElementById('tn') || {}).value || '';
      if (!sigDrawn) { alert('서명을 입력해 주세요.'); return; }
      if (!by.trim()) { alert('트레이너 이름을 입력해 주세요.'); return; }
      S.sign = { img: cv2.toDataURL('image/png'), by: by.trim(), at: today(), stale: false };
      save(); render(); return;
    }
    if (e.target.closest('[data-sigclear]')) { S.sign = null; save(); render(); return; }
    if (e.target.closest('[data-copy]')) {
      var txt = certText();
      if (navigator.clipboard) navigator.clipboard.writeText(txt).then(function () { alert('복사되었습니다.'); });
      else prompt('아래 내용을 복사하세요', txt);
      return;
    }
    if (e.target.closest('[data-share]')) {
      var txt2 = certMsg();
      if (navigator.share) navigator.share({ title: '교육 수료 보고', text: txt2 }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(txt2).then(function () { alert('복사되었습니다. 카톡에 붙여넣어 주세요.'); });
      else prompt('아래 내용을 복사하세요', txt2);
      return;
    }
    if (t = e.target.closest('[data-addok]')) {
      var o = null;
      try { o = JSON.parse(unb64u(t.dataset.addok)); } catch (e2) { }
      if (!o) { alert('링크를 읽을 수 없습니다.'); return; }
      var n = addReports([recFromPack(o)]);
      alert(o.n + '님 보고를 ' + (n.upd ? '갱신' : '등록') + '했습니다.');
      go('admin'); return;
    }
    if (e.target.closest('[data-import]')) {
      var ta = document.getElementById('paste');
      var got = parseReports(ta ? ta.value : '');
      if (!got.length) { alert('읽을 수 있는 수료 보고가 없습니다.'); return; }
      var n2 = addReports(got);
      render();
      alert('새로 ' + n2.add + '건, 갱신 ' + n2.upd + '건 반영했습니다.');
      return;
    }
    if (t = e.target.closest('[data-tdetail]')) {
      var rec = (S.team || [])[parseInt(t.dataset.tdetail, 10)];
      if (rec) showSheet(timeSheet(rec));
      return;
    }
    if (t = e.target.closest('[data-drop]')) {
      S.team.splice(parseInt(t.dataset.drop, 10), 1); save(); render(); return;
    }
    if (e.target.closest('[data-teamcopy]')) {
      var tsv = teamTsv();
      if (navigator.clipboard) navigator.clipboard.writeText(tsv).then(function () { alert('복사되었습니다.'); });
      else prompt('아래 내용을 복사하세요', tsv);
      return;
    }
    if (e.target.closest('[data-teamreset]')) {
      if (!confirm('모아둔 팀 현황을 모두 지웁니다. 계속할까요?')) return;
      S.team = []; save(); render(); return;
    }
    if (e.target.closest('[data-reset]')) {
      if (!confirm('학습 기록과 서명을 모두 지웁니다. 계속할까요?')) return;
      S.done = {}; S.study = {}; S.daily = {}; S.sign = null; S.quiz = {}; S.qseen = {}; QZ = null; save(); render(); return;
    }
  });

  document.addEventListener('input', function (e) {
    var t = e.target;
    if (t.dataset && t.dataset.me) {
      if (t.dataset.me === 'pos') {
        S.me.pos = t.value;
        var f = positionsOf(S.brand).filter(function (x) { return x.id === t.value; })[0];
        S.me.posLabel = f ? f.label + (f.kr ? ' · ' + f.kr : '') : '';
        save(); render(); return;
      }
      S.me[t.dataset.me] = t.value;
      if (!S.me.start) S.me.start = today();
      save(); return;
    }
    if (t.id === 'sq') {
      S.q = t.value;
      var y = window.scrollY; render(); window.scrollTo(0, y);
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeSheet();
  });
  window.addEventListener('hashchange', function () { closeSheet(); render(); window.scrollTo(0, 0); });

  // 좌우 스크롤 이미지가 화면에 다 들어오면(넓은 화면) '밀어서 보기' 안내를 숨긴다
  document.addEventListener('load', function (e) {
    var fig = e.target.closest && e.target.closest('.shot.pan');
    if (!fig) return;
    var box = fig.querySelector('.pan-in');
    fig.classList.toggle('nosc', box.scrollWidth <= box.clientWidth + 2);
  }, true);

  /* ── 원본 개정에 따른 페이지 번호 이동 (2026-09-23 매장정보반영본) ──
   * BARTENDER·BARBACK(두 브랜드), MENU KNOWLEDGE ①②(WASA) 장이 빠져 뒤 페이지 번호가 당겨졌다.
   * 기기에 저장된 진도·학습시간·체크·포지션을 새 번호로 한 번만 옮긴다 (0 = 없어진 장). */
  var DATA_VER = 2;
  function renum(deck, n) {
    n = +n;
    if (n < 19) return n;
    if (n <= 20) return 0;
    if (deck === 'wasa-manual') return n <= 48 ? n - 2 : (n <= 50 ? 0 : n - 4);
    return n - 2;
  }
  function migrate() {
    if ((S.dv || 1) >= DATA_VER) return;
    var rx = /^(ksc-manual|wasa-manual):(\d+)$/;
    function mapKey(k) {
      var m = rx.exec(k);
      if (!m) return k;
      var n = renum(m[1], m[2]);
      return n ? m[1] + ':' + n : null;
    }
    ['done', 'study'].forEach(function (f) {
      var o = {};
      Object.keys(S[f] || {}).forEach(function (k) { var nk = mapKey(k); if (nk) o[nk] = S[f][k]; });
      S[f] = o;
    });
    var dl = {};
    Object.keys(S.daily || {}).forEach(function (k) {
      var p = k.split('|'); if (p[1]) p[1] = mapKey(p[1]);
      if (p[1]) dl[p.join('|')] = S.daily[k];
    });
    S.daily = dl;
    if (S.me && S.me.pos) {
      var np = mapKey(S.me.pos);
      if (!np) { S.me.pos = ''; S.me.posLabel = ''; } else S.me.pos = np;
    }
    S.dv = DATA_VER;
    save();
  }

  /* ── 시작 ─────────────────────────────────────────── */
  fetch('data.json?v=' + (document.currentScript && document.currentScript.src.split('v=')[1] || '1'))
    .then(function (r) { return r.json(); })
    .then(function (d) {
      DATA = d;
      DATA.forEach(function (x) { if (BRANDS.indexOf(x.brand) < 0) BRANDS.push(x.brand); });
      if (BRANDS.indexOf(S.brand) < 0) S.brand = BRANDS[0];
      migrate();
      buildIndex();
      render();
      if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(function () {});
    })
    .catch(function (err) {
      $main.innerHTML = '<div class="empty">자료를 불러오지 못했습니다.<br><small>' + esc(err.message) + '</small></div>';
    });
})();
