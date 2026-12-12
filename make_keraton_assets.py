"""Majapahit v3: NEW keraton character + prop assets, drawn from scratch (PIL).
Characters are flat cut-out cards in the kit (body/head/arm/leg PNGs, same canvas
sizes and pivots), so new artwork in the same format keeps every walk/gesture/
dialogue animation. Variants: Gajah Mada/prajurit (bare chest + selempang + iket
+ keris), pejabat istana (blangkon + surjan lurik), rakyat (iket + baju polos),
perempuan (sanggul + kebaya). All wear jarik batik (kawung/parang sogan), bare
legs/feet. No epaulettes, medals, military caps, cross straps, uniform trousers.
Also redraws European prop art: statue->Gajah Mada monument, throne->singgasana
kayu ukir, armchair->kursi ukir, drum->kendang, barrel->gentong, bench->bangku
bambu, lamp_post->obor, musket->tombak, camera->easel lukisan, newspaper->lontar.
"""
import os, math, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
S = 2  # supersample
OUT = (38, 24, 16, 255)          # outline dark brown
SKINS = ["#c98a5a", "#b97a4c", "#d69a68", "#a96f42", "#cd9060"]

def C(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def canvas(w, h):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def fin(im, path):
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)

def poly(d, pts, fill, outline=OUT, w=5):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
    if outline: d.line([(x * S, y * S) for x, y in pts + [pts[0]]], fill=outline, width=w * S, joint="curve")

def ell(d, box, fill, outline=OUT, w=5):
    d.ellipse([v * S for v in box], fill=fill, outline=outline, width=w * S)

def line(d, pts, fill, w=5):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=w * S, joint="curve")

def rrect(d, box, r, fill, outline=OUT, w=5):
    d.rounded_rectangle([v * S for v in box], radius=r * S, fill=fill, outline=outline, width=w * S)

