# -*- coding: utf-8 -*-
"""어온가 도곡점 테이블 배치도 — 서리재·상림숯집 배치도와 같은 그림체로 직접 그린 개념도.

근거: 2026-12-28 받은 도면 캡처(KakaoTalk_20261228_183234157.png, 콜벨·무전기 배치안).
좌표 = 캡처의 (860, 80)을 원점으로 3배 확대한 값. 주방은 테이블이 없어 가로를 86%로 줄여 그린다(kx)
— 전체가 A4 가로 비율(3508×2480, 300dpi)이 되게 맞춘 값이라 바깥 벽이 종이 끝까지 온다. 건물 밖인 왼쪽 위에는 제목·범례를 둔다.

  python build/eonga_dogok_floor.py   → src/img/eonga-dogok-floorplan.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "img", "eonga-dogok-floorplan.jpg")
Y0, Y1, X1 = 180, 1840, 1364
A4 = (3508, 2480)
X0 = X1 - (Y1 - Y0) * A4[0] / A4[1]
S = 1.5                                 # 크게 그려서 줄인다
K = A4[1] * S / (Y1 - Y0)
BLUE, DARK, TEAL = (11, 99, 206), (70, 78, 90), (20, 122, 132)
GRAY, LINE, RED, GLASS = (143, 152, 163), (20, 20, 20), (200, 60, 40), (120, 170, 220)
HALL, ROOM, SERV, WOOD = (232, 241, 251), (251, 242, 226), (226, 226, 226), (214, 200, 182)

img = Image.new("RGB", (round(A4[0] * S), round(A4[1] * S)), "white")
d = ImageDraw.Draw(img)


def kx(x):
    return 30 + (x - 1350) * 0.8635


def p(x, y):
    return ((x - X0) * K, (y - Y0) * K)


def R(x0, y0, x1, y1, fill="white", w=2.5, outline=LINE, r=0):
    d.rounded_rectangle(p(x0, y0) + p(x1, y1), radius=r * K, fill=fill, outline=outline if w else None, width=round(w * K))


def L(x0, y0, x1, y1, w=9, fill=LINE):
    d.line(p(x0, y0) + p(x1, y1), fill=fill, width=round(w * K))


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", round(size * K))


def text(x, y, s, size, fill=(100, 108, 120)):
    d.text(p(x, y), s, font=font(size), fill=fill, anchor="mm")


def badge(x, y, n):
    s = str(n)
    h, w = 34, 34 if len(s) == 1 else 41
    R(x - w - 3, y - h - 3, x + w + 3, y + h + 3, "white", 0, r=h + 3)
    R(x - w, y - h, x + w, y + h, BLUE, 0, r=h)
    text(x, y - 1, s, 39, "white")


def tag(x, y, s, fill=DARK, size=25):
    w = d.textlength(s, font=font(size)) / K / 2 + 13
    R(x - w, y - 22, x + w, y + 22, fill, 0, r=9)
    text(x, y - 1, s, size, "white")


def chair(x, y):
    R(x - 20, y - 20, x + 20, y + 20, "white", 2.5, (70, 70, 70), r=8)


def seat(x, y):
    """벤치(붙박이) 좌석 방석"""
    R(x - 23, y - 20, x + 23, y + 20, GRAY, 0, r=5)


# ── 바탕 ──
R(343, 238, 1352, 1830, HALL, 0)
R(35, 738, 1352, 1750, HALL, 0)
R(200, 1700, 1352, 1830, HALL, 0)
R(kx(185), 735, 35, 1750, SERV, 0)
R(kx(1240), 1562, 60, 1750, HALL, 0)
R(-180, 290, 330, 735, (246, 246, 246), 2.5, GRAY)
text(75, 512, "화장실", 34)
R(35, 742, 343, 812, SERV, 0)
d.polygon([p(37, 1496), p(37, 1566), p(-4, 1566)], fill=HALL)

# ── 세미룸 1~3 (붙박이 벤치) ──
R(360, 262, 1066, 372, WOOD, 0)
R(360, 372, 1066, 575, ROOM, 0)
R(360, 490, 545, 575, WOOD, 0)
R(880, 490, 1066, 575, WOOD, 0)
for i, (x0, x1) in enumerate(((377, 543), (627, 795), (881, 1049)), 1):
    a, b = x0 + 43, x1 - 43
    for x in (a, b):
        seat(x, 342)
        (chair if i == 2 else seat)(x, 518)
    R(x0, 381, x1, 484, r=8)
    badge((x0 + x1) / 2, 432, i)
L(362, 578, 548, 578, 8)
L(876, 578, 1064, 578, 8)
text(710, 600, "세미룸", 32)

# ── 4 · 5 (긴 타원 테이블) ──
for x in (588, 671, 770, 852):
    chair(x, 734)
    chair(x, 884)
R(505, 758, 935, 860, "white", 2.5, r=50)
L(720, 758, 720, 860, 3)
badge(627, 809, 4)
badge(813, 809, 5)

# ── 6 · 7 · 8 / 9 · 10 · 11 (가운데 붙박이 벤치) ──
R(290, 1062, 322, 1355, WOOD, 0)
R(290, 1194, 902, 1355, WOOD, 0)
R(684, 1062, 793, 1200, WOOD, 0)
L(290, 1060, 290, 1355, 5)
L(290, 1355, 902, 1355, 5)
for x0, x1, xs, n in ((325, 491, (363, 453), 6), (577, 681, (629,), 7)):
    for x in xs:
        chair(x, 1058)
        seat(x, 1219)
    R(x0, 1081, x1, 1186, r=8)
    badge((x0 + x1) / 2, 1133, n)
for y in (1100, 1190):
    d.rounded_rectangle(p(740, y - 23) + p(782, y + 23), radius=5 * K, fill=GRAY)
    chair(928, y)
R(801, 1064, 904, 1230, r=8)
badge(852, 1147, 8)
for x0, x1, xs, n in ((291, 459, (333, 420), 9), (547, 649, (598,), 10), (737, 903, (775, 866), 11)):
    for x in xs:
        seat(x, 1324)
        chair(x, 1490)
    R(x0, 1364, x1, 1466, r=8)
    badge((x0 + x1) / 2, 1415, n)
R(910, 1234, 1030, 1354, GRAY)
text(600, 1570, "홀", 36)

# ── 27 · 26 (부스) — 번호는 2026-12-31 변경: 오른쪽 벽 위→아래 21~25, 부스 오른쪽 26 · 왼쪽 27 ──
for x in (482, 734, 986):
    L(x, 1655, x, 1826, 8)
for x0, n in ((490, 27), (742, 26)):
    R(x0, 1662, x0 + 62, 1816, GRAY, 0, r=5)
    R(x0 + 176, 1662, x0 + 238, 1816, GRAY, 0, r=5)
    R(x0 + 68, 1656, x0 + 170, 1822, r=8)
    badge(x0 + 119, 1739, n)

# ── 21~25 (오른쪽 벽 소파) ──
R(1268, 768, 1340, 1822, GRAY, 0)
for y in (943, 1120, 1296, 1471, 1646):
    L(1268, y, 1340, y, 3, "white")
for y0, y1, ys, n in ((768, 935, (808, 895), 21), (1022, 1187, (1062, 1147), 22), (1192, 1290, (1241,), 23),
                      (1403, 1569, (1443, 1529), 24), (1655, 1822, (1695, 1782), 25)):
    for y in ys:
        chair(1134, y)
    R(1160, y0, 1259, y1, r=8)
    badge(1209, (y0 + y1) / 2, n)

# ── 카운터 · 포스 · 반찬 스테이션 ──
R(1147, 420, 1328, 517, WOOD)
text(1237, 467, "카운터", 34, DARK)
tag(1212, 372, "포스 · 빌프린터 · 벨", size=23)
# 1번 테이블 칸막이 뒤 서비스 스테이션 (점장 요청 2027-01-01) — 포스가 놓인 자리
R(356, 592, 548, 664, WOOD)
text(452, 627, "서비스 스테이션", 23, DARK)
tag(454, 696, "포스 · 빌프린터")
tag(320, 1700, "포스 · 빌프린터")
R(215, 1742, 478, 1822, WOOD)
for g, c in ((2.5, LINE), (0, WOOD)):          # ㄱ자 한 덩어리로 보이게 테두리 → 속 순서로
    R(47 - g, 826 - g, 255 + g, 896 + g, c, 0, r=34)
    R(47 - g, 826 - g, 130 + g, 1486 + g, c, 0, r=34)
text(150, 859, "서비스 테이블", 27, DARK)
for y0, y1 in ((991, 1186), (1233, 1388)):      # 반찬 쇼케이스 2칸
    R(57, y0, 118, y1, (247, 249, 251), 2.5, r=6)
for i, c in enumerate("반찬스테이션"):
    text(174, 1010 + i * 54 + (24 if i > 1 else 0), c, 36, DARK)

# ── 벽 ──
L(330, 238, 1130, 238)
L(1000, 238, 1356, 238)
R(914, 190, 1021, 300, GRAY)
L(343, 234, 343, 816)
L(35, 812, 347, 812)
L(35, 742, 347, 742)
L(1352, 238, 1352, 570)
L(1352, 745, 1352, 1830)
L(1095, 750, 1352, 750, 7)
L(196, 1828, 1356, 1828)
L(200, 1750, 200, 1828)
L(60, 1750, 204, 1750)
L(kx(1240), 1750, 60, 1750, 6, GLASS)
L(35, 738, 35, 1500)
L(35, 1496, -4, 1562)
L(kx(185), 738, 39, 738)
L(kx(185), 734, kx(185), 1754)
L(kx(185), 1750, kx(1240), 1750)
L(kx(1240), 1562, kx(1240), 1750, 5)
L(kx(185), 1230, kx(985), 1230)
L(kx(1130), 1230, 35, 1230)
L(kx(505), 1230, kx(505), 1750)
L(kx(505), 1562, kx(985), 1562)
L(kx(1145), 1562, 0, 1562)
R(kx(1145), 1240, kx(1265), 1350, GRAY)

# ── 주방 ──
text(-498, 965, "주방", 44)
text(-836, 1490, "워크인", 32)
text(-450, 1630, "프렙존", 32)
tag(-687, 868, "빌프린터", TEAL)
tag(-226, 1060, "빌프린터", TEAL)
tag(-338, 1290, "벨 · 빌프린터", TEAL)
tag(-418, 1390, "빌프린터", TEAL)
tag(-450, 1702, "빌프린터", TEAL)

# ── 입구 (A4 바깥 여백이 없어 문 안쪽에 표시) ──
L(1352, 570, 1352, 745, 6, GLASS)
d.polygon([p(1286, 657), p(1326, 632), p(1326, 682)], fill=RED)
text(1240, 657, "입구", 36, RED)

# ── 제목 · 범례 ──
LX = kx(185) + 8
d.text(p(LX, 236), "어온가 도곡점", font=font(66), fill=(15, 47, 84), anchor="lm")
d.text(p(LX, 312), "테이블 배치도", font=font(42), fill=DARK, anchor="lm")
d.text(p(LX, 368), "테이블 18개 (1~11번 · 21~27번)", font=font(30), fill=(100, 108, 120), anchor="lm")
L(LX, 412, LX + 700, 412, 2.5, (200, 206, 214))


def legend(x, y, s):
    d.text(p(x + 58, y), s, font=font(28), fill=DARK, anchor="lm")


for x, y, s in ((LX, 462, "테이블 번호"), (LX, 530, "의자"), (LX, 598, "벤치 · 소파 좌석"), (LX, 666, "붙박이 가구 · 카운터"),
                (LX + 380, 462, "홀 포스 · 벨"), (LX + 380, 530, "주방 프린터 · 벨"), (LX + 380, 598, "세미룸"), (LX + 380, 666, "주방 구역")):
    legend(x, y, s)
R(LX, 440, LX + 44, 484, BLUE, 0, r=22)
text(LX + 22, 461, "1", 26, "white")
chair(LX + 22, 530)
seat(LX + 22, 598)
for y, c in ((462, DARK), (530, TEAL), (598, ROOM), (666, SERV)):
    R(LX + 380, y - 17, LX + 424, y + 17, c, 0 if y < 590 else 2, GRAY, r=7)
R(LX, 649, LX + 44, 683, WOOD, 2, GRAY, r=4)

img = img.resize(A4, Image.LANCZOS)
img.save(OUT, "JPEG", quality=88, optimize=True, dpi=(300, 300))
print("[OK]", OUT, img.size)
