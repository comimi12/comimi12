# -*- coding: utf-8 -*-
"""서리재 청주점 비빔밥 코너 — 항공뷰 그림 1장 + 실물 사진 4장 라벨. 라벨 글자 = 현장 네임택 그대로.

근거: 2026-12-23 19:08 받은 변경 세팅 사진 4장(KakaoTalk_20261223_190840612*). 위에서 찍은 사진이 없어 전체는 그림으로 그린다.
위치: A 창가(1~4번) 쪽 · B 벽(31~33번) 쪽 · C 창가 쪽에서 볼 때 오른쪽 끝 · D 왼쪽 끝(벽 쪽을 보고 놓임).
  python build/seorijae_bibim.py   → src/img/seorijae-bibim-{top,a2,b2,c2,d2}.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), "src", "img")
RAW = os.path.join(HERE, "_seorijae_src")
DARK, BROWN = (45, 50, 58), (150, 84, 30)

# 이름: (자르기, 글자 크기, [(문구, 중심, 가리킬 점 | None)])
SHOTS = {
    "a": ((0, 150, 1600, 730), 70, [("통들깨\n무나물", (272, 520), None), ("아삭 궁채\n볶음", (826, 476), None),
                                    ("호박고지\n볶음", (1268, 450), None)]),
    "b": ((0, 135, 1600, 660), 60, [("알배추\n겉절이", (195, 440), None), ("된장 가지\n무침", (550, 462), None),
                                    ("김 퓨레\n소스", (862, 395), None), ("매실\n고추장", (1100, 530), None),
                                    ("김가루", (1310, 420), None), ("서리재\n참기름", (1480, 245), (1395, 310))]),
    "c": ((0, 740, 1200, 1500), 56, [("시래기\n된장 지짐", (300, 985), None), ("몽글\n순두부", (895, 1010), None)]),
    "d": ((0, 740, 1200, 1420), 56, [("김 퓨레\n청포묵", (430, 940), None)]),
}


def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", n)


def tag(d, s, xy, size, fill=DARK, tip=None):
    if tip:
        d.line(tuple(xy) + tuple(tip), fill="white", width=12)
        d.line(tuple(xy) + tuple(tip), fill=fill, width=6)
    f = font(size)
    l, t, r, b = d.multiline_textbbox(xy, s, font=f, anchor="mm", align="center", spacing=6)
    p = size * .28
    d.rounded_rectangle((l - p, t - p * .8, r + p, b + p), radius=size * .36, fill=fill, outline="white", width=5)
    d.multiline_text(xy, s, font=f, fill="white", anchor="mm", align="center", spacing=6)


def top_view():
    """위에서 내려다본 배치 — 아래 = 창가 쪽, 위 = 벽 쪽"""
    S = 2
    W, H = 1500, 1130
    im = Image.new("RGB", (W * S, H * S), (240, 236, 229))
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, r, fill, line=None, w=0):
        d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), r * S, fill=fill, outline=line, width=w * S)

    def disc(x, y, rx, ry, fill, line=(90, 70, 50)):
        d.ellipse(((x - rx + 5) * S, (y - ry + 8) * S, (x + rx + 5) * S, (y + ry + 8) * S), fill=(38, 28, 23))
        d.ellipse(((x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S), fill=fill, outline=line, width=2 * S)
        d.ellipse(((x - rx * .8) * S, (y - ry * .8) * S, (x + rx * .8) * S, (y + ry * .8) * S), outline=line, width=S)

    TAN, CREAM, CLAY = (176, 148, 122), (240, 228, 196), (150, 118, 92)
    box(20, 90, 1480, 1040, 18, (92, 74, 62), (60, 46, 38), 4)              # 상판
    for y0, y1 in ((130, 530), (610, 1000)):                               # 냉장 트레이 2칸
        box(290, y0, 1010, y1, 14, (62, 34, 26))
        box(308, y0 + 18, 992, y1 - 18, 8, (112, 92, 78))
    # B 뒷줄(벽 쪽) — 벽 쪽에서 본 순서의 좌우 반전
    row_b = [("서리재\n참기름", 372, 235, 42, 42, (40, 40, 42)), ("김가루", 480, 415, 72, 72, CREAM),
             ("매실\n고추장", 590, 235, 72, 72, CREAM), ("김 퓨레\n소스", 690, 415, 72, 72, CLAY),
             ("된장 가지\n무침", 790, 235, 88, 78, CREAM), ("알배추\n겉절이", 905, 415, 82, 88, TAN)]
    row_a = [("통들깨\n무나물", 425, 805, 105, 105, TAN), ("아삭 궁채\n볶음", 655, 805, 105, 105, CREAM),
             ("호박고지\n볶음", 878, 805, 98, 98, TAN)]
    for _, x, y, rx, ry, c in row_a + row_b:
        disc(x, y, rx, ry, c)
    box(48, 200, 262, 470, 10, (66, 36, 34))                               # D 인덕션
    box(60, 212, 250, 458, 6, (18, 18, 20))
    disc(155, 335, 88, 80, CREAM)
    box(1034, 650, 1242, 930, 10, (66, 36, 34))                            # C 인덕션
    box(1046, 662, 1230, 918, 6, (18, 18, 20))
    d.ellipse((1068 * S, 720 * S, 1208 * S, 860 * S), outline=(200, 200, 200), width=2 * S)
    box(1262, 670, 1462, 910, 70, (246, 245, 243), (190, 186, 182), 3)     # C 밥솥
    im = im.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for s, x, y, *_ in row_a + row_b:
        tag(d, s, (x, y), 40 if y < 600 else 46)
    tag(d, "김 퓨레\n청포묵", (155, 335), 42)
    tag(d, "시래기\n된장 지짐", (1138, 790), 40)
    tag(d, "몽글\n순두부", (1362, 790), 42)
    for s, xy in (("A", (650, 965)), ("B", (650, 130)), ("C", (1250, 610)), ("D", (155, 160))):
        tag(d, s, xy, 44, BROWN)
    d.text((750, 45), "▲ 벽 쪽 (31 ~ 33번 테이블)", font=font(42), fill=(90, 80, 70), anchor="mm")
    d.text((750, 1085), "▼ 창가 쪽 (1 ~ 4번 테이블)", font=font(42), fill=(90, 80, 70), anchor="mm")
    return im


def save(im, key):
    im.save(os.path.join(IMG, "seorijae-bibim-%s.jpg" % key), "JPEG", quality=88, optimize=True)


def main():
    save(top_view(), "top")
    for key, (box, size, items) in SHOTS.items():
        im = Image.open(os.path.join(RAW, "bibim2-%s.jpg" % key)).convert("RGB")
        d = ImageDraw.Draw(im)
        for s, xy, tip in items:
            tag(d, s, xy, size, tip=tip)
        save(im.crop(box), key + "2")


if __name__ == "__main__":
    main()
