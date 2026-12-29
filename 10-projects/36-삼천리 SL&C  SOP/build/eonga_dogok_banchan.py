# -*- coding: utf-8 -*-
"""어온가 도곡점 반찬 스테이션 배치도 — 가로로 긴 바에 반찬 2줄. 고객이 홀에서 바라보는 방향
(위 = 주방 벽, 오른쪽 = 서비스 테이블 · 세미룸 쪽, 왼쪽 = 21·22번 테이블 쪽). 플로어플랜을 시계 방향으로 90도 돌린 것.

스테이션 모양·쇼케이스 2칸(1,500 / 1,200)은 도곡점 도면, 반찬 구성·순서는 고양점 '반찬 스테이션 배치' 그림을 따른다.
  python build/eonga_dogok_banchan.py   → src/img/eonga-dogok-banchan-map.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "img", "eonga-dogok-banchan-map.jpg")
W, H, S = 1490, 690, 3
OLIVE, ORANGE, GREEN, GRAY = (163, 131, 10), (214, 126, 34), (58, 122, 56), (112, 118, 126)
WOOD, WELL, LINE, INK = (230, 219, 204), (220, 226, 231), (176, 152, 122), (74, 62, 52)
img = Image.new("RGB", (round(W * S), round(H * S)), (247, 245, 241))
d = ImageDraw.Draw(img)


def R(x0, y0, x1, y1, fill, r=0, outline=None, w=3):
    d.rounded_rectangle([v * S for v in (x0, y0, x1, y1)], radius=r * S, fill=fill, outline=outline, width=w * S)


def text(x, y, s, size, fill="white"):
    f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", size * S)
    d.multiline_text((x * S, y * S), s, font=f, fill=fill, anchor="mm", align="center", spacing=3 * S)


def dish(x, y, s, col, rad=60):
    d.ellipse([(x - rad - 3) * S, (y - rad - 3) * S, (x + rad + 3) * S, (y + rad + 3) * S], fill="white")
    d.ellipse([(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S], fill=col)
    n = max(len(v) for v in s.split("\n"))
    text(x, y, s, 22 if n > 4 else 27)


def label(x, s, col, half):
    R(x - half, 444, x + half, 494, col, 10)
    text(x, 468, s, 23 if half < 70 and len(s) > 4 else 29)


text(745, 38, "어온가 도곡점 반찬 스테이션", 40, (15, 47, 84))
R(0, 74, W, 110, (205, 209, 214))
text(745, 91, "주방 벽", 25, INK)
for g, c in ((3, LINE), (0, WOOD)):                   # ㄱ자 상판: 테두리 → 속
    R(1340 - g, 122 - g, 1466 + g, 650 + g, c, 40)
    R(24 - g, 122 - g, 1466 + g, 430 + g, c, 40)
for i, c in enumerate("서비스테이블"):
    text(1403, 212 + i * 54 + (24 if i > 2 else 0), c, 34, INK)

A, Z = 210, 342                                       # 윗줄 · 아랫줄
R(74, 136, 464, 416, WELL, 14, (150, 160, 170))       # 쇼케이스 2 (1,200) — 5종
R(684, 136, 1200, 416, WELL, 14, (150, 160, 170))     # 쇼케이스 1 (1,500) — 7종
for tag, col, tc, rad, cx, half, items in (
        ("스페셜", GREEN, GREEN, 60, 143, 58, ((143, A, "들깨소스\n도토리묵"), (143, Z, "낙지\n애호박초회"))),
        ("김치", OLIVE, GRAY, 60, 332, 121, ((269, A, "알타리\n백김치"), (395, A, "갓\n얼갈이"), (332, Z, "배추김치"))),
        ("비빔밥 소스", ORANGE, ORANGE, 50, 574, 100, ((520, A, "김자반"), (628, A, "어간장"), (574, Z, "비빔\n소스"))),
        ("나물", OLIVE, GRAY, 60, 816, 121, ((753, A, "된장\n시래기"), (879, A, "들깨\n고구마순"), (816, Z, "호박고지"))),
        ("쌈", OLIVE, GRAY, 60, 1005, 58, ((1005, A, "깻잎조림"), (1005, Z, "다시마"))),
        ("기본", OLIVE, GRAY, 60, 1131, 58, ((1131, A, "보리새우\n볶음"), (1131, Z, "어묵볶음"))),
        ("고객용 그릇", ORANGE, ORANGE, 58, 1270, 64, ((1270, A, "비빔밥\n그릇"), (1270, Z, "반찬\n그릇")))):
    for x, y, n in items:
        dish(x, y, n, col, rad)
    label(cx, tag, tc, half)

SUB = (112, 119, 130)
text(670, 568, "홀 — 고객이 서는 쪽", 36, SUB)
text(200, 640, "◀ 21 · 22번 테이블 쪽", 29, SUB)
text(1185, 640, "세미룸 · 입구 쪽 ▶", 29, SUB)

img.resize((2980, 1380), Image.LANCZOS).save(OUT, "JPEG", quality=90, optimize=True, dpi=(255, 255))
print("[OK]", OUT)
