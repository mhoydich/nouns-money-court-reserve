#!/usr/bin/env python3
"""
Nouns Money — TREASURY CURRENCY, ART STOCK CERTIFICATES & EL SEGUNDO SMALL BUSINESS RESERVE (#101 -> #124)
Mints 24 museum-grade real-currency & American Bank Note Co. (ABNCo) engraved equity plates:
  1. Main Street Treasury Series (8 ultra-currency-like banknotes: $1, $2, $5, $10, $20, $50, $100, $500)
     - True 156x66.3 mm US Dollar / Puloon ATM aspect ratio (1792x762)
     - Crane & Co. cotton-linen paper with red & blue micro-security fibers
     - Real mathematical NumPy spirograph/guilloche corner rosettes & continuous woven lathe border
     - Horizontal steel-engraved intaglio line-screen CC0 @nouns/assets portrait inside oval medallion
     - Vertical embedded security thread, 12-ES District Seal, Treasury Seal, OCR serials, M. HOYDICH (MH) signature
  2. Art Stock Certificates of Tomorrow (8 engraved 1600x1120 ABNCo Bearer Equity & Patronage Shares)
     - Classic wide multi-color guilloche frame, top-center engraved vignette, NUMBER / SHARES boxes
     - Formal charter typography, embossed corporate seal, real scannable Tezos FA2 QR registry
     - 4 perforated detachable quarterly dividend/perk coupons along the bottom edge
  3. El Segundo Small Business Reserve (8 currency-grade merchant notes for real El Segundo independents)
     - Blue Butterfly Coffee Co., Smoky Hollow Roasters, The Coffee Bar, El Segundo Brewing Co.,
       Five Point Five Brewing, Sugar Monkey & Boardroom, Studio Antiques, ESMoA & Jame Enoteca

Writes:
  - 24 retina WebP plates -> assets/<id>.webp
  - 24 bespoke 1200x630 Duplex Unfurl Shrine OG cards -> assets/og/<id>.jpg
  - 24 TZIP-21 Tezos metadata JSONs -> api/tezos-metadata/<100..123>.json
  - scripts/treasury_equity_24_manifest.json (merged automatically by build_site.py!)
"""
import json
import math
import os
import sys
import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import (
    SITE_DIR, SITE_ASSETS, FONT_SERIF, FONT_SANS, FONT_MONO,
    fnt, hex_rgb, hex_rgba, build_cc0_noun_png,
)

OG_DIR = os.path.join(SITE_ASSETS, "og")
os.makedirs(OG_DIR, exist_ok=True)
FONT_ITAL = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
FONT_SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"

def fnt_reg(size):
    try:
        return ImageFont.truetype(FONT_SERIF_REG, size)
    except Exception:
        return fnt(FONT_SERIF, size)

def fnt_ital(size):
    try:
        return ImageFont.truetype(FONT_ITAL, size)
    except Exception:
        return fnt(FONT_SERIF, size)

