# -*- coding: utf-8 -*-
"""상림숯집 음료 매뉴얼 — 사진 대신 새로 그린 일러스트 카드 (2026-12-06 사용자 요청: "복원 말고 아예 새로 만들어줘").

매장 안내판(build/_sanglim_src/drink_sign.jpg)의 내용만 옮기고, 그림은 전부 SVG로 직접 그린다
(하이볼잔 · 얼음 · 탄산수 병 · 진저에일 캔 · 레몬 · 위스키잔 · 위스키 병 · 아이스버킷 · 집게 · 바스푼).
HTML 카드 → Playwright(Chromium, 2배 해상도)로 PNG. 폰 폭에 맞춘 세로 카드(단계마다 그림 + 큰 글씨).

  python build/sanglim_drink_cards.py   → src/img/sanglim-drink-1.jpg · -2.jpg · -3.jpg
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "src", "img")

GREEN = "#4A5638"
INK = "#2E2A26"
GLASS = "#E8F1F4"
ICE = "#F4FAFC"
ICE_ST = "#9DBFCC"
AMBER = "#C9772B"
SODA = "#F2DFA8"
GINGER = "#E7BE62"

# ── SVG 부품 (viewBox 0 0 200 200) ───────────────────────────
TALL = "M58 34 L142 34 L133 178 Q132 186 124 186 L76 186 Q68 186 67 178 Z"   # 하이볼잔
ROCK = "M62 96 L138 96 L132 176 Q131 182 125 182 L75 182 Q69 182 68 176 Z"   # 위스키(록)잔
SHOT = "M74 104 L126 104 L121 170 Q120 175 115 175 L85 175 Q80 175 79 170 Z"  # 위스키잔(샷)


def ice_cube(x, y, s=26, r=0):
    return ('<rect x="%g" y="%g" width="%g" height="%g" rx="5" fill="%s" stroke="%s" stroke-width="2.5" '
            'transform="rotate(%g %g %g)"/>' % (x, y, s, s, ICE, ICE_ST, r, x + s / 2, y + s / 2)
            + '<path d="M%g %g l%g 0" stroke="#fff" stroke-width="3" stroke-linecap="round" transform="rotate(%g %g %g)"/>'
            % (x + 5, y + 6, s * 0.4, r, x + s / 2, y + s / 2))


def tall_glass(uid, liquid=None, level=70, ice=True, bubbles=False):
    """하이볼잔. liquid = 색, level = 액체 윗면 y."""
    g = '<defs><clipPath id="c%s"><path d="%s"/></clipPath></defs>' % (uid, TALL)
    g += '<path d="%s" fill="%s"/>' % (TALL, GLASS)
    if liquid:
        g += '<rect x="50" y="%d" width="100" height="140" fill="%s" clip-path="url(#c%s)" opacity=".92"/>' % (level, liquid, uid)
    if ice:
        g += '<g clip-path="url(#c%s)">' % uid
        for x, y, r in [(70, 140, 8), (100, 146, -10), (82, 112, -6), (108, 116, 12), (68, 84, 14), (98, 82, -4), (84, 52, 6), (110, 50, -12)]:
            g += ice_cube(x, y, 27, r)
        g += '</g>'
    if bubbles:
        for cx, cy, r in [(78, 100, 3), (120, 130, 2.5), (92, 160, 2.5), (114, 92, 3), (86, 132, 2), (104, 172, 2)]:
            g += '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="#fff" stroke-width="2"/>' % (cx, cy, r)
    g += '<path d="%s" fill="none" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (TALL, INK)
    g += '<path d="M66 46 L60 166" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"/>'
    return g


def shot_glass(uid, x=0, y=0, scale=1.0, liquid=AMBER):
    g = '<g transform="translate(%g %g) scale(%g)">' % (x, y, scale)
    g += '<defs><clipPath id="s%s"><path d="%s"/></clipPath></defs>' % (uid, SHOT)
    g += '<path d="%s" fill="%s"/>' % (SHOT, GLASS)
    if liquid:
        g += '<rect x="70" y="128" width="60" height="50" fill="%s" clip-path="url(#s%s)"/>' % (liquid, uid)
    g += '<path d="%s" fill="none" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (SHOT, INK)
    g += '<path d="M83 114 L86 162" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"/>'
    return g + '</g>'


def rock_glass(uid, x=0, y=0, scale=1.0):
    g = '<g transform="translate(%g %g) scale(%g)">' % (x, y, scale)
    g += '<defs><clipPath id="r%s"><path d="%s"/></clipPath></defs>' % (uid, ROCK)
    g += '<path d="%s" fill="%s"/>' % (ROCK, GLASS)
    g += '<rect x="60" y="138" width="80" height="50" fill="%s" clip-path="url(#r%s)"/>' % (AMBER, uid)
    g += '<g clip-path="url(#r%s)">%s%s</g>' % (uid, ice_cube(76, 122, 28, 10), ice_cube(102, 118, 26, -12))
    g += '<path d="%s" fill="none" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (ROCK, INK)
    return g + '</g>'


def soda_bottle(x, y, rot, label="탄산수"):
    """병 — 원점이 병 입구. rot 만큼 기울임."""
    body = ("M-9 0 L9 0 L9 22 Q9 30 18 40 Q26 50 26 64 L26 150 Q26 160 16 160 L-16 160 Q-26 160 -26 150 "
            "L-26 64 Q-26 50 -18 40 Q-9 30 -9 22 Z")
    return ('<g transform="translate(%g %g) rotate(%g)">' % (x, y, rot)
            + '<path d="%s" fill="#DDEFE6" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (body, INK)
            + '<rect x="-11" y="-6" width="22" height="9" rx="2" fill="%s"/>' % GREEN
            + '<rect x="-26" y="84" width="52" height="46" fill="%s" stroke="%s" stroke-width="4"/>' % (GREEN, INK)
            + '<text x="0" y="114" font-size="15" font-weight="800" fill="#fff" text-anchor="middle">%s</text>' % label
            + '<path d="M-17 70 L-17 146" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"/></g>')


def can(x, y, rot):
    return ('<g transform="translate(%g %g) rotate(%g)">' % (x, y, rot)
            + '<rect x="-24" y="0" width="48" height="96" rx="8" fill="#3F7A45" stroke="%s" stroke-width="5"/>' % INK
            + '<rect x="-24" y="0" width="48" height="12" rx="6" fill="#C9D3D6" stroke="%s" stroke-width="4"/>' % INK
            + '<rect x="-24" y="30" width="48" height="36" fill="#F3E7B4"/>'
            + '<text x="0" y="45" font-size="11" font-weight="800" fill="#3F7A45" text-anchor="middle">GINGER</text>'
            + '<text x="0" y="60" font-size="11" font-weight="800" fill="#3F7A45" text-anchor="middle">ALE</text>'
            + '<rect x="-24" y="0" width="48" height="96" rx="8" fill="none" stroke="%s" stroke-width="5"/></g>' % INK)


def stream(d, color, w=8):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>' % (d, color, w)


def lemon(x, y, r=26):
    g = '<g transform="translate(%g %g)">' % (x, y)
    g += '<circle r="%g" fill="#F7D64A" stroke="%s" stroke-width="4"/>' % (r, INK)
    g += '<circle r="%g" fill="#FBEB9A"/>' % (r - 6)
    for a in range(0, 360, 45):
        g += '<line x1="0" y1="0" x2="%g" y2="0" stroke="#F2CF3E" stroke-width="3" transform="rotate(%d)"/>' % (r - 7, a)
    return g + '</g>'


def tongs(x, y, rot=0, s=1.0):
    return ('<g transform="translate(%g %g) rotate(%g) scale(%g)" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round">'
            % (x, y, rot, s, INK)
            + '<path d="M0 0 Q-4 40 -14 86"/><path d="M0 0 Q4 40 14 86"/><path d="M-16 86 l-6 8 M16 86 l6 8"/></g>')


def ice_bucket(x, y, s=1.0):
    g = '<g transform="translate(%g %g) scale(%g)">' % (x, y, s)
    for ix, iy, r in [(-28, -14, 8), (-2, -20, -6), (22, -12, 10), (-14, -32, -4), (10, -34, 6)]:
        g += ice_cube(ix - 13, iy - 13, 26, r)
    g += '<path d="M-48 -4 L48 -4 L40 62 Q39 68 33 68 L-33 68 Q-39 68 -40 62 Z" fill="#B9C4CA" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % INK
    g += '<path d="M-34 8 L-30 56" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>'
    return g + '</g>'


def whisky_bottle(x, y, s=1.0):
    return ('<g transform="translate(%g %g) scale(%g)">' % (x, y, s)
            + '<rect x="-10" y="-12" width="20" height="16" rx="3" fill="%s"/>' % INK
            + '<path d="M-9 4 L9 4 L9 30 Q32 40 32 64 L32 168 Q32 176 24 176 L-24 176 Q-32 176 -32 168 L-32 64 Q-32 40 -9 30 Z" '
              'fill="#9A4F1B" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % INK
            + '<rect x="-26" y="82" width="52" height="58" rx="4" fill="#2F2A26" stroke="#D8B26A" stroke-width="3"/>'
            + '<text x="0" y="110" font-size="11" font-weight="800" fill="#D8B26A" text-anchor="middle">WHISKY</text>'
            + '<path d="M-22 62 L-22 160" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".35"/></g>')


def bar_spoon(x, y, rot=0):
    return ('<g transform="translate(%g %g) rotate(%g)" stroke="%s" stroke-linecap="round" fill="none">' % (x, y, rot, INK)
            + '<path d="M0 0 L0 150" stroke-width="5"/>'
            + ''.join('<path d="M-5 %d l10 6" stroke-width="3"/>' % yy for yy in range(10, 90, 12))
            + '<ellipse cx="0" cy="160" rx="9" ry="14" fill="#C9C9C9" stroke-width="4"/></g>')


def swirl(cx, cy):
    return ('<path d="M%g %g a38 12 0 1 0 60 -4" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round"/>'
            '<path d="M%g %g l10 -2 l-6 9" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            % (cx - 30, cy, GREEN, cx + 26, cy - 8, GREEN))


def svg(inner):
    return '<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">%s</svg>' % inner


# 각 단계 그림 — 붓는 그림은 잔을 왼쪽 아래로 줄여 두고, 오른쪽 위에 병 · 캔 · 잔을 기울여 놓는다
def G(inner, tx=0, ty=0, sc=1.0):
    return '<g transform="translate(%g %g) scale(%g)">%s</g>' % (tx, ty, sc, inner)


def ic_ice(uid):
    return svg(G(tall_glass(uid), 6, 8, .94))


def ic_whisky30(uid):
    return svg(G(tall_glass(uid, liquid=AMBER, level=158), -14, 40, .8)
               + '<g transform="translate(124 60) rotate(-120) scale(.72) translate(-100 -104)">%s</g>' % shot_glass(uid + "b", liquid=None)
               + stream("M118 62 Q92 74 74 140", AMBER, 6)
               + '<text x="150" y="150" font-size="28" font-weight="800" fill="%s" text-anchor="middle">30ml</text>' % AMBER)


def ic_soda(uid):
    return svg(G(tall_glass(uid, liquid=SODA, level=50, bubbles=True), -14, 40, .8)
               + '<g transform="translate(130 76) scale(.5)">%s</g>' % soda_bottle(0, 0, -135)
               + stream("M127 79 Q94 76 76 110", "#BFE2EE", 7)
               + ''.join('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="2.5"/>' % (cx, cy, r, ICE_ST)
                         for cx, cy, r in [(56, 56, 4), (40, 44, 3), (72, 40, 3)]))


def ic_stir(uid):
    return svg(G(tall_glass(uid, liquid=SODA, level=50, bubbles=True), 10, 22, .86)
               + bar_spoon(118, 8, 16) + swirl(104, 40))


def ic_ginger(uid):
    return svg(G(tall_glass(uid, liquid=GINGER, level=96), -14, 40, .8)
               + '<g transform="translate(132 66) scale(.72)">%s</g>' % can(0, 0, -135)
               + stream("M128 70 Q94 72 76 118", GINGER, 9))


def ic_lemon(uid):
    return svg(G(tall_glass(uid, liquid=GINGER, level=50, bubbles=True), 0, 22, .86)
               + lemon(124, 48, 26)
               + '<path d="M124 74 L124 54" stroke="%s" stroke-width="3"/>' % INK)


def ic_glass_order(uid):
    return svg(shot_glass(uid, -28, -52, 1.1) + ice_bucket(150, 98, .7) + tongs(170, 40, 24, .6))


def ic_bottle_order(uid):
    return svg(whisky_bottle(50, 20, .88) + rock_glass(uid, 46, 82, .52) + ice_bucket(166, 150, .48) + tongs(178, 104, 20, .45))


CARDS = [
    dict(no="①", title="탈리스커 하이볼", tag="하이볼잔", steps=[
        (ic_ice, "하이볼잔에 얼음 가득", "잔 끝까지 얼음을 채운다"),
        (ic_whisky30, "위스키 30ml", "위스키잔으로 계량해서 붓는다"),
        (ic_soda, "탄산수를 입끝까지", "싱하 탄산수로 끝까지 채운다"),
        (ic_stir, "살짝 저어서 서빙", "바스푼으로 가볍게 한두 번"),
    ]),
    dict(no="②", title="논알콜 하이볼", tag="하이볼잔", steps=[
        (ic_ice, "하이볼잔에 얼음 가득", "잔 끝까지 얼음을 채운다"),
        (ic_ginger, "진저에일 1개", "캔 하나를 모두 붓는다"),
        (ic_lemon, "레몬 슬라이스 1개", "잔 위에 올려 마무리"),
    ]),
    dict(no="③", title="위스키 서빙", tag="잔 · 바틀", steps=[
        (ic_glass_order, "잔으로 주문", "위스키잔에 30ml + 얼음 & 집게 함께"),
        (ic_bottle_order, "바틀 주문", "포장된 그대로 자리로 → 고객 앞에서 개봉 + 잔 · 얼음 · 집게"),
    ]),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;font-family:'Malgun Gothic','맑은 고딕',sans-serif;color:%(ink)s}
.card{width:450px;background:#FBF8F1;border-radius:26px;overflow:hidden;margin:0 0 30px}
.hd{background:%(green)s;color:#fff;padding:22px 26px 20px;display:flex;align-items:center;gap:12px}
.hd .no{font-size:30px;font-weight:800;line-height:1}
.hd h1{font-size:29px;font-weight:800;letter-spacing:-.5px;flex:1}
.hd .tag{font-size:15px;font-weight:700;background:rgba(255,255,255,.18);border:1.5px solid rgba(255,255,255,.55);
  padding:5px 12px;border-radius:99px}
.steps{padding:16px 14px 6px}
.st{display:flex;align-items:center;gap:14px;background:#fff;border-radius:20px;padding:10px 14px 10px 10px;margin-bottom:14px;
  box-shadow:0 1px 0 rgba(0,0,0,.04)}
.st .ic{width:118px;height:118px;flex:0 0 118px;background:#F4EFE3;border-radius:16px;display:grid;place-items:center}
.st .ic svg{width:108px;height:108px}
.st .n{display:inline-block;font-style:normal;font-size:15px;font-weight:800;color:%(green)s;background:#E6EADC;border-radius:99px;
  padding:3px 10px;margin-bottom:8px;letter-spacing:.5px}
.st b{display:block;font-size:27px;font-weight:800;letter-spacing:-.6px;line-height:1.25}
.st span{display:block;font-size:19px;color:#6E655E;margin-top:6px;line-height:1.4;font-weight:600}
.arrow{text-align:center;margin:-8px 0 6px;color:%(green)s;font-size:20px;line-height:1}
.ft{padding:4px 26px 20px;font-size:15px;color:#9A9085;font-weight:600}
""" % dict(ink=INK, green=GREEN)