# ---------------------------------------------------------------- batik
def batik(im, mask_poly, base="#6e4423", motif="kawung", accent="#e8d5a8", dark="#4a2c14"):
    """fill polygon area with sogan batik: kawung petals or parang diagonals"""
    w, h = im.size
    layer = Image.new("RGBA", (w, h), C(base))
    d = ImageDraw.Draw(layer)
    xs = [p[0] for p in mask_poly]; ys = [p[1] for p in mask_poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if motif == "kawung":
        step = max(16, (x1 - x0) / 4.6)
        yy = y0 - step
        row = 0
        while yy < y1 + step:
            xx = x0 - step + (step / 2 if row % 2 else 0)
            while xx < x1 + step:
                r = step * 0.34
                for dx, dy in ((0, -r), (0, r), (-r, 0), (r, 0)):
                    d.ellipse([(xx + dx - r * .72) * S, (yy + dy - r * .72) * S,
                               (xx + dx + r * .72) * S, (yy + dy + r * .72) * S],
                              outline=C(accent), width=max(2, int(step * .07)) * S)
                d.ellipse([(xx - 3) * S, (yy - 3) * S, (xx + 3) * S, (yy + 3) * S], fill=C("#c9a24a"))
                xx += step
            yy += step * 0.92; row += 1
    else:  # parang: diagonal bands with dots
        step = max(30, (x1 - x0) / 3.4)
        for k in range(-8, 14):
            bx = x0 + k * step
            d.polygon([((bx) * S, y1 * S), ((bx + step * .45) * S, y1 * S),
                       ((bx + step * .45 + (y1 - y0) * .55) * S, y0 * S), ((bx + (y1 - y0) * .55) * S, y0 * S)],
                      fill=C(dark))
            for t in range(9):
                px = bx + step * .22 + (y1 - y0) * .55 * t / 8
                py = y1 - (y1 - y0) * t / 8
                d.ellipse([(px - 3.4) * S, (py - 3.4) * S, (px + 3.4) * S, (py + 3.4) * S], fill=C(accent))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon([(x * S, y * S) for x, y in mask_poly], fill=255)
    im.paste(layer, (0, 0), mask)
    d2 = ImageDraw.Draw(im)
    d2.line([(x * S, y * S) for x, y in mask_poly + [mask_poly[0]]], fill=OUT, width=5 * S, joint="curve")
    return d2

# ---------------------------------------------------------------- body
def draw_body(w, h, kind, skin, cloth, jarik_base, motif, keris=True, selempang=None):
    """kind: bare (dada telanjang), surjan (lurik), polos (plain shirt), kebaya"""
    im, d = canvas(w, h)
    cx = w / 2
    # keris at back waist, protruding right side (drawn first, behind body)
    if keris:
        kx, ky = cx + w * 0.34, h * 0.50
        poly(d, [(kx, ky), (kx + w * .40, ky + h * .24), (kx + w * .47, ky + h * .20),
                 (kx + w * .10, ky - h * .03)], C("#7a4a26"))                       # sarung kayu
        poly(d, [(kx + w * .30, ky + h * .185), (kx + w * .40, ky + h * .17),
                 (kx + w * .36, ky + h * .13)], C("#c9a24a"))                       # ujung emas
        line(d, [(kx - w * .02, ky - h * .01), (kx - w * .10, ky - h * .09),
                 (kx - w * .05, ky - h * .14)], C("#4a2c14"), w=max(6, w // 28))   # gagang melengkung
        ell(d, [kx - w * .09, ky - h * .165, kx - w * .01, ky - h * .115], C("#8a5a30"), w=4)
    # torso silhouette: rounded shoulders tapering to waist
    tw = w * 0.40          # half torso width
    top, waist = h * 0.04, h * 0.50
    torso = [(cx - tw, top + h * .10), (cx - tw * .92, top + h * .02), (cx - tw * .45, top),
             (cx + tw * .45, top), (cx + tw * .92, top + h * .02), (cx + tw, top + h * .10),
             (cx + tw * .88, waist), (cx - tw * .88, waist)]
    if kind == "bare":
        poly(d, torso, C(skin))
        # chest shading + pec lines
        line(d, [(cx - tw * .55, top + h * .20), (cx - tw * .12, top + h * .235)], C("#8a5a34"), w=4)
        line(d, [(cx + tw * .55, top + h * .20), (cx + tw * .12, top + h * .235)], C("#8a5a34"), w=4)
        line(d, [(cx, top + h * .16), (cx, top + h * .34)], C("#8a5a34"), w=3)
        # gold necklace
        d.arc([(cx - tw * .34) * S, (top + h * .02) * S, (cx + tw * .34) * S, (top + h * .20) * S],
              15, 165, fill=C("#d4a23c"), width=5 * S)
        ell(d, [cx - 7, top + h * .175, cx + 7, top + h * .175 + 14], C("#d4a23c"), w=3)
        if selempang:  # kain over left shoulder hanging straight down (not a sash)
            sx0, sx1 = cx - tw * .98, cx - tw * .42
            poly(d, [(sx0, top + h * .06), (sx1, top + h * .015), (sx1 + w * .02, waist + h * .10),
                     (sx0 + w * .01, waist + h * .13)], C(selempang))
            line(d, [(sx1 - 4, top + h * .03), (sx1 + w * .02 - 4, waist + h * .10)], C("#d4a23c"), w=4)
            for i in range(4):  # fringe
                fx = sx0 + (sx1 - sx0) * (i + .5) / 4
                line(d, [(fx, waist + h * .125), (fx, waist + h * .17)], C("#d4a23c"), w=3)
    else:
        poly(d, torso, C(cloth))
        if kind == "surjan":  # lurik vertical stripes
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
            x = cx - tw
            i = 0
            while x < cx + tw:
                if i % 2 == 0:
                    ld.rectangle([x * S, 0, (x + w * .035) * S, waist * S], fill=C("#000000", 70))
                x += w * .07; i += 1
            mask = Image.new("L", im.size, 0)
            ImageDraw.Draw(mask).polygon([(x * S, y * S) for x, y in torso], fill=255)
            layer.putalpha(Image.composite(layer.split()[3], Image.new("L", im.size, 0), mask))
            im.alpha_composite(layer); d = ImageDraw.Draw(im)
            d.line([(x * S, y * S) for x, y in torso + [torso[0]]], fill=OUT, width=5 * S, joint="curve")
        # V neck skin + cloth knot (no buttons/tie)
        poly(d, [(cx - tw * .34, top + 2), (cx + tw * .34, top + 2), (cx, top + h * .20)], C(skin))
        line(d, [(cx - tw * .34, top + 2), (cx, top + h * .20), (cx + tw * .34, top + 2)], C("#d4a23c"), w=4)
        if kind == "kebaya":
            ell(d, [cx - 8, top + h * .21, cx + 8, top + h * .21 + 16], C("#d4a23c"), w=3)
        else:
            line(d, [(cx, top + h * .20), (cx, waist)], C("#000000", 90), w=3)
    # jarik: wrapped cloth from waist to hem, wider trapezoid
    jw = w * 0.44
    jarik = [(cx - tw * .90, waist - h * .01), (cx + tw * .90, waist - h * .01),
             (cx + jw, h * 0.965), (cx - jw, h * 0.965)]
    d = batik(im, jarik, base=jarik_base, motif=motif)
    # waistband kain lilit + knot
    rrect(d, [cx - tw * .94, waist - h * .045, cx + tw * .94, waist + h * .035], 8, C("#7a2430"))
    line(d, [(cx - tw * .94, waist - h * .045), (cx + tw * .94, waist - h * .045)], C("#d4a23c"), w=4)
    ell(d, [cx + tw * .30, waist - h * .05, cx + tw * .52, waist + h * .045], C("#8c2f3a"), w=4)
    # jarik front fold line
    line(d, [(cx + jw * .18, waist + h * .05), (cx + jw * .30, h * .95)], C("#000000", 80), w=3)
    return im

# ---------------------------------------------------------------- head
def draw_head(w, h, kind, skin, cloth="#5d3a1e", mustache=False):
    """head ellipse matches kit geometry (face overlays align); kind iket/blangkon/sanggul"""
    im, d = canvas(w, h)
    # kit head ellipse approx (for 1020x810): x 240..797 y 300..770; scale to canvas
    sx, sy = w / 1020.0, h / 810.0
    # grenadier canvas is taller (1110): head sits lower; keep ellipse anchored to bottom
    ey1 = h - 40 * sy
    ey0 = ey1 - 470 * sy
    ex0, ex1 = 240 * sx, 797 * sx
    cx = (ex0 + ex1) / 2
    # ears
    ell(d, [ex0 - 34 * sx, ey0 + 210 * sy, ex0 + 26 * sx, ey0 + 310 * sy], C(skin), w=5)
    ell(d, [ex1 - 26 * sx, ey0 + 210 * sy, ex1 + 34 * sx, ey0 + 310 * sy], C(skin), w=5)
    ell(d, [ex0, ey0, ex1, ey1], C(skin), w=6)
    if kind == "sanggul":
        # black hair cap + bun + flower
        cap = [(ex0 + 8 * sx, ey0 + 150 * sy), (ex0 + 60 * sx, ey0 + 30 * sy), (cx - 80 * sx, ey0 - 28 * sy),
               (cx + 130 * sx, ey0 - 18 * sy), (ex1 - 50 * sx, ey0 + 45 * sy), (ex1 - 8 * sx, ey0 + 150 * sy),
               (cx + 110 * sx, ey0 + 112 * sy), (cx - 120 * sx, ey0 + 112 * sy)]
        poly(d, cap, C("#241a12"), w=6)
        ell(d, [cx + 85 * sx, ey0 - 150 * sy, cx + 300 * sx, ey0 + 35 * sy], C("#241a12"), w=6)
        for dx, dy in ((0, 0), (34, -20), (64, 4)):
            ell(d, [cx + (140 + dx) * sx, ey0 + (-88 + dy) * sy, cx + (186 + dx) * sx, ey0 + (-44 + dy) * sy],
                C("#e8e0f0"), w=3)
        ell(d, [cx + 158 * sx, ey0 - 78 * sy, cx + 186 * sx, ey0 - 50 * sy], C("#d4a23c"), w=3)
    elif kind == "blangkon":
        # batik cap: dome + side wings + back bump
        cap = [(ex0 - 6 * sx, ey0 + 150 * sy), (ex0 + 30 * sx, ey0 - 60 * sy), (cx - 60 * sx, ey0 - 150 * sy),
               (cx + 150 * sx, ey0 - 140 * sy), (ex1 - 10 * sx, ey0 - 40 * sy), (ex1 + 8 * sx, ey0 + 150 * sy),
               (cx + 120 * sx, ey0 + 105 * sy), (cx - 140 * sx, ey0 + 105 * sy)]
        d = batik(im, cap, base=cloth, motif="kawung")
        ell(d, [ex1 - 60 * sx, ey0 - 30 * sy, ex1 + 95 * sx, ey0 + 130 * sy], C(cloth), w=6)  # back bump (mondholan)
        line(d, [(ex0 + 6 * sx, ey0 + 148 * sy), (cx, ey0 + 108 * sy), (ex1 - 4 * sx, ey0 + 148 * sy)], C("#d4a23c"), w=5)
    else:  # iket kepala: cloth band + top knot + side tail
        band = [(ex0 - 4 * sx, ey0 + 165 * sy), (ex0 + 16 * sx, ey0 - 30 * sy), (cx - 40 * sx, ey0 - 105 * sy),
                (cx + 170 * sx, ey0 - 85 * sy), (ex1 - 6 * sx, ey0 + 20 * sy), (ex1 + 4 * sx, ey0 + 165 * sy),
                (cx + 110 * sx, ey0 + 118 * sy), (cx - 130 * sx, ey0 + 118 * sy)]
        d = batik(im, band, base=cloth, motif="parang")
        ell(d, [cx + 60 * sx, ey0 - 165 * sy, cx + 215 * sx, ey0 - 55 * sy], C(cloth), w=6)   # knot
        poly(d, [(ex1 - 30 * sx, ey0 + 90 * sy), (ex1 + 70 * sx, ey0 + 130 * sy),
                 (ex1 + 46 * sx, ey0 + 300 * sy), (ex1 - 36 * sx, ey0 + 240 * sy)], C(cloth))  # tail
        line(d, [(ex0 + 4 * sx, ey0 + 162 * sy), (cx, ey0 + 120 * sy), (ex1 - 2 * sx, ey0 + 162 * sy)], C("#d4a23c"), w=5)
    if mustache:
        my = ey0 + 312 * sy
        d.arc([(cx - 105 * sx) * S, (my - 60 * sy) * S, (cx + 105 * sx) * S, (my + 55 * sy) * S],
              25, 155, fill=C("#2a1c10"), width=int(17 * sx) * S)
    return im

# ---------------------------------------------------------------- arm / leg
def draw_arm(w, h, kind, skin, cloth):
    im, d = canvas(w, h)
    cx = w * 0.52
    # tapered arm, shoulder at top, hand at bottom (kit bbox x~54..180 y~9..490 of 220x600)
    arm = [(cx - w * .20, h * .02), (cx + w * .22, h * .02), (cx + w * .15, h * .68),
           (cx + w * .13, h * .80), (cx - w * .13, h * .80), (cx - w * .16, h * .68)]
    if kind == "bare":
        poly(d, arm, C(skin))
        # gold armlet (gelang lengan) for prajurit
        rrect(d, [cx - w * .205, h * .16, cx + w * .225, h * .225], 6, C("#d4a23c"), w=4)
    else:
        poly(d, arm, C(cloth))
        if kind == "surjan":
            for i in range(4):
                x = cx - w * .16 + i * w * .10
                line(d, [(x, h * .03), (x - w * .02, h * .78)], C("#000000", 70), w=4)
        # cuff
        rrect(d, [cx - w * .15, h * .70, cx + w * .17, h * .80], 6, C("#7a2430"), w=4)
    ell(d, [cx - w * .16, h * .78, cx + w * .16, h * .93], C(skin), w=5)  # hand
    return im

def draw_leg(w, h, skin):
    im, d = canvas(w, h)
    cx = w * 0.46
    leg = [(cx - w * .17, h * .06), (cx + w * .17, h * .06), (cx + w * .13, h * .78),
           (cx + w * .12, h * .88), (cx - w * .12, h * .88), (cx - w * .14, h * .78)]
    poly(d, leg, C(skin))
    # bare foot pointing right
    poly(d, [(cx - w * .12, h * .86), (cx + w * .12, h * .86), (cx + w * .40, h * .93),
             (cx + w * .42, h * .965), (cx - w * .14, h * .965)], C(skin))
    for i in range(3):
        line(d, [(cx + w * (.30 + i * .045), h * .925), (cx + w * (.30 + i * .045), h * .955)], C("#8a5a34"), w=3)
    return im

# ---------------------------------------------------------------- variants
# body art name -> (kind, cloth, jarik, motif, keris, selempang)
BODY_ART = {
    "body_captain":    ("bare", None, "#6e4423", "kawung", True, "#8c2432"),   # Gajah Mada
    "body_soldier_a":  ("bare", None, "#5d3a1e", "parang", True, None),
    "body_soldier_b":  ("bare", None, "#74482a", "kawung", True, "#31456b"),
    "body_soldier_c":  ("bare", None, "#66401f", "parang", True, None),
    "body_soldier_d":  ("bare", None, "#5d3a1e", "kawung", True, "#5a6b35"),
    "body_police":     ("bare", None, "#66401f", "kawung", True, None),
    "body_kaiser":     ("surjan", "#3a2c20", "#6e4423", "kawung", True, None),  # ratu/pejabat agung
    "body_mayor":      ("surjan", "#2e2620", "#5d3a1e", "parang", True, None),
    "body_treasurer":  ("surjan", "#4a3a26", "#66401f", "kawung", False, None),
    "body_clerk":      ("surjan", "#54402a", "#74482a", "parang", False, None),
    "body_cobbler":    ("polos", "#8a6b42", "#5d3a1e", "parang", False, None),
    "body_shopkeeper": ("kebaya", "#7a3450", "#6e4423", "kawung", False, None),
    "body_photographer": ("polos", "#5a6b4a", "#66401f", "kawung", False, None),
    "body_newsboy":    ("polos", "#a85a34", "#5d3a1e", "parang", False, None),
}
FOLK = [("polos", "#9c6b3f"), ("kebaya", "#8c4a5a"), ("bare", None), ("polos", "#6b7a4a"),
        ("kebaya", "#5a6b8c"), ("polos", "#b08a52"), ("bare", None), ("kebaya", "#7a5a8c"),
        ("polos", "#8c5a3a"), ("polos", "#5f7a6b"), ("kebaya", "#a86a4a"), ("polos", "#7a6b42")]
for i, (k, c) in enumerate(FOLK, 1):
    BODY_ART[f"body_folk_{i:02d}"] = (k, c, ["#6e4423", "#5d3a1e", "#74482a"][i % 3],
                                      "kawung" if i % 2 else "parang", False, None)

# cast name -> (head kind, head cloth, mustache, arm kind, arm cloth, body spec key)
def cast_spec(name):
    if name in ("voigt", "voigt_v3"): return ("iket", "#6e4423", True, "bare", None, "body_captain")
    if name.startswith("grenadier") or name.startswith("police"):
        return ("iket", "#5d3a1e", name[-1] in "13579", "bare", None, "body_soldier_a")
    if name in ("kaiser", "kaiser_v3"): return ("blangkon", "#4a2c14", False, "surjan", "#3a2c20", "body_kaiser")
    if name == "mayor": return ("blangkon", "#3a2c20", True, "surjan", "#2e2620", "body_mayor")
    if name == "treasurer": return ("blangkon", "#54402a", True, "surjan", "#4a3a26", "body_treasurer")
    if name == "clerk": return ("blangkon", "#66401f", False, "surjan", "#54402a", "body_clerk")
    if name == "shopkeeper": return ("sanggul", None, False, "kebaya", "#7a3450", "body_shopkeeper")
    if name == "voigt_poor": return ("iket", "#7a5a34", True, "polos", "#8a6b42", "body_cobbler")
    if name == "photographer": return ("iket", "#5a6b4a", False, "polos", "#5a6b4a", "body_photographer")
    if name == "newsboy": return ("iket", "#a85a34", False, "polos", "#a85a34", "body_newsboy")
    # crowd
    n = int(name.split("_")[1][:2]); fi = (n - 1) % 12
    k, c = FOLK[fi]
    if k == "kebaya": return ("sanggul", None, False, "kebaya", c, f"body_folk_{fi+1:02d}")
    return ("iket", "#6e4423", n % 3 == 0, "bare" if k == "bare" else "polos", c, f"body_folk_{fi+1:02d}")

def main():
    # 1) body art in kit/art_v3b (same canvas sizes)
    for art, (kind, cloth, jarik, motif, keris, sel) in BODY_ART.items():
        p = os.path.join(ROOT, "kit/art_v3b", art + ".png")
        w, h = 440, 600  # larger canvas than kit art for crisp batik
        skin = SKINS[hash(art) % len(SKINS)]
        fin(draw_body(w, h, kind, skin, cloth, jarik, motif, keris, sel), p)
        print("body art", art, w, h, kind)
    # 2) every cast dir: body/head/arm/legs (same sizes)
    cast_root = os.path.join(ROOT, "story-majapahit/cast")
    for name in sorted(os.listdir(cast_root)):
        d = os.path.join(cast_root, name)
        if not os.path.isdir(d) or name == "gags": continue
        hk, hcloth, mus, ak, acloth, bkey = cast_spec(name)
        skin = SKINS[hash(name) % len(SKINS)]
        kind, cloth, jarik, motif, keris, sel = BODY_ART[bkey]
        for fn, maker in [
            ("body.png", lambda w, h: draw_body(w, h, kind, skin, cloth, jarik, motif, keris, sel)),
            ("head.png", lambda w, h: draw_head(w, h, hk, skin, hcloth or "#5d3a1e", mus)),
            ("arm.png", lambda w, h: draw_arm(w, h, ak, skin, acloth)),
            ("v3c_arm.png", lambda w, h: draw_arm(w, h, ak, skin, acloth)),
            ("leg_l.png", lambda w, h: draw_leg(w, h, skin)),
            ("leg_r.png", lambda w, h: draw_leg(w, h, skin)),
            ("v3c_leg_l.png", lambda w, h: draw_leg(w, h, skin)),
            ("v3c_leg_r.png", lambda w, h: draw_leg(w, h, skin)),
        ]:
            p = os.path.join(d, fn)
            if os.path.exists(p):
                w, h = Image.open(p).size
                fin(maker(w, h), p)
        print("cast", name, hk, kind)
    # 3) hands: white skin -> brown skin
    for fn in os.listdir(os.path.join(ROOT, "kit/art_v3b")):
        if fn.startswith("hand_") and fn.endswith(".png"):
            p = os.path.join(ROOT, "kit/art_v3b", fn)
            import numpy as np
            im = Image.open(p).convert("RGBA"); a = np.array(im).astype(int)
            m = (a[:,:,3] > 10) & (a[:,:,0] > 200) & (a[:,:,1] > 185) & (a[:,:,2] > 160) & (a[:,:,0] - a[:,:,2] < 70)
            a[m,0], a[m,1], a[m,2] = 201, 138, 90
            Image.fromarray(a.astype("uint8")).save(p); print("hand", fn)
    props()

# ---------------------------------------------------------------- props
def props():
    A = os.path.join(ROOT, "kit/art_v3b")
    def size(n): return Image.open(os.path.join(A, n + ".png")).size
    # statue -> Gajah Mada monument on candi pedestal, arm raised (sumpah)
    w, h = size("statue"); im, d = canvas(w, h); cx = w / 2
    for i, (ww, yy, hh) in enumerate([(w*.96, h*.90, h*.10), (w*.80, h*.815, h*.09), (w*.64, h*.735, h*.085)]):
        rrect(d, [cx - ww/2, yy, cx + ww/2, yy + hh], 6, C("#8a4630" if i % 2 else "#7a3a28"), w=5)
    rrect(d, [cx - w*.26, h*.60, cx + w*.26, h*.74], 6, C("#8a4630"), w=5)
    rrect(d, [cx - w*.20, h*.635, cx + w*.20, h*.705], 4, C("#c9a24a"), w=4)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(w * .058) * S)
        d.text((cx * S, h * .67 * S), "GAJAH MADA", font=f, fill=C("#3a2410"), anchor="mm")
    except Exception: pass
    body = draw_body(int(w*.62), int(h*.30), "bare", SKINS[0], None, "#6e4423", "kawung", True, "#8c2432")
    im.alpha_composite(body.resize((int(w*.62)*S, int(h*.30)*S), Image.LANCZOS), (int((cx-w*.31)*S), int(h*.315*S)))
    head = draw_head(510, 405, "iket", SKINS[0], "#6e4423", True)
    im.alpha_composite(head.resize((int(w*.52)*S, int(w*.52*405/510)*S), Image.LANCZOS),
                       (int((cx-w*.26)*S), int(h*.115*S)))
    # raised right arm + resting left arm
    line(d, [(cx + w*.24, h*.36), (cx + w*.40, h*.20), (cx + w*.44, h*.10)], C(SKINS[0]), w=int(w*.075))
    ell(d, [cx + w*.385, h*.055, cx + w*.495, h*.125], C(SKINS[0]), w=5)
    line(d, [(cx - w*.24, h*.36), (cx - w*.34, h*.52)], C(SKINS[0]), w=int(w*.075))
    ell(d, [cx - w*.395, h*.50, cx - w*.285, h*.565], C(SKINS[0]), w=5)
    fin(im, os.path.join(A, "statue.png")); print("prop statue")
    # throne -> singgasana kayu ukir with gunungan back
    w, h = size("throne"); im, d = canvas(w, h); cx = w / 2
    poly(d, [(cx, h*.02), (cx + w*.30, h*.30), (cx + w*.36, h*.62), (cx - w*.36, h*.62), (cx - w*.30, h*.30)], C("#5d3a1e"))
    poly(d, [(cx, h*.09), (cx + w*.22, h*.32), (cx + w*.27, h*.60), (cx - w*.27, h*.60), (cx - w*.22, h*.32)], C("#7a2430"))
    ell(d, [cx - w*.10, h*.16, cx + w*.10, h*.16 + w*.20], C("#d4a23c"), w=5)
    rrect(d, [cx - w*.34, h*.60, cx + w*.34, h*.72], 10, C("#8c2f3a"), w=6)
    for sx in (-1, 1):
        rrect(d, [cx + sx*w*.40 - w*.07, h*.52, cx + sx*w*.40 + w*.07, h*.86], 8, C("#5d3a1e"), w=6)
        ell(d, [cx + sx*w*.40 - w*.085, h*.46, cx + sx*w*.40 + w*.085, h*.46 + w*.17], C("#c9a24a"), w=5)
        rrect(d, [cx + sx*w*.30 - w*.05, h*.72, cx + sx*w*.30 + w*.05, h*.98], 6, C("#4a2c14"), w=5)
    fin(im, os.path.join(A, "throne.png")); print("prop throne")
    # armchair -> kursi kayu ukir
    w, h = size("armchair"); im, d = canvas(w, h); cx = w / 2
    rrect(d, [cx - w*.34, h*.06, cx + w*.34, h*.62], 26, C("#5d3a1e"), w=7)
    rrect(d, [cx - w*.26, h*.14, cx + w*.26, h*.58], 20, C("#7a2430"), w=5)
    ell(d, [cx - w*.11, h*.20, cx + w*.11, h*.20 + w*.22], C("#c9a24a"), w=5)
    rrect(d, [cx - w*.38, h*.60, cx + w*.38, h*.74], 12, C("#8c2f3a"), w=6)
    for sx in (-1, 1):
        rrect(d, [cx + sx*w*.42 - w*.07, h*.48, cx + sx*w*.42 + w*.07, h*.80], 10, C("#5d3a1e"), w=6)
        rrect(d, [cx + sx*w*.32 - w*.045, h*.74, cx + sx*w*.32 + w*.045, h*.98], 6, C("#4a2c14"), w=5)
    fin(im, os.path.join(A, "armchair.png")); print("prop armchair")
    # drum / drum_b -> kendang
    for nm in ("drum", "drum_b"):
        if not os.path.exists(os.path.join(A, nm + ".png")): continue
        w, h = size(nm); im, d = canvas(w, h)
        poly(d, [(w*.06, h*.22), (w*.94, h*.30), (w*.94, h*.72), (w*.06, h*.80)], C("#8a5a30"))
        ell(d, [w*.0, h*.16, w*.16, h*.86], C("#e8dcc0"), w=6)
        ell(d, [w*.86, h*.24, w*1.0, h*.78], C("#e8dcc0"), w=6)
        for i in range(6):
            x = w * (.16 + i * .135)
            line(d, [(x, h*.24 + i*h*.012), (x + w*.07, h*.76 - i*h*.01)], C("#4a2c14"), w=4)
            line(d, [(x, h*.76 - i*h*.01), (x + w*.07, h*.24 + i*h*.012)], C("#4a2c14"), w=4)
        fin(im, os.path.join(A, nm + ".png")); print("prop", nm)
    # barrel -> gentong tanah liat
    w, h = size("barrel"); im, d = canvas(w, h); cx = w / 2
    poly(d, [(cx - w*.26, h*.10), (cx + w*.26, h*.10), (cx + w*.44, h*.42), (cx + w*.36, h*.94),
             (cx - w*.36, h*.94), (cx - w*.44, h*.42)], C("#9c5a38"))
    ell(d, [cx - w*.28, h*.04, cx + w*.28, h*.17], C("#7a4230"), w=6)
    ell(d, [cx - w*.20, h*.065, cx + w*.20, h*.145], C("#3a2418"), w=4)
    for yy in (.38, .58, .78):
        d.arc([(cx - w*.45) * S, (h*yy - h*.10) * S, (cx + w*.45) * S, (h*yy + h*.10) * S], 15, 165,
              fill=C("#6e3a24"), width=5 * S)
    fin(im, os.path.join(A, "barrel.png")); print("prop gentong")
    # bench -> bangku bambu
    w, h = size("bench"); im, d = canvas(w, h)
    for i in range(4):
        rrect(d, [w*.04, h*(.30 + i*.11), w*.96, h*(.38 + i*.11)], 8, C("#c8a165"), w=5)
    for sx in (.14, .86):
        rrect(d, [w*sx - w*.035, h*.72, w*sx + w*.035, h*.98], 6, C("#a9825e"), w=5)
        line(d, [(w*sx, h*.74), (w*sx, h*.96)], C("#7a5a34"), w=3)
    fin(im, os.path.join(A, "bench.png")); print("prop bangku")
    # lamp_post -> obor bambu
    w, h = size("lamp_post"); im, d = canvas(w, h); cx = w / 2
    rrect(d, [cx - w*.05, h*.30, cx + w*.05, h*.99], 6, C("#8a6b42"), w=5)
    poly(d, [(cx - w*.17, h*.30), (cx + w*.17, h*.30), (cx + w*.10, h*.13), (cx - w*.10, h*.13)], C("#5d3a1e"))
    poly(d, [(cx, h*.005), (cx + w*.15, h*.10), (cx + w*.06, h*.17), (cx - w*.06, h*.17), (cx - w*.15, h*.10)], C("#e8842c"))
    poly(d, [(cx, h*.045), (cx + w*.08, h*.115), (cx - w*.08, h*.115)], C("#f2c14e"))
    fin(im, os.path.join(A, "lamp_post.png")); print("prop obor")
    # musket -> tombak
    w, h = size("musket"); im, d = canvas(w, h); cx = w / 2
    rrect(d, [cx - w*.07, h*.20, cx + w*.07, h*.99], 4, C("#7a4a26"), w=4)
    poly(d, [(cx, h*.005), (cx + w*.30, h*.13), (cx + w*.10, h*.22), (cx - w*.10, h*.22), (cx - w*.30, h*.13)], C("#b8bcc2"))
    line(d, [(cx, h*.02), (cx, h*.21)], C("#6a6e74"), w=3)
    rrect(d, [cx - w*.16, h*.21, cx + w*.16, h*.26], 4, C("#c9a24a"), w=4)
    fin(im, os.path.join(A, "musket.png")); print("prop tombak")
    # camera_tripod -> easel lukisan gunungan
    w, h = size("camera_tripod"); im, d = canvas(w, h); cx = w / 2
    line(d, [(cx - w*.34, h*.99), (cx, h*.08)], C("#7a4a26"), w=int(w*.035))
    line(d, [(cx + w*.34, h*.99), (cx, h*.08)], C("#7a4a26"), w=int(w*.035))
    line(d, [(cx, h*.30), (cx, h*.99)], C("#5d3a1e"), w=int(w*.03))
    rrect(d, [cx - w*.36, h*.12, cx + w*.36, h*.58], 8, C("#efe4cc"), w=7)
    poly(d, [(cx, h*.17), (cx + w*.20, h*.40), (cx + w*.24, h*.54), (cx - w*.24, h*.54), (cx - w*.20, h*.40)], C("#31456b"))
    ell(d, [cx - w*.08, h*.26, cx + w*.08, h*.26 + w*.16], C("#d4a23c"), w=4)
    fin(im, os.path.join(A, "camera_tripod.png")); print("prop easel")
    # newspaper_stack -> tumpukan lontar
    if os.path.exists(os.path.join(A, "newspaper_stack.png")):
        w, h = size("newspaper_stack"); im, d = canvas(w, h)
        for i in range(6):
            yy = h * (.16 + i * .13)
            rrect(d, [w*.06 + (i % 2) * w*.03, yy, w*.94 - (i % 2) * w*.02, yy + h*.11], 8, C("#d9c49a"), w=5)
            line(d, [(w*.16, yy + h*.055), (w*.84, yy + h*.055)], C("#8a6b42"), w=3)
        fin(im, os.path.join(A, "newspaper_stack.png")); print("prop lontar stack")

if __name__ == "__main__":
    main()
