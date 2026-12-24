# -*- coding: utf-8 -*-
"""서리재 직화 청주점 테이블 배치도 — 상림숯집 배치도와 같은 그림체로 직접 그린 가로형 개념도.

근거: 2026-12-23 받은 도면 사진(KakaoTalk_20261223_165030897.jpg)을 반시계 90도로 돌린 좌표.
룸 번호는 사용자 지시로 변경: 51→R1 · 52→R2 · 53→R2-1 · 61→R3 · 62→R4 · 63→R5.
오른쪽 주방 안쪽(냉장고·창고)과 SUB ENT 쪽은 테이블이 없어 생략했다.

  python build/seorijae_floor.py   → src/img/seorijae-floorplan.jpg
  python build/seorijae_floor.py --a4 <파일>   → A4 가로 300dpi 여백 없는 인쇄용만 저장
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "src", "img", "seorijae-floorplan.jpg")

X0, Y0, X1, Y1 = 195, 222, 1565, 1372   # 도면 좌표에서 그릴 범위
Z = 1.4                                 # 출력 배율
S = 2                                   # 2배로 그려서 줄인다
K = Z * S
A4 = "--a4" in sys.argv
if A4:                                  # 바깥 벽이 종이 끝에 닿게. 글자·배지·의자는 늘리지 않고 가로 간격만 넓힌다
    X0, Y0, X1, Y1 = 217.5, 243.5, 1542.5, 1315.5
    K = 2480 * S / (Y1 - Y0)
KX = 3508 * S / (X1 - X0) if A4 else K
BLUE, ORANGE, DARK = (11, 99, 206), (200, 134, 50), (70, 78, 90)
GRAY, LINE, RED = (143, 152, 163), (20, 20, 20), (200, 60, 40)
HALL, ROOM, SERV, WOOD = (232, 241, 251), (251, 242, 226), (226, 226, 226), (214, 200, 182)

img = Image.new("RGB", (round((X1 - X0) * KX), round((Y1 - Y0) * K)), "white")
d = ImageDraw.Draw(img)


def p(x, y):
    return ((x - X0) * KX, (y - Y0) * K)


def box(x, y, w, h):
    """(x, y) 중심에서 좌우 w·상하 h — 가로로 늘어나지 않는 네모."""
    cx, cy = p(x, y)
    return (cx - w * K, cy - h * K, cx + w * K, cy + h * K)


def R(x0, y0, x1, y1, fill="white", w=1.5, outline=LINE):
    d.rectangle(p(x0, y0) + p(x1, y1), fill=fill, outline=outline if w else None, width=round(w * K))


def L(x0, y0, x1, y1, w=5, fill=LINE):
    d.line(p(x0, y0) + p(x1, y1), fill=fill, width=round(w * K))


def dash(x0, y0, x1, y1, fill=GRAY, w=3, step=16):
    n = max(1, int((abs(x1 - x0) + abs(y1 - y0)) / step))
    for i in range(n):
        a, b = i / n, (i + 0.6) / n
        L(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b, w, fill)


def text(x, y, s, size, fill=(100, 108, 120)):
    d.text(p(x, y), s, font=ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", round(size * K)), fill=fill, anchor="mm")


def badge(x, y, s, fill=BLUE):
    h = 21
    w = 29 if len(s) > 3 else max(h, 10 + 8 * len(s))   # R2-1은 옆 의자를 가리지 않게 좁게
    d.rounded_rectangle(box(x, y, w + 2, h + 2), radius=(h + 2) * K, fill="white")
    d.rounded_rectangle(box(x, y, w, h), radius=h * K, fill=fill)
    text(x, y, s, 19 if len(s) > 3 else 22, "white")


def chair(x, y):
    d.rounded_rectangle(box(x, y, 11, 11), radius=4 * K, fill="white",
                        outline=(70, 70, 70), width=round(1.5 * K))


def arrow(x, y, dx, dy):
    d.polygon([p(x + dx * 14, y + dy * 14), p(x - dy * 12, y - dx * 12), p(x + dy * 12, y + dx * 12)], fill=RED)


# ── 구역 바탕 ──
R(220, 246, 1540, 1313, HALL, 0)
R(220, 246, 876, 884, ROOM, 0)
R(441, 246, 553, 884, "white", 0)          # 룸 복도
R(909, 246, 1540, 905, SERV, 0)            # 주방 · 주방 앞 통로
R(990, 785, 1412, 905, HALL, 0)            # 31~33 자리
text(497, 640, "룸", 20)
text(497, 666, "복도", 20)
text(1225, 440, "주방", 30)
text(520, 1050, "홀", 26)
text(1200, 965, "홀", 26)

# ── 벽 ──
L(220, 246, 1540, 246)
L(220, 244, 220, 1313)
L(1540, 246, 1540, 912)
L(1540, 973, 1540, 1313)
L(218, 1313, 376, 1313)
L(735, 1313, 1542, 1313)
L(376, 1313, 735, 1313, 3, (120, 170, 220))
wy = 1313 if A4 else 1318
L(912, wy, 1350, wy, 3, (120, 170, 220))
L(220, 667, 441, 667)
for a, b in ((246, 420), (488, 667), (737, 884)):
    L(441, a, 441, b)
for a, b in ((246, 315), (381, 566), (595, 742), (807, 884)):
    L(553, a, 553, b)
L(220, 884, 441, 884)
L(553, 884, 876, 884)
L(876, 246, 876, 884)
L(909, 246, 909, 905)
for y in (457, 669):                       # 룸 사이 칸막이
    dash(555, y, 876, y, RED, 4)
L(909, 681, 1375, 681)
L(1375, 575, 1375, 681)
L(909, 552, 1080, 552)
L(1080, 552, 1375, 552)
L(988, 785, 1414, 785)
L(990, 785, 990, 905)
L(1412, 785, 1412, 905)
dash(441, 884, 553, 884)
dash(912, 905, 988, 905)
dash(1414, 905, 1490, 905)
for b in ((220, 818, 268, 884), (855, 823, 912, 900), (1490, 825, 1540, 905)):
    R(*b, fill=GRAY)

# ── 룸: 왼쪽(세로 테이블) · 오른쪽(가로 테이블) ──
for top, bot, n in ((256, 392, "R2-1"), (523, 659, "R2"), (740, 876, "R1")):
    for i in range(3):
        for x in (307, 387):
            chair(x, top + 24 + i * 44)
    R(321, top, 373, bot)
    badge(347, (top + bot) / 2, n, ORANGE)
for top, n in ((324, "R5"), (537, "R4"), (751, "R3")):
    for x in (645, 693, 731, 774, 812):
        chair(x, top - 13)
        chair(x, top + 65)
    R(618, top, 833, top + 52)
    L(667, top, 667, top + 52, 1)
    L(753, top, 753, top + 52, 1)
    badge(710, top + 26, n, ORANGE)

# ── 21~25 · 31~33 (벽 쪽 벤치) ──
R(224, 898, 438, 916, GRAY, 0)
R(556, 898, 852, 916, GRAY, 0)
R(995, 793, 1407, 811, GRAY, 0)
for x0, x1, top, xs, n in (
        (232, 316, 924, (255, 293), "21"), (355, 438, 924, (377, 416), "22"),
        (558, 642, 924, (581, 619), "23"), (679, 762, 924, (701, 740), "24"), (797, 850, 924, (823,), "25"),
        (1010, 1092, 820, (1031, 1070), "31"), (1133, 1215, 820, (1154, 1194), "32"),
        (1262, 1392, 820, (1283, 1321, 1368), "33")):
    for x in xs:
        chair(x, top + 67)
    R(x0, top, x1, top + 54)
    badge((x0 + x1) / 2, top + 27, n)

# ── 11 · 12 (긴 테이블) ──
for x in (608, 651, 692, 737, 777, 818):
    chair(x, 1108)
    chair(x, 1200)
R(579, 1121, 850, 1187, WOOD)
L(715, 1121, 715, 1187, 1.5)
badge(647, 1154, "11")
badge(782, 1154, "12")

# ── 41 · 42 ──
for top, n in ((985, "42"), (1073, "41")):
    for y in (top + 22, top + 62):
        chair(1412, y)
        chair(1492, y)
    R(1426, top, 1478, top + 84)
    badge(1452, top + 42, n)

# ── 1~4 (창가 부스: 소파 + 테이블 + 소파) ──
for i in range(4):
    x = 915 + i * 130
    L(x, 1213, x, 1311, 5)
    R(x + 6, 1216, x + 32, 1304, GRAY, 0)
    R(x + 92, 1216, x + 118, 1304, GRAY, 0)
    R(x + 36, 1216, x + 88, 1304)
    badge(x + 62, 1260, str(i + 1))
L(1435, 1213, 1435, 1311, 5)

# ── 카운터 · 반찬 스테이션 · 999 ──
R(224, 1110, 355, 1155, WOOD)
text(289, 1133, "카운터", 20, DARK)
badge(289, 1220, "888", DARK)
R(1092, 1015, 1312, 1107, WOOD)
text(1202, 1061, "반찬 스테이션", 24, DARK)
badge(1160, 617, "999", DARK)

# ── 출입구 ──
ey = 1262 if A4 else 1332                # A4는 바깥 여백이 없어 입구 표시를 안쪽에 둔다
arrow(455, ey, 0, -1)
text(455, ey + 24, "입구", 20, RED)
arrow(1522, 942, 1, 0)
text(1462, 942, "FIRE ENT", 18, RED)

if A4:
    out = sys.argv[sys.argv.index("--a4") + 1]
    img.resize((3508, 2480), Image.LANCZOS).save(out, dpi=(300, 300))
    print("[OK]", out)
    sys.exit()

img = img.resize((round((X1 - X0) * Z), round((Y1 - Y0) * Z)), Image.LANCZOS)
img.save(OUT, "JPEG", quality=90, optimize=True)
print("[OK]", OUT, img.size)