def card_html(i, c):
    rows = []
    for k, (fn, t, sub) in enumerate(c["steps"], 1):
        if k > 1 and c["no"] != "③":
            rows.append('<div class="arrow">▼</div>')
        lab = ("방법 %d" % k) if c["no"] == "③" else ("STEP %d" % k)
        rows.append('<div class="st"><div class="ic">%s</div><div><i class="n">%s</i><b>%s</b><span>%s</span></div></div>'
                    % (fn("c%d%d" % (i, k)), lab, t, sub))
    return ('<section class="card" id="card%d"><div class="hd"><span class="no">%s</span><h1>%s</h1><span class="tag">%s</span></div>'
            '<div class="steps">%s</div><div class="ft">상림숯집 음료 매뉴얼</div></section>' % (i, c["no"], c["title"], c["tag"], "".join(rows)))


def build():
    from playwright.sync_api import sync_playwright
    html = "<!DOCTYPE html><html><head><meta charset='utf-8'><style>%s</style></head><body>%s</body></html>" % (
        CSS, "".join(card_html(i, c) for i, c in enumerate(CARDS, 1)))
    with open(os.path.join(HERE, "_sanglim_src", "drink_cards.html"), "w", encoding="utf-8") as f:
        f.write(html)
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 470, "height": 1000}, device_scale_factor=2)
        pg.set_content(html)
        pg.wait_for_timeout(300)
        for i in range(1, len(CARDS) + 1):
            tmp = os.path.join(HERE, "_sanglim_src", "card%d.png" % i)
            pg.locator("#card%d" % i).screenshot(path=tmp, omit_background=True)
            im = Image.open(tmp).convert("RGBA")
            bg = Image.new("RGBA", im.size, (255, 255, 255, 0))
            flat = Image.new("RGB", im.size, (255, 255, 255))   # 둥근 모서리 밖 = 그림 칸(흰색) 바탕
            flat.paste(Image.alpha_composite(bg, im), (0, 0), im)
            name = "sanglim-drink-%d.jpg" % i
            flat.save(os.path.join(IMG, name), "JPEG", quality=92, optimize=True, progressive=True)
            out.append(("img/" + name, flat.size))
        b.close()
    return out


if __name__ == "__main__":
    for r in build():
        print(r)
