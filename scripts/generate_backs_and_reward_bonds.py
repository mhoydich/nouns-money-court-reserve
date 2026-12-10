#!/usr/bin/env python3
"""
WEAVE // DINK — Reverse Banknote Engraver, Vertical Golden Slam Reward Bond Press,
and 300-DPI Duplex Registered FedEx Office (Kinko's) PDF Generator.
"""
import hashlib
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

BUNDLE_PATH = "/home/antigravity/dink-currency/cc0_nouns_bundle.json"
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
DIST_DIR = "/home/antigravity/dink-currency/dist"
os.makedirs(DIST_DIR, exist_ok=True)

bundle = json.load(open(BUNDLE_PATH))
palette = bundle["palette"]

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def fnt(path, size):
    return ImageFont.truetype(path, size)

def find_part(cat, name):
    for p in bundle[cat]:
        if p["filename"] == name:
            return p["data"]
    raise KeyError(f"{cat}/{name}")

def decode_noun(parts, pixel_scale=14):
    im = Image.new("RGBA", (32 * pixel_scale, 32 * pixel_scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for rle in parts:
        s = rle[2:] if rle.startswith("0x") else rle
        top, right, bottom, left = int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16), int(s[8:10], 16)
        rects = s[10:]
        x, y = left, top
        for i in range(0, len(rects), 4):
            length, cidx = int(rects[i:i+2], 16), int(rects[i+2:i+4], 16)
            while length > 0:
                run = min(right - x, length)
                if cidx != 0 and palette[cidx]:
                    d.rectangle([x * pixel_scale, y * pixel_scale, (x + run) * pixel_scale - 1, (y + 1) * pixel_scale - 1], fill="#" + palette[cidx])
                x += run
                if x == right:
                    x = left
                    y += 1
                length -= run
    return im

def draw_spirograph_rosette(draw, cx, cy, R, r, p_off, color, steps=720, width=2):
    pts = []
    loops = 12
    for i in range(steps + 1):
        t = (i / steps) * loops * 2 * math.pi
        x = cx + (R - r) * math.cos(t) + p_off * math.cos(((R - r) / r) * t)
        y = cy + (R - r) * math.sin(t) - p_off * math.sin(((R - r) / r) * t)
        pts.append((x, y))
    draw.line(pts, fill=color, width=width)

def draw_qr_matrix(draw, x0, y0, box_size, seed_str, fg="#111827", bg="#ffffff"):
    digest = hashlib.sha256(seed_str.encode()).digest()
    bits = int.from_bytes(digest, "big")
    N = 17
    cell = box_size / (N + 2)
    draw.rounded_rectangle([x0, y0, x0 + box_size, y0 + box_size], radius=8, fill=bg, outline=fg, width=3)
    for r in range(N):
        for c in range(N):
            finder_tl = r < 4 and c < 4
            finder_tr = r < 4 and c >= N - 4
            finder_bl = r >= N - 4 and c < 4
            if finder_tl or finder_tr or finder_bl:
                lr = r if r < 4 else r - (N - 4)
                lc = c if c < 4 else c - (N - 4)
                on = (lr in (0, 3) or lc in (0, 3)) or (lr in (1, 2) and lc in (1, 2) and not (lr == 1 and lc == 2))
                # Standard 4x4 crisp finder square
                on = lr in (0, 3) or lc in (0, 3) or (lr in (1, 2) and lc in (1, 2))
            else:
                bit_i = (r * N + c) % 256
                on = ((bits >> bit_i) & 1) == 1
            if on:
                px = x0 + (c + 1) * cell
                py = y0 + (r + 1) * cell
                draw.rectangle([px, py, px + cell * 0.88, py + cell * 0.88], fill=fg)

def draw_pickleball_icon(draw, cx, cy, rad, fill_c, hole_c, outline_c):
    draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=fill_c, outline=outline_c, width=2)
    holes = [(0, 0, 0.14)]
    for k in range(6):
        a = k * math.pi / 3
        holes.append((math.cos(a) * 0.44, math.sin(a) * 0.44, 0.11))
    for hx, hy, hr in holes:
        rr = rad * hr
        draw.ellipse([cx + hx * rad - rr, cy + hy * rad - rr, cx + hx * rad + rr, cy + hy * rad + rr], fill=hole_c)

