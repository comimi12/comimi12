# -*- coding: utf-8 -*-
"""어온가 도곡점 반찬 스테이션 배치도 — A4 가로. 고객이 홀에서 바라보는 방향
(위 = 주방 벽, 오른쪽 = 서비스 테이블 · 세미룸 쪽, 왼쪽 = 21·22번 테이블 쪽). 플로어플랜을 시계 방향으로 90도 돌린 것.

스테이션 모양·쇼케이스 2칸(1,500 / 1,200)은 도곡점 도면, 반찬 구성·순서는 고양점 '반찬 스테이션 배치' 그림을 따른다.
  python build/eonga_dogok_banchan.py   → src/img/eonga-dogok-banchan-map.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "img", "eonga-dogok-banchan-map.jpg")
W, H, S = 1490, 1053.4, 3
OLIVE, ORANGE, GREEN, GRAY = (163, 131, 10), (214, 126, 34), (58, 122, 56), (112, 118, 126)
WOOD, WELL, LINE, INK = (230, 219, 204), (220, 226, 231), (176, 152, 122), (74, 62, 52)
img = Image.new("RGB", (round(W * S), round(H * S)), (247, 245, 241))
d = ImageDraw.Draw(img)


def R(x0, y0, x1, y1, fill, r=0, outline=None, w=3):
    d.rounded_rectangle([v * S for v in (x0, y0, x1, y1)], radius=r * S, fill=fill, outline=outline, width=w * S)


def text(x, y, s, size, fill="white"):
    f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", size * S)
    d.multiline_text((x * S, y * S), s, font=f, fill=fill, anchor="mm", align="center", spacing=3 * S)


def dish(x, y, s, col, rad=77):
    d.ellipse([(x - rad - 4) * S, (y - rad - 4) * S, (x + rad + 4) * S, (y + rad + 4) * S], fill="white")
    d.ellipse([(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S], fill=col)
    n = max(len(v) for v in s.split("\n"))
    text(x, y, s, 28 if n > 4 else 33)


def label(x, s, col=GRAY):
    R(x - 76, 724, x + 76, 780, col, 10)
    text(x, 751, s, 27 if len(s) > 4 else 32)


text(745, 45, "어온가 도곡점 반찬 스테이션", 44, (15, 47, 84))
R(0, 92, W, 134, (205, 209, 214))
text(745, 112, "주방 벽", 27, INK)
for g, c in ((3, LINE), (0, WOOD)):                   # ㄱ자 상판: 테두리 → 속
    R(1302 - g, 146 - g, 1452 + g, 960 + g, c, 46)
    R(36 - g, 146 - g, 1452 + g, 700 + g, c, 46)
for i, c in enumerate("서비스테이블"):
    text(1377, 330 + i * 62 + (30 if i > 2 else 0), c, 38, INK)

TWO, THREE = (308, 538), (258, 423, 588)
R(122, 164, 462, 682, WELL, 14, (150, 160, 170))      # 쇼케이스 2 (1,200)
R(624, 164, 1118, 682, WELL, 14, (150, 160, 170))     # 쇼케이스 1 (1,500)
for x, ys, names, tag, col, tc, rad in (
        (208, TWO, ("들깨소스\n도토리묵", "낙지\n애호박초회"), "스페셜", GREEN, GREEN, 77),
        (376, THREE, ("알타리\n백김치", "갓\n얼갈이", "배추김치"), "김치", OLIVE, GRAY, 77),
        (543, THREE, ("김자반", "어간장", "비빔\n소스"), "비빔밥 소스", ORANGE, ORANGE, 66),
        (710, THREE, ("된장\n시래기", "들깨\n고구마순", "호박고지"), "나물", OLIVE, GRAY, 77),
        (871, TWO, ("깻잎조림", "다시마"), "쌈", OLIVE, GRAY, 77),
        (1032, TWO, ("보리새우\n볶음", "어묵볶음"), "기본", OLIVE, GRAY, 77),
        (1206, TWO, ("비빔밥용\n그릇", "반찬\n그릇"), "고객용 그릇", ORANGE, ORANGE, 70)):
    for y, n in zip(ys, names):
        dish(x, y, n, col, rad)
    label(x, tag, tc)

SUB = (112, 119, 130)
text(660, 870, "홀 — 고객이 서는 쪽", 38, SUB)
text(205, 960, "◀ 21 · 22번 테이블 쪽", 30, SUB)
text(1150, 960, "세미룸 · 입구 쪽 ▶", 30, SUB)

img.resize((2480, round(2480 * H / W)), Image.LANCZOS).save(OUT, "JPEG", quality=90, optimize=True, dpi=(212, 212))
print("[OK]", OUT)
