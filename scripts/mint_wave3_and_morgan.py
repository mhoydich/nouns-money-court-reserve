#!/usr/bin/env python3
"""
Mints Wave 3 (12 Moody, Phil Collins, PVTC, SBTC, Mayberry IPA, Coffee, Happy Hour,
Lots-of-Money Bankrolls, LA Sunset) + Special "FOR MORGAN · 20+ YEARS" Reserve Note
+ 2 Moving, Aspirational Original-Place Noggles-Free Reverses:
  - "THE MARINE LAYER SANCTUARY" (Moody 10:14 PM Coastal Bluff Fog Nocturne)
  - "THE CATHEDRAL OF FIRST LIGHT" (6:15 AM Sunlit Coastal Arches Sanctuary)
Then exports ALL 38 collection plates to crisp web-optimized 1120px WebP in
/home/antigravity/nouns-money-site/assets/ for instant Cloudflare edge hosting!
"""
import glob
import hashlib
import json
import math
import os
import random
import shutil
from PIL import Image, ImageChops, ImageDraw, ImageFont

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
REFS_DIR = "/home/antigravity/dink-currency/nouns_refs"
EDITIONS_DIR = "/home/antigravity/dink-currency/editions"
SITE_ASSETS = "/home/antigravity/nouns-money-site/assets"
os.makedirs(EDITIONS_DIR, exist_ok=True)
os.makedirs(SITE_ASSETS, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def fnt(p, s): return ImageFont.truetype(p, s)
def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def load_transparent_noun(png_name, target_px):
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
    rng = random.Random(seed)
    w, h = im.size
    noise = Image.new("L", (w // 4, h // 4))
    nd = noise.load()
    for y in range(h // 4):
        for x in range(w // 4):
            nd[x, y] = 128 + rng.randint(-strength, strength)
    noise = noise.resize((w, h), Image.BILINEAR)
    rgb = im.convert("RGB")
    overlay = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(rgb, ImageChops.multiply(rgb, overlay), 0.06).convert("RGBA")

def draw_wave_blanket(draw, W, H, y_center, amp1, amp2, freq1, freq2, lines, spacing, color_rgba, width=2):
    for idx in range(-lines // 2, lines // 2 + 1):
        phase = idx * 0.11
        y_base = y_center + idx * spacing
        pts = []
        for x in range(0, W + 24, 24):
            t = x / W
            y = y_base + amp1 * math.sin(t * math.pi * freq1 + phase) + amp2 * math.cos(t * math.pi * freq2 - phase * 1.4)
            pts.append((x, y))
        draw.line(pts, fill=color_rgba, width=width)

def draw_hypotrochoid(draw, cx, cy, R, r, d_off, loops, color_rgba, steps=1100, width=2):
    pts = []
    for i in range(steps + 1):
        t = (i / steps) * loops * 2 * math.pi
        x = cx + (R - r) * math.cos(t) + d_off * math.cos(((R - r) / r) * t)
        y = cy + (R - r) * math.sin(t) - d_off * math.sin(((R - r) / r) * t)
        pts.append((x, y))
    draw.line(pts, fill=color_rgba, width=width)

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

def draw_corner_rosette(draw, cx, cy, rad, denom_str, bg_hex, ink_hex, accent_hex):
    draw_hypotrochoid(draw, cx, cy, rad, rad * 0.22, rad * 0.34, 11, hex_rgba(accent_hex, 190), steps=600, width=3)
    draw.ellipse([cx - rad * 0.74, cy - rad * 0.74, cx + rad * 0.74, cy + rad * 0.74],
                 fill=hex_rgba(bg_hex, 248), outline=hex_rgba(ink_hex, 255), width=6)
    draw.ellipse([cx - rad * 0.64, cy - rad * 0.64, cx + rad * 0.64, cy + rad * 0.64],
                 outline=hex_rgba(accent_hex, 220), width=3)
    f_sz = 88 if len(denom_str) <= 2 else (64 if len(denom_str) <= 4 else 46)
    f_num = fnt(FONT_SERIF, f_sz)
    bb = draw.textbbox((0, 0), denom_str, font=f_num)
    draw.text((cx - (bb[2] - bb[0]) / 2, cy - (bb[3] - bb[1]) / 2 - 8), denom_str, font=f_num, fill=hex_rgba(ink_hex))

def draw_holo_foil_strip(im, x0, strip_w, palette_stops, ink_hex, badge_text="2027"):
    W, H = im.size
    strip = Image.new("RGBA", (strip_w, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    n_stops = len(palette_stops)
    for y in range(H):
        t = (y / H) * (n_stops - 1)
        idx = min(n_stops - 2, int(t))
        frac = t - idx
        c1, c2 = hex_rgba(palette_stops[idx]), hex_rgba(palette_stops[idx + 1])
        sh = int(20 * math.sin(y * 0.028))
        r = max(0, min(255, int(c1[0] + (c2[0] - c1[0]) * frac + sh)))
        g = max(0, min(255, int(c1[1] + (c2[1] - c1[1]) * frac + sh)))
        b = max(0, min(255, int(c1[2] + (c2[2] - c1[2]) * frac + sh)))
        sd.line([(0, y), (strip_w, y)], fill=(r, g, b, 236))
    sd.line([(0, 0), (0, H)], fill=hex_rgba(ink_hex), width=5)
    sd.line([(strip_w - 3, 0), (strip_w - 3, H)], fill=hex_rgba(ink_hex), width=5)
    cx = strip_w // 2
    f_b = fnt(FONT_MONO, 22)
    for idx_m in range(7):
        cy = 125 + idx_m * 210
        if idx_m % 2 == 0:
            draw_pickleball_emblem(sd, cx, cy, 42, "#ffffff", ink_hex, "#111827")
        else:
            bb = sd.textbbox((0, 0), badge_text, font=f_b)
            tw = bb[2] - bb[0]
            sd.rounded_rectangle([cx - tw // 2 - 12, cy - 22, cx + tw // 2 + 12, cy + 22], radius=10, fill=(17, 24, 39, 215))
            sd.text((cx - tw // 2, cy - 15), badge_text, font=f_b, fill=(255, 255, 255, 250))
    im.alpha_composite(strip, (x0, 0))

def draw_baroque_qr_seal(draw, x0, y0, box_sz, seed_str, frame_hex, gold_hex, bg_hex):
    pad = 24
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
            ftl, ftr, fbl = (r < 5 and c < 5), (r < 5 and c >= N - 5), (r >= N - 5 and c < 5)
            if ftl or ftr or fbl:
                lr = r if r < 5 else r - (N - 5)
                lc = c if c < 5 else c - (N - 5)
                on = (lr in (0, 4) or lc in (0, 4)) or (lr == 2 and lc == 2)
            else:
                on = ((bits >> ((r * N + c) % 256)) & 1) == 1
            if on:
                px, py = x0 + (c + 1) * cell, y0 + (r + 1) * cell
                draw.rectangle([px, py, px + cell * 0.9, py + cell * 0.9], fill=(17, 24, 39, 255))

def render_note(spec):
    W, H = 2240, 1260  # Crisp fast supersampled!
    S = W / 2688.0
    im = Image.new("RGBA", (W, H), hex_rgba(spec["paper"]))
    im = add_paper_grain(im, strength=7, seed=spec["seed"])
    ink, acc, sec = spec["ink"], spec["accent"], spec["secondary"]
    dark = spec.get("dark", False)

    lat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lat)
    for k in range(-H, W + H, 26):
        ld.line([(k, 0), (k + H, H)], fill=hex_rgba(ink, 26 if not dark else 38), width=2)
        ld.line([(k, H), (k + H, 0)], fill=hex_rgba(acc, 22 if not dark else 32), width=2)

    draw_wave_blanket(ld, W, H, H * 0.35, 78, 34, 3.0, 7.0, 28, 13, hex_rgba(acc, 55), width=2)
    draw_wave_blanket(ld, W, H, H * 0.67, 72, 30, 2.5, 6.0, 28, 13, hex_rgba(sec, 55), width=2)

    # Special Moody Spotlight / Gated-Drum Sonar Rings for Phil Collins & Moody series!
    if spec.get("spotlight"):
        for rad_s in range(180, 920, 48):
            ld.ellipse([900 - rad_s, H // 2 - rad_s, 900 + rad_s, H // 2 + rad_s],
                       outline=hex_rgba(acc, max(18, 135 - rad_s // 8)), width=3)
        # Dramatic diagonal theatrical spotlight beam from top-left
        ld.polygon([(120, 60), (620, 60), (1260, H - 60), (540, H - 60)], fill=hex_rgba(acc, 28))

    im.alpha_composite(lat)
    d = ImageDraw.Draw(im)

    d.rectangle([46, 46, W - 46, H - 46], outline=hex_rgba(ink), width=10)
    d.rectangle([66, 66, W - 66, H - 66], outline=hex_rgba(acc), width=4)
    d.rectangle([80, 80, W - 80, H - 80], outline=hex_rgba(ink), width=2)

    mcx, mcy = int(1080 * S), H // 2 + 10
    draw_hypotrochoid(d, mcx, mcy, int(450 * S), int(90 * S), int(138 * S), 12, hex_rgba(acc, 185), steps=1000, width=3)
    mr = int(378 * S)
    d.ellipse([mcx - mr, mcy - mr, mcx + mr, mcy + mr], fill=hex_rgba(spec["medallion_bg"]), outline=hex_rgba(acc), width=10)
    d.ellipse([mcx - mr + 20, mcy - mr + 20, mcx + mr - 20, mcy + mr - 20], outline=hex_rgba(ink), width=4)

    noun_im = load_transparent_noun(spec["noun_png"], 480)  # 32 * 15 = 480 exact integer!
    im.alpha_composite(noun_im, (mcx - 240, mcy - 226))
    d = ImageDraw.Draw(im)

    # Right Emblem & Inscription Cartouche
    scx, scy = int(1775 * S), H // 2 + 14
    draw_hypotrochoid(d, scx, scy, int(235 * S), int(48 * S), int(82 * S), 12, hex_rgba(acc, 210), steps=800, width=3)
    sr = int(162 * S)
    d.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], fill=hex_rgba(spec["paper"], 238), outline=hex_rgba(ink), width=5)
    draw_pickleball_emblem(d, scx, scy - 22, 54, acc, spec["paper"], ink)
    f_tag = fnt(FONT_SANS, 23)
    tbb = d.textbbox((0, 0), spec["seal_label"], font=f_tag)
    d.text((scx - (tbb[2] - tbb[0]) / 2, scy + 52), spec["seal_label"], font=f_tag, fill=hex_rgba(ink))

    # Left Serial & Dedication ("not legal tender. just tender.")
    d.text((196, 345), spec["serial"], font=fnt(FONT_MONO, 36), fill=hex_rgba(spec["serial_color"]))
    d.text((196, 398), spec["sub_left"], font=fnt(FONT_MONO, 20), fill=hex_rgba(ink))
    draw_hypotrochoid(d, 365, 705, 134, 30, 50, 10, hex_rgba(ink, 150), steps=600, width=3)
    draw_pickleball_emblem(d, 365, 705, 50, sec, spec["paper"], ink)
    d.text((196, 854), "NOT LEGAL TENDER. JUST TENDER.", font=fnt(FONT_MONO, 17), fill=hex_rgba(acc if dark else ink))
    d.text((196, 882), spec["serial"], font=fnt(FONT_MONO, 32), fill=hex_rgba(spec["serial_color"]))

    draw_holo_foil_strip(im, int(2110 * S), int(134 * S), spec["foil_stops"], ink, badge_text=spec["foil_badge"])
    d = ImageDraw.Draw(im)

    f_top = fnt(FONT_SERIF, 46)
    tbb = d.textbbox((0, 0), spec["top_banner"], font=f_top)
    tw = tbb[2] - tbb[0]
    d.rounded_rectangle([W // 2 - tw // 2 - 48, 88, W // 2 + tw // 2 + 48, 178],
                        radius=20, fill=hex_rgba(spec["banner_bg"]), outline=hex_rgba(acc), width=5)
    d.text((W // 2 - tw // 2, 104), spec["top_banner"], font=f_top, fill=hex_rgba(spec["banner_fg"]))

    f_bot = fnt(FONT_SANS, 27)
    bbb = d.textbbox((0, 0), spec["bottom_banner"], font=f_bot)
    bw = bbb[2] - bbb[0]
    d.rounded_rectangle([W // 2 - bw // 2 - 40, H - 168, W // 2 + bw // 2 + 40, H - 94],
                        radius=16, fill=hex_rgba(spec["banner_bg"]), outline=hex_rgba(acc), width=4)
    d.text((W // 2 - bw // 2, H - 148), spec["bottom_banner"], font=f_bot, fill=hex_rgba(spec["banner_fg"]))

    ds = str(spec["denom"])
    for rcx, rcy in [(188, 188), (W - 188, 188), (188, H - 188), (W - 188, H - 188)]:
        draw_corner_rosette(d, rcx, rcy, 124, ds, spec["paper"], ink, acc)

    final = im.convert("RGB").resize((1344, 756), Image.LANCZOS)
    final.save(os.path.join(ARTIFACT_DIR, spec["filename"]), quality=93)
    final.save(os.path.join(EDITIONS_DIR, spec["filename"]), quality=93)
    print("Minted:", spec["filename"])

# =============================================================================
# 2 MOVING, ASPIRATIONAL ORIGINAL-PLACE NOGGLES-FREE REVERSES
#   (No fabricated real buildings — poetic dream courts + QR + Serial + Series!)
# =============================================================================
def render_aspirational_reverse(filename, mode="marine_layer"):
    W, H = 2240, 1260
    if mode == "marine_layer":
        bg, sky_top, sky_bot, ink, acc, glow = "#0b101b", (11, 16, 27), (30, 48, 74), "#e2e8f0", "#7dd3fc", "#fbbf24"
        title = "THE MARINE LAYER SANCTUARY · 10:14 PM"
        poetic = "ONE LIGHT LEFT ON ABOVE THE PACIFIC FOG · NOT LEGAL TENDER. JUST TENDER."
        serial = "NM-2027-SANCTUARY-014"
    else:
        bg, sky_top, sky_bot, ink, acc, glow = "#faf5ea", (254, 240, 215), (253, 186, 116), "#291d12", "#c2410c", "#f59e0b"
        title = "THE CATHEDRAL OF FIRST LIGHT · 6:15 AM"
        poetic = "BEFORE THE FIRST SERVE · DEW ON THE BASELINE · NOT LEGAL TENDER. JUST TENDER."
        serial = "NM-2027-DAWN-001"

    im = Image.new("RGBA", (W, H), hex_rgba(bg))
    d = ImageDraw.Draw(im)

    # Poetic sky gradient inside central panoramic arch
    for y in range(160, H - 180):
        t = (y - 160) / (H - 340)
        r = int(sky_top[0] + (sky_bot[0] - sky_top[0]) * t)
        g = int(sky_top[1] + (sky_bot[1] - sky_top[1]) * t)
        b = int(sky_top[2] + (sky_bot[2] - sky_top[2]) * t)
        d.line([(160, y), (W - 160, y)], fill=(r, g, b, 255))

    lat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lat)

    # Rolling ocean / marine-layer fog harmonic guilloche waves across horizon
    for idx_f in range(32):
        fy = int(H * 0.56 + idx_f * 9)
        draw_wave_blanket(ld, W, H, fy, 26, 12, 3.2, 7.5, 2, 5, hex_rgba(acc, 55), width=2)

    # Celestial Sun / Crescent Moon & Sacred Astrolabe Meridian Rings (NO Noggles!)
    cx, cy = W // 2 - 90, int(H * 0.42)
    draw_hypotrochoid(ld, cx, cy, 420, 88, 145, 16, hex_rgba(glow, 130), steps=1400, width=3)
    ld.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=hex_rgba(glow, 210))
    if mode == "marine_layer":
        # Crescent moon cutout + warm tungsten light cone over solitary cliffside dream court
        ld.ellipse([cx - 72, cy - 122, cx + 128, cy + 78], fill=(22, 34, 54, 245))
        ld.polygon([(cx - 10, 250), (cx + 10, 250), (cx + 460, H - 210), (cx - 460, H - 210)], fill=hex_rgba(glow, 34))
    else:
        # Classical aspirational coastal colonnade arches catching dawn sunbeams
        for col_i in range(7):
            ax = 340 + col_i * 220
            ld.rectangle([ax, 380, ax + 26, 740], fill=hex_rgba(ink, 175))
            ld.arc([ax - 96, 290, ax + 124, 480], 180, 360, fill=hex_rgba(ink, 185), width=10)

    # Solitary Aspirational Infinity-Edge Court in perspective on the coastal bluff
    c_top_y, c_bot_y = int(H * 0.63), int(H * 0.82)
    court_poly = [(cx - 260, c_top_y), (cx + 260, c_top_y), (cx + 470, c_bot_y), (cx - 470, c_bot_y)]
    ld.polygon(court_poly, fill=hex_rgba("#1e293b" if mode == "marine_layer" else "#7c2d12", 225), outline=hex_rgba(glow, 245))
    mid_y = (c_top_y + c_bot_y) // 2
    ld.line([(cx - 375, mid_y), (cx + 375, mid_y)], fill=hex_rgba("#ffffff", 240), width=6)
    ld.line([(cx, c_top_y), (cx, c_bot_y)], fill=hex_rgba(glow, 200), width=3)
    # Kitchen lines
    k1 = int(c_top_y + (c_bot_y - c_top_y) * 0.36)
    k2 = int(c_top_y + (c_bot_y - c_top_y) * 0.64)
    ld.line([(cx - 335, k1), (cx + 335, k1)], fill=hex_rgba(acc, 210), width=3)
    ld.line([(cx - 395, k2), (cx + 395, k2)], fill=hex_rgba(acc, 210), width=3)

    im.alpha_composite(lat)
    d = ImageDraw.Draw(im)

    # Museum Intaglio Borders
    d.rectangle([46, 46, W - 46, H - 46], outline=hex_rgba(ink), width=10)
    d.rectangle([66, 66, W - 66, H - 66], outline=hex_rgba(glow), width=4)
    d.rectangle([82, 82, W - 82, H - 82], outline=hex_rgba(acc), width=2)

    # Top Series & Poetic Title
    f_t = fnt(FONT_SERIF, 42)
    t_full = f"SERIES 2027 · {title}"
    tbb = d.textbbox((0, 0), t_full, font=f_t)
    tw = tbb[2] - tbb[0]
    d.rounded_rectangle([W // 2 - tw // 2 - 44, 92, W // 2 + tw // 2 + 44, 174],
                        radius=18, fill=hex_rgba(bg, 242), outline=hex_rgba(glow), width=4)
    d.text((W // 2 - tw // 2, 108), t_full, font=f_t, fill=hex_rgba(ink))

    # Left Translucent Polymer Constellation Window (Zero Noggles!)
    d.rounded_rectangle([140, 250, 460, 1010], radius=38,
                        fill=(15, 23, 42, 175) if mode == "marine_layer" else (255, 255, 255, 185),
                        outline=hex_rgba(glow), width=4)
    draw_pickleball_emblem(d, 300, 430, 88, bg, glow, acc)
    d.text((178, 575), "NOUNS MONEY", font=fnt(FONT_MONO, 26), fill=hex_rgba(glow if mode == "marine_layer" else ink))
    d.text((178, 618), "ARCHIVE 2027", font=fnt(FONT_MONO, 22), fill=hex_rgba(ink))
    d.text((178, 682), "EDITION ID:", font=fnt(FONT_MONO, 19), fill=hex_rgba(acc))
    d.text((178, 714), serial[-13:], font=fnt(FONT_MONO, 22), fill=hex_rgba(ink))
    d.text((178, 786), "ORIGINAL", font=fnt(FONT_MONO, 20), fill=hex_rgba(ink))
    d.text((178, 814), "SANCTUARY", font=fnt(FONT_MONO, 20), fill=hex_rgba(ink))
    d.text((178, 842), "ENGRAVING", font=fnt(FONT_MONO, 20), fill=hex_rgba(ink))

    # Bottom-Right Baroque Jewel QR Code Seal + Serial
    draw_baroque_qr_seal(d, W - 470, H - 510, 270, f"https://nouns-money-pickleball.mhoydich.workers.dev/#{serial}", acc, glow, bg)
    d.text((W - 515, 255), serial, font=fnt(FONT_MONO, 28), fill=hex_rgba(glow if mode == "marine_layer" else ink))

    f_p = fnt(FONT_MONO, 22)
    pbb = d.textbbox((0, 0), poetic, font=f_p)
    d.text((W // 2 - (pbb[2] - pbb[0]) // 2, H - 134), poetic, font=f_p, fill=hex_rgba(ink))

    final = im.convert("RGB").resize((1344, 756), Image.LANCZOS)
    final.save(os.path.join(ARTIFACT_DIR, filename), quality=93)
    final.save(os.path.join(EDITIONS_DIR, filename), quality=93)
    print("Minted aspirational reverse:", filename)

WAVE3_NOTES = [
    # 0. SPECIAL ANNIVERSARY DEDICATION FOR MORGAN ("morgan is my wife of over 20 years, yeee")
    {
        "filename": "edition_for_morgan_20_years.jpg",
        "seed": 2020,
        "denom": 20,
        "noun_png": "ed_baddies.png",
        "paper": "#fdf8f0",
        "medallion_bg": "#fff1f2",
        "ink": "#4c0519",
        "accent": "#d97706",
        "secondary": "#e11d48",
        "serial": "MM-20YRS-FOREVER",
        "serial_color": "#be123c",
        "sub_left": "FOR MORGAN · 20+ YEARS PARTNER",
        "seal_label": "MIKE + MORGAN",
        "top_banner": "TWENTY YEARS & COUNTING · FOREVER PARTNER",
        "bottom_banner": "FOR MORGAN · BEST MIXED DOUBLES PARTNER IN LIFE · LOVE, MIKE",
        "banner_bg": "#4c0519",
        "banner_fg": "#fde68a",
        "foil_stops": ["#fde68a", "#f9a8d4", "#fbbf24", "#fda4af", "#fef3c7", "#fde68a"],
        "foil_badge": "20+Y",
        "dark": False,
    },
    # 1. Phil Collins — "Talk to Me" Moody Nocturne
    {
        "filename": "edition_phil_collins_talk_to_me.jpg",
        "seed": 1981,
        "denom": 81,
        "noun_png": "w3_philcollins.png",
        "paper": "#0a0d14",
        "medallion_bg": "#131926",
        "ink": "#e2e8f0",
        "accent": "#38bdf8",
        "secondary": "#f59e0b",
        "serial": "PC-1981-TALKTOME",
        "serial_color": "#38bdf8",
        "sub_left": "GATED REVERB · MIDNIGHT AIR",
        "seal_label": "TALK TO ME",
        "top_banner": "TALK TO ME · IN THE AIR TONIGHT",
        "bottom_banner": "PHIL COLLINS NOCTURNE EDITION · AFTER-HOURS COURT SCRIP",
        "banner_bg": "#0f172a",
        "banner_fg": "#bae6fd",
        "foil_stops": ["#0284c7", "#bae6fd", "#f59e0b", "#1e293b", "#7dd3fc", "#0284c7"],
        "foil_badge": "1981",
        "dark": True,
        "spotlight": True,
    },
    # 2. Moody Marine Layer Nocturne
    {
        "filename": "edition_moody_marine_layer.jpg",
        "seed": 2158,
        "denom": 50,
        "noun_png": "w3_moody_moon.png",
        "paper": "#0f141c",
        "medallion_bg": "#182230",
        "ink": "#cbd5e1",
        "accent": "#64748b",
        "secondary": "#eab308",
        "serial": "MDY-2158-FOG-CA",
        "serial_color": "#fde047",
        "sub_left": "COASTAL FOG · 9:58 PM FLOODLIGHT",
        "seal_label": "NIGHT FOG",
        "top_banner": "MARINE LAYER · LAST GAME AT DUSK",
        "bottom_banner": "MOODY COASTAL NOCTURNE SERIES · QUIET HANDS IN THE MIST",
        "banner_bg": "#182230",
        "banner_fg": "#f1f5f9",
        "foil_stops": ["#94a3b8", "#e2e8f0", "#fbbf24", "#475569", "#cbd5e1", "#94a3b8"],
        "foil_badge": "DUSK",
        "dark": True,
        "spotlight": True,
    },
    # 3. Moody Velvet Rain
    {
        "filename": "edition_moody_velvet_rain.jpg",
        "seed": 2202,
        "denom": 20,
        "noun_png": "w3_moody_rain.png",
        "paper": "#121318",
        "medallion_bg": "#1d202a",
        "ink": "#e2e8f0",
        "accent": "#818cf8",
        "secondary": "#38bdf8",
        "serial": "MDY-RAIN-0020-LA",
        "serial_color": "#a5b4fc",
        "sub_left": "WET ASPHALT & SQUEEGEE ROLLERS",
        "seal_label": "AFTER RAIN",
        "top_banner": "VELVET RAIN · SQUEEGEE & STAY",
        "bottom_banner": "MOODY COURT WEATHER EDITION · PLAY THROUGH THE DRIZZLE",
        "banner_bg": "#1e1b4b",
        "banner_fg": "#e0e7ff",
        "foil_stops": ["#818cf8", "#38bdf8", "#e2e8f0", "#6366f1", "#bae6fd", "#818cf8"],
        "foil_badge": "RAIN",
        "dark": True,
    },
    # 4. PVTC — Palos Verdes Tennis Club
    {
        "filename": "edition_pvtc_palos_verdes.jpg",
        "seed": 1961,
        "denom": 100,
        "noun_png": "w3_pvtc.png",
        "paper": "#f4f7f2",
        "medallion_bg": "#ffffff",
        "ink": "#14532d",
        "accent": "#b45309",
        "secondary": "#15803d",
        "serial": "PVTC-1961-PVE-CA",
        "serial_color": "#166534",
        "sub_left": "PALOS VERDES ESTATES · EST. 1961",
        "seal_label": "PVTC CLUB",
        "top_banner": "PALOS VERDES TENNIS CLUB · PVTC",
        "bottom_banner": "PASEO DEL CAMPO · PENINSULA PICKLEBALL & RACQUET SCRIP",
        "banner_bg": "#14532d",
        "banner_fg": "#fef3c7",
        "foil_stops": ["#fde68a", "#86efac", "#d97706", "#bbf7d0", "#fbbf24", "#fde68a"],
        "foil_badge": "PVTC",
        "dark": False,
    },
    # 5. South Bay Tennis & Pickleball Center (SBTC · Torrance)
    {
        "filename": "edition_south_bay_tennis_center.jpg",
        "seed": 90505,
        "denom": 50,
        "noun_png": "w3_sbtc.png",
        "paper": "#f0f7ff",
        "medallion_bg": "#ffffff",
        "ink": "#1e3a8a",
        "accent": "#0284c7",
        "secondary": "#eab308",
        "serial": "SBTC-25924-TORR",
        "serial_color": "#0369a1",
        "sub_left": "25924 ROLLING HILLS RD · TORRANCE",
        "seal_label": "SOUTH BAY",
        "top_banner": "SOUTH BAY TENNIS & PICKLEBALL CENTER",
        "bottom_banner": "ROLLING HILLS ROAD · TORRANCE, CALIFORNIA · COURT & LEAGUE SCRIP",
        "banner_bg": "#1e3a8a",
        "banner_fg": "#fef08a",
        "foil_stops": ["#38bdf8", "#fef08a", "#60a5fa", "#bae6fd", "#facc15", "#38bdf8"],
        "foil_badge": "SBTC",
        "dark": False,
    },
    # 6. El Segundo Brewing Co. — Mayberry IPA Pint Scrip
    {
        "filename": "edition_elsegundo_brewing_mayberry_ipa.jpg",
        "seed": 140,
        "denom": 9,
        "noun_png": "w3_mayberry_ipa.png",
        "paper": "#fffbeb",
        "medallion_bg": "#fef3c7",
        "ink": "#451a03",
        "accent": "#15803d",
        "secondary": "#d97706",
        "serial": "ESBC-140MAIN-72",
        "serial_color": "#15803d",
        "sub_left": "140 MAIN ST · MOSAIC WEST COAST IPA",
        "seal_label": "ONE PINT",
        "top_banner": "EL SEGUNDO BREWING · MAYBERRY IPA SCRIP",
        "bottom_banner": "MAYBERRY BY THE SEA · 7.2% ABV · GOOD FOR ONE POST-MATCH PINT",
        "banner_bg": "#14532d",
        "banner_fg": "#fde68a",
        "foil_stops": ["#fbbf24", "#86efac", "#f59e0b", "#fef3c7", "#4ade80", "#fbbf24"],
        "foil_badge": "IPA",
        "dark": False,
    },
    # 7. Dawn Patrol Coffee & Cortado Scrip
    {
        "filename": "edition_dawn_patrol_coffee_scrip.jpg",
        "seed": 700,
        "denom": 7,
        "noun_png": "w3_coffee.png",
        "paper": "#faf3eb",
        "medallion_bg": "#f3e5d4",
        "ink": "#29180e",
        "accent": "#9a3412",
        "secondary": "#b45309",
        "serial": "CAFE-0700AM-ES",
        "serial_color": "#9a3412",
        "sub_left": "7:00 AM FIRST SERVE · ESPRESSO BAR",
        "seal_label": "ONE COFFEE",
        "top_banner": "DAWN PATROL · MORNING COFFEE SCRIP",
        "bottom_banner": "FIRST GAME AT 7AM · RUNNER-UP BUYS THE CORTADOS",
        "banner_bg": "#29180e",
        "banner_fg": "#fed7aa",
        "foil_stops": ["#fdba74", "#fef3c7", "#b45309", "#fed7aa", "#d97706", "#fdba74"],
        "foil_badge": "CAFE",
        "dark": False,
    },
    # 8. Golden Hour Happy Hour Scrip
    {
        "filename": "edition_golden_hour_happy_hour_scrip.jpg",
        "seed": 1700,
        "denom": 25,
        "noun_png": "w3_happyhour.png",
        "paper": "#fff5f2",
        "medallion_bg": "#ffe4e6",
        "ink": "#4c0519",
        "accent": "#ea580c",
        "secondary": "#e11d48",
        "serial": "HH-5PM-CLUB-TAB",
        "serial_color": "#e11d48",
        "sub_left": "5:00 PM SUNSET · THE KITCHEN BAR",
        "seal_label": "HAPPY HOUR",
        "top_banner": "APRES-COURT · HAPPY HOUR TAB SCRIP",
        "bottom_banner": "SUNSET DOUBLES · FIRST ROUND AT THE CLUBHOUSE BAR",
        "banner_bg": "#7c2d12",
        "banner_fg": "#ffedd5",
        "foil_stops": ["#fb923c", "#fda4af", "#fde047", "#f43f5e", "#fed7aa", "#fb923c"],
        "foil_badge": "5PM",
        "dark": False,
    },
    # 9. Lots of Money — 1,000 Whale Bankroll
    {
        "filename": "edition_bankroll_1000_whale.jpg",
        "seed": 1000,
        "denom": 1000,
        "noun_png": "w3_1000_whale.png",
        "paper": "#091514",
        "medallion_bg": "#112624",
        "ink": "#d1fae5",
        "accent": "#34d399",
        "secondary": "#fbbf24",
        "serial": "WHALE-1000-STACK",
        "serial_color": "#6ee7b7",
        "sub_left": "HIGH ROLLER COURT BANKROLL",
        "seal_label": "1,000 STACK",
        "top_banner": "ONE THOUSAND · PACIFIC WHALE RESERVE",
        "bottom_banner": "HEAVY MONEY SERIES · COURT #1 CHAMPIONSHIP BANKROLL",
        "banner_bg": "#064e3b",
        "banner_fg": "#fef08a",
        "foil_stops": ["#34d399", "#fde047", "#5eead4", "#a7f3d0", "#fbbf24", "#34d399"],
        "foil_badge": "1K",
        "dark": True,
    },
    # 10. Lots of Money — 5,000 Iron Wall Safe
    {
        "filename": "edition_bankroll_5000_safe.jpg",
        "seed": 5000,
        "denom": 5000,
        "noun_png": "w3_5000_safe.png",
        "paper": "#111317",
        "medallion_bg": "#1e222b",
        "ink": "#f8fafc",
        "accent": "#fbbf24",
        "secondary": "#94a3b8",
        "serial": "VAULT-5000-BULLION",
        "serial_color": "#fbbf24",
        "sub_left": "SWISS COMBINATION ESCROW VAULT",
        "seal_label": "5,000 VAULT",
        "top_banner": "FIVE THOUSAND · IRON VAULT RESERVE",
        "bottom_banner": "HEAVY MONEY SERIES · LOCKED UNTIL MATCH POINT",
        "banner_bg": "#1e293b",
        "banner_fg": "#fde68a",
        "foil_stops": ["#fde68a", "#e2e8f0", "#d97706", "#f8fafc", "#fbbf24", "#fde68a"],
        "foil_badge": "5K",
        "dark": True,
    },
    # 11. Lots of Money — 10,000 Grand Treasury Bank
    {
        "filename": "edition_bankroll_10000_treasury.jpg",
        "seed": 10000,
        "denom": 10000,
        "noun_png": "w3_10000_bank.png",
        "paper": "#0a0e0c",
        "medallion_bg": "#141f1a",
        "ink": "#ecfdf5",
        "accent": "#4ade80",
        "secondary": "#eab308",
        "serial": "TREAS-10000-RADIUM",
        "serial_color": "#4ade80",
        "sub_left": "RADIUM-GOLD SOVEREIGN TREASURY",
        "seal_label": "10,000 MINT",
        "top_banner": "TEN THOUSAND · GRAND NOUNS TREASURY",
        "bottom_banner": "URANIUM & 24K BULLION EDITION · MAXIMUM COURT STAKES",
        "banner_bg": "#052e16",
        "banner_fg": "#bbf7d0",
        "foil_stops": ["#4ade80", "#fde047", "#86efac", "#22d3ee", "#bef264", "#4ade80"],
        "foil_badge": "10K",
        "dark": True,
    },
    # 12. Los Angeles Sunset Edition
    {
        "filename": "edition_los_angeles_sunset.jpg",
        "seed": 213,
        "denom": 100,
        "noun_png": "w3_losangeles.png",
        "paper": "#1b1124",
        "medallion_bg": "#2b1938",
        "ink": "#fef3c7",
        "accent": "#fb923c",
        "secondary": "#c084fc",
        "serial": "LA-310-213-SUNSET",
        "serial_color": "#fdba74",
        "sub_left": "LOS ANGELES, CALIFORNIA · 256 COURTS",
        "seal_label": "CITY OF LA",
        "top_banner": "LOS ANGELES · ENDLESS GOLDEN HOUR",
        "bottom_banner": "SOUTH BAY TO GRIFFITH · CALIFORNIA PICKLEBALL TENDER",
        "banner_bg": "#3b0764",
        "banner_fg": "#fde68a",
        "foil_stops": ["#fb923c", "#c084fc", "#fde047", "#f472b6", "#fdba74", "#fb923c"],
        "foil_badge": "310",
        "dark": True,
    },
]

for item in WAVE3_NOTES:
    render_note(item)

render_aspirational_reverse("reverse_sanctuary_marine_layer_2027.jpg", mode="marine_layer")
render_aspirational_reverse("reverse_sanctuary_first_light_2027.jpg", mode="first_light")

# =============================================================================
# CONVERT ALL CURATED PLATES INTO FAST RETINA WEBP IN /nouns-money-site/assets/
# =============================================================================
PLATE_MAP = {
    # Special Dedication
    "for-morgan": "edition_for_morgan_20_years.jpg",
    # Core 8 Denominations
    "dink-1": "cc0_noun_dink_1_1796770137820.jpg",
    "dink-2": "cc0_noun_dink_2_1796770470234.jpg",
    "dink-5": "cc0_noun_dink_5_1796770157531.jpg",
    "dink-10": "cc0_noun_dink_10_1796770471163.jpg",
    "dink-20": "cc0_noun_dink_20_clean_1796770194426.jpg",
    "dink-50": "cc0_noun_dink_50_1796770473525.jpg",
    "dink-100": "cc0_noun_dink_100_1796770166819.jpg",
    # Vertical Golden Slam & CAPA Bonds
    "slam-500": "cc0_noun_dink_500_vertical_1796770477978.jpg",
    "slam-1000": "golden_slam_1000_pickle_bond.jpg",
    "slam-777": "golden_slam_777_streak_bond.jpg",
    "slam-250": "golden_slam_250_atp_bond.jpg",
    "capa-2027": "edition_capa_2027_schedule_1796913876702.jpg",
    # Music & Moody Nocturnes
    "pink-floyd": "edition_pink_floyd_prism_1796913886490.jpg",
    "phil-collins": "edition_phil_collins_talk_to_me.jpg",
    "moody-fog": "edition_moody_marine_layer.jpg",
    "moody-rain": "edition_moody_velvet_rain.jpg",
    "la-sunset": "edition_los_angeles_sunset.jpg",
    # El Segundo & South Bay Clubs
    "es-clubs": "edition_elsegundo_clubs_scrip_1796913893745.jpg",
    "network-es": "edition_network_elsegundo_1796913997343.jpg",
    "pvtc": "edition_pvtc_palos_verdes.jpg",
    "sbtc": "edition_south_bay_tennis_center.jpg",
    # Hospitality Scrips & Good Feels
    "mayberry-ipa": "edition_elsegundo_brewing_mayberry_ipa.jpg",
    "coffee-scrip": "edition_dawn_patrol_coffee_scrip.jpg",
    "happy-hour": "edition_golden_hour_happy_hour_scrip.jpg",
    "good-feels": "edition_good_feels_good_vibes_1796913881286.jpg",
    # Teams & Worlds
    "the-squeeze": "edition_team_the_squeeze_1796914000312.jpg",
    "team-eleven": "edition_team_eleven_1796914013453.jpg",
    "baddies": "edition_team_baddies_2027.jpg",
    "court-fire": "edition_team_court_fire_2027.jpg",
    "candy-crush": "edition_candy_crush_2027.jpg",
    "treasure-ai": "edition_treasure_island_ai_2027.jpg",
    # Lots of Money Bankrolls
    "whale-1000": "edition_bankroll_1000_whale.jpg",
    "safe-5000": "edition_bankroll_5000_safe.jpg",
    "treasury-10000": "edition_bankroll_10000_treasury.jpg",
    # 5 Moving, Aspirational Noggles-Free Reverses
    "back-marine-sanctuary": "reverse_sanctuary_marine_layer_2027.jpg",
    "back-first-light": "reverse_sanctuary_first_light_2027.jpg",
    "back-golden-slam": "reverse_back_golden_slam_2027_1796913874364.jpg",
    "back-celestial-prism": "reverse_back_nocturne_prism_2027.jpg",
    "back-coastal-pavilion": "reverse_back_la_elsegundo_2027_1796913998033.jpg",
}

tot_bytes = 0
for slug, src_name in PLATE_MAP.items():
    src = os.path.join(ARTIFACT_DIR, src_name)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w > h:
        out_im = im.resize((1120, 630), Image.LANCZOS)
    else:
        out_im = im.resize((680, 1208), Image.LANCZOS)
    dst = os.path.join(SITE_ASSETS, f"{slug}.webp")
    out_im.save(dst, "WEBP", quality=82, method=4)
    tot_bytes += os.path.getsize(dst)

# Copy 12 iMessage stickers as crisp WebP/PNG too
os.makedirs(os.path.join(SITE_ASSETS, "stickers"), exist_ok=True)
for st_png in sorted(glob.glob("/home/antigravity/dink-currency/imessage-stickers/0*.png")) + sorted(glob.glob("/home/antigravity/dink-currency/imessage-stickers/1*.png")):
    shutil.copy2(st_png, os.path.join(SITE_ASSETS, "stickers", os.path.basename(st_png)))

print(f"Exported {len(PLATE_MAP)} WebP plates ({tot_bytes/1024/1024:.2f} MB total) + 12 transparent PNG stickers!")
