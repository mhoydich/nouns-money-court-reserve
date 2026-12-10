#!/usr/bin/env python3
"""
NOUNS MONEY ARCHIVE — 2x-Supersampled Mathematical Intaglio & Guilloche Press
Renders high-detail 1344x756 (from 2688x1512 supersampled canvas) collector notes for:
  1. BADDIES — Los Angeles Court Royalty Scrip (CC0 Cherry Noun + Rose-Gold Lacework)
  2. COURT FIRE — Hands Battle Reserve (CC0 Erupting Volcano Noun + Charred Carbon & Magma Guilloche)
  3. CANDY CRUSH SET — Sugar Crush Sweet Spot Reserve (CC0 Cotton Candy Noun + Glossy Gummy Jewels & Candy-Cane Foil)
  4. TREASURE ISLAND x AI PANTHEON — Frontier Doubloon (CC0 Pirate Ship Noun + Antique Nautical Chart + ANTIGRAVITY / CLAUDE / CHATGPT Crests)
  5. NOGGLES-FREE COLLECTOR REVERSE: Dark Side Cosmic Prism & LA Griffith Astrolabe Reverse (Zero Noggles, Pure Fine-Art Intaglio + Baroque QR + Serial + Series)
"""
import hashlib
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
REFS_DIR = "/home/antigravity/dink-currency/nouns_refs"
OUT_DIR = "/home/antigravity/dink-currency/editions"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def fnt(path, sz):
    return ImageFont.truetype(path, sz)

def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def load_transparent_noun(png_name, target_px):
    """Loads 1024x1024 CC0 Noun PNG and keys out its flat top-left background color cleanly."""
    im = Image.open(os.path.join(REFS_DIR, png_name)).convert("RGBA")
    bg = im.getpixel((4, 4))
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if (r, g, b) == (bg[0], bg[1], bg[2]):
                px[x, y] = (0, 0, 0, 0)
    return im.resize((target_px, target_px), Image.NEAREST)

def add_paper_grain(im, strength=7, seed=42):
    """Subtle cotton-linen banknote fiber texture."""
    rng = random.Random(seed)
    w, h = im.size
    gw, gh = w // 4, h // 4
    noise = Image.new("L", (gw, gh))
    nd = noise.load()
    for y in range(gh):
        for x in range(gw):
            nd[x, y] = 128 + rng.randint(-strength, strength)
    noise = noise.resize((w, h), Image.BILINEAR)
    # Apply subtle brightness modulation
    rgb = im.convert("RGB")
    from PIL import ImageChops
    # Center around 128 -> soft overlay
    overlay = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(rgb, ImageChops.multiply(rgb, overlay), 0.06).convert("RGBA")