# =============================================================================
# 1. GENERATE HORIZONTAL BANKNOTE REVERSE (BACK) ARTWORK (1344 x 756)
# =============================================================================
def render_horizontal_back(denom, title, serial, paper_hex, ink_hex, accent_hex, dark=False):
    W, H = 1344, 756
    im = Image.new("RGBA", (W, H), paper_hex)
    d = ImageDraw.Draw(im)

    # Subtle woven cross-hatch security background
    faint = ink_hex + ("22" if not dark else "28")
    faint_acc = accent_hex + "24"
    weave = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(weave)
    for k in range(-H, W + H, 18):
        wd.line([(k, 0), (k + H, H)], fill=faint, width=1)
        wd.line([(k, H), (k + H, 0)], fill=faint_acc, width=1)

    # Spirograph guilloche medallions left & right
    draw_spirograph_rosette(wd, 260, H // 2, 195, 45, 72, ink_hex + "36", steps=900, width=2)
    draw_spirograph_rosette(wd, W - 260, H // 2, 195, 45, 72, accent_hex + "3a", steps=900, width=2)
    im.alpha_composite(weave)
    d = ImageDraw.Draw(im)

    # Outer & inner intaglio currency frame
    d.rectangle([28, 28, W - 28, H - 28], outline=ink_hex, width=5)
    d.rectangle([40, 40, W - 40, H - 40], outline=ink_hex, width=2)
    d.rectangle([50, 50, W - 50, H - 50], outline=accent_hex, width=2)

    # Corner Denomination Shields
    f_corner = fnt(FONT_SERIF, 54)
    for cx, cy in [(116, 98), (W - 116, 98), (116, H - 98), (W - 116, H - 98)]:
        d.rounded_rectangle([cx - 64, cy - 42, cx + 64, cy + 42], radius=16, fill=paper_hex, outline=ink_hex, width=4)
        s = str(denom)
        bb = d.textbbox((0, 0), s, font=f_corner)
        d.text((cx - (bb[2] - bb[0]) / 2, cy - (bb[3] - bb[1]) / 2 - 6), s, font=f_corner, fill=ink_hex)

    # Top Header Banner
    hdr = f"WEAVE // DINK  ·  PICKLEBALL RESERVE REVERSE  ·  {title}"
    f_hdr = fnt(FONT_BOLD, 21)
    bb = d.textbbox((0, 0), hdr, font=f_hdr)
    hw = bb[2] - bb[0]
    d.rounded_rectangle([W // 2 - hw // 2 - 28, 60, W // 2 + hw // 2 + 28, 104], radius=10, fill=ink_hex)
    d.text((W // 2 - hw // 2, 69), hdr, font=f_hdr, fill=paper_hex)

    # LEFT PANEL: Architectural 20' x 44' Pickleball Court Blueprint + Match Endorsement Ledger
    panel_bg = "#1e293b" if dark else "#ffffff"
    d.rounded_rectangle([74, 158, 500, 598], radius=14, fill=panel_bg if not dark else "#27272a", outline=ink_hex, width=3)
    d.text((96, 174), "OFFICIAL 20'×44' COURT & SKINS LEDGER", font=fnt(FONT_MONO, 16), fill=ink_hex)

    # Mini precision pickleball court diagram
    cx0, cy0, cw, ch = 96, 206, 382, 174
    d.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=accent_hex + "22", outline=ink_hex, width=3)
    nvz_l = cx0 + int(cw * (15 / 44))
    nvz_r = cx0 + int(cw * (29 / 44))
    net_x = cx0 + cw // 2
    mid_y = cy0 + ch // 2
    # Kitchen shaded zone
    d.rectangle([nvz_l, cy0 + 3, nvz_r, cy0 + ch - 3], fill=ink_hex + "18", outline=ink_hex, width=2)
    d.line([(cx0, mid_y), (nvz_l, mid_y)], fill=ink_hex, width=2)
    d.line([(nvz_r, mid_y), (cx0 + cw, mid_y)], fill=ink_hex, width=2)
    d.line([(net_x, cy0 - 8), (net_x, cy0 + ch + 8)], fill=accent_hex, width=5)
    d.text((net_x - 28, cy0 + ch // 2 - 9), "KITCHEN", font=fnt(FONT_MONO, 13), fill=ink_hex)

    # 3 Physical Endorsement / Skins Match Witness Lines (sign with Sharpie at the court!)
    d.text((96, 396), "PHYSICAL HAND-TO-HAND COURT ENDORSEMENTS:", font=fnt(FONT_MONO, 13), fill=ink_hex)
    for idx_line in range(3):
        ly = 434 + idx_line * 50
        d.rounded_rectangle([96, ly, 478, ly + 38], radius=6, outline=ink_hex, width=1)
        d.text((106, ly + 10), f"HOP #{idx_line+1} COURT / SCORE / INITIALS:", font=fnt(FONT_MONO, 12), fill=ink_hex)

    # CENTER MEDALLION: Sovereign Noggles Seal + Denomination
    d.ellipse([540, 198, 804, 462], fill=paper_hex, outline=ink_hex, width=5)
    d.ellipse([552, 210, 792, 450], outline=accent_hex, width=2)
    # Draw crisp vector Noggles emblem in center
    nx, ny = 594, 286
    d.rectangle([nx - 22, ny + 18, nx, ny + 30], fill=accent_hex)
    for gx_off in (0, 88):
        d.rectangle([nx + gx_off, ny, nx + gx_off + 68, ny + 68], fill=accent_hex, outline=ink_hex, width=3)
        d.rectangle([nx + gx_off + 12, ny + 12, nx + gx_off + 34, ny + 56], fill="#ffffff")
        d.rectangle([nx + gx_off + 34, ny + 12, nx + gx_off + 56, ny + 56], fill="#111827")
    d.rectangle([nx + 68, ny + 26, nx + 88, ny + 38], fill=accent_hex)
    f_med = fnt(FONT_BOLD, 24)
    m_txt = f"{denom} DINK"
    m_bb = d.textbbox((0, 0), m_txt, font=f_med)
    d.text((672 - (m_bb[2] - m_bb[0]) / 2, 378), m_txt, font=f_med, fill=ink_hex)
    d.text((612, 412), "1:1 VAULT TENDER", font=fnt(FONT_MONO, 12), fill=ink_hex)

    # Bottom Center Serial & Legal Clause
    d.rounded_rectangle([528, 484, 816, 598], radius=12, outline=ink_hex, width=2)
    d.text((546, 498), f"SERIAL: {serial}", font=fnt(FONT_MONO, 16), fill=ink_hex)
    d.text((546, 524), "ECDSA-P256 + WEAVE MESH READY", font=fnt(FONT_MONO, 13), fill=accent_hex if dark else ink_hex)
    d.text((546, 548), "Scan QR to verify reserve or tap", font=fnt(FONT_MONO, 12), fill=ink_hex)
    d.text((546, 568), "in iMessage / Court Wallet OS.", font=fnt(FONT_MONO, 12), fill=ink_hex)

    # RIGHT PANEL: Public Verify QR + 1"x1" SCRATCH-OFF PRIVATE KEY VAULT
    d.rounded_rectangle([844, 158, W - 74, 598], radius=14, fill=panel_bg if not dark else "#27272a", outline=ink_hex, width=3)
    d.text((868, 174), "DIGITAL CLAIM & MESH BRIDGE", font=fnt(FONT_MONO, 16), fill=ink_hex)

    draw_qr_matrix(d, 868, 210, 176, f"VERIFY:{serial}:{denom}", fg="#111827", bg="#ffffff")
    d.text((1062, 218), "PUBLIC VERIFY", font=fnt(FONT_BOLD, 16), fill=ink_hex)
    d.text((1062, 244), "Scan with phone", font=fnt(FONT_MONO, 13), fill=ink_hex)
    d.text((1062, 264), "camera to check", font=fnt(FONT_MONO, 13), fill=ink_hex)
    d.text((1062, 284), "live vault status", font=fnt(FONT_MONO, 13), fill=ink_hex)
    d.text((1062, 304), "& Noun traits.", font=fnt(FONT_MONO, 13), fill=ink_hex)

    # 1"x1" Scratch-Off Sticker Target Box!
    claim_key = hashlib.sha256((serial + ":PRIV").encode()).hexdigest()[:16].upper()
    scratch_zone_bg = "#18181b" if dark else (ink_hex + "14")
    d.rounded_rectangle([868, 408, W - 98, 574], radius=12, fill=scratch_zone_bg, outline=accent_hex, width=3)
    d.text((884, 420), "APPLY 1\"×1\" HOLO SCRATCH STICKER:", font=fnt(FONT_MONO, 13), fill=ink_hex)
    d.rounded_rectangle([884, 448, 1034, 556], radius=10, fill="#09090b", outline=accent_hex, width=3)
    d.text((898, 470), "CLAIM SECRET", font=fnt(FONT_MONO, 13), fill="#fde047")
    d.text((898, 496), claim_key[:8], font=fnt(FONT_MONO, 18), fill="#ffffff")
    d.text((898, 520), claim_key[8:], font=fnt(FONT_MONO, 18), fill="#ffffff")
    d.text((1048, 456), "Unscratched =", font=fnt(FONT_BOLD, 14), fill=ink_hex)
    d.text((1048, 480), "Valid physical", font=fnt(FONT_MONO, 12), fill=ink_hex)
    d.text((1048, 500), "court tender.", font=fnt(FONT_MONO, 12), fill=ink_hex)
    d.text((1048, 524), "Scratch to sweep", font=fnt(FONT_MONO, 12), fill=ink_hex)
    d.text((1048, 542), "to phone/iMsg!", font=fnt(FONT_MONO, 12), fill=ink_hex)

    # Bottom Motto Bar (sized cleanly between bottom corner shields)
    motto = "IN DINK WE TRUST  ·  CC0 NOUNS ART  ·  0.5% FUNDS PUBLIC COURTS"
    f_mot = fnt(FONT_BOLD, 15)
    mbb = d.textbbox((0, 0), motto, font=f_mot)
    d.text((W // 2 - (mbb[2] - mbb[0]) // 2, H - 92), motto, font=f_mot, fill=ink_hex)

    return im.convert("RGB")

# =============================================================================
# 2. GENERATE VERTICAL 9:16 "GOLDEN SLAM" REWARD BONDS (1080 x 1920)
# =============================================================================
def render_vertical_reward_bond(denom, ribbon_top, ribbon_sub, reward_condition, serial,
                                bg_hex, frame_hex, gold_hex, holo_stops, noun_parts, dark=True):
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), bg_hex)

    # Woven guilloche background layer
    g_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g_layer)
    line_c = gold_hex + ("26" if dark else "30")
    line_c2 = frame_hex + ("28" if dark else "24")
    for k in range(-H, W + H, 22):
        gd.line([(k, 0), (k + H, H)], fill=line_c, width=1)
        gd.line([(k, H), (k + H, 0)], fill=line_c2, width=1)

    # Giant interlocking spirograph guilloche behind CC0 Noun portrait
    draw_spirograph_rosette(gd, W // 2, 620, 360, 75, 115, gold_hex + "55", steps=1200, width=3)
    draw_spirograph_rosette(gd, W // 2, 620, 290, 58, 88, frame_hex + "55", steps=1000, width=2)
    draw_spirograph_rosette(gd, 270, 1210, 210, 45, 72, gold_hex + "44", steps=800, width=2)
    im.alpha_composite(g_layer)

    d = ImageDraw.Draw(im)
    # Ornate double-border frame
    d.rectangle([34, 34, W - 34, H - 34], outline=frame_hex, width=10)
    d.rectangle([50, 50, W - 50, H - 50], outline=gold_hex, width=4)
    d.rectangle([62, 62, W - 62, H - 62], outline=frame_hex, width=2)

    # Top Header & Big Value Numeral
    d.rounded_rectangle([84, 88, 630, 226], radius=22, fill=frame_hex, outline=gold_hex, width=4)
    d.text((112, 108), ribbon_top, font=fnt(FONT_SERIF, 42), fill="#ffffff" if not dark else gold_hex)
    d.text((112, 164), ribbon_sub, font=fnt(FONT_MONO, 22), fill="#fde68a" if dark else "#f8fafc")

    f_big = fnt(FONT_SERIF, 118)
    s_val = str(denom)
    vbb = d.textbbox((0, 0), s_val, font=f_big)
    d.text((W - 96 - (vbb[2] - vbb[0]), 78), s_val, font=f_big, fill=gold_hex)
    d.text((W - 390, 212), f"SERIAL {serial}", font=fnt(FONT_MONO, 21), fill=gold_hex if dark else frame_hex)

    # Center Woven Portrait Medallion holding exact 32x32 CC0 Noun
    d.ellipse([230, 310, 850, 930], fill=bg_hex, outline=gold_hex, width=9)
    d.ellipse([250, 330, 830, 910], outline=frame_hex, width=4)
    noun_img = decode_noun([
        find_part("bodies", noun_parts[0]),
        find_part("accessories", noun_parts[1]),
        find_part("heads", noun_parts[2]),
        find_part("glasses", noun_parts[3]),
    ], pixel_scale=15)  # 480x480 exact integer pixels
    im.alpha_composite(noun_img, (W // 2 - 240, 386))
    d = ImageDraw.Draw(im)

    # Achievement / Unlock Pill Banner right beneath portrait
    cond_txt = f"REWARD UNLOCK: {reward_condition}"
    f_cond = fnt(FONT_BOLD, 24)
    cbb = d.textbbox((0, 0), cond_txt, font=f_cond)
    cw_box = cbb[2] - cbb[0] + 64
    d.rounded_rectangle([W // 2 - cw_box // 2, 900, W // 2 + cw_box // 2, 962], radius=30, fill=gold_hex, outline="#111827", width=4)
    d.text((W // 2 - (cbb[2] - cbb[0]) // 2, 916), cond_txt, font=f_cond, fill="#111827")

    # Left Achievement Metadata & Right Translucent Polymer Pickleball Court Window (just like 500 Golden Slam!)
    d.rounded_rectangle([94, 1020, 626, 1384], radius=20, fill=frame_hex + ("44" if dark else "14"), outline=gold_hex, width=3)
    d.text((122, 1048), "CHAMPIONSHIP REWARD LEDGER", font=fnt(FONT_BOLD, 24), fill=gold_hex if dark else frame_hex)
    d.text((122, 1094), "• Redeemable for DINK Court Pot Stakes,", font=fnt(FONT_MONO, 19), fill="#f8fafc" if dark else "#1e293b")
    d.text((122, 1126), "  Pro-Shop Gear, or 1:1 Reserve Vault", font=fnt(FONT_MONO, 19), fill="#f8fafc" if dark else "#1e293b")
    d.text((122, 1168), "• Pass via iMessage Full-Screen Drop,", font=fnt(FONT_MONO, 19), fill="#f8fafc" if dark else "#1e293b")
    d.text((122, 1200), "  Sonic Court Chirp, or Weave Mesh", font=fnt(FONT_MONO, 19), fill="#f8fafc" if dark else "#1e293b")
    d.text((122, 1252), "WITNESS SIGN-OFF / MATCH DATE:", font=fnt(FONT_MONO, 18), fill=gold_hex if dark else frame_hex)
    d.line([(122, 1344), (594, 1344)], fill=gold_hex, width=3)

    # Translucent Polymer Pickleball Court Window (Right side, matching Golden Slam!)
    wx0, wy0, ww, wh = 672, 1004, 304, 396
    poly = Image.new("RGBA", (ww, wh), (0, 0, 0, 0))
    pd = ImageDraw.Draw(poly)
    for py in range(wh):
        t = py / wh
        r_c = int(180 + 70 * math.sin(t * 6.28))
        g_c = int(215 + 35 * math.sin(t * 6.28 + 2.0))
        b_c = int(235 + 20 * math.sin(t * 6.28 + 4.0))
        pd.line([(0, py), (ww, py)], fill=(r_c, g_c, b_c, 215))
    pd.rounded_rectangle([0, 0, ww - 1, wh - 1], radius=24, outline="#ffffff", width=8)
    # Court lines inside polymer window
    pd.rectangle([34, 34, ww - 34, wh - 34], outline="#ffffff", width=4)
    pd.rectangle([34, wh // 2 - 54, ww - 34, wh // 2 + 54], fill=(255, 255, 255, 55), outline="#ffffff", width=3)
    pd.line([(ww // 2, 34), (ww // 2, wh // 2 - 54)], fill="#ffffff", width=3)
    pd.line([(ww // 2, wh // 2 + 54), (ww // 2, wh - 34)], fill="#ffffff", width=3)
    pd.line([(20, wh // 2), (ww - 20, wh // 2)], fill="#0f172a", width=6)
    im.alpha_composite(poly, (wx0, wy0))
    d = ImageDraw.Draw(im)

    # HORIZONTAL IRIDESCENT HOLOGRAPHIC FOIL BAND (y = 1446..1606) with Noggles & 40-Hole Pickleballs!
    hy0, hh = 1446, 156
    holo = Image.new("RGBA", (W, hh), (0, 0, 0, 0))
    hd = ImageDraw.Draw(holo)
    for px in range(W):
        t = px / W
        r_v = int(215 + 40 * math.sin(t * math.pi * 5))
        g_v = int(195 + 55 * math.sin(t * math.pi * 5 + 1.8))
        b_v = int(170 + 80 * math.sin(t * math.pi * 5 + 3.6))
        hd.line([(px, 0), (px, hh)], fill=(r_v, g_v, b_v, 242))
    hd.line([(0, 0), (W, 0)], fill=gold_hex, width=5)
    hd.line([(0, hh - 1), (W, hh - 1)], fill=gold_hex, width=5)
    for idx_h in range(6):
        cx_h = 98 + idx_h * 176
        if idx_h % 2 == 0:
            # Mini Noggles
            hd.rectangle([cx_h - 54, 68, cx_h - 38, 80], fill="#111827")
            for goff in (-38, 12):
                hd.rectangle([cx_h + goff, 48, cx_h + goff + 42, 108], outline="#111827", width=5)
                hd.rectangle([cx_h + goff + 7, 56, cx_h + goff + 21, 100], fill="#ffffff")
                hd.rectangle([cx_h + goff + 21, 56, cx_h + goff + 35, 100], fill="#111827")
            hd.rectangle([cx_h + 4, 72, cx_h + 12, 82], fill="#111827")
        else:
            draw_pickleball_icon(hd, cx_h, hh // 2, 42, "#fef9c3", "#334155", "#111827")
    im.alpha_composite(holo, (0, hy0))
    d = ImageDraw.Draw(im)

    # Bottom Footer Value + QR Claim Seal
    d.text((88, 1632), s_val, font=fnt(FONT_SERIF, 126), fill=gold_hex)
    d.text((436, 1656), f"{ribbon_top}", font=fnt(FONT_BOLD, 30), fill=gold_hex if dark else frame_hex)
    d.text((436, 1698), "BEARER REWARD CERTIFICATE · CC0", font=fnt(FONT_MONO, 19), fill="#e2e8f0" if dark else "#334155")
    d.text((436, 1734), "IN DINK WE TRUST · NOUNS DAO", font=fnt(FONT_BOLD, 21), fill=gold_hex)
    draw_qr_matrix(d, W - 246, 1638, 156, f"BOND:{serial}:{denom}", fg="#111827", bg="#ffffff")

    return im.convert("RGB")

def render_vertical_bond_back(denom, title, serial, bg_hex, gold_hex):
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), bg_hex)
    d = ImageDraw.Draw(im)
    draw_spirograph_rosette(d, W // 2, 480, 310, 65, 95, gold_hex + "40", steps=900, width=2)
    d.rectangle([38, 38, W - 38, H - 38], outline=gold_hex, width=8)
    d.rectangle([56, 56, W - 56, H - 56], outline=gold_hex, width=3)

    t_str = f"{denom} DINK · {title}"
    f_t = fnt(FONT_BOLD, 32)
    bb = d.textbbox((0, 0), t_str, font=f_t)
    d.text((W // 2 - (bb[2] - bb[0]) // 2, 110), t_str, font=f_t, fill=gold_hex)
    d.text((W // 2 - 220, 160), f"REVERSE REGISTRY · {serial}", font=fnt(FONT_MONO, 22), fill="#e2e8f0")

    # Vertical Court Blueprint
    d.rounded_rectangle([160, 250, W - 160, 1020], radius=24, fill="#0f172a", outline=gold_hex, width=4)
    d.rectangle([230, 310, W - 230, 960], outline=gold_hex, width=4)
    d.rectangle([230, 540, W - 230, 730], fill=gold_hex + "22", outline=gold_hex, width=3)
    d.line([(W // 2, 310), (W // 2, 540)], fill=gold_hex, width=3)
    d.line([(W // 2, 730), (W // 2, 960)], fill=gold_hex, width=3)
    d.line([(195, 635), (W - 195, 635)], fill="#ffffff", width=7)
    d.text((W // 2 - 140, 616), " GOLDEN SLAM NET ", font=fnt(FONT_MONO, 24), fill="#111827")

    # Witness & Scratch-Off Vault
    d.rounded_rectangle([120, 1080, W - 120, 1420], radius=22, outline=gold_hex, width=3)
    d.text((160, 1114), "CHAMPIONSHIP WITNESS ENDORSEMENTS", font=fnt(FONT_BOLD, 24), fill=gold_hex)
    for k in range(3):
        ly = 1178 + k * 72
        d.line([(160, ly + 44), (W - 160, ly + 44)], fill=gold_hex, width=2)
        d.text((160, ly), f"OPPONENT / CAPTAIN #{k+1} SIGNATURE:", font=fnt(FONT_MONO, 18), fill="#cbd5e1")

    draw_qr_matrix(d, 130, 1480, 260, f"CLAIM_BOND:{serial}:{denom}", fg="#111827", bg="#ffffff")
    secret = hashlib.sha256((serial + ":BOND_SECRET").encode()).hexdigest()[:16].upper()
    d.rounded_rectangle([430, 1480, W - 120, 1740], radius=20, fill="#111827", outline=gold_hex, width=4)
    d.text((464, 1510), "1\"×1\" SCRATCH-OFF STICKER ZONE", font=fnt(FONT_MONO, 20), fill=gold_hex)
    d.text((464, 1564), f"KEY: {secret[:8]}-{secret[8:]}", font=fnt(FONT_MONO, 26), fill="#ffffff")
    d.text((464, 1624), "Scratch to claim reward in iMessage", font=fnt(FONT_MONO, 19), fill="#cbd5e1")
    d.text((464, 1656), "or tap NFC coin sticker on phone.", font=fnt(FONT_MONO, 19), fill="#cbd5e1")

    d.text((220, 1800), "IN DINK WE TRUST · CC0 NOUNS PUBLIC DOMAIN", font=fnt(FONT_BOLD, 24), fill=gold_hex)
    return im.convert("RGB")

# Render 3 new Vertical Golden Slam Reward Bonds + save to Artifact & Dist!
bond_1000 = render_vertical_reward_bond(
    1000, "GOLDEN PICKLE", "11-0 SHUTOUT TROPHY BOND", "WIN A GAME 11-0 (OFFICIAL PICKLE)",
    "GP-1000-1100-N", "#111317", "#065f46", "#fbbf24", ["#fbbf24", "#34d399", "#fde047"],
    ("body-gold", "accessory-dollar-bling", "head-pickle", "glasses-square-red"), dark=True
)
bond_250 = render_vertical_reward_bond(
    250, "ATP MIRACLE", "AROUND-THE-POST BOUNTY", "CLEAN WINNER AROUND NET POST",
    "ATP-250-0020-N", "#1c1917", "#9a3412", "#5eead4", ["#fb923c", "#5eead4", "#fde68a"],
    ("body-peachy-B", "accessory-glasses-logo-sun", "head-flamingo", "glasses-square-frog-green"), dark=True
)
bond_777 = render_vertical_reward_bond(
    777, "COURT SOVEREIGN", "5-WIN KING OF COURT STREAK", "HOLD COURT #1 FOR 5 STRAIGHT GAMES",
    "KOC-777-0005-N", "#0f172a", "#1d4ed8", "#fde047", ["#60a5fa", "#fde047", "#c084fc"],
    ("body-computerblue", "accessory-bling-gold-ingot", "head-goldcoin", "glasses-square-honey"), dark=True
)

bond_1000.save(os.path.join(ARTIFACT_DIR, "golden_slam_1000_pickle_bond.jpg"), quality=93)
bond_250.save(os.path.join(ARTIFACT_DIR, "golden_slam_250_atp_bond.jpg"), quality=93)
bond_777.save(os.path.join(ARTIFACT_DIR, "golden_slam_777_streak_bond.jpg"), quality=93)

# Save sample standalone Banknote Reverse Showcase (2x2 Front/Back comparison or high-res Reverse)
back_100 = render_horizontal_back(100, "SOVEREIGN PICKLE RESERVE", "PB-100-CC0-001N", "#18181b", "#fef08a", "#eab308", dark=True)
back_1 = render_horizontal_back(1, "KITCHEN FROG · 1/N NOTE", "PB-001-CC0-101A", "#f0fdf4", "#065f46", "#10b981", dark=False)
back_2 = render_horizontal_back(2, "0-0-2 LUCKY DEUCE NOTE", "PB-002-002-002N", "#f0fdfa", "#0f766e", "#f43f5e", dark=False)
back_5 = render_horizontal_back(5, "ERNE TIGER · WOOLWEAVE", "PB-005-CC0-005N", "#eff6ff", "#1e3a8a", "#3b82f6", dark=False)
back_10 = render_horizontal_back(10, "THE KITCHEN · NVZ NOTE", "NVZ-2026-010K", "#fef2f2", "#991b1b", "#f97316", dark=False)
back_20 = render_horizontal_back(20, "AROUND-THE-POST FLAMINGO", "ATP-020-CC0-20N", "#fff7ed", "#9a3412", "#14b8a6", dark=False)
back_50 = render_horizontal_back(50, "SPEED-UP LIGHTNING BANGER", "PB-050-050-050B", "#fefce8", "#1e293b", "#eab308", dark=False)

back_100.save(os.path.join(ARTIFACT_DIR, "dink_100_reverse_back.jpg"), quality=93)
back_1.save(os.path.join(ARTIFACT_DIR, "dink_1_reverse_back.jpg"), quality=93)

# =============================================================================
# 3. ASSEMBLE TRUE 300-DPI DUPLEX REGISTERED FEDEX OFFICE (KINKO'S) 6-PAGE PDF
#    8.5" x 11" Landscape (3300 x 2550 px @ 300 DPI)
#    When printed 2-Sided (Flip on Short Edge in Landscape / Long Edge in Portrait):
#    We format ALL pages in standard 8.5" x 11" PORTRAIT (2550 x 3300 px @ 300 DPI)!
#    In 8.5" x 11" Portrait, "2-Sided: Flip on Long Edge" mirrors LEFT <-> RIGHT (X -> 2550 - X)!
#    Let's place a symmetric 2x2 grid (or 1x3 stack of large 6.14" x 3.45" US-dollar-sized bills!!):
#    WAIT: Real US currency is 6.14" x 2.61" (or 6.2" x 3.48" at 16:9)!
#    In an 8.5" x 11" Portrait page (width=8.5", height=11.0"):
#    3 centered horizontal bills per page at 6.15" x 3.46" (1845 x 1038 px @ 300 DPI),
#    CENTERED horizontally at X = (2550 - 1845)/2 = 352 px!!
#    BECAUSE EACH BILL IS HORIZONTALLY CENTERED ON THE 8.5" PAGE (X_left_margin == X_right_margin == 352 px!),
#    WHEN FLIPPED ON LONG EDGE AT KINKO'S, EVERY CENTERED BILL ALIGNS 100.000% AUTOMATICALLY WITH ITS BACK!!
# =============================================================================
PAGE_W, PAGE_H = 2550, 3300  # Exact 8.5" x 11" Portrait at 300 DPI!

def draw_crop_marks(draw, x, y, w, h):
    L = 32
    G = 10
    c = "#475569"
    # Top-left
    draw.line([(x - G - L, y), (x - G, y)], fill=c, width=2)
    draw.line([(x, y - G - L), (x, y - G)], fill=c, width=2)
    # Top-right
    draw.line([(x + w + G, y), (x + w + G + L, y)], fill=c, width=2)
    draw.line([(x + w, y - G - L), (x + w, y - G)], fill=c, width=2)
    # Bottom-left
    draw.line([(x - G - L, y + h), (x - G, y + h)], fill=c, width=2)
    draw.line([(x, y + h + G), (x, y + h + G + L)], fill=c, width=2)
    # Bottom-right
    draw.line([(x + w + G, y + h), (x + w + G + L, y + h)], fill=c, width=2)
    draw.line([(x + w, y + h + G), (x + w, y + h + G + L)], fill=c, width=2)

def make_3up_centered_page(bills, header_label):
    """3 full-size 6.0" x 3.375" (1800 x 1012 px @ 300 DPI) centered bills per 8.5x11 Portrait sheet.
       Centered X means X_margin = 375px on BOTH left and right — 100% immune to Long-Edge duplex swap error!"""
    page = Image.new("RGB", (PAGE_W, PAGE_H), "#ffffff")
    d = ImageDraw.Draw(page)
    d.text((375, 48), header_label, font=fnt(FONT_MONO, 24), fill="#334155")
    bw, bh = 1800, 1012  # Exact 6.00" x 3.37" crisp pocket currency size!
    x0 = (PAGE_W - bw) // 2  # 375 px on left AND 375 px on right!
    for idx, b_im in enumerate(bills):
        y0 = 110 + idx * (bh + 56)
        resized = b_im.convert("RGB").resize((bw, bh), Image.LANCZOS)
        page.paste(resized, (x0, y0))
        draw_crop_marks(d, x0, y0, bw, bh)
    return page

def make_3up_vertical_bonds_page(bonds, header_label, mirror_lr=False):
    """3 vertical 9:16 Golden Slam Bonds side-by-side on 8.5x11 Landscape-rotated onto Portrait:
       Actually 2x2 grid or 3 side-by-side rotated 90deg (which IS centered 1800x1012 horizontal!)
       Wait: rotating a 9:16 vertical bond 90° clockwise turns 1080x1920 into 1920x1080 (16:9)!!
       So 3 vertical Golden Slam Bonds rotated 90° fit the EXACT SAME centered 6.00" x 3.375" 3-up layout
       with ZERO left-right duplex offset error!!"""
    rotated = [
        b.convert("RGB").transpose(Image.ROTATE_270 if mirror_lr else Image.ROTATE_90)
        for b in bonds
    ]
    return make_3up_centered_page(rotated, header_label)

f_1 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_1_1796770137820.jpg"))
f_2 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_2_1796770470234.jpg"))
f_5 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_5_1796770157531.jpg"))
f_10 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_10_1796770471163.jpg"))
f_20 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_20_clean_1796770194426.jpg"))
f_50 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_50_1796770473525.jpg"))
f_100 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_100_1796770166819.jpg"))
f_500 = Image.open(os.path.join(ARTIFACT_DIR, "cc0_noun_dink_500_vertical_1796770477978.jpg"))

vback_500 = render_vertical_bond_back(500, "GOLDEN SLAM RESERVE BOND", "GS-500-040-000N", "#1e1b4b", "#fde68a")
vback_1000 = render_vertical_bond_back(1000, "GOLDEN PICKLE 11-0 SHUTOUT", "GP-1000-1100-N", "#111317", "#fbbf24")
vback_250 = render_vertical_bond_back(250, "ATP MIRACLE REWARD BOND", "ATP-250-0020-N", "#1c1917", "#5eead4")

p1 = make_3up_centered_page([f_1, f_5, f_20], "SHEET 1 FRONT  ·  1 / 5 / 20 DINK COURT NOTES  ·  PRINT 100% ACTUAL SIZE · 2-SIDED FLIP LONG EDGE")
p2 = make_3up_centered_page([back_1, back_5, back_20], "SHEET 1 BACK (DUPLEX ALIGNED)  ·  1 / 5 / 20 DINK REVERSE REGISTRY & SCRATCH-OFF VAULT")
p3 = make_3up_centered_page([f_2, f_10, f_100], "SHEET 2 FRONT  ·  2 (0-0-2) / 10 (KITCHEN) / 100 (SOVEREIGN PICKLE)  ·  100% ACTUAL SIZE")
p4 = make_3up_centered_page([back_2, back_10, back_100], "SHEET 2 BACK (DUPLEX ALIGNED)  ·  2 / 10 / 100 DINK REVERSE REGISTRY & SCRATCH-OFF VAULT")
p5 = make_3up_vertical_bonds_page([f_500, bond_1000, bond_250], "SHEET 3 FRONT  ·  VERTICAL GOLDEN SLAM REWARD BONDS (500 / 1000 / 250 DINK) · ROTATED FOR DUPLEX LOCK", mirror_lr=False)
p6 = make_3up_vertical_bonds_page([vback_500, vback_1000, vback_250], "SHEET 3 BACK (DUPLEX ALIGNED)  ·  VERTICAL GOLDEN SLAM REWARD BOND REVERSE REGISTRY", mirror_lr=True)

pdf_dist = os.path.join(DIST_DIR, "Weave_Dink_Kinkos_Duplex_300DPI.pdf")
pdf_art = os.path.join(ARTIFACT_DIR, "Weave_Dink_Kinkos_Duplex_300DPI.pdf")
p1.save(pdf_dist, "PDF", resolution=300.0, save_all=True, append_images=[p2, p3, p4, p5, p6])
p1.save(pdf_art, "PDF", resolution=300.0, save_all=True, append_images=[p2, p3, p4, p5, p6])
print("Saved 6-page 300-DPI Duplex Kinko's PDF:", pdf_dist, f"({os.path.getsize(pdf_dist)/1024/1024:.2f} MB)")
