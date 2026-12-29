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
    ("주차 안내", "“지하주차장 이용하시면 됩니다.” (런치 2시간)"),
    ("화장실 위치", "“카운터 나가서 왼편으로 돌아서 직진하면 왼편에 위치합니다.”"),
    ("유모차 / 휠체어", "유모차는 매장 통유리창으로 매장 밖에 보관합니다. / 휠체어 고객은 통로 넓은 좌석으로 안내"),
    ("매장 이용", "1인 1식사 주문, 미취학 아동은 키즈메뉴 주문, 식사시간 2시간 이내 운영"),
    ("한상차림 기준", "2인 이상 주문 가능 (시그니처 中 2~3인 / 大 3~4인)"),
]
# 매장 정보와 어긋나는 본문 문구 (고양점 → 도곡점)
TEXT = [
    ("유모차는 대기 공간에 주차하시면 됩니다.", "유모차는 매장 통유리창으로 매장 밖에 보관합니다."),
    ("무료 주차 가능합니다.", "지하주차장 이용하시면 됩니다. 런치에는 2시간 이용 가능합니다."),
]
# 고양점 문제 → 도곡점 문제 (첫 보기가 정답)
QUIZ = {
    "유모차를 가지고 오신 고객께 드리는 안내는?": (
        "유모차를 가지고 오신 고객께 드리는 안내는?",
        ["매장 밖(통유리창 쪽)에 보관하도록 안내", "테이블 옆에 두시도록 안내", "화장실 앞에 두시도록 안내", "반입이 안 된다고 안내"]),
    "어온가 스타필드 고양점의 주차 안내는?": (
        "어온가 도곡점의 주차 안내는?",
        ["지하주차장 이용 (런치 2시간)", "지상 주차장 이용 (런치 1시간)", "매장 앞 노상 주차", "주차 불가"]),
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
            continue
        d["sub"] = STORE
        info = next(p for p in d["pages"] if p["title"] == "우리 매장 정보")
        info["blocks"] = [dict(head=k, lines=[v], kind="meta", x=0, w=6.7, y=i / 10.0) for i, (k, v) in enumerate(FACTS)]
        plan = next(im for im in info["images"] if im.get("plan"))
        plan.update(src="img/eonga-dogok-floorplan.jpg", h=4.78)   # build/eonga_dogok_floor.py
        s = json.dumps(d["pages"], ensure_ascii=False)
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