def draw_wave_blanket(draw, W, H, y_center, amp1, amp2, freq1, freq2, lines, spacing, color_rgba, width=2):
    """True banknote engraving lathe wave blanket (phase-shifted harmonic sine mesh)."""
    for idx in range(-lines // 2, lines // 2 + 1):
        phase = idx * 0.11
        y_base = y_center + idx * spacing
        pts = []
        for x in range(0, W + 16, 16):
            t = x / W
            y = (
                y_base
                + amp1 * math.sin(t * math.pi * freq1 + phase)
                + amp2 * math.cos(t * math.pi * freq2 - phase * 1.4)
            )
            pts.append((x, y))
        draw.line(pts, fill=color_rgba, width=width)

def draw_hypotrochoid(draw, cx, cy, R, r, d_off, loops, color_rgba, steps=1400, width=2):
    pts = []
    for i in range(steps + 1):
        t = (i / steps) * loops * 2 * math.pi
        x = cx + (R - r) * math.cos(t) + d_off * math.cos(((R - r) / r) * t)
        y = cy + (R - r) * math.sin(t) - d_off * math.sin(((R - r) / r) * t)
        pts.append((x, y))
    draw.line(pts, fill=color_rgba, width=width)

def draw_corner_rosette(draw, cx, cy, rad, denom_str, bg_hex, ink_hex, accent_hex):
    draw_hypotrochoid(draw, cx, cy, rad, rad * 0.22, rad * 0.34, 11, hex_rgba(accent_hex, 190), steps=700, width=3)
    draw.ellipse([cx - rad * 0.72, cy - rad * 0.72, cx + rad * 0.72, cy + rad * 0.72],
                 fill=hex_rgba(bg_hex, 248), outline=hex_rgba(ink_hex, 255), width=6)
    draw.ellipse([cx - rad * 0.62, cy - rad * 0.62, cx + rad * 0.62, cy + rad * 0.62],
                 outline=hex_rgba(accent_hex, 220), width=3)
    f_sz = 92 if len(denom_str) <= 2 else 74
    f_num = fnt(FONT_SERIF, f_sz)
    bb = draw.textbbox((0, 0), denom_str, font=f_num)
    draw.text((cx - (bb[2] - bb[0]) / 2, cy - (bb[3] - bb[1]) / 2 - 10), denom_str, font=f_num, fill=hex_rgba(ink_hex))

def draw_pickleball_emblem(draw, cx, cy, rad, ball_hex, hole_hex, rim_hex):
    draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=hex_rgba(ball_hex), outline=hex_rgba(rim_hex), width=4)
    holes = [(0, 0, 0.14)]
    for k in range(6):
        a = k * math.pi / 3 + 0.2
        holes.append((math.cos(a) * 0.42, math.sin(a) * 0.42, 0.11))
    for k in range(10):
        a = k * math.pi / 5
        holes.append((math.cos(a) * 0.72, math.sin(a) * 0.72, 0.075))
    for hx, hy, hr in holes:
        rr = rad * hr
        draw.ellipse([cx + hx * rad - rr, cy + hy * rad - rr, cx + hx * rad + rr, cy + hy * rad + rr], fill=hex_rgba(hole_hex))

