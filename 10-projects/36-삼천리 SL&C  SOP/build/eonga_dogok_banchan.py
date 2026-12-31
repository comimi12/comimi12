# -*- coding: utf-8 -*-
"""어온가 도곡점 반찬 스테이션 배치도 — 고객이 홀에서 바라보는 방향
(위 = 주방 벽, 오른쪽 = 서비스 테이블 · 세미룸 쪽, 왼쪽 = 26·27번 테이블 쪽). 플로어플랜을 시계 방향으로 90도 돌린 것.

2026-12-31 매장 사진·사용자 지시: 반찬 12종 일렬(쇼케이스 2칸에 6종씩, 뒤에 집게통) → 오른쪽에 소스 3종 → 파티션 → 빈 그릇.
반찬 구성·순서는 고양점 '반찬 스테이션 배치' 그림을 따른다.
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


def dish(x, y, s, col, rx, ry, size):
    for g, c in ((3, "white"), (0, col)):
        d.ellipse([(x - rx - g) * S, (y - ry - g) * S, (x + rx + g) * S, (y + ry + g) * S], fill=c)
    text(x, y - 2, s, size)


def label(x0, x1, y, s, col, size=27):
    R(x0, y - 24, x1, y + 24, col, 10)
    text((x0 + x1) / 2, y - 1, s, size)


text(745, 38, "어온가 도곡점 반찬 스테이션", 40, (15, 47, 84))
R(0, 74, W, 110, (205, 209, 214))
text(745, 91, "주방 벽", 25, INK)
for g, c in ((3, LINE), (0, WOOD)):                   # ㄱ자 상판: 테두리 → 속
    R(1326 - g, 122 - g, 1466 + g, 674 + g, c, 40)
    R(24 - g, 122 - g, 1466 + g, 410 + g, c, 40)

# 반찬 12종 일렬 — 쇼케이스 2칸에 6종씩, 그릇 뒤에 집게통
P, DY = 88, 300
WELLS = (
    (44, ("들깨\n소스\n도토리\n묵", "낙지\n애호박\n초회", "알타리\n백김치", "갓\n얼갈이", "배추\n김치", "된장\n시래기"),
     (("스페셜", 2, GREEN), ("김치", 3, GRAY), ("나물", 1, GRAY))),
    (660, ("들깨\n고구마\n순", "호박\n고지", "깻잎\n조림", "다시마", "보리\n새우\n볶음", "어묵\n볶음"),
     (("나물", 2, GRAY), ("쌈", 2, GRAY), ("기본", 2, GRAY))))
for x0, names, tags in WELLS:
    R(x0, 142, x0 + 6 * P + 8, 392, WELL, 12, (150, 160, 170))
    i = 0
    for tag, n, col in tags:
        label(x0 + 4 + i * P + 5, x0 + 4 + (i + n) * P - 5, 446, tag, col)
        for j in range(i, i + n):
            x = x0 + 4 + P / 2 + j * P
            R(x - 17, 158, x + 17, 192, (38, 38, 40), 17)
            R(x - 3, 150, x + 3, 178, (196, 200, 205), 2)
            dish(x, DY, names[j], GREEN if col == GREEN else OLIVE, 40, 78, 24)
        i += n
R(588, 134, 652, 400, (112, 84, 66), 6)               # 쇼케이스 사이 나무 상자

# 소스 3종 → 파티션 → 빈 그릇
label(1212, 1452, 196, "비빔밥 소스 3종", ORANGE, 26)
for x, n in ((1246, "김자반"), (1331, "어간장"), (1416, "비빔\n소스")):
    dish(x, DY, n, ORANGE, 38, 38, 22)
R(1318, 426, 1474, 442, (60, 40, 34), 3)
text(1264, 434, "파티션", 27, (60, 40, 34))
dish(1396, 508, "비빔밥\n그릇", ORANGE, 50, 50, 25)
dish(1396, 616, "반찬\n그릇", ORANGE, 50, 50, 25)
text(1252, 562, "빈 그릇", 27, (176, 96, 16))

SUB = (112, 119, 130)
R(47, 494, 75, 522, (38, 38, 40), 14)
text(146, 507, "= 집게통", 24, SUB)
text(620, 574, "홀 — 고객이 서는 쪽", 36, SUB)
text(200, 648, "◀ 26 · 27번 테이블 쪽", 29, SUB)
text(1150, 648, "세미룸 · 입구 쪽 ▶", 29, SUB)

img.resize((2980, 1380), Image.LANCZOS).save(OUT, "JPEG", quality=90, optimize=True, dpi=(255, 255))
print("[OK]", OUT)
