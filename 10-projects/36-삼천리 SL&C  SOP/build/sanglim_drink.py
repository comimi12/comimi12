# -*- coding: utf-8 -*-
"""상림숯집 음료 매뉴얼(하이볼 & 위스키 레시피) — 매장 안내판 사진 → 스마트폰용 이미지.

원본: 매장 냉장고에 붙은 코팅 안내판 사진(카톡, 2026-12-06) → build/_sanglim_src/drink_sign.jpg 로 복사해 둠.
처리: 네 모서리로 원근 보정 → 조명 얼룩 평탄화 → 섹션 3개(탈리스커 하이볼 · 논알콜 하이볼 · 위스키 서빙)를
      각각 좌/우 두 덩어리로 잘라 세로로 쌓는다(가로로 긴 줄을 폰 폭에서도 글씨가 읽히게).

  python build/sanglim_drink.py      → src/img/sanglim-drink-{full,1,2,3}.jpg
"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "_sanglim_src", "drink_sign.jpg")
IMG = os.path.join(ROOT, "src", "img")
BG = (238, 231, 216)          # 안내판 바탕(베이지)

# 원본(4000x3000) 기준 안내판 네 모서리 — 900px 축소본에서 잰 값 × 4000/900
_K = 4000 / 900
QUAD = [(64, 66), (80, 584), (892, 588), (887, 62)]   # TL, BL, BR, TR (PIL QUAD 순서)
W, H = 2400, 1540

# 보정된 판(W×H) 비율 좌표 (x0, y0, x1, y1) — 섹션마다 [왼쪽 덩어리, 오른쪽 덩어리]
SECTIONS = {
    1: [(0.085, 0.215, 0.4885, 0.475), (0.4885, 0.215, 0.860, 0.475)],   # 탈리스커 하이볼
    2: [(0.085, 0.500, 0.484, 0.730), (0.484, 0.500, 0.800, 0.730)],   # 논알콜 하이볼
    3: [(0.085, 0.740, 0.525, 0.905), (0.525, 0.735, 0.860, 0.975)],   # 위스키 서빙
}


def flatten(im):
    """조명 얼룩 제거 — 큰 블러로 바탕 밝기를 추정해 나눈 뒤 베이지 바탕으로 맞춘다."""
    a = np.asarray(im, dtype=np.float32)
    small = im.resize((im.width // 8, im.height // 8), Image.BILINEAR)
    # 글씨·그림(어두운 곳)이 바탕 추정에 끼지 않게 밝은 값 위주로 — 최대값 필터 후 블러
    bg = small.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    b = np.asarray(bg, dtype=np.float32) + 1.0
    out = a / b * np.array(BG, dtype=np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


def board():
    im = Image.open(SRC).convert("RGB")
    quad = []
    for x, y in QUAD:
        quad += [x * _K, y * _K]
    b = im.transform((W, H), Image.QUAD, quad, Image.BICUBIC)
    b = flatten(b)
    b = ImageEnhance.Contrast(b).enhance(1.12)
    return ImageEnhance.Sharpness(b).enhance(1.4)


def crop(b, box):
    x0, y0, x1, y1 = box
    return b.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))


def stack(parts, pad=36):
    """덩어리를 세로로 쌓는다. 여백 색 = 덩어리 바탕색(중앙값)이라 이음매가 안 보인다."""
    w = max(p.width for p in parts) + pad * 2
    h = sum(p.height for p in parts) + pad * (len(parts) + 1)
    px = np.concatenate([np.asarray(p).reshape(-1, 3) for p in parts])
    out = Image.new("RGB", (w, h), tuple(int(v) for v in np.median(px, axis=0)))
    y = pad
    for p in parts:
        out.paste(p, ((w - p.width) // 2, y))
        y += p.height + pad
    return out


def save(im, name, maxside):
    im = im.copy()
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    p = os.path.join(IMG, name)
    im.save(p, "JPEG", quality=88, optimize=True, progressive=True)
    return "img/" + name, im.size


def build():
    """[(rel, size)] — full, 1, 2, 3. 원본 사진이 없으면 이미 만든 파일을 쓴다."""
    names = ["sanglim-drink-full.jpg"] + ["sanglim-drink-%d.jpg" % i for i in (1, 2, 3)]
    if not os.path.exists(SRC):
        return [("img/" + n, Image.open(os.path.join(IMG, n)).size) for n in names]
    b = board()
    out = [save(b.crop((int(0.02 * W), int(0.02 * H), int(0.985 * W), int(0.985 * H))), names[0], 2000)]
    for i in (1, 2, 3):
        out.append(save(stack([crop(b, bx) for bx in SECTIONS[i]]), names[i], 1100))
    return out


if __name__ == "__main__":
    for rel, size in build():
        print(rel, size)
