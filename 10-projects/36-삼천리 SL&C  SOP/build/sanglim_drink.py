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
BASE = BG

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


ESRGAN = os.path.expanduser("~/.realesrgan/anime6b.onnx")   # Real-ESRGAN x4plus anime 6B (HF RekluzLabs, BSD-3)
_sess = None


def ai_restore(im, base=1200, tile=192, ov=16):
    """AI 복원 (2026-12-06 사용자 요청 '고화질로 깔끔하게'): 폭 base로 줄인 뒤 Real-ESRGAN(일러스트용 anime 6B)으로
    4배 키운다 → 사진 노이즈 · 번짐이 빠지고 선 · 글씨 외곽이 또렷해진다. CPU라 타일(겹침 ov)로 나눠 추론."""
    import onnxruntime as ort
    global _sess
    if _sess is None:
        _sess = ort.InferenceSession(ESRGAN, providers=["CPUExecutionProvider"])
    s = im.resize((base, round(im.height * base / im.width)), Image.LANCZOS)
    a = np.asarray(s, dtype=np.float32) / 255.0
    h, w = a.shape[:2]
    out = np.zeros((h * 4, w * 4, 3), dtype=np.float32)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            y0, x0 = max(0, y - ov), max(0, x - ov)
            y1, x1 = min(h, y + tile + ov), min(w, x + tile + ov)
            t = a[y0:y1, x0:x1].transpose(2, 0, 1)[None]
            r = _sess.run(None, {"input": t})[0][0].transpose(1, 2, 0)
            ty, tx = (y - y0) * 4, (x - x0) * 4
            th, tw = (min(h, y + tile) - y) * 4, (min(w, x + tile) - x) * 4
            out[y * 4:y * 4 + th, x * 4:x * 4 + tw] = r[ty:ty + th, tx:tx + tw]
    return Image.fromarray(np.clip(out * 255, 0, 255).astype("uint8"))


def clean_bg(im, lo=34, hi=84):
    """바탕을 완전한 단색 베이지로 — 바탕색과 가까운 픽셀(얼룩 · 종이결 · 반사)은 BG로, 그림 · 글씨는 그대로 (부드럽게 섞음)."""
    a = np.asarray(im, dtype=np.float32)
    bg = np.array(BG, dtype=np.float32)
    d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    # 바탕보다 밝은 쪽(반사 · 하이라이트)도 바탕으로 본다
    d = np.where(a.mean(axis=2) > bg.mean(), d * 0.15, d)
    k = np.clip((d - lo) / (hi - lo), 0, 1)[..., None]
    return Image.fromarray(np.clip(bg * (1 - k) + a * k, 0, 255).astype("uint8"))


def board():
    im = Image.open(SRC).convert("RGB")
    quad = []
    for x, y in QUAD:
        quad += [x * _K, y * _K]
    b = im.transform((W, H), Image.QUAD, quad, Image.BICUBIC)
    b = flatten(b)
    b = ai_restore(b).resize((W, H), Image.LANCZOS)   # 4800 → 2400 (다운샘플로 한 번 더 매끈하게)
    return clean_bg(b)


def crop(b, box):
    x0, y0, x1, y1 = box
    return b.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))


def stack(parts, pad=36):
    """덩어리를 세로로 쌓는다."""
    w = max(p.width for p in parts) + pad * 2
    h = sum(p.height for p in parts) + pad * (len(parts) + 1)
    out = Image.new("RGB", (w, h), BASE)   # clean_bg 후 바탕은 단색 — 같은 색이라 이음매가 안 보인다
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
    outs = [os.path.join(IMG, n) for n in names]
    have = all(os.path.exists(o) for o in outs)
    # 원본 사진이 없거나, 결과가 원본 · 이 스크립트보다 새로우면 AI 복원(약 3분)을 다시 돌리지 않는다
    if have and (not os.path.exists(SRC) or min(os.path.getmtime(o) for o in outs)
                 > max(os.path.getmtime(SRC), os.path.getmtime(os.path.abspath(__file__)))):
        return [("img/" + n, Image.open(o).size) for n, o in zip(names, outs)]
    b = board()
    # 내용 없는 가장자리 — 오른쪽 위 테이프 반사 · 오른쪽 끝 · 왼쪽 아래 얼룩은 바탕색으로 덮는다
    from PIL import ImageDraw
    d = ImageDraw.Draw(b)
    for x0, y0, x1, y1 in [(0.78, 0.0, 1.0, 0.13), (0.0, 0.0, 1.0, 0.025), (0.90, 0.0, 1.0, 1.0), (0.0, 0.0, 0.06, 1.0), (0.0, 0.93, 0.40, 1.0)]:
        d.rectangle((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)), fill=BG)
    out = [save(b.crop((int(0.03 * W), int(0.02 * H), int(0.93 * W), int(0.985 * H))), names[0], 2000)]
    for i in (1, 2, 3):
        out.append(save(stack([crop(b, bx) for bx in SECTIONS[i]]), names[i], 1100))
    return out


if __name__ == "__main__":
    for rel, size in build():
        print(rel, size)
