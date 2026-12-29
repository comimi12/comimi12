# -*- coding: utf-8 -*-
"""어온가 도곡점 반찬 스테이션 배치도 — 플로어플랜과 같은 방향(왼쪽이 주방 벽, 위가 서비스 테이블).

스테이션 모양·쇼케이스 2칸(1,500 / 1,200)은 도곡점 도면, 반찬 구성·순서는 고양점 '반찬 스테이션 배치' 그림을 따른다.
  python build/eonga_dogok_banchan.py   → src/img/eonga-dogok-banchan-map.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "img", "eonga-dogok-banchan-map.jpg")
W, H, S = 900, 1490, 3
OLIVE, ORANGE, GREEN, GRAY = (163, 131, 10), (214, 126, 34), (58, 122, 56), (112, 118, 126)
WOOD, WELL, LINE, INK = (230, 219, 204), (220, 226, 231), (176, 152, 122), (74, 62, 52)
img = Image.new("RGB", (W * S, H * S), (247, 245, 241))
d = ImageDraw.Draw(img)


def R(x0, y0, x1, y1, fill, r=0, outline=None, w=3):
    d.rounded_rectangle([v * S for v in (x0, y0, x1, y1)], radius=r * S, fill=fill, outline=outline, width=w * S)


def text(x, y, s, size, fill="white"):
    f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", size * S)
    d.multiline_text((x * S, y * S), s, font=f, fill=fill, anchor="mm", align="center", spacing=3 * S)


def dish(x, y, s, col, rad=70, size=29):
    d.ellipse([(x - rad - 4) * S, (y - rad - 4) * S, (x + rad + 4) * S, (y + rad + 4) * S], fill="white")
    d.ellipse([(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S], fill=col)
    text(x, y, s, size)


def label(y, s, col=GRAY):
    R(566, y - 29, 746, y + 29, col, 10)
    text(656, y - 1, s, 30)


R(0, 0, 44, H, (205, 209, 214))                       # 주방 벽
for i, c in enumerate("주방벽"):
    text(22, 690 + i * 40 + (12 if i == 2 else 0), c, 28, INK)
for g, c in ((3, LINE), (0, WOOD)):                   # ㄱ자 상판: 테두리 → 속
    R(56 - g, 40 - g, 850 + g, 190 + g, c, 46)
    R(56 - g, 40 - g, 540 + g, 1450 + g, c, 46)
text(600, 115, "서비스 테이블", 34, INK)

dish(205, 285, "반찬\n그릇", ORANGE, 60, 27)
dish(390, 285, "비빔밥용\n그릇", ORANGE, 60, 25)
label(285, "고객용 그릇", ORANGE)

R(72, 370, 524, 866, WELL, 14, (150, 160, 170))       # 쇼케이스 1 (1,500)
dish(190, 455, "어묵볶음", OLIVE)
dish(406, 455, "보리새우\n볶음", OLIVE)
label(455, "기본")
dish(190, 618, "다시마", OLIVE)
dish(406, 618, "깻잎조림", OLIVE)
label(618, "쌈")
for x, s in ((150, "호박고지"), (298, "들깨\n고구마순"), (446, "된장\n시래기")):
    dish(x, 781, s, OLIVE, 68, 28)
label(781, "나물")

for x, s in ((150, "비빔\n소스"), (298, "어간장"), (446, "김자반")):
    dish(x, 948, s, ORANGE, 56, 27)
label(948, "비빔밥 소스", ORANGE)

R(72, 1030, 524, 1366, WELL, 14, (150, 160, 170))     # 쇼케이스 2 (1,200)
for x, s in ((150, "배추김치"), (298, "갓\n얼갈이"), (446, "알타리\n백김치")):
    dish(x, 1115, s, OLIVE, 68, 28)
label(1115, "김치")
dish(190, 1281, "들깨소스\n도토리묵", GREEN, 70, 27)
dish(406, 1281, "낙지\n애호박초회", GREEN, 70, 24)
label(1281, "스페셜", GREEN)

for i, c in enumerate("홀고객"):
    text(838, 640 + i * 46 + (30 if i else 0), c, 36, (120, 126, 136))
text(700, 1425, "▼ 21 · 22번 테이블 쪽", 26, (120, 126, 136))
text(700, 222, "▲ 세미룸 쪽", 26, (120, 126, 136))

img.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS).save(OUT, "JPEG", quality=90, optimize=True)
print("[OK]", OUT)
