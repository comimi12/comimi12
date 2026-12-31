# -*- coding: utf-8 -*-
"""어온가 도곡점 매장 촬영본(2026-12-31) → 매뉴얼용 사진. 공개 페이지라 사람·신발이 나온 부분은 잘라낸다.

  python build/eonga_dogok_photo.py [원본 폴더]   → src/img/eonga-dogok-{base-2p,base-4p,bar-1,bar-2}.jpg
"""
import os, sys
from PIL import Image, ImageOps

IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "img")
RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Downloads")
N = "KakaoTalk_20261231_001736817"
for f, box, out in (                       # box = 원본 크기에 대한 비율 (왼, 위, 오른, 아래)
        (N + ".jpg", (0, .335, 1, .765), "base-2p"),
        (N + "_01.jpg", (0, .315, 1, .805), "base-4p"),
        (N + "_02.jpg", (0, 0, 1, .87), "bar-1"),
        (N + "_03.jpg", (0, .2, 1, .80), "bar-2")):
    im = ImageOps.exif_transpose(Image.open(os.path.join(RAW, f))).convert("RGB")
    w, h = im.size
    im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    im.thumbnail((1500, 1500), Image.LANCZOS)
    im.save(os.path.join(IMG, "eonga-dogok-%s.jpg" % out), "JPEG", quality=84, optimize=True)
    print("[OK]", out, im.size, "w/h=%.3f" % (im.width / im.height))
