# -*- coding: utf-8 -*-
"""서리재 청주점 비빔밥 코너 — 위에서 내려다본 배치 그림 3장(전체 · A면 · B면).

근거: 2026-12-24 받은 '반찬바.pptx'(서리재 반찬바 세팅 매뉴얼) + 사용자 지시
      — 김가루 포함(PPT에는 없지만 제공, 김 퓨레·고추장과 한 줄) · 참기름은 트레이 밖 상판에 따로 · B면 호박고지 제외(반찬 3개) · 인덕션 없음 · 전부 비빔밥바에 차갑게 · 밥솥에는 몽글 순두부만.
음식은 그 PPT 사진에서 오려 접시 그림에 담는다. 이름은 현장 네임택, 토핑은 사진에 올라간 고명 기준(사용자 확인 완료).
A면 = 창가(1~4번) 쪽, B면 = 벽(31~33번) 쪽. 번호는 각 면 앞에 서서 왼쪽 → 오른쪽.
  python build/seorijae_bibim.py   → src/img/seorijae-bibim-{top,side-a,side-b}.jpg
  python build/seorijae_bibim.py --a4 <파일>   → 전체 그림만 A4 가로 300dpi 여백 없이 저장
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), "src", "img")
RAW = os.path.join(HERE, "_seorijae_src")
S = 2                                     # 2배로 그려서 줄인다
BG, TOP, WELL, RIM = (247, 244, 239), (104, 88, 77), (74, 61, 54), (52, 33, 28)
WHITE, SAND = (246, 243, 235), (196, 174, 150)
INK, SUB, ORANGE, BLUE = (40, 44, 52), (166, 84, 20), (200, 120, 40), (11, 99, 206)

# 오려낼 음식: (사진, 원점x, 원점y, 배율, 윤곽) — 윤곽은 확대본 좌표
CUT = {
    "mu": ("a", 80, 570, 2.839, [(175, 235), (230, 150), (330, 90), (460, 35), (560, 50), (650, 75), (745, 110),
                                 (750, 190), (680, 230), (660, 295), (560, 308), (330, 304), (240, 285)]),
    "muk": ("a", 430, 575, 3.2, [(128, 340), (130, 260), (140, 190), (240, 130), (360, 68), (490, 82), (650, 112),
                                 (740, 190), (790, 270), (750, 325), (690, 358), (400, 355)]),
    "gung": ("a", 745, 580, 3.143, [(195, 230), (240, 140), (315, 80), (325, 35), (380, 25), (490, 50), (590, 100),
                                    (640, 180), (695, 315), (620, 360), (330, 358), (260, 335), (200, 290)]),
    "ho": ("a", 1060, 595, 2.885, [(140, 205), (150, 130), (175, 62), (270, 64), (390, 52), (490, 38), (530, 80),
                                   (540, 135), (600, 185), (625, 250), (615, 318), (250, 318), (150, 240)]),
    "bae": ("b", 400, 470, 2.97, [(140, 230), (230, 190), (330, 165), (460, 160), (530, 205), (575, 245), (615, 340),
                                  (610, 395), (560, 440), (430, 455), (300, 455), (205, 420), (180, 350), (145, 290)]),
    "gaji": ("b", 655, 480, 2.97, [(115, 180), (135, 105), (210, 80), (330, 75), (450, 95), (470, 180), (530, 240),
                                   (590, 290), (635, 350), (620, 420), (550, 450), (360, 458), (220, 435), (150, 380), (115, 290)]),
    "si": ("b", 875, 485, 2.882, [(165, 220), (230, 170), (320, 140), (340, 100), (430, 100), (520, 170), (640, 185),
                                  (650, 240), (710, 330), (680, 400), (550, 430), (410, 450), (260, 400), (170, 310)]),
}
# key: (이름, 토핑, 접시 색, 소스·국물 색)
MENU = {
    "mu": ("통들깨\n무나물", "토핑 통들깨 · 쪽파", WHITE, (232, 200, 120)),
    "muk": ("김 퓨레\n청포묵", "토핑 숙주 · 당근", WHITE, None),
    "gung": ("아삭 궁채\n볶음", "", SAND, None),
    "ho": ("호박고지\n볶음", "", SAND, None),
    "bae": ("알배추\n겉절이", "", SAND, None),
    "gaji": ("된장 가지\n무침", "토핑 쪽파\n된장 소스", WHITE, None),
    "si": ("시래기\n된장 지짐", "", WHITE, (176, 150, 62)),
    "kim": ("김 퓨레\n소스", "", (112, 94, 78), (30, 27, 20)),
    "go": ("매실\n고추장", "", WHITE, (196, 48, 18)),
    "flake": ("김가루", "", WHITE, None),
    "oil": ("서리재\n참기름", "병째 배치", None, None),
}
SIDE_A = ["mu", "muk", "gung", "ho"]
SIDE_B = ["bae", "gaji", "si", "kim", "flake", "go", "oil"]


def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", round(n * S))


def food(key, w):
    """사진 속 음식 더미를 위에서 본 둥근 더미로 편 그림(지름 w).

    윤곽 안쪽을 방향별로 늘려 원에 맞춘다 — 음식의 결과 고명은 사진 그대로 남는다.
    """
    side, ox, oy, k, poly = CUT[key]
    raw = Image.open(os.path.join(RAW, "bar-%s.jpg" % side)).convert("RGB")
    pts = np.array([(ox + x / k, oy - 460 + y / k) for x, y in poly])
    lo, hi = pts.min(0), pts.max(0)
    Z = 4                                                    # 원본이 작아 먼저 키운 뒤 편다
    big = raw.resize(tuple(int(v * Z) for v in np.ceil(hi) - np.floor(lo)), Image.LANCZOS,
                     box=tuple(np.floor(lo)) + tuple(np.ceil(hi)))
    src = np.asarray(big.filter(ImageFilter.UnsharpMask(5, 60, 2)), float)
    q = (pts - (lo + hi) / 2) / ((hi - lo) / 2)              # -1 ~ 1 로 정규화한 윤곽
    n = round(w * S)
    yy, xx = np.mgrid[0:n, 0:n]
    u, v = (xx + .5) / n * 2 - 1, (yy + .5) / n * 2 - 1
    ang, rho = np.arctan2(v, u), np.hypot(u, v)
    t = np.linspace(-np.pi, np.pi, 721)
    reach = np.full(t.shape, 9.0)                            # 중심에서 각 방향 윤곽까지 거리
    for a, b in zip(q, np.roll(q, -1, 0)):
        e = b - a
        den = np.cos(t) * e[1] - np.sin(t) * e[0]
        with np.errstate(all="ignore"):
            d, m = (a[0] * e[1] - a[1] * e[0]) / den, (a[0] * np.sin(t) - a[1] * np.cos(t)) / den
        ok = (d > 0) & (m >= -1e-9) & (m <= 1 + 1e-9)
        reach = np.where(ok, np.minimum(reach, d), reach)
    reach = np.convolve(np.pad(reach[:-1], 24, "wrap"), np.ones(49) / 49, "valid")
    reach = np.append(reach, reach[0]) * .93
    ph = sum(map(ord, key))
    edge = .93 + .025 * np.sin(5 * ang + ph) + .02 * np.sin(9 * ang + 2 * ph) + .012 * np.sin(23 * ang + ph)
    f = rho / edge * np.interp(ang, t, reach)
    H, W = src.shape[:2]
    sx = np.clip((np.cos(ang) * f + 1) / 2 * (W - 1), 0, W - 1).astype(int)
    sy = np.clip((np.sin(ang) * f + 1) / 2 * (H - 1), 0, H - 1).astype(int)
    shade = 1.05 - .30 * np.clip(rho / edge, 0, 1) ** 4      # 가장자리를 살짝 어둡게 → 봉긋하게
    im = Image.fromarray(np.clip(src[sy, sx] * shade[..., None], 0, 255).astype("uint8"))
    m = Image.fromarray(np.where(rho <= edge, 255, 0).astype("uint8"))
    return im.filter(ImageFilter.GaussianBlur(.6)), m.filter(ImageFilter.GaussianBlur(1.2 * S))


class Board:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * S, h * S), BG)
        self.d = ImageDraw.Draw(self.im)

    def shadow(self, shape, xy, r=0, dy=8, blur=9, a=120):
        g = blur * 3                                         # 그림자 주변만 계산한다
        w, h = xy[2] - xy[0], xy[3] - xy[1]
        m = Image.new("L", (round((w + 2 * g) * S), round((h + 2 * g) * S)), 0)
        d, b = ImageDraw.Draw(m), (g * S, g * S, (g + w) * S, (g + h) * S)
        d.ellipse(b, fill=a) if shape == "o" else d.rounded_rectangle(b, r * S, fill=a)
        m = m.filter(ImageFilter.GaussianBlur(blur * S))
        self.im.paste(Image.new("RGB", m.size, (15, 10, 8)), (round((xy[0] - g + 3) * S), round((xy[1] - g + dy) * S)), m)

    def rect(self, x0, y0, x1, y1, r, fill, line=None, w=0):
        self.d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), r * S, fill=fill, outline=line, width=w * S)

    def disc(self, x, y, r, fill, line=None, w=0, q=1):
        """q = 세로/가로 비율 (1이면 원, 작으면 가로로 긴 타원)"""
        self.d.ellipse(((x - r) * S, (y - r * q) * S, (x + r) * S, (y + r * q) * S), fill=fill, outline=line, width=w * S)

    def text(self, x, y, s, size, fill=INK, anchor="mm"):
        self.d.multiline_text((x * S, y * S), s, font=font(size), fill=fill, anchor=anchor, align="center", spacing=4 * S)

    def tray(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, 18, RIM)
        self.rect(x0 + 14, y0 + 14, x1 - 14, y1 - 14, 10, WELL)

    def dish(self, key, x, y, r, oval=1):
        _, _, plate, sauce = MENU[key]
        self.shadow("o", (x - r, y - r * oval, x + r, y + r * oval))
        if key == "oil":                                     # 위에서 본 병
            self.disc(x, y, r, (150, 92, 24), (96, 56, 12), 3)
            self.disc(x, y, r * .72, (188, 124, 40))
            self.disc(x, y, r * .42, (34, 34, 36), (90, 90, 92), 2)
            return
        dark = tuple(int(c * .86) for c in plate)
        self.disc(x, y, r, plate, dark, 2, oval)
        self.disc(x, y, r * .84, tuple(int(c * .96) for c in plate), dark, 1, oval)
        if sauce:
            self.disc(x, y, r * (.76 if key in ("kim", "go") else .74), sauce, q=oval)
        if key == "flake":                                   # 김가루 — 잘게 부순 김 조각
            g = np.random.default_rng(7)
            self.disc(x, y, r * .7, (24, 30, 22))
            for a, q, t, w in zip(g.uniform(0, 6.28, 900), g.uniform(0, 1, 900) ** .5 * r * .72,
                                  g.uniform(0, 3.14, 900), g.uniform(2, 6, 900)):
                cx, cy, v = x + q * np.cos(a), y + q * np.sin(a), g.uniform(.6, 2.1)
                dx, dy = np.cos(t) * w, np.sin(t) * w
                self.d.line(((cx - dx) * S, (cy - dy) * S, (cx + dx) * S, (cy + dy) * S),
                            fill=(int(26 * v), int(36 * v), int(24 * v)), width=round(1.6 * S))
            return
        if key in ("kim", "go"):                             # 소스 윤기
            hi = tuple(min(255, c + 45) for c in sauce)
            q = r * .56
            self.d.arc(((x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S), 195, 265, fill=hi, width=5 * S)
            return
        im, m = food(key, r * 1.5)
        if oval != 1:
            wh = (im.width, round(im.height * oval))
            im, m = im.resize(wh, Image.LANCZOS), m.resize(wh, Image.LANCZOS)
        q = r * .72
        self.shadow("o", (x - q, y - q * oval, x + q, y + q * oval), dy=5, blur=5, a=110)
        self.im.paste(im, (round(x * S - im.width / 2), round(y * S - im.height / 2)), m)

    def oval_dish(self, key, x, y, r, q=.68, deg=45):
        """타원 접시를 비스듬히 — 따로 그린 접시를 deg 만큼 돌려 얹는다."""
        n = round(r * 1.1)
        t = Board(2 * n, 2 * n)
        t.dish(key, n, n, r, q)
        m = Image.new("L", t.im.size, 0)
        ImageDraw.Draw(m).ellipse(((n - r) * S, (n - r * q) * S, (n + r) * S, (n + r * q) * S), fill=255)
        im, m = (v.rotate(deg, Image.BICUBIC) for v in (t.im, m))
        m = m.filter(ImageFilter.GaussianBlur(1))
        at = (round((x - n) * S), round((y - n) * S))
        g = 27 * S                                           # 그림자
        sh = Image.new("L", (m.width + 2 * g, m.height + 2 * g), 0)
        sh.paste(m.point(lambda v: v * 120 // 255), (g, g))
        sh = sh.filter(ImageFilter.GaussianBlur(9 * S))
        self.im.paste(Image.new("RGB", sh.size, (15, 10, 8)), (at[0] - g + 3 * S, at[1] - g + 8 * S), sh)
        self.im.paste(im, at, m)

    def num(self, x, y, n, r=25):
        self.disc(x, y, r + 4, "white")
        self.disc(x, y, r, ORANGE)
        self.text(x, y - 1, str(n), r * 1.3, "white")

    def label(self, x, y, key, size, w):
        """접시 아래 이름표 — y = 위쪽 끝. 토핑이 있으면 아랫줄에 적는다."""
        name, top = MENU[key][:2]
        h = (name.count("\n") + 1) * size * 1.36
        th = (top.count("\n") + 1) * size * 1.12 if top else 0
        self.rect(x - w / 2, y, x + w / 2, y + h + th + 16, 14, "white")
        nw = self.d.multiline_textbbox((0, 0), name, font=font(size))[2] / S
        self.text(x, y + 6 + h / 2, name, size * min(1, (w - 20) / nw))
        if top:
            fs = size * .74
            tw = self.d.multiline_textbbox((0, 0), top, font=font(fs))[2] / S
            fs *= min(1, (w - 24) / tw)
            self.text(x, y + 6 + h + th / 2, top, fs, SUB if top.startswith("토핑") else (90, 98, 110))

    def pill(self, x, y, s, size, fill):
        b = self.d.textbbox((x * S, y * S), s, font=font(size), anchor="mm")
        p = size * .55 * S
        self.d.rounded_rectangle((b[0] - p, y * S - size * .85 * S, b[2] + p, y * S + size * .85 * S), size * .85 * S, fill=fill)
        self.text(x, y, s, size, "white")

    def out(self, name):
        self.im.resize((self.w, self.h), Image.LANCZOS).save(
            os.path.join(IMG, "seorijae-bibim-%s.jpg" % name), "JPEG", quality=90, optimize=True)


def row_a(b, x0, x1, y, r, size):
    c = (x1 - x0) / 4
    for i, k in enumerate(SIDE_A):
        x = x0 + c * (i + .5)
        b.dish(k, x, y, r)
        b.num(x - r * .8, y - r * .8, i + 1)
        b.label(x, y + r + 16, k, size, c - 26)


def b_half(pill=False):
    """B면을 벽 쪽에 선 사람 시야로 — 냉장 트레이(반찬 3 · 소스와 김가루 3) + 오른쪽 끝 상판에 참기름."""
    T = 110 if pill else 60                                  # 트레이 위 상판 폭
    b = Board(1820, T + (584 if pill else 570))
    b.rect(0, 0, b.w, b.h, 0, TOP)
    b.tray(10, T, 1590, T + 560)
    x0, W, e, size = 26, 1548, 121, 52
    y = T + 17 + e
    for i, k in enumerate(SIDE_B[:3]):
        x = x0 + W * .19 * (i + .5)
        b.oval_dish(k, x, y, e / .855)                       # 타원 접시를 45도로
        b.num(x - e * .7, y - e * .7, i + 1)
        b.label(x, y + e + 8, k, size, W * .19 - 20)
    for i, k in enumerate(SIDE_B[3:6]):                      # 김 퓨레 · 김가루 · 고추장 한 줄
        x, r = x0 + W * (.57 + .1433 * (i + .5)), 94
        b.dish(k, x, y, r)
        b.num(x - r * .85, y - r * .8, i + 4)
        b.label(x, y + e + 8, k, size, W * .1433 - 16)
    b.dish("oil", 1705, y, 72)                               # 참기름은 트레이 밖, 고추장 옆 상판에 따로
    b.num(1705 - 62, y - 62, 7)
    b.label(1705, y + e + 8, "oil", size, 204)
    if pill:
        b.pill(800, 55, "B면  차갑게", 46, BLUE)
    return b


def caption(b, y, name, where):
    b.pill(680, y, name + "  차갑게", 50, BLUE)
    b.text(890, y, "▼ " + where, 50, (96, 84, 74), "lm")


def top_view():
    """전체 — 아래 A면은 창가에서, 위 B면은 벽 쪽에서 바로 읽히도록 마주 보게 그린다."""
    b = Board(2120, 1456)
    b.shadow("r", (10, 104, 2110, 1352), 26, 10, 12, 70)
    b.rect(10, 104, 2110, 1352, 26, TOP)
    cap = Board(2120, 100)
    caption(cap, 50, "B면", "벽 쪽 (31 ~ 33번 테이블)")
    b.im.paste(cap.im.rotate(180), (0, 0))
    b.im.paste(b_half().im.rotate(180), (12 * S, 130 * S))   # 트레이 x 242~1822, y 140~700
    b.tray(242, 760, 1822, 1326)
    row_a(b, 258, 1806, 916, 140, 56)
    # 밥솥 — 몽글 순두부만
    b.shadow("r", (1846, 850, 2090, 1104), 82)
    b.rect(1846, 850, 2090, 1104, 82, (250, 249, 247), (205, 200, 194), 3)
    b.rect(1865, 869, 2071, 1085, 66, (242, 240, 237), (222, 218, 213), 2)
    b.disc(1968, 963, 48, (250, 249, 247), (190, 186, 181), 3)
    b.pill(1968, 800, "밥솥", 48, ORANGE)
    b.rect(1846, 1124, 2090, 1282, 14, "white")
    b.text(1968, 1201, "몽글\n순두부", 56)
    caption(b, 1406, "A면", "창가 쪽 (1 ~ 4번 테이블)")
    return b


def side(name, h, rows):
    b = Board(1600, h)
    b.rect(0, 0, 1600, h, 0, TOP)
    b.tray(24, 24, 1576, h - 24)
    rows(b)
    b.out(name)


def a4(path):
    global S
    S = 4                                                    # 인쇄용은 더 크게 그린다
    im = top_view().im
    im = im.resize((3508, round(3508 * im.height / im.width)), Image.LANCZOS)
    page = Image.new("RGB", (3508, 2480), BG)                # 남는 위아래 몇 mm는 같은 바탕색
    page.paste(im, (0, (2480 - im.height) // 2))
    page.save(path, dpi=(300, 300))
    print("[OK]", path, page.size)


def main():
    if "--a4" in sys.argv:
        return a4(sys.argv[sys.argv.index("--a4") + 1])
    top_view().out("top")
    side("side-a", 710, lambda b: row_a(b, 46, 1554, 228, 172, 58))
    b_half(pill=True).out("side-b")


if __name__ == "__main__":
    main()
