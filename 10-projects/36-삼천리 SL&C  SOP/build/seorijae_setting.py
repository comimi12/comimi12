# -*- coding: utf-8 -*-
"""서리재 청주점 기본 세팅 사진 라벨 — 2026-12-23 받은 실물 사진 2장에 명칭을 얹는다.

사용자 기준: 긴 물통 = 냉수 · 짧은 물통 = 온수 · 컵 6개 · 앞접시 6개 · 가운데 화로.
  python build/seorijae_setting.py   → src/img/seorijae-set-table.jpg · seorijae-set-drawer.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), "src", "img")
RAW = os.path.join(HERE, "_seorijae_src")
BLUE, RED, DARK, ORANGE = (11, 99, 206), (200, 50, 40), (45, 50, 58), (190, 110, 20)


def label(im, items, size):
    """items = [(문구, 라벨 중심, 가리킬 점, 색)] — 흰 테두리 알약 라벨 + 지시선"""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", size)
    for s, (x, y), (tx, ty), c in items:
        d.line((x, y, tx, ty), fill="white", width=9)
        d.line((x, y, tx, ty), fill=c, width=4)
        d.ellipse((tx - 9, ty - 9, tx + 9, ty + 9), fill=c, outline="white", width=3)
    for s, (x, y), _, c in items:
        w, h = d.textlength(s, font=f) / 2 + size * .55, size * .85
        d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=h, fill=c, outline="white", width=4)
        d.text((x, y), s, font=f, fill="white", anchor="mm")
    return im


def main():
    t = Image.open(os.path.join(RAW, "table.jpg")).crop((0, 60, 1200, 1340))
    label(t, [("냉수 (긴 물통)", (215, 660), (265, 480), BLUE),
              ("온수 (짧은 물통)", (965, 660), (920, 480), RED),
              ("컵 6개", (430, 130), (425, 375), DARK),
              ("앞접시 6개", (735, 130), (715, 440), DARK),
              ("화로", (613, 1170), (613, 1040), ORANGE)], 40)
    t.save(os.path.join(IMG, "seorijae-set-table.jpg"), "JPEG", quality=88, optimize=True)
    # 서랍은 여는 사람 쪽에서 보이는 방향(180도)으로 돌린다
    d = Image.open(os.path.join(RAW, "drawer.jpg"))
    label(d, [("숟가락", (270, 420), (270, 420), DARK), ("젓가락", (270, 170), (270, 170), DARK),
              ("냅킨", (775, 400), (775, 400), DARK), ("물티슈", (775, 110), (775, 110), DARK)], 34)
    d.save(os.path.join(IMG, "seorijae-set-drawer.jpg"), "JPEG", quality=88, optimize=True)


if __name__ == "__main__":
    main()