# ---------------------------------------------------------------------------
# 1. CRANE & CO. COTTON-LINEN PAPER + RED/BLUE SECURITY FIBERS
# ---------------------------------------------------------------------------
def make_cotton_paper(w, h, base_hex, seed=2027):
    rng = np.random.default_rng(seed)
    base = np.array(hex_rgb(base_hex), dtype=np.float32)
    # Fine rag grain + subtle horizontal laid-paper watermark lines
    grain = rng.standard_normal((h, w)).astype(np.float32) * 3.8
    y_grid = np.linspace(0, h, h, dtype=np.float32)[:, None]
    laid = np.sin(y_grid * 0.95) * 1.4
    arr = np.clip(base[None, None, :] + grain[:, :, None] + laid[:, :, None], 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")

    # Scatter subtle red & blue cotton-rag security fibers (signature of real US currency paper!)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(160):
        x0 = int(rng.integers(20, w - 20))
        y0 = int(rng.integers(20, h - 20))
        ang = float(rng.uniform(0, math.tau))
        ln = float(rng.uniform(8, 22))
        x1 = x0 + math.cos(ang) * ln
        y1 = y0 + math.sin(ang) * ln
        col = (180, 48, 62, 55) if rng.random() < 0.5 else (42, 82, 165, 55)
        d.line([(x0, y0), (x1, y1)], fill=col, width=1)
    return img

# ---------------------------------------------------------------------------
# 2. REAL MATHEMATICAL GUILLOCHE / SPIROGRAPH LATHE ENGINE
# ---------------------------------------------------------------------------
def draw_guilloche_rosette(draw, cx, cy, R, r_ratio, d_ratio, petals, ink_rgba, accent_rgba, layers=3):
    """Draw multi-layered spirograph guilloche rosette (banknote corner ornament)."""
    for layer in range(layers):
        scale = 1.0 - layer * 0.14
        R_l = R * scale
        r_l = R_l * r_ratio
        d_l = R_l * d_ratio
        phase = layer * (math.pi / petals)
        steps = 480
        pts = []
        for i in range(steps + 1):
            t = (i / steps) * math.tau * 2.0
            # Epitrochoid / rosette modulation
            rad = R_l * (0.72 + 0.24 * math.cos(petals * t + phase)) + d_l * 0.18 * math.cos((petals * 2) * t)
            x = cx + rad * math.cos(t) + r_l * 0.12 * math.cos((petals - 1) * t)
            y = cy + rad * math.sin(t) - r_l * 0.12 * math.sin((petals - 1) * t)
            pts.append((x, y))
        col = ink_rgba if layer % 2 == 0 else accent_rgba
        draw.line(pts, fill=col, width=2 if layer == 0 else 1)

def draw_guilloche_border(draw, x0, y0, x1, y1, band_w, ink_rgba, accent_rgba, freq=0.14):
    """Draw continuous banknote/ABNCo woven sinusoidal guilloche border around rectangle."""
    # Outer & inner hairline security rules
    for off, w in [(0, 3), (6, 1), (band_w, 2), (band_w + 5, 1)]:
        draw.rectangle([x0 + off, y0 + off, x1 - off, y1 - off], outline=ink_rgba, width=w)

    # Woven 3-strand sinusoidal guilloche ribbon on all 4 sides
    amp = (band_w - 14) * 0.42
    mid_off = band_w * 0.5
    phases = [0.0, 2.094, 4.188]

    # Top & Bottom horizontal weaves
    xs = np.linspace(x0 + band_w * 0.6, x1 - band_w * 0.6, 520)
    for pi, ph in enumerate(phases):
        col = ink_rgba if pi != 1 else accent_rgba
        pts_top = [(float(x), float(y0 + mid_off + amp * math.sin(x * freq + ph))) for x in xs]
        pts_bot = [(float(x), float(y1 - mid_off + amp * math.sin(x * freq + ph))) for x in xs]
        draw.line(pts_top, fill=col, width=2 if pi == 0 else 1)
        draw.line(pts_bot, fill=col, width=2 if pi == 0 else 1)

    # Left & Right vertical weaves
    ys = np.linspace(y0 + band_w * 0.6, y1 - band_w * 0.6, 260)
    for pi, ph in enumerate(phases):
        col = ink_rgba if pi != 1 else accent_rgba
        pts_l = [(float(x0 + mid_off + amp * math.sin(y * freq + ph)), float(y)) for y in ys]
        pts_r = [(float(x1 - mid_off + amp * math.sin(y * freq + ph)), float(y)) for y in ys]
        draw.line(pts_l, fill=col, width=2 if pi == 0 else 1)
        draw.line(pts_r, fill=col, width=2 if pi == 0 else 1)

def draw_serrated_seal(draw, cx, cy, rad, ink_rgba, fill_rgba, top_txt, center_txt, bot_txt):
    """Federal Reserve / Treasury serrated banknote seal."""
    teeth = 36
    pts = []
    for i in range(teeth * 2):
        ang = (i / (teeth * 2)) * math.tau
        r = rad if i % 2 == 0 else rad - 6
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill_rgba, outline=ink_rgba)
    draw.ellipse([cx - rad + 10, cy - rad + 10, cx + rad - 10, cy + rad - 10], outline=ink_rgba, width=2)
    draw.ellipse([cx - rad + 16, cy - rad + 16, cx + rad - 16, cy + rad - 16], outline=ink_rgba, width=1)
    draw.text((cx, cy - rad * 0.42), top_txt, fill=ink_rgba, font=fnt(FONT_MONO, 13), anchor="mm")
    draw.text((cx, cy + 1), center_txt, fill=ink_rgba, font=fnt(FONT_SERIF, 28), anchor="mm")
    draw.text((cx, cy + rad * 0.42), bot_txt, fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

def draw_engraved_portrait_oval(img, cx, cy, rx, ry, head_idx, glasses_idx, body_idx, acc_idx, ink_hex, accent_hex, paper_hex):
    """Place a CC0 @nouns/assets portrait inside an authentic steel-engraved banknote oval."""
    d = ImageDraw.Draw(img, "RGBA")
    ink_rgba = hex_rgba(ink_hex, 235)
    acc_rgba = hex_rgba(accent_hex, 190)

    # Multi-ring guilloche oval frame
    for dr, w, col in [(16, 2, ink_rgba), (11, 1, acc_rgba), (6, 3, ink_rgba), (0, 2, ink_rgba)]:
        d.ellipse([cx - rx - dr, cy - ry - dr, cx + rx + dr, cy + ry + dr], outline=col, width=w)

    # Scalloped lathe lace around oval perimeter
    steps = 360
    lace = []
    for i in range(steps + 1):
        t = (i / steps) * math.tau
        wobble = 1.0 + 0.032 * math.sin(28 * t)
        lace.append((cx + (rx + 10) * wobble * math.cos(t), cy + (ry + 10) * wobble * math.sin(t)))
    d.line(lace, fill=ink_rgba, width=1)

    # Subtle horizontal engraving lines inside the oval background
    oval_mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(oval_mask).ellipse([cx - rx + 2, cy - ry + 2, cx + rx - 2, cy + ry - 2], fill=255)

    bg_tint = Image.new("RGBA", img.size, hex_rgba(paper_hex, 255))
    bd = ImageDraw.Draw(bg_tint, "RGBA")
    for yy in range(int(cy - ry), int(cy + ry), 5):
        bd.line([(cx - rx, yy), (cx + rx, yy)], fill=hex_rgba(ink_hex, 36), width=1)
    img.paste(bg_tint, (0, 0), oval_mask)

    # Build CC0 Noun sprite and apply subtle steel-plate intaglio line-screen
    tag = f"te_{head_idx}_{glasses_idx}_{body_idx}_{acc_idx}"
    sprite = build_cc0_noun_png(tag, head_idx, glasses_idx, body_idx, acc_idx, target_px=int(min(rx, ry) * 1.95))
    # Subtle intaglio scanline modulation over the sprite so it feels steel-engraved yet unmistakably CC0 Noun
    sp_arr = np.array(sprite, dtype=np.float32)
    sh, sw, _ = sp_arr.shape
    lines = (np.sin(np.arange(sh, dtype=np.float32) * 1.35) * 0.08 + 0.96)[:, None, None]
    sp_arr[:, :, :3] = np.clip(sp_arr[:, :, :3] * lines, 0, 255)
    engraved_sprite = Image.fromarray(sp_arr.astype(np.uint8), "RGBA")

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    px = int(cx - engraved_sprite.width // 2)
    py = int(cy - engraved_sprite.height // 2 + 12)
    layer.paste(engraved_sprite, (px, py), engraved_sprite)
    # Clip sprite neatly to oval
    clipped = Image.composite(layer, Image.new("RGBA", img.size, (0, 0, 0, 0)), oval_mask)
    img.alpha_composite(clipped)

def make_qr_stamp(url, size, fg_hex, bg_hex):
    qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=4, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    im = qr.make_image(fill_color=fg_hex, back_color=bg_hex).convert("RGBA")
    return im.resize((size, size), Image.NEAREST)

# ---------------------------------------------------------------------------
# 3. RENDERER A: REAL-WORLD CURRENCY-GRADE BANKNOTE (1792x762 = 156x66.3mm)
# ---------------------------------------------------------------------------
def render_currency_banknote(spec):
    (nid, title, cat, denom, word_denom, serial, head_idx, glasses_idx, body_idx, acc_idx,
     rev_id, paper_hex, ink_hex, accent_hex, serial_hex, issuer_top, district_code,
     district_sub, motto, story, addr_line) = spec

    W, H = 1792, 762
    img = make_cotton_paper(W, H, paper_hex, seed=abs(hash(nid)) % 100000)
    d = ImageDraw.Draw(img, "RGBA")

    ink_rgba = hex_rgba(ink_hex, 238)
    acc_rgba = hex_rgba(accent_hex, 195)
    ser_rgba = hex_rgba(serial_hex, 235)

    # 1. Background faint security guilloche mesh across field
    for x in range(120, W - 120, 28):
        pts = [(x + 8 * math.sin(y * 0.03), y) for y in range(95, H - 95, 16)]
        d.line(pts, fill=hex_rgba(accent_hex, 24), width=1)

    # 2. Embedded vertical security thread (subtle woven metallic ribbon, like US $100)
    tx = int(W * 0.645)
    for yy in range(78, H - 78, 22):
        d.rectangle([tx - 7, yy, tx + 7, min(yy + 13, H - 78)], fill=hex_rgba(accent_hex, 72))
    d.line([(tx - 8, 76), (tx - 8, H - 76)], fill=hex_rgba(ink_hex, 55), width=1)
    d.line([(tx + 8, 76), (tx + 8, H - 76)], fill=hex_rgba(ink_hex, 55), width=1)

    # 3. Continuous woven guilloche outer border
    draw_guilloche_border(d, 30, 26, W - 30, H - 26, 48, ink_rgba, acc_rgba, freq=0.15)

    # 4. Four corner spirograph rosettes + bold engraved denomination numerals
    corners = [(112, 102), (W - 112, 102), (112, H - 102), (W - 112, H - 102)]
    for cx, cy in corners:
        draw_guilloche_rosette(d, cx, cy, 58, 0.38, 0.45, 12, ink_rgba, acc_rgba, layers=3)
        d.ellipse([cx - 38, cy - 34, cx + 38, cy + 34], fill=hex_rgba(paper_hex, 240), outline=ink_rgba, width=2)
        df_sz = 38 if len(denom) <= 3 else 30
        d.text((cx + 2, cy + 2), denom, fill=hex_rgba(accent_hex, 90), font=fnt(FONT_SERIF, df_sz), anchor="mm")
        d.text((cx, cy), denom, fill=ink_rgba, font=fnt(FONT_SERIF, df_sz), anchor="mm")

    # 5. Top Banknote Header Banner
    d.text((W // 2, 102), issuer_top, fill=ink_rgba, font=fnt(FONT_SERIF, 32), anchor="mm")
    d.text((W // 2, 134), addr_line, fill=acc_rgba, font=fnt(FONT_MONO, 15), anchor="mm")
    d.line([(230, 152), (W - 230, 152)], fill=hex_rgba(ink_hex, 130), width=1)

    # 6. Center Steel-Engraved Portrait Oval (CC0 @nouns/assets)
    draw_engraved_portrait_oval(img, W // 2, H // 2 + 6, 168, 206, head_idx, glasses_idx, body_idx, acc_idx, ink_hex, accent_hex, paper_hex)
    d = ImageDraw.Draw(img, "RGBA")

    # 7. Left Side: OCR Serial Number + Federal Reserve-Style District Seal + Legal Notice
    d.text((230, 188), serial, fill=ser_rgba, font=fnt(FONT_MONO, 27), anchor="lm")
    draw_serrated_seal(d, 355, 368, 92, ink_rgba, hex_rgba(paper_hex, 235), "DISTRICT", district_code, district_sub)
    d.text((228, 498), "THIS NOTE IS NEIGHBORHOOD TENDER", fill=ink_rgba, font=fnt(FONT_MONO, 13), anchor="lm")
    d.text((228, 516), "FOR ALL DEBTS, COURTS & HOSPITALITY", fill=ink_rgba, font=fnt(FONT_MONO, 13), anchor="lm")

    # 8. Right Side: Treasury Seal + Large Ghost Denomination + OCR Serial + Series
    d.text((W - 230, 188), "SERIES 2027 · MH", fill=ink_rgba, font=fnt(FONT_MONO, 18), anchor="rm")
    draw_serrated_seal(d, W - 355, 358, 86, ser_rgba, hex_rgba(paper_hex, 235), "TREASURY", "MH", "EL SEGUNDO")
    d.text((W - 230, 488), serial, fill=ser_rgba, font=fnt(FONT_MONO, 27), anchor="rm")
    d.text((W - 230, 520), f"EL SEGUNDO · 90245 · 5.5 SQ MI", fill=acc_rgba, font=fnt(FONT_MONO, 13), anchor="rm")

    # 9. Bottom Engraved Signature Lines + Spelled-Out Denomination Ribbon
    d.text((355, 582), "M. Hoydich", fill=ink_rgba, font=fnt_ital(30), anchor="mm")
    d.line([(235, 602), (475, 602)], fill=ink_rgba, width=1)
    d.text((355, 618), "TREASURER · MAIN STREET RESERVE · MH", fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    d.text((W - 355, 582), "Nouns Money Press", fill=ink_rgba, font=fnt_ital(26), anchor="mm")
    d.line([(W - 475, 602), (W - 235, 602)], fill=ink_rgba, width=1)
    d.text((W - 355, 618), "REGISTRAR · TEZOS FA2 & COTTON LEDGER", fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    # Center-bottom spelled-out denomination plaque + clean motto band
    d.rectangle([W // 2 - 265, 608, W // 2 + 265, 654], fill=hex_rgba(paper_hex, 248), outline=ink_rgba, width=2)
    d.text((W // 2, 631), word_denom, fill=ink_rgba, font=fnt(FONT_SERIF, 24), anchor="mm")
    d.rectangle([W // 2 - 310, 660, W // 2 + 310, 682], fill=hex_rgba(paper_hex, 235))
    d.text((W // 2, 671), motto, fill=acc_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    out_webp = os.path.join(SITE_ASSETS, f"{nid}.webp")
    img.convert("RGB").save(out_webp, "WEBP", quality=92, method=6)
    return img.convert("RGB")

# ---------------------------------------------------------------------------
# 4. RENDERER B: AMERICAN BANK NOTE CO. ART STOCK CERTIFICATE (1600x1120)
# ---------------------------------------------------------------------------
def render_stock_certificate(spec):
    (nid, title, cat, shares_str, cert_no, head_idx, glasses_idx, body_idx, acc_idx,
     rev_id, border_hex, ink_hex, paper_hex, company_name, subtitle_law,
     charter_line1, charter_line2, coupons, story) = spec

    W, H = 1600, 1120
    img = make_cotton_paper(W, H, paper_hex, seed=abs(hash(nid)) % 100000)
    d = ImageDraw.Draw(img, "RGBA")

    b_rgba = hex_rgba(border_hex, 242)
    i_rgba = hex_rgba(ink_hex, 240)
    soft_b = hex_rgba(border_hex, 68)

    # 1. Wide Ornate ABNCo Multi-Color Guilloche Border Frame (excluding bottom coupon strip)
    CERT_H = 870
    draw_guilloche_border(d, 34, 30, W - 34, CERT_H, 68, b_rgba, i_rgba, freq=0.14)
    # 4 heavy ABNCo corner rosettes
    for cx, cy in [(74, 70), (W - 74, 70), (74, CERT_H - 40), (W - 74, CERT_H - 40)]:
        draw_guilloche_rosette(d, cx, cy, 44, 0.42, 0.5, 10, b_rgba, i_rgba, layers=3)

    # Faint sun-ray watermark behind charter text
    cx_m, cy_m = W // 2, 460
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        d.line([(cx_m, cy_m), (cx_m + 420 * math.cos(rad), cy_m + 260 * math.sin(rad))], fill=hex_rgba(border_hex, 22), width=1)

    # 2. NUMBER & SHARES Engraved Boxes (Top-Left & Top-Right)
    d.rectangle([142, 134, 456, 206], fill=hex_rgba(paper_hex, 245), outline=b_rgba, width=2)
    d.text((156, 152), "NUMBER", fill=b_rgba, font=fnt(FONT_MONO, 14), anchor="lm")
    d.text((300, 178), cert_no, fill=hex_rgba("#991b1b", 240), font=fnt(FONT_MONO, 24), anchor="mm")

    d.rectangle([W - 456, 134, W - 142, 206], fill=hex_rgba(paper_hex, 245), outline=b_rgba, width=2)
    d.text((W - 442, 152), "SHARES", fill=b_rgba, font=fnt(FONT_MONO, 14), anchor="lm")
    d.text((W - 298, 178), shares_str, fill=i_rgba, font=fnt(FONT_SERIF, 24), anchor="mm")

    # 3. Top-Center Engraved Vignette (CC0 @nouns/assets inside classical ABNCo medallion)
    draw_engraved_portrait_oval(img, W // 2, 214, 118, 108, head_idx, glasses_idx, body_idx, acc_idx, border_hex, ink_hex, paper_hex)
    d = ImageDraw.Draw(img, "RGBA")

    # 4. Formal Incorporated Header & Company Name
    d.text((W // 2, 354), subtitle_law, fill=b_rgba, font=fnt(FONT_MONO, 15), anchor="mm")
    d.text((W // 2, 408), company_name, fill=i_rgba, font=fnt(FONT_SERIF, 44), anchor="mm")
    d.line([(240, 444), (W - 240, 444)], fill=b_rgba, width=2)
    d.line([(320, 450), (W - 320, 450)], fill=soft_b, width=1)

    # 5. Classical Charter Body Copy
    d.text((W // 2, 492), "THIS CERTIFIES THAT", fill=b_rgba, font=fnt(FONT_MONO, 16), anchor="mm")
    # Bearer name line
    d.text((W // 2, 536), "THE BEARER OF THIS NUMBERED COTTON SHEET", fill=i_rgba, font=fnt_ital(34), anchor="mm")
    d.line([(310, 560), (W - 310, 560)], fill=hex_rgba(ink_hex, 120), width=1)
    d.text((W // 2, 598), charter_line1, fill=i_rgba, font=fnt_reg(24), anchor="mm")
    d.text((W // 2, 632), charter_line2, fill=i_rgba, font=fnt_reg(22), anchor="mm")
    d.text((W // 2, 668), "Transferable in person on Main Street or cryptographically via Tezos FA2 QR Registry · Fully Paid & Non-Assessable.",
           fill=hex_rgba(ink_hex, 180), font=fnt_ital(18), anchor="mm")

    # 6. Corporate Embossed Seal (Bottom-Left), Signatures (Center), & Tezos QR Registry (Bottom-Right)
    draw_serrated_seal(d, 250, 734, 68, b_rgba, hex_rgba(paper_hex, 245), "CORPORATE", "MH", "SEAL 2027")

    # Registrar & President signatures
    d.text((620, 728), "M. Hoydich", fill=i_rgba, font=fnt_ital(34), anchor="mm")
    d.line([(480, 752), (760, 752)], fill=i_rgba, width=1)
    d.text((620, 772), "PRESIDENT & ISSUER · MH", fill=b_rgba, font=fnt(FONT_MONO, 13), anchor="mm")

    d.text((980, 728), "El Segundo · 90245", fill=i_rgba, font=fnt_ital(28), anchor="mm")
    d.line([(840, 752), (1120, 752)], fill=i_rgba, width=1)
    d.text((980, 772), "TRANSFER AGENT · NOUNS MONEY PRESS", fill=b_rgba, font=fnt(FONT_MONO, 13), anchor="mm")

    # Real Scannable Tezos FA2 QR Code (cleanly above bottom guilloche frame)
    qr_url = f"https://nouns-money-court-reserve.mhoydich.workers.dev/n/{nid}"
    qr_im = make_qr_stamp(qr_url, 114, ink_hex, paper_hex)
    img.paste(qr_im, (W - 284, 654), qr_im)
    d.rectangle([W - 288, 650, W - 166, 772], outline=b_rgba, width=2)
    d.text((W - 227, 785), "VERIFY ON TEZOS", fill=b_rgba, font=fnt(FONT_MONO, 11), anchor="mm")

    # 7. PERFORATED DETACHABLE QUARTERLY DIVIDEND COUPONS ALONG BOTTOM EDGE!
    perf_y = 894
    for x in range(36, W - 36, 18):
        d.line([(x, perf_y), (x + 9, perf_y)], fill=hex_rgba(ink_hex, 150), width=2)
    d.text((54, perf_y - 11), "✂ DETACHABLE 2027 PATRONAGE DIVIDEND COUPONS — PRESENT AT COUNTER OR SCAN QR",
           fill=b_rgba, font=fnt(FONT_MONO, 12), anchor="lm")

    cw = (W - 108) // 4
    for idx, (q_label, perk_title, perk_sub) in enumerate(coupons):
        cx0 = 36 + idx * (cw + 12)
        cy0 = 912
        cx1 = cx0 + cw
        cy1 = H - 28
        d.rectangle([cx0, cy0, cx1, cy1], fill=hex_rgba(paper_hex, 245), outline=b_rgba, width=2)
        d.rectangle([cx0 + 6, cy0 + 6, cx1 - 6, cy1 - 6], outline=soft_b, width=1)
        d.text((cx0 + 18, cy0 + 26), f"{q_label} · {cert_no}", fill=b_rgba, font=fnt(FONT_MONO, 13), anchor="lm")
        d.text((cx0 + cw // 2, cy0 + 78), perk_title, fill=i_rgba, font=fnt(FONT_SERIF, 22), anchor="mm")
        d.text((cx0 + cw // 2, cy0 + 114), perk_sub, fill=hex_rgba(ink_hex, 190), font=fnt(FONT_MONO, 13), anchor="mm")
        d.text((cx0 + cw // 2, cy1 - 22), "BEARER DIVIDEND · MH", fill=b_rgba, font=fnt(FONT_MONO, 11), anchor="mm")

    out_webp = os.path.join(SITE_ASSETS, f"{nid}.webp")
    img.convert("RGB").save(out_webp, "WEBP", quality=92, method=6)
    return img.convert("RGB")

# ---------------------------------------------------------------------------
# 5. BESPOKE 1200x630 DUPLEX UNFURL SHRINE OG CARD
# ---------------------------------------------------------------------------
def build_og_card(nid, obverse_img, rev_id, title, denom, serial, accent_hex):
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), (11, 13, 19))
    d = ImageDraw.Draw(canvas)
    acc = hex_rgb(accent_hex)

    # Subtle top & bottom hairline rules
    d.rectangle([28, 24, W - 28, H - 24], outline=(38, 44, 58), width=2)
    d.text((54, 48), "NOUNS MONEY · EL SEGUNDO, CA · MH", fill=acc, font=fnt(FONT_MONO, 15))
    d.text((W - 54, 48), serial, fill=(148, 163, 184), font=fnt(FONT_MONO, 15), anchor="ra")

    # Place obverse cleanly on left/center and reverse peek on right
    rev_path = os.path.join(SITE_ASSETS, f"{rev_id}.webp")
    if os.path.exists(rev_path):
        rev = Image.open(rev_path).convert("RGB")
        rev.thumbnail((420, 340), Image.LANCZOS)
        canvas.paste(rev, (W - rev.width - 56, 138))
        d.rectangle([W - rev.width - 57, 137, W - 55, 138 + rev.height + 1], outline=(71, 85, 105), width=2)

    obv = obverse_img.copy()
    obv.thumbnail((650, 380), Image.LANCZOS)
    canvas.paste(obv, (54, 112))
    d.rectangle([53, 111, 54 + obv.width + 1, 112 + obv.height + 1], outline=acc, width=2)

    d.text((54, H - 86), title[:54], fill=(248, 250, 252), font=fnt(FONT_SERIF, 28))
    d.text((54, H - 48), f"DENOMINATION: {denom}  ·  STEEL-ENGRAVED COTTON & TEZOS FA2", fill=(148, 163, 184), font=fnt(FONT_MONO, 14))

    og_path = os.path.join(OG_DIR, f"{nid}.jpg")
    canvas.save(og_path, "JPEG", quality=90)

# ---------------------------------------------------------------------------
# 6. THE 24 NEW PLATES (#101 -> #124)
# ---------------------------------------------------------------------------
TREASURY_NOTES = [
    # SET 1: REAL-WORLD CURRENCY-GRADE BANKNOTES ("MAIN STREET TREASURY SERIES", #101-#108)
    ("treasury-1-one-noun", "Treasury Note · $1 One Noun", "treasury_currency", "1", "ONE NOUN · RESERVE NOTE", "ES 001012027 A",
     25, 0, 2, 57, "back-first-light", "#f1ecdc", "#1a2f23", "#2d6a4f", "#14532d",
     "FEDERAL COURT RESERVE OF EL SEGUNDO", "12-ES", "CALIFORNIA",
     "IN GOOD GAMES WE TRUST · COTTON-LINEN SERIES 2027 · MH",
     "Authentic US Dollar Crane & Co. cotton-rag geometry: red & blue pulp fibers, spirograph rosettes, 12-ES District Seal, and steel-engraved CC0 Noun #25.",
     "MAIN STREET & RICHMOND · EL SEGUNDO, CA 90245"),

    ("treasury-2-two-nouns", "Treasury Note · $2 Two Nouns", "treasury_currency", "2", "TWO NOUNS · MONTICELLO EDITION", "ES 001022027 B",
     84, 3, 7, 100, "back-dawn-courtyard", "#eaeff2", "#172a3a", "#2b5c80", "#1e3a8a",
     "UNITED COURTS OF THE SOUTH BAY", "12-SB", "90245",
     "THE LUCKY TWO-DOLLAR COURT NOTE · SERIES 2027 · MH",
     "Rare $2 denomination slate-blue reserve note with engraved Monticello-inspired lathe frame and lucky pocket-carry geometry.",
     "MAIN STREET RESERVE · EL SEGUNDO, CALIFORNIA"),

    ("treasury-5-five-nouns", "Treasury Note · $5 Five Nouns", "treasury_currency", "5", "FIVE NOUNS · SMOKY HOLLOW NOTE", "ES 001032027 C",
     112, 7, 15, 66, "back-watertower-dusk", "#f4ebe1", "#3a2318", "#9a4a24", "#7c2d12",
     "SMOKY HOLLOW TREASURY NOTE", "12-SH", "5.5 SQ MI",
     "GOOD FOR ONE MORNING POUR-OVER OR ONE DOUBLES SET · MH",
     "Copper-umber five-noun banknote printed on warm kraft cotton with woven guilloche corners and Smoky Hollow district mark.",
     "SIERRA ST & GRAND AVE · EL SEGUNDO, CA 90245"),

    ("treasury-10-gold-cert", "1928 Gold Certificate · $10 Ten Nouns", "treasury_currency", "10", "TEN NOUNS · GOLD CERTIFICATE", "ES 001042027 G",
     143, 11, 9, 81, "back-sovereign-vault-rotunda", "#f5eed9", "#241e12", "#b47b19", "#a16207",
     "GOLD CERTIFICATE · MAIN STREET RESERVE", "12-AU", "GOLD SEAL",
     "REDEEMABLE IN COLD PINTS, ESPRESSO & GOODWILL · MH",
     "Homage to the 1928 US Gold Certificate — amber-gold treasury seal, charcoal intaglio engraving, and warm bullion parchment.",
     "140 MAIN STREET · EL SEGUNDO, CALIFORNIA"),

    ("treasury-20-pacific-sage", "Treasury Note · $20 Twenty Nouns", "treasury_currency", "20", "TWENTY NOUNS · PACIFIC RESERVE", "ES 001052027 D",
     201, 14, 18, 91, "back-marine-layer", "#e7efe8", "#153226", "#1e6b4e", "#047857",
     "PACIFIC COAST COURT RESERVE", "12-LA", "SOUTH BAY",
     "TWENTY YEARS & COUNTING · COTTON RESERVE · MH",
     "The workhorse $20 ATM banknote — Swiss-inspired sage security tint, embedded vertical thread, and crisp Puloon cassette sizing.",
     "EL SEGUNDO TO PALOS VERDES · CALIFORNIA"),

    ("treasury-50-sunset-crimson", "Treasury Note · $50 Fifty Nouns", "treasury_currency", "50", "FIFTY NOUNS · GOLDEN HOUR NOTE", "ES 001062027 E",
     179, 5, 22, 65, "back-venice-drum-sunset", "#f3e7ea", "#3b1420", "#9f1239", "#881337",
     "LOS ANGELES RESERVE BANKNOTE", "12-LAX", "SUNSET",
     "DINNER ON MAIN STREET · HIGH-DENOMINATION TENDER · MH",
     "Crimson-plum fifty-noun reserve bill with multi-phase corner spirographs and dusk-rose cotton-rag paper.",
     "MAIN STREET & IMPERIAL · EL SEGUNDO, CA"),

    ("treasury-100-benji-intaglio", "Treasury Note · $100 One Hundred Nouns", "treasury_currency", "100", "ONE HUNDRED NOUNS · RESERVE", "ES 001072027 F",
     33, 16, 10, 100, "back-catalinatrench", "#edf0f3", "#102136", "#1d4ed8", "#1e3a8a",
     "THE HUNDRED · EL SEGUNDO RESERVE", "12-ES", "CENTURY",
     "BLUE-THREAD INTAGLIO RESERVE · NOT LEGAL TENDER. JUST TENDER. · MH",
     "Flagship $100 banknote with iconic blue security ribbon, steel-engraved horizontal intaglio portrait oval, and 12-ES seal.",
     "5.5 SQUARE MILES · EL SEGUNDO, CALIFORNIA"),

    ("treasury-500-swiss-reserve", "Treasury Note · $500 High Reserve", "treasury_currency", "500", "FIVE HUNDRED NOUNS · VAULT NOTE", "ES 001082027 H",
     219, 22, 25, 57, "back-joshua-tree-starvault", "#eee9f2", "#231636", "#6d28d9", "#5b21b6",
     "SOVEREIGN NEIGHBORHOOD RESERVE", "12-VAULT", "SERIES 27",
     "HIGH-DENOMINATION TOURNAMENT & PATRONAGE RESERVE · MH",
     "Euro-500 & Swiss Franc inspired violet-silver vault banknote for tournament jackpots and collector framing.",
     "HOYDICH PRESS · EL SEGUNDO & TEZOS FA2"),
]

EL_SEGUNDO_BIZ_NOTES = [
    # SET 3: EL SEGUNDO SMALL BUSINESS RESERVE (8 real verified El Segundo independents, #117-#124)
    ("es-blue-butterfly-coffee", "Blue Butterfly Coffee Co. · 351 Main St", "el_segundo_biz", "5", "FIVE DINK · MORNING POUR SCRIP", "ESB-351-MAIN-01",
     12, 3, 2, 57, "back-poppy-headlands", "#eaf1f8", "#102a4c", "#1d63b8", "#1e40af",
     "BLUE BUTTERFLY COFFEE CO. · EST. MAIN ST", "351-MS", "MAIN ST",
     "GOOD FOR ONE ESPRESSO, LATTE OR MORNING CHAT · MH",
     "23+ year Main Street mainstay named for the native El Segundo Blue Butterfly — neighborhood coffee tender that circulates between courts and counter.",
     "351 MAIN STREET · EL SEGUNDO, CA 90245"),

    ("es-smoky-hollow-roasters", "Smoky Hollow Roasters · 118 Sierra St", "el_segundo_biz", "10", "TEN DINK · ROASTERY RESERVE", "ESB-118-SIERRA-02",
     47, 7, 15, 81, "back-watertower-dusk", "#f3ebe2", "#2f1b10", "#a6511e", "#9a3412",
     "SMOKY HOLLOW COFFEE ROASTERS", "118-SS", "SIERRA ST",
     "HALF-KAF, EDGE OF DARKNESS & FRESH BEANS · MH",
     "Industrial-courtyard craft roastery in Smoky Hollow — redeemable for small-batch whole beans, pour-overs, and work-session fuel.",
     "118 SIERRA STREET UNIT C · EL SEGUNDO, CA 90245"),

    ("es-the-coffee-bar", "The Coffee Bar · 520 Center St", "el_segundo_biz", "5", "FIVE DINK · FLAT WHITE & CANELE", "ESB-520-CENTER-03",
     64, 14, 18, 66, "back-dawn-courtyard", "#edf2ec", "#1b3324", "#2e7d53", "#166534",
     "THE COFFEE BAR · FARM-TO-CUP RESERVE", "520-CS", "CENTER ST",
     "ANALOG NEIGHBORHOOD HOSPITALITY · 520 CENTER ST · MH",
     "Independent farm-to-cup neighborhood coffee house on Center Street — crisp sage scrip for flat whites, warm caneles, and Coffee 101 mornings.",
     "520 CENTER STREET · EL SEGUNDO, CA 90245"),

    ("es-brewing-taproom", "El Segundo Brewing Co. · 140 Main St", "el_segundo_biz", "10", "TEN DINK · TAPROOM PINT SCRIP", "ESB-140-MAIN-04",
     98, 11, 9, 100, "back-hop-conservatory", "#f2efe2", "#1d2e18", "#5c7a29", "#3f6212",
     "EL SEGUNDO BREWING COMPANY · TAPROOM", "140-MS", "HOP RESERVE",
     "CITRA, PACIFIC PRISM, MAYBERRY & CROWLERS TO GO · MH",
     "Award-winning Main Street craft taproom tender — pass a crisp hop-emerald note across the bar after Friday doubles.",
     "140 MAIN STREET · EL SEGUNDO, CA 90245"),

    ("es-five-point-five", "Five Point Five Brewing · 137 Nevada St", "el_segundo_biz", "5.5", "FIVE POINT FIVE · SQUARE MILES", "ESB-137-NEVADA-05",
     131, 5, 7, 91, "back-marine-layer", "#e9eff4", "#12263a", "#c26d1f", "#1d4ed8",
     "FIVE POINT FIVE BREWING COMPANY", "5.5-MI", "NEVADA ST",
     "INSPIRED BY EL SEGUNDO'S 5.5 SQUARE MILES · MH",
     "Named for El Segundo's exact 5.5 square miles — a 5.5-denomination local note for Food Truck Fridays, trivia nights, and patio pours.",
     "137 NEVADA STREET · EL SEGUNDO, CA 90245"),

    ("es-sugar-monkey-boardroom", "Sugar Monkey & Boardroom · Smoky Hollow", "el_segundo_biz", "10", "TEN DINK · SOCIAL CLUB RESERVE", "ESB-339-IND-06",
     156, 16, 22, 65, "back-echo-stage", "#f1eaf4", "#2d1638", "#9333ea", "#6b21a8",
     "SMOKY HOLLOW SOCIAL & BREWING RESERVE", "339-IN", "INDIANA ST",
     "TRIVIA NIGHTS, NATURAL WINE & SMALL-BATCH POURS · MH",
     "Community brewery & taproom scrip celebrating Smoky Hollow's playful social-club energy at Sugar Monkey & Boardroom.",
     "339 INDIANA ST & SMOKY HOLLOW · EL SEGUNDO, CA"),

    ("es-studio-antiques", "Studio Antiques · 337 Richmond St", "el_segundo_biz", "20", "TWENTY DINK · VINYL & TREASURE", "ESB-337-RICH-07",
     182, 15, 25, 57, "back-vinyl-listening-alcove", "#f4ece3", "#361e1b", "#8c2d38", "#7f1d1d",
     "STUDIO ANTIQUES · RICHMOND STREET", "337-RS", "VINYL CRATE",
     "TURNTABLES, FIRST PRESSINGS & TIMELESS FINDS · MH",
     "One block off Main on Richmond Street — sepia-burgundy collector scrip for vinyl crates, mid-century glass, and treasure hunting.",
     "337 RICHMOND STREET · EL SEGUNDO, CA 90245"),

    ("es-esmoa-jame", "ESMoA & Jame Enoteca · Main St Culture", "el_segundo_biz", "50", "FIFTY DINK · ART & PASTA RESERVE", "ESB-208-MAIN-08",
     223, 22, 10, 100, "back-redwood-clearing", "#f5efe6", "#2c1d18", "#b5482a", "#9a3412",
     "MAIN STREET ART & TABLE RESERVE", "208-MS", "ESMoA / JAME",
     "EXPERIMENTAL ART AT 208 · HANDMADE PASTA AT 241 · MH",
     "A Main Street evening in one banknote — gallery curiosity at El Segundo Museum of Art followed by Californian-Italian pasta at Jame Enoteca.",
     "208 & 241 MAIN STREET · EL SEGUNDO, CA 90245"),
]

ART_STOCK_CERTIFICATES = [
    # SET 2: ART STOCK CERTIFICATES OF TOMORROW (8 engraved 1600x1120 ABNCo share sheets, #109-#116)
    ("equity-neighborhood-patron", "Neighborhood Patronage Share · Class A", "art_equity", "ONE (1)", "ES-EQ-2027-001",
     33, 3, 10, 100, "back-first-light", "#c2551a", "#1f1914", "#f5efe1",
     "MAIN STREET PATRONAGE SYNDICATE",
     "INCORPORATED UNDER THE LAWS OF EL SEGUNDO (5.5 SQ. MI.) & TEZOS FA2",
     "is the registered bearer of ONE (1) Neighborhood Patronage Art Share,",
     "entitling the holder to quarterly in-kind dividends at participating Main Street independents.",
     [("Q1 2027", "2 POUR-OVERS", "MAIN ST ROASTERS"),
      ("Q2 2027", "2 CRAFT PINTS", "TAPROOM DIVIDEND"),
      ("Q3 2027", "1 PRINT PROOF", "COTTON ARCHIVE"),
      ("Q4 2027", "ANNUAL SUPPER", "SHAREHOLDER TABLE")],
     "Classic ABNCo orange-border stock certificate reimagined for 2027: customers buy a framable $100 art share that pays quarterly coffee, pint, and print dividends instead of loyalty points."),

    ("equity-art-backed-treasury", "Art-Backed Treasury Certificate · Steel Plate", "art_equity", "TEN (10)", "ES-EQ-2027-002",
     219, 16, 22, 65, "back-sovereign-vault-rotunda", "#1d4e89", "#111c2d", "#eff2f6",
     "THE NOUNS MONEY ENGRAVING PRESS",
     "CHARTERED IN LOS ANGELES COUNTY · ON-CHAIN PROVENANCE VIA TEZOS FA2",
     "holds TEN (10) Fractional Steel-Plate Print & Reserve Units,",
     "backed 1:1 by archival cotton editions and numbered intaglio sanctuary plates.",
     [("Q1 2027", "SIGNED PROOF", "EDITION #101-124"),
      ("Q2 2027", "STUDIO VISIT", "EL SEGUNDO PRESS"),
      ("Q3 2027", "ATELIER VOTE", "NEXT SERIES BRIEF"),
      ("Q4 2027", "VAULT FOLIO", "ANNUAL BOX SET")],
     "Cobalt-blue ABNCo share sheet pairing physical museum-grade printmaking with cryptographic Tezos FA2 authenticity — the art stock certificate of tomorrow."),

    ("equity-civic-55-bond", "El Segundo 5.5 Sq. Mi. Civic Mural Bond", "art_equity", "FIVE (5)", "ES-EQ-2027-003",
     131, 7, 18, 91, "back-poppy-headlands", "#1b6b46", "#13291e", "#edf3ee",
     "FIVE POINT FIVE CIVIC ART TRUST",
     "MUNICIPAL PATRONAGE BOND · EL SEGUNDO, CALIFORNIA · ZIP 90245",
     "is the bearer of FIVE (5) Civic Culture & Public Art Bonds,",
     "funding alley murals, public pickleball nets, and Main Street shade trees.",
     [("Q1 2027", "MURAL CREDIT", "NAME ON PLAQUE"),
      ("Q2 2027", "COURT PASS", "SPRING LADDER"),
      ("Q3 2027", "GALLERY NIGHT", "ESMoA WALK"),
      ("Q4 2027", "CIVIC SEAL", "YEAR-END PROOF")],
     "Forest-green municipal bond certificate showing how neighborhoods can crowdfund public joy with framable paper bonds and tangible seasonal perks."),

    ("equity-main-st-coop", "Main Street Small Business Co-Op Share", "art_equity", "ONE (1)", "ES-EQ-2027-004",
     98, 11, 9, 81, "back-hop-conservatory", "#9b1c31", "#261217", "#f6eeef",
     "DOWNTOWN EL SEGUNDO MERCHANT CO-OP",
     "SMALL BUSINESS PATRONAGE EQUITY · ZERO-FEE LOCAL CLEARINGHOUSE",
     "owns ONE (1) Preferred Member Share of the Main Street Merchant Co-Op,",
     "redeemable across coffee houses, taprooms, bookshops, and vinyl counters with zero 3% card fees.",
     [("Q1 2027", "ZERO-FEE DROP", "10% BONUS SCRIP"),
      ("Q2 2027", "MERCHANT WALK", "VIP TASTING"),
      ("Q3 2027", "SUMMER NIGHT", "MAIN ST BLOCK"),
      ("Q4 2027", "HOLIDAY MINT", "GIFT FOLIO")],
     "Crimson ABNCo preferred stock designed for small business coalitions: turns regulars into proud card-carrying local stakeholders while bypassing credit-card processing drag."),

    ("equity-agent-microcorp", "2027 Agent-Run Micro-Corp Equity Share", "art_equity", "100", "ES-EQ-2027-005",
     201, 22, 15, 57, "back-shortwave-lattice", "#5b21b6", "#1c1330", "#f1eef7",
     "POINTCAST AUTONOMOUS STUDIO, INC.",
     "HYBRID HUMAN-AGENT MICRO-ENTERPRISE · HTTP x402 & TEZOS FA2 LEDGER",
     "holds ONE HUNDRED (100) Common Revenue-Participation Units,",
     "settled automatically by AI agents over x402 and verifiable on paper via QR.",
     [("Q1 2027", "x402 PAYOUT", "AGENT LEDGER"),
      ("Q2 2027", "COMPUTE GRANT", "STUDIO CREDITS"),
      ("Q3 2027", "PRINT DROP", "100-NOTE FOLIO"),
      ("Q4 2027", "GOVERNANCE", "ROADMAP VOTE")],
     "Royal-plum future equity certificate bridging physical 19th-century engraving with 2027 autonomous AI micro-corporations and PointCast Bot Money."),

    ("equity-perpetual-espresso", "Perpetual Espresso & Roastery Dividend", "art_equity", "ONE (1)", "ES-EQ-2027-006",
     47, 14, 2, 66, "back-dawn-courtyard", "#9a6b16", "#241b0c", "#f6f1e3",
     "SMOKY HOLLOW ROASTING & ESPRESSO CO.",
     "PERPETUAL CONSUMABLE DIVIDEND CERTIFICATE · ROASTED IN EL SEGUNDO",
     "is the bearer of ONE (1) Perpetual Roastery Dividend Certificate,",
     "yielding freshly roasted whole-bean bags and morning espresso pours every season.",
     [("Q1 2027", "12OZ ROAST", "WINTER BLEND"),
      ("Q2 2027", "12OZ ROAST", "SPRING SINGLE"),
      ("Q3 2027", "12OZ ROAST", "SUMMER COLD"),
      ("Q4 2027", "12OZ ROAST", "HOLIDAY LOT")],
     "Antique-gold coffee roastery share certificate — how an independent cafe raises upfront equipment capital from regulars in exchange for framable, tradable bean dividends."),

    ("equity-south-bay-solar", "South Bay Solar & Court Lights Trust", "art_equity", "TWENTY (20)", "ES-EQ-2027-007",
     179, 5, 7, 100, "back-catalinatrench", "#0f766e", "#0e2626", "#eaf3f2",
     "SOUTH BAY MICROGRID & COURT TRUST",
     "LOCAL CLEAN-ENERGY & RECREATION TRUST · CALIFORNIA COASTAL ZONE",
     "holds TWENTY (20) Kilowatt-Hour & Night-Court Lighting Units,",
     "converting rooftop Pacific sunshine into free evening pickleball floodlights.",
     [("Q1 2027", "NIGHT COURT", "2HR FLOODLIGHT"),
      ("Q2 2027", "SOLAR CREDIT", "50 KWH OFFSET"),
      ("Q3 2027", "SUNSET MIXER", "SOUTH BAY OPEN"),
      ("Q4 2027", "GRID REPORT", "ANNUAL METER")],
     "Slate-teal infrastructure trust certificate uniting neighborhood solar microgrids with community pickleball court lighting."),

    ("equity-hoydich-founders", "The Hoydich Press Founders' Certificate · MH", "art_equity", "ONE (1)", "ES-EQ-2027-100",
     84, 0, 25, 57, "back-twenty-year-promenade", "#7f1d1d", "#211111", "#f6eee8",
     "THE HOYDICH PRESS · EL SEGUNDO",
     "FOUNDERS' CLASS-A ART & CURRENCY CHARTER · SIGNED MH · SERIES 2027",
     "is a Founding Patron of Nouns Money & The Hoydich Press,",
     "holding perpetual archival provenance across all physical cotton notes and Tezos FA2 drops.",
     [("Q1 2027", "FIRST PRESS", "SIGNED PROOF"),
      ("Q2 2027", "ATM KEYCARD", "MAIN ST ACCESS"),
      ("Q3 2027", "ARCHIVE SEAT", "CURATOR VOTE"),
      ("Q4 2027", "CENTURY BOX", "COMPLETE FOLIO")],
     "Deep-burgundy Founders' Certificate signed MH — the keystone art stock certificate tying together physical currency, local El Segundo commerce, and Tezos FA2."),
]

def main():
    manifest = []
    token_id = 100  # Continues right after Century #0..99!
    tezos_dir = os.path.join(SITE_DIR, "api", "tezos-metadata")
    os.makedirs(tezos_dir, exist_ok=True)

    # 1. Mint 8 Treasury Currency Banknotes + 8 El Segundo Small Business Notes
    for spec in TREASURY_NOTES + EL_SEGUNDO_BIZ_NOTES:
        nid, title, cat, denom, word_denom, serial, h_i, g_i, b_i, a_i, rev_id, paper_hex, ink_hex, acc_hex, ser_hex, issuer_top, d_code, d_sub, motto, story, addr = spec
        im = render_currency_banknote(spec)
        build_og_card(nid, im, rev_id, title, denom, serial, acc_hex)
        manifest.append({
            "id": nid,
            "title": title,
            "category": cat,
            "denom": denom,
            "serial": serial,
            "trait": f"head-#{h_i} · glasses-#{g_i} · guilloche-currency · MH",
            "story": story,
            "file": f"/assets/{nid}.webp",
            "image": f"/assets/{nid}.webp",
            "og_image": f"/assets/og/{nid}.jpg",
            "orientation": "landscape",
            "reverse": rev_id,
            "aspect": "banknote",
        })
        meta = {
            "name": f"Nouns Money · {title}",
            "description": story,
            "symbol": "NMONEY",
            "decimals": 0,
            "artifactUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{nid}.webp",
            "displayUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/og/{nid}.jpg",
            "thumbnailUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{nid}.webp",
            "attributes": [
                {"name": "Category", "value": cat},
                {"name": "Denomination", "value": denom},
                {"name": "Serial", "value": serial},
                {"name": "Issuer", "value": "MH · Nouns Money · El Segundo"},
                {"name": "Location", "value": addr},
            ],
        }
        with open(os.path.join(tezos_dir, f"{token_id}.json"), "w") as f:
            json.dump(meta, f, indent=2)
        token_id += 1
        print(f"  [CURRENCY #{token_id}] {nid} -> {denom} ({serial})")

    # 2. Mint 8 ABNCo Art Stock Certificates of Tomorrow
    for spec in ART_STOCK_CERTIFICATES:
        nid, title, cat, shares_str, cert_no, h_i, g_i, b_i, a_i, rev_id, b_hex, i_hex, p_hex, co_name, sub_law, c1, c2, coupons, story = spec
        im = render_stock_certificate(spec)
        build_og_card(nid, im, rev_id, title, f"{shares_str} SHARE", cert_no, b_hex)
        manifest.append({
            "id": nid,
            "title": title,
            "category": cat,
            "denom": shares_str,
            "serial": cert_no,
            "trait": f"head-#{h_i} · glasses-#{g_i} · abnco-stock-certificate · MH",
            "story": story,
            "file": f"/assets/{nid}.webp",
            "image": f"/assets/{nid}.webp",
            "og_image": f"/assets/og/{nid}.jpg",
            "orientation": "landscape",
            "reverse": rev_id,
            "aspect": "certificate",
        })
        meta = {
            "name": f"Nouns Money · {title}",
            "description": story,
            "symbol": "NMONEY",
            "decimals": 0,
            "artifactUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{nid}.webp",
            "displayUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/og/{nid}.jpg",
            "thumbnailUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{nid}.webp",
            "attributes": [
                {"name": "Category", "value": "Art Stock Certificate"},
                {"name": "Shares", "value": shares_str},
                {"name": "Certificate No.", "value": cert_no},
                {"name": "Company", "value": co_name},
                {"name": "Registrar", "value": "MH · The Hoydich Press"},
            ],
        }
        with open(os.path.join(tezos_dir, f"{token_id}.json"), "w") as f:
            json.dump(meta, f, indent=2)
        token_id += 1
        print(f"  [EQUITY   #{token_id}] {nid} -> {shares_str} ({cert_no})")

    out_manifest = os.path.join(SITE_DIR, "scripts", "treasury_equity_24_manifest.json")
    with open(out_manifest, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nDONE! Minted {len(manifest)} Treasury Currency, Art Stock Certificate & El Segundo Small Business plates -> {out_manifest}")

if __name__ == "__main__":
    main()