def draw_holo_foil_strip(im, x0, strip_w, palette_stops, ink_hex, motif="balls", badge_text="2027"):
    W, H = im.size
    strip = Image.new("RGBA", (strip_w, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    n_stops = len(palette_stops)
    for y in range(H):
        t = (y / H) * (n_stops - 1)
        idx = min(n_stops - 2, int(t))
        frac = t - idx
        c1 = hex_rgba(palette_stops[idx])
        c2 = hex_rgba(palette_stops[idx + 1])
        # Shimmer ripple
        sh = int(22 * math.sin(y * 0.028))
        r = max(0, min(255, int(c1[0] + (c2[0] - c1[0]) * frac + sh)))
        g = max(0, min(255, int(c1[1] + (c2[1] - c1[1]) * frac + sh)))
        b = max(0, min(255, int(c1[2] + (c2[2] - c1[2]) * frac + sh)))
        sd.line([(0, y), (strip_w, y)], fill=(r, g, b, 238))

    if motif == "candy":
        # Diagonal candy-cane holographic shimmer stripes
        for k in range(-H, H + strip_w, 64):
            sd.polygon([(0, k), (strip_w, k + 42), (strip_w, k + 68), (0, k + 26)], fill=(255, 255, 255, 88))

    sd.line([(0, 0), (0, H)], fill=hex_rgba(ink_hex), width=5)
    sd.line([(strip_w - 3, 0), (strip_w - 3, H)], fill=hex_rgba(ink_hex), width=5)

    cx = strip_w // 2
    f_b = fnt(FONT_MONO, 24)
    for idx_m in range(7):
        cy = 125 + idx_m * 210
        if idx_m % 2 == 0:
            draw_pickleball_emblem(sd, cx, cy, 44, "#ffffff", ink_hex, "#111827")
        else:
            bb = sd.textbbox((0, 0), badge_text, font=f_b)
            tw = bb[2] - bb[0]
            sd.rounded_rectangle([cx - tw // 2 - 12, cy - 22, cx + tw // 2 + 12, cy + 22], radius=10, fill=(17, 24, 39, 210))
            sd.text((cx - tw // 2, cy - 15), badge_text, font=f_b, fill=(255, 255, 255, 250))
    im.alpha_composite(strip, (x0, 0))

def draw_baroque_qr_seal(draw, x0, y0, box_sz, seed_str, frame_hex, gold_hex, bg_hex):
    pad = 26
    draw.rounded_rectangle([x0 - pad, y0 - pad, x0 + box_sz + pad, y0 + box_sz + pad],
                           radius=24, fill=hex_rgba(bg_hex), outline=hex_rgba(gold_hex), width=7)
    draw.rounded_rectangle([x0 - pad + 10, y0 - pad + 10, x0 + box_sz + pad - 10, y0 + box_sz + pad - 10],
                           radius=16, outline=hex_rgba(frame_hex), width=3)
    draw.rounded_rectangle([x0, y0, x0 + box_sz, y0 + box_sz], radius=10, fill=(255, 255, 255, 255), outline=hex_rgba(frame_hex), width=3)

    digest = hashlib.sha256(seed_str.encode()).digest()
    bits = int.from_bytes(digest, "big")
    N = 19
    cell = box_sz / (N + 2)
    for r in range(N):
        for c in range(N):
            ftl = r < 5 and c < 5
            ftr = r < 5 and c >= N - 5
            fbl = r >= N - 5 and c < 5
            if ftl or ftr or fbl:
                lr = r if r < 5 else r - (N - 5)
                lc = c if c < 5 else c - (N - 5)
                on = lr in (0, 4) or lc in (0, 4) or (lr in (1, 2, 3) and lc in (1, 2, 3) and not (lr in (1, 3) and lc in (1, 3) and (lr + lc) % 2 == 1 and False))
                on = lr in (0, 4) or lc in (0, 4) or (1 <= lr <= 3 and 1 <= lc <= 3 and not (lr in (1, 3) and lc in (1, 3))) or (lr == 2 and lc == 2)
                # Standard crisp 5x5 finder pattern: outer ring 0/4, inner white ring 1/3, solid 2,2 center!
                on = (lr in (0, 4) or lc in (0, 4)) or (lr == 2 and lc == 2)
            else:
                on = ((bits >> ((r * N + c) % 256)) & 1) == 1
            if on:
                px = x0 + (c + 1) * cell
                py = y0 + (r + 1) * cell
                draw.rectangle([px, py, px + cell * 0.9, py + cell * 0.9], fill=(17, 24, 39, 255))

def build_edition_note(spec):
    W, H = 2688, 1512  # 2x Supersampled!
    im = Image.new("RGBA", (W, H), hex_rgba(spec["paper"]))
    im = add_paper_grain(im, strength=8, seed=spec["seed"])
    d = ImageDraw.Draw(im)

    ink = spec["ink"]
    acc = spec["accent"]
    sec = spec["secondary"]
    dark = spec.get("dark", False)

    # Diagonal carbon or silk twill background lattice
    lat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lat)
    step = 26 if dark else 30
    c_lat1 = hex_rgba(ink, 28 if not dark else 42)
    c_lat2 = hex_rgba(acc, 24 if not dark else 36)
    for k in range(-H, W + H, step):
        ld.line([(k, 0), (k + H, H)], fill=c_lat1, width=2)
        ld.line([(k, H), (k + H, 0)], fill=c_lat2, width=2)

    # Multi-harmonic intaglio wave blankets
    draw_wave_blanket(ld, W, H, H * 0.36, 95, 42, 3.0, 7.0, 34, 15, hex_rgba(acc, 55), width=2)
    draw_wave_blanket(ld, W, H, H * 0.66, 88, 38, 2.5, 6.0, 34, 15, hex_rgba(sec, 55), width=2)

    # Theme-specific fine-art motifs!
    theme = spec["theme"]
    if theme == "candy":
        # Glossy translucent gummy spheres & lemon-drop diamonds woven into the guilloche!
        gummies = [
            (480, 520, 78, "#ec4899"), (590, 960, 64, "#a3e635"), (1680, 470, 82, "#38bdf8"),
            (1820, 980, 72, "#facc15"), (1540, 760, 58, "#c084fc"), (680, 380, 52, "#fb923c")
        ]
        for gx, gy, gr, gc in gummies:
            ld.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=hex_rgba(gc, 165), outline=hex_rgba("#ffffff", 220), width=5)
            ld.ellipse([gx - gr * 0.55, gy - gr * 0.65, gx - gr * 0.1, gy - gr * 0.25], fill=(255, 255, 255, 190))
    elif theme == "treasure":
        # Nautical compass rose, Pacific latitude/longitude graticule, dotted X-marks-the-Kitchen island trail, & 3 AI Navigator Seals!
        for mx in range(320, W - 320, 260):
            ld.line([(mx, 140), (mx, H - 140)], fill=hex_rgba(ink, 45), width=2)
        for my in range(240, H - 200, 220):
            ld.line([(160, my), (W - 160, my)], fill=hex_rgba(ink, 45), width=2)
        # Dotted treasure trail curving from left to X on right court!
        trail_pts = []
        for idx_t in range(28):
            tt = idx_t / 27
            tx = 360 + tt * 1580
            ty = H * 0.52 + 230 * math.sin(tt * math.pi * 2.2)
            ld.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=hex_rgba("#991b1b", 210))
        # Red Pirate X at target
        xx, xy = 1860, int(H * 0.52 + 230 * math.sin(math.pi * 2.2))
        ld.line([(xx - 34, xy - 34), (xx + 34, xy + 34)], fill=hex_rgba("#b91c1c", 235), width=12)
        ld.line([(xx - 34, xy + 34), (xx + 34, xy - 34)], fill=hex_rgba("#b91c1c", 235), width=12)
    elif theme == "fire":
        # Rising ember & solar-flare hypotrochoid rings
        draw_hypotrochoid(ld, 1140, H // 2, 540, 84, 150, 14, hex_rgba("#ef4444", 125), steps=1600, width=4)
        draw_hypotrochoid(ld, 1140, H // 2, 470, 68, 120, 14, hex_rgba("#f59e0b", 135), steps=1600, width=3)
    elif theme == "baddies":
        # Rose-gold diamond filigree lace & twin spirograph medallions
        draw_hypotrochoid(ld, 1140, H // 2, 520, 92, 165, 16, hex_rgba("#f472b6", 135), steps=1600, width=3)
        draw_hypotrochoid(ld, 1740, H // 2, 300, 52, 95, 12, hex_rgba("#fb7185", 115), steps=1200, width=3)

    im.alpha_composite(lat)
    d = ImageDraw.Draw(im)

    # Outer Intricate Intaglio Frame
    d.rectangle([56, 56, W - 56, H - 56], outline=hex_rgba(ink), width=12)
    d.rectangle([78, 78, W - 78, H - 78], outline=hex_rgba(acc), width=5)
    d.rectangle([96, 96, W - 96, H - 96], outline=hex_rgba(ink), width=3)

    # Central CC0 Noun Portrait Medallion (x_center = 1080)
    mcx, mcy = 1080, H // 2 + 12
    draw_hypotrochoid(d, mcx, mcy, 470, 95, 145, 12, hex_rgba(acc, 180), steps=1400, width=4)
    d.ellipse([mcx - 390, mcy - 390, mcx + 390, mcy + 390], fill=hex_rgba(spec["medallion_bg"]), outline=hex_rgba(acc), width=12)
    d.ellipse([mcx - 366, mcy - 366, mcx + 366, mcy + 366], outline=hex_rgba(ink), width=5)
    draw_hypotrochoid(d, mcx, mcy, 345, 65, 98, 10, hex_rgba(ink, 95), steps=1000, width=2)

    noun_im = load_transparent_noun(spec["noun_png"], 576)  # Exact 18x integer pixel scale (32 * 18 = 576)
    im.alpha_composite(noun_im, (mcx - 288, mcy - 270))
    d = ImageDraw.Draw(im)

    # Right Side Decorative Crest / Navigator Seals (before Holo Foil Strip at x=2120)
    if theme == "treasure":
        # Three Engraved AI Navigator Houses: ANTIGRAVITY, CLAUDE, CHATGPT!
        houses = [
            ("ANTIGRAVITY", "ORBITAL COMPASS HOUSE", 435, "#d97706"),
            ("CLAUDE", "SUNBURST ASTROLABE MINT", 765, "#b45309"),
            ("CHATGPT", "EMERALD HEX-KNOT GUILD", 1095, "#065f46"),
        ]
        for h_name, h_sub, hy, h_col in houses:
            hx = 1775
            d.rounded_rectangle([hx - 235, hy - 112, hx + 235, hy + 112], radius=26,
                                fill=hex_rgba(spec["paper"], 242), outline=hex_rgba(ink), width=5)
            d.rounded_rectangle([hx - 223, hy - 100, hx + 223, hy + 100], radius=18,
                                outline=hex_rgba(h_col), width=3)
            draw_hypotrochoid(d, hx - 148, hy, 64, 15, 25, 8, hex_rgba(h_col, 220), steps=360, width=3)
            d.text((hx - 62, hy - 52), h_name, font=fnt(FONT_SERIF, 38), fill=hex_rgba(ink))
            d.text((hx - 62, hy + 8), h_sub, font=fnt(FONT_MONO, 20), fill=hex_rgba(h_col))
    else:
        # Elegant Right-Center Intaglio Seal & Callout
        scx, scy = 1785, H // 2 + 20
        draw_hypotrochoid(d, scx, scy, 235, 48, 82, 12, hex_rgba(acc, 210), steps=900, width=4)
        d.ellipse([scx - 165, scy - 165, scx + 165, scy + 165], fill=hex_rgba(spec["paper"], 235), outline=hex_rgba(ink), width=6)
        draw_pickleball_emblem(d, scx, scy - 26, 68, acc, spec["paper"], ink)
        f_tag = fnt(FONT_BOLD if False else FONT_SANS, 28)
        t_lbl = spec["seal_label"]
        tbb = d.textbbox((0, 0), t_lbl, font=f_tag)
        d.text((scx - (tbb[2] - tbb[0]) / 2, scy + 62), t_lbl, font=f_tag, fill=hex_rgba(ink))

    # Left Serial & Reserve Seal
    d.text((235, 420), spec["serial"], font=fnt(FONT_MONO, 44), fill=hex_rgba(spec["serial_color"]))
    d.text((235, 482), spec["sub_left"], font=fnt(FONT_MONO, 25), fill=hex_rgba(ink))
    draw_hypotrochoid(d, 435, 845, 165, 36, 62, 10, hex_rgba(ink, 155), steps=700, width=3)
    draw_pickleball_emblem(d, 435, 845, 62, sec, spec["paper"], ink)
    d.text((235, 1075), spec["serial"], font=fnt(FONT_MONO, 44), fill=hex_rgba(spec["serial_color"]))

    # Vertical Holographic Foil Strip on Right
    draw_holo_foil_strip(im, 2110, 136, spec["foil_stops"], ink, motif="candy" if theme == "candy" else "balls", badge_text=spec["foil_badge"])
    d = ImageDraw.Draw(im)

    # Top & Bottom Banners
    f_top = fnt(FONT_SERIF, 58)
    top_txt = spec["top_banner"]
    tbb = d.textbbox((0, 0), top_txt, font=f_top)
    tw = tbb[2] - tbb[0]
    d.rounded_rectangle([W // 2 - tw // 2 - 58, 108, W // 2 + tw // 2 + 58, 216],
                        radius=24, fill=hex_rgba(spec["banner_bg"]), outline=hex_rgba(acc), width=6)
    d.text((W // 2 - tw // 2, 126), top_txt, font=f_top, fill=hex_rgba(spec["banner_fg"]))

    f_bot = fnt(FONT_SANS, 34)
    bot_txt = spec["bottom_banner"]
    bbb = d.textbbox((0, 0), bot_txt, font=f_bot)
    bw = bbb[2] - bbb[0]
    d.rounded_rectangle([W // 2 - bw // 2 - 48, H - 202, W // 2 + bw // 2 + 48, H - 114],
                        radius=20, fill=hex_rgba(spec["banner_bg"]), outline=hex_rgba(acc), width=5)
    d.text((W // 2 - bw // 2, H - 180), bot_txt, font=f_bot, fill=hex_rgba(spec["banner_fg"]))

    # Four Corner Denomination Rosettes
    denom_s = str(spec["denom"])
    for rcx, rcy in [(224, 224), (W - 224, 224), (224, H - 224), (W - 224, H - 224)]:
        draw_corner_rosette(d, rcx, rcy, 150, denom_s, spec["paper"], ink, acc)

    # Downsample 2x -> Razor-sharp anti-aliased 1344x756!
    final = im.convert("RGB").resize((1344, 756), Image.LANCZOS)
    out_art = os.path.join(ARTIFACT_DIR, spec["filename"])
    out_loc = os.path.join(OUT_DIR, spec["filename"])
    final.save(out_art, quality=94)
    final.save(out_loc, quality=94)
    print("Saved edition:", spec["filename"])

# =============================================================================
# RENDER THE 4 REMAINING COLLECTOR EDITIONS AT 2X SUPERSAMPLED INTAGLIO QUALITY
# =============================================================================
EDITIONS = [
    {
        "filename": "edition_team_baddies_2027.jpg",
        "theme": "baddies",
        "seed": 101,
        "denom": 100,
        "noun_png": "ed_baddies.png",
        "paper": "#1c1219",
        "medallion_bg": "#2b1924",
        "ink": "#fce7f3",
        "accent": "#f472b6",
        "secondary": "#fb7185",
        "serial": "BAD-2027-LA-099",
        "serial_color": "#f9a8d4",
        "sub_left": "LOS ANGELES · WESTSIDE ROYALTY",
        "seal_label": "BADDIES",
        "top_banner": "BADDIES · COURT ROYALTY SCRIP",
        "bottom_banner": "SERVE LOOKS · TAKE THE POT · LOS ANGELES, CA",
        "banner_bg": "#2b1924",
        "banner_fg": "#fbcfe8",
        "foil_stops": ["#f9a8d4", "#fdf2f8", "#f43f5e", "#e879f9", "#fde047", "#f9a8d4"],
        "foil_badge": "LA",
        "dark": True,
    },
    {
        "filename": "edition_team_court_fire_2027.jpg",
        "theme": "fire",
        "seed": 202,
        "denom": 50,
        "noun_png": "ed_courtfire.png",
        "paper": "#14110f",
        "medallion_bg": "#231915",
        "ink": "#fef3c7",
        "accent": "#f97316",
        "secondary": "#ef4444",
        "serial": "CFR-2027-999F",
        "serial_color": "#fb923c",
        "sub_left": "THERMONUCLEAR HANDS BATTLE",
        "seal_label": "COURT FIRE",
        "top_banner": "COURT FIRE · HANDS BATTLE NOTE",
        "bottom_banner": "HEAT IN THE KITCHEN · EL SEGUNDO & LOS ANGELES",
        "banner_bg": "#27150e",
        "banner_fg": "#fde68a",
        "foil_stops": ["#fbbf24", "#ef4444", "#fde047", "#f97316", "#fca5a5", "#fbbf24"],
        "foil_badge": "FIRE",
        "dark": True,
    },
    {
        "filename": "edition_candy_crush_2027.jpg",
        "theme": "candy",
        "seed": 303,
        "denom": 25,
        "noun_png": "ed_candycrush.png",
        "paper": "#fff5fb",
        "medallion_bg": "#ffffff",
        "ink": "#831843",
        "accent": "#ec4899",
        "secondary": "#06b6d4",
        "serial": "CND-2027-777S",
        "serial_color": "#db2777",
        "sub_left": "SPUN-SUGAR & SOUR GUMMY MINT",
        "seal_label": "SWEET SPOT",
        "top_banner": "SUGAR CRUSH · SWEET SPOT RESERVE",
        "bottom_banner": "CANDY COURT COLLECTOR EDITION · SERIES 2027",
        "banner_bg": "#9d174d",
        "banner_fg": "#fdf2f8",
        "foil_stops": ["#f472b6", "#38bdf8", "#fde047", "#a3e635", "#c084fc", "#f472b6"],
        "foil_badge": "SWEET",
        "dark": False,
    },
    {
        "filename": "edition_treasure_island_ai_2027.jpg",
        "theme": "treasure",
        "seed": 404,
        "denom": 500,
        "noun_png": "ed_treasure_ai.png",
        "paper": "#f6eedb",
        "medallion_bg": "#efe2c4",
        "ink": "#291d12",
        "accent": "#b45309",
        "secondary": "#0f766e",
        "serial": "TI-AI-2027-CA",
        "serial_color": "#991b1b",
        "sub_left": "33.9192° N · PACIFIC ARCHIPELAGO",
        "seal_label": "DOUBLOON",
        "top_banner": "TREASURE ISLAND · FRONTIER AI DOUBLOON",
        "bottom_banner": "ANTIGRAVITY · CLAUDE · CHATGPT · X MARKS THE KITCHEN",
        "banner_bg": "#291d12",
        "banner_fg": "#fde68a",
        "foil_stops": ["#fbbf24", "#fef3c7", "#d97706", "#5eead4", "#fde68a", "#fbbf24"],
        "foil_badge": "500",
        "dark": False,
    },
]

for ed in EDITIONS:
    build_edition_note(ed)

# =============================================================================
# ALSO RENDER A DARK-OBSIDIAN NOGGLES-FREE REVERSE BACK FOR DARK EDITIONS
# (Pink Floyd / Baddies / Court Fire / 100 Sovereign — STRICTLY ZERO NOGGLES!)
# =============================================================================
def build_dark_prism_reverse():
    W, H = 2688, 1512
    im = Image.new("RGBA", (W, H), hex_rgba("#0d0f14"))
    im = add_paper_grain(im, strength=7, seed=808)
    lat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lat)

    # Cosmic guilloche wave field
    rainbow = ["#ef4444", "#f97316", "#eab308", "#22c55e", "#06b6d4", "#6366f1", "#d946ef"]
    for idx_c, r_hex in enumerate(rainbow):
        draw_wave_blanket(ld, W, H, H * 0.30 + idx_c * 95, 78, 32, 2.5, 5.5, 10, 12, hex_rgba(r_hex, 85), width=2)

    # Giant sacred-geometry Griffith-Observatory celestial astrolabe in center (NO NOGGLES!)
    cx, cy = W // 2 - 120, H // 2 + 20
    draw_hypotrochoid(ld, cx, cy, 520, 110, 185, 16, hex_rgba("#fde68a", 150), steps=1800, width=3)
    draw_hypotrochoid(ld, cx, cy, 380, 72, 125, 14, hex_rgba("#38bdf8", 145), steps=1600, width=3)
    draw_hypotrochoid(ld, cx, cy, 240, 48, 82, 12, hex_rgba("#f472b6", 155), steps=1200, width=3)

    # Architectural Los Angeles Observatory Dome + Floodlit Night Court Silhouette (No characters, no glasses!)
    ld.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=hex_rgba("#111827", 235), outline=hex_rgba("#fde68a", 235), width=6)
    # Perspective pickleball court engraved inside celestial compass
    pts_court = [(cx - 145, cy + 68), (cx + 145, cy + 68), (cx + 96, cy - 52), (cx - 96, cy - 52)]
    ld.polygon(pts_court, fill=hex_rgba("#1e293b", 220), outline=hex_rgba("#fde68a", 240))
    ld.line([(cx - 122, cy + 6), (cx + 122, cy + 6)], fill=hex_rgba("#38bdf8", 255), width=5)
    ld.line([(cx, cy - 52), (cx, cy + 68)], fill=hex_rgba("#fde68a", 200), width=3)
    # Celestial meridian rings
    ld.arc([cx - 175, cy - 175, cx + 175, cy + 175], 195, 345, fill=hex_rgba("#fde68a", 220), width=4)
    im.alpha_composite(lat)

    d = ImageDraw.Draw(im)
    d.rectangle([56, 56, W - 56, H - 56], outline=hex_rgba("#fde68a"), width=10)
    d.rectangle([78, 78, W - 78, H - 78], outline=hex_rgba("#38bdf8"), width=4)
    d.rectangle([94, 94, W - 94, H - 94], outline=hex_rgba("#fde68a"), width=2)

    # Left Polymer Geodesic Pickleball Constellation Window (NO glasses!)
    d.rounded_rectangle([180, 290, 560, 1220], radius=48, fill=(30, 41, 59, 175), outline=hex_rgba("#fde68a"), width=5)
    draw_pickleball_emblem(d, 370, 560, 118, "#1e293b", "#fde68a", "#38bdf8")
    d.text((228, 745), "SERIES 2027", font=fnt(FONT_MONO, 34), fill=hex_rgba("#fde68a"))
    d.text((228, 800), "LOS ANGELES", font=fnt(FONT_MONO, 30), fill=hex_rgba("#bae6fd"))
    d.text((228, 845), "EL SEGUNDO", font=fnt(FONT_MONO, 30), fill=hex_rgba("#bae6fd"))
    d.text((228, 910), "33.9192° N", font=fnt(FONT_MONO, 26), fill=hex_rgba("#94a3b8"))
    d.text((228, 950), "118.4165° W", font=fnt(FONT_MONO, 26), fill=hex_rgba("#94a3b8"))
    d.text((228, 1030), "EDITION NO.", font=fnt(FONT_MONO, 24), fill=hex_rgba("#fde68a"))
    d.text((228, 1070), "NM-27-00108", font=fnt(FONT_MONO, 32), fill=(255, 255, 255, 255))

    # Top & Bottom Archival Titles
    top_s = "SERIES 2027 · NOUNS MONEY CELESTIAL ARCHIVE · LOS ANGELES"
    f_t = fnt(FONT_SERIF, 46)
    tbb = d.textbbox((0, 0), top_s, font=f_t)
    d.text((W // 2 - (tbb[2] - tbb[0]) // 2, 126), top_s, font=f_t, fill=hex_rgba("#fde68a"))

    bot_s = "COLLECTOR BEARER REVERSE · VERIFY AUTHENTICITY & LINEAGE VIA SEAL · 33.9192° N, 118.4165° W"
    f_b = fnt(FONT_MONO, 26)
    bbb = d.textbbox((0, 0), bot_s, font=f_b)
    d.text((W // 2 - (bbb[2] - bbb[0]) // 2, H - 156), bot_s, font=f_b, fill=hex_rgba("#cbd5e1"))

    # Bottom-Right Ornate Baroque Jewel QR Code Seal + Serial
    draw_baroque_qr_seal(d, W - 590, H - 640, 340, "NOUNS_MONEY:SERIES_2027:LA_ES:NM-27-00108", "#38bdf8", "#fde68a", "#1e293b")
    d.text((W - 615, 310), "NM-2027-LA-00108", font=fnt(FONT_MONO, 40), fill=hex_rgba("#fde68a"))
    d.text((W - 615, 368), "PACIFIC OBSERVATORY MINT", font=fnt(FONT_MONO, 24), fill=hex_rgba("#38bdf8"))

    final = im.convert("RGB").resize((1344, 756), Image.LANCZOS)
    final.save(os.path.join(ARTIFACT_DIR, "reverse_back_nocturne_prism_2027.jpg"), quality=94)
    final.save(os.path.join(OUT_DIR, "reverse_back_nocturne_prism_2027.jpg"), quality=94)
    print("Saved dark nocturne Noggles-free reverse!")

build_dark_prism_reverse()
