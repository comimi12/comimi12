# -*- coding: utf-8 -*-
"""어온가 도곡점 2인·4인 한상차림 세팅 예시 — 실제 메뉴·기물 사진을 오려 구성표대로 놓은 합성 사진.

도곡점은 기본 3찬만 세팅한다(나머지는 반찬바 셀프). 실제 매장 촬영본을 받으면 이 그림 대신 쓴다.
  python build/eonga_dogok_table.py   → src/img/eonga-dogok-set-{2p,4p}.jpg
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "img")
Q = 4   # 윤곽선을 4배로 그려 부드럽게


def E(x0, y0, x1, y1):
    return ("e", (x0, y0, x1, y1))


def P(*pts):
    return ("p", pts)


# 이름: (사진, 윤곽들, 놓을 때 폭) — 좌표는 원본 픽셀
CUT = {
    "솥밥": ("eonga-m38.jpg", [P((202, 147), (210, 139), (557, 139), (565, 147), (586, 381), (582, 400), (583, 410), (574, 421),
                               (565, 427), (562, 468), (556, 473), (216, 473), (210, 468), (208, 427), (195, 421), (188, 412), (187, 381)),
                             E(234, 123, 538, 330)], 262),
    "계란찜": ("eonga-m36.jpg", [E(189, 184, 607, 475), E(189, 196, 607, 487), E(233, 144, 555, 350), E(230, 200, 556, 430)], 240),
    "된장찌개": ("eonga-m35.jpg", [E(189, 189, 595, 462), E(189, 198, 595, 471), E(238, 139, 552, 345), E(238, 190, 552, 417)], 240),
    "메인": ("eonga-m13.jpg", [E(295, 244, 615, 439), P((590, 288), (618, 291), (637, 296), (642, 307), (635, 318), (616, 330), (606, 345))], 440),
    "찬1": ("eonga-m13.jpg", [E(299, 99, 421, 176)], 186),
    "찬2": ("eonga-m13.jpg", [E(273, 431, 424, 540)], 190),
    "찬3": ("eonga-m13.jpg", [E(117, 457, 270, 568)], 190),
    "앞접시": ("eonga-set-2p.jpg", [E(709, 613, 903, 790)], 176),
    "조개 앞접시": ("eonga-ware-02.jpg", [P((84, 59), (134, 59), (139, 67), (162, 75), (173, 88), (174, 99), (168, 114), (152, 128), (134, 136),
                                       (112, 138), (90, 136), (72, 128), (57, 115), (52, 100), (55, 87), (64, 77), (79, 70))], 184),
}

TONE = {"앞접시": (1.04, 1.0, 0.93), "조개 앞접시": (1.42, 1.36, 1.28)}


def cut(name):
    f, shapes, w = CUT[name]
    im = Image.open(os.path.join(IMG, f)).convert("RGB")
    m = Image.new("L", (im.width * Q, im.height * Q))
    d = ImageDraw.Draw(m)
    for kind, v in shapes:
        if kind == "e":
            d.ellipse([a * Q for a in v], fill=255)
        else:
            d.polygon([(x * Q, y * Q) for x, y in v], fill=255)
    m = m.resize(im.size, Image.LANCZOS).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    if name in TONE:                                   # 다른 날 찍은 기물은 색을 맞춘다
        im = Image.fromarray(np.clip(np.asarray(im, float) * TONE[name], 0, 255).astype("uint8"))
    im.putalpha(m)
    im = im.crop(m.getbbox())
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def wood(w, h, seed=7):
    """메뉴 사진 테이블과 같은 색의 나뭇결"""
    r = np.random.default_rng(seed)
    g = np.zeros((h, w))
    for bx, by, a in ((260, 5, 9), (90, 1.2, 6), (400, 26, 9)):
        n = r.random((max(4, round(h / by)), max(4, round(w / bx)))) * 255
        n = Image.fromarray(n.astype("float32"), "F").resize((w, h), Image.BICUBIC)
        n = np.asarray(n, float)
        g += (n - n.mean()) / (n.std() + 1e-6) * a
    light = np.linspace(10, -12, w)[None, :] + np.linspace(6, -8, h)[:, None]
    base = np.array([139, 106, 83], float)
    return Image.fromarray(np.clip(base + (g * 0.75 + light)[..., None] * np.array([1, .9, .8]), 0, 255).astype("uint8"))


FONT = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 38)


def table(w, h, items, labels, out):
    bg = wood(w, h).convert("RGBA")
    for name, x, y in items:
        im = cut(name)
        x0, y0 = round(x - im.width / 2), round(y - im.height / 2)
        a = im.getchannel("A")
        for dx, dy, blur, k in ((26, 16, 13, .42), (6, 7, 4, .45)):       # 빛은 왼쪽 위
            s = Image.new("L", (w, h))
            s.paste(a, (x0 + dx, y0 + dy))
            s = s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * k))
            bg.paste(Image.new("RGBA", (w, h), (24, 14, 8, 255)), (0, 0), s)
        bg.paste(im, (x0, y0), im)
    d = ImageDraw.Draw(bg)
    for s, x, y, c in labels:
        tw = d.textlength(s, font=FONT) / 2 + 16
        d.rounded_rectangle((x - tw, y - 27, x + tw, y + 27), radius=14, fill=c)
        d.text((x, y - 2), s, font=FONT, fill="white", anchor="mm")
    bg.convert("RGB").save(os.path.join(IMG, out), "JPEG", quality=88, optimize=True)
    print("[OK]", out, bg.size)


D, B = (34, 30, 28), (11, 99, 206)

# 2인 (80×80) — 솥밥 상하 1개씩 · 된장찌개/계란찜 중앙 공유 · 앞접시·조개 앞접시 양측 · 기본 3찬
it, lb = [], []
for y, ly in ((150, 268), (905, 1022)):
    it += [("앞접시", 290, y), ("솥밥", 600, y), ("조개 앞접시", 905, y)]
    lb += [("앞접시", 290, y + 92, D), ("솥밥", 600, ly, D), ("조개 앞접시", 905, y + 92, D)]
it += [("된장찌개", 185, 490), ("메인", 610, 455), ("계란찜", 1020, 490)]
it += [("찬1", 390, 685), ("찬2", 600, 685), ("찬3", 810, 685)]
lb += [("된장찌개", 185, 606, D), ("메인", 610, 565, D), ("계란찜", 1020, 606, D), ("기본 3찬", 600, 757, B)]
table(1200, 1070, it, lb, "eonga-dogok-set-2p.jpg")

# 4인 (130×80) — 솥밥 4 · 계란찜 1 중앙 · 된장찌개 2 좌우 · 앞접시·조개 앞접시 각 좌석 · 기본 3찬
it, lb = [], []
for y, ly in ((150, 268), (905, 1022)):
    for x in (430, 1280):
        it += [("앞접시", x - 265, y), ("솥밥", x, y), ("조개 앞접시", x + 260, y)]
        lb += [("앞접시", x - 265, y + 92, D), ("솥밥", x, ly, D), ("조개 앞접시", x + 260, y + 92, D)]
it += [("된장찌개", 230, 520), ("메인", 730, 455), ("계란찜", 1115, 470), ("된장찌개", 1480, 520)]
it += [("찬1", 645, 685), ("찬2", 855, 685), ("찬3", 1065, 685)]
lb += [("된장찌개", 230, 636, D), ("메인", 730, 565, D), ("계란찜", 1115, 583, D), ("된장찌개", 1480, 636, D), ("기본 3찬", 855, 757, B)]
table(1710, 1070, it, lb, "eonga-dogok-set-4p.jpg")
