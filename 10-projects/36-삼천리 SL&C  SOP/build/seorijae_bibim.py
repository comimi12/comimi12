# -*- coding: utf-8 -*-
"""서리재 청주점 비빔밥 코너 사진 라벨 — 2026-12-23 받은 실물 사진 4장. 라벨 글자 = 현장 네임택 그대로.

폰 폭(약 290px)에서도 읽히도록 1600px 사진에 큰 글씨로 얹는다. 좌표는 1600x901 기준.
  python build/seorijae_bibim.py   → src/img/seorijae-bibim-{all,a,b,c}.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), "src", "img")
RAW = os.path.join(HERE, "_seorijae_src")
DARK, BROWN = (45, 50, 58), (122, 74, 34)

# 파일: (자르기, 글자 크기, [(문구, 중심, 가리킬 점 | None, 색)])
SHOTS = {
    "all": ((0, 0, 1600, 870), 64, [
        ("A 앞줄", (690, 715), None, BROWN), ("B 뒷줄", (720, 540), None, BROWN),
        ("C 옆", (1330, 660), None, BROWN)]),
    "a": ((0, 165, 1600, 765), 70, [
        ("통들깨\n무나물", (155, 565), None, DARK), ("아삭 궁채\n볶음", (585, 565), None, DARK),
        ("된장 가지\n무침", (1012, 565), None, DARK), ("호박고지\n볶음", (1425, 565), None, DARK)]),
    "b": ((0, 210, 1600, 810), 66, [
        ("알배추\n겉절이", (172, 560), None, DARK), ("김 퓨레\n청포묵", (522, 580), None, DARK),
        ("김 퓨레\n소스", (890, 600), None, DARK), ("매실\n고추장", (1185, 610), None, DARK),
        ("김가루", (1478, 690), None, DARK), ("서리재\n참기름", (1445, 420), (1575, 505), DARK)]),
    "c": ((0, 0, 1330, 740), 64, [
        ("시래기\n된장 지짐", (410, 320), None, DARK), ("몽글\n순두부", (1000, 330), None, DARK)]),
}


def main():
    for key, (box, size, items) in SHOTS.items():
        im = Image.open(os.path.join(RAW, "bibim-%s.jpg" % key)).convert("RGB")
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", size)
        for s, (x, y), tip, c in items:
            if tip:
                d.line((x, y) + tip, fill="white", width=12)
                d.line((x, y) + tip, fill=c, width=6)
            l, t, r, b = d.multiline_textbbox((x, y), s, font=f, anchor="mm", align="center", spacing=6)
            d.rounded_rectangle((l - 22, t - 16, r + 22, b + 18), radius=26, fill=c, outline="white", width=5)
            d.multiline_text((x, y), s, font=f, fill="white", anchor="mm", align="center", spacing=6)
        im.crop(box).save(os.path.join(IMG, "seorijae-bibim-%s.jpg" % key), "JPEG", quality=87, optimize=True)


if __name__ == "__main__":
    main()
