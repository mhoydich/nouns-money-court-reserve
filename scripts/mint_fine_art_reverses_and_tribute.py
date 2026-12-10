#!/usr/bin/env python3
"""
Nouns Money (@nounsmoneyxyz) — Fine-Art Steel-Plate Intaglio Reverse Engine
& Pink Floyd "Comfortably Numb (1979 · The Wall)" CC0 Noun Tribute Scrip.

Rules enforced on ALL Reverse Backs:
  - STRICTLY ZERO Noggles, ZERO characters, ZERO utilitarian form boxes.
  - Original, poetic, aspirational sanctuaries (no fabricated claims on real municipal buildings).
  - Vectorized NumPy + SciPy dual-burin curved line-engraving halftone shader + Sobel contour etching.
  - Multi-band braided guilloche border, 4 scalloped corner spirograph medallions,
    left-fifth iridescent polymer geodesic constellation strip, and ornate baroque
    filigree jewel-framed REAL ISO-scannable QR code seal.
"""
import hashlib
import json
import math
import os
import re
import subprocess
import numpy as np
from scipy.ndimage import gaussian_filter, sobel
import qrcode
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
REFS_DIR = "/home/antigravity/dink-currency/nouns_refs"
EDITIONS_DIR = "/home/antigravity/dink-currency/editions"
SITE_DIR = "/home/antigravity/nouns-money-site"
SITE_ASSETS = os.path.join(SITE_DIR, "assets")
os.makedirs(EDITIONS_DIR, exist_ok=True)
os.makedirs(SITE_ASSETS, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_SERIF_ITAL = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def fnt(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(FONT_SERIF, size)

def hex_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def hex_rgba(h, a=255):
    r, g, b = hex_rgb(h)
    return (r, g, b, a)

# =============================================================================
# 1. EXACT CC0 @nouns/assets SVG -> PIXEL-PERFECT TRANSPARENT PNG RASTERIZER
# =============================================================================
def build_cc0_noun_png(tag, head_idx, glasses_idx, body_idx, acc_idx, target_px=960):
    svg_path = os.path.join(REFS_DIR, f"{tag}.svg")
    js = f"""
    const fs = require('fs');
    const {{ ImageData, getNounData }} = require('/home/antigravity/dink-currency/node_modules/@nouns/assets');
    const {{ buildSVG }} = require('/home/antigravity/dink-currency/node_modules/@nouns/sdk');
    const seed = {{ background: 0, body: {body_idx}, accessory: {acc_idx}, head: {head_idx}, glasses: {glasses_idx} }};
    const {{ parts }} = getNounData(seed);
    const svg = buildSVG(parts, ImageData.palette, '00000000');
    fs.writeFileSync({json.dumps(svg_path)}, svg);
    """
    subprocess.run(["node", "-e", js], check=True)
    with open(svg_path, "r") as f:
        svg_txt = f.read()
    # Nouns SDK SVG uses 320x320 viewBox with integer 10x10 rects
    grid = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    rect_re = re.compile(r'<rect\s+width="(\d+)"\s+height="(\d+)"\s+x="(\d+)"\s+y="(\d+)"\s+fill="#([0-9a-fA-F]{6,8})"\s*/>')
    for m in rect_re.finditer(svg_txt):
        rw, rh, rx, ry, col = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)
        if len(col) == 8 and col.endswith("00"):
            continue
        c = hex_rgba(col[:6], 255)
        if rw > 0 and rh > 0:
            gd.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], fill=c)
    out = grid.resize((target_px, target_px), Image.NEAREST)
    out.save(os.path.join(REFS_DIR, f"{tag}.png"))
    return out

# =============================================================================
# 2. VECTORIZED NUMPY MULTI-OCTAVE fBm & STEEL-PLATE BURIN ENGRAVING SHADER
# =============================================================================
def fbm2d(shape, scale=64.0, octaves=4, seed=42, lacunarity=2.0, gain=0.5):
    rng = np.random.default_rng(seed)
    H, W = shape
    acc = np.zeros((H, W), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    cur_scale = scale
    for _ in range(octaves):
        gh = max(4, int(H / cur_scale) + 2)
        gw = max(4, int(W / cur_scale) + 2)
        small = rng.standard_normal((gh, gw)).astype(np.float32)
        up = np.array(Image.fromarray(small, mode="F").resize((W, H), Image.BICUBIC), dtype=np.float32)
        acc += amp * up
        norm += amp
        amp *= gain
        cur_scale = max(2.0, cur_scale / lacunarity)
    acc /= max(norm, 1e-6)
    mn, mx = acc.min(), acc.max()
    return (acc - mn) / max(mx - mn, 1e-6)

def render_steel_engraved_plate(
    W, H, darkness_field, wash_rgb, paper_hex, ink_hex, ink2_hex,
    vignette_mask, seed=101, line_pitch=5.0, dark_paper=False
):
    """
    Transforms a continuous-tone scene darkness_field (0=highlight, 1=deep shadow)
    and RGB watercolor wash into a tactile Orell-Fussli / BEP copper- & steel-plate
    intaglio engraving on 100% cotton banknote paper.
    """
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paper_rgb = np.array(hex_rgb(paper_hex), dtype=np.float32)
    ink1 = np.array(hex_rgb(ink_hex), dtype=np.float32)
    ink2 = np.array(hex_rgb(ink2_hex), dtype=np.float32)

    # Cotton rag paper fiber micro-grain
    grain_fine = fbm2d((H, W), scale=6.0, octaves=2, seed=seed + 7) - 0.5
    grain_coarse = fbm2d((H, W), scale=55.0, octaves=3, seed=seed + 13) - 0.5
    paper = np.clip(
        paper_rgb[None, None, :] + grain_fine[:, :, None] * 9.0 + grain_coarse[:, :, None] * 7.0,
        0, 255
    )

    # Edge contour enhancement (burin outline bite along architectural & landscape silhouettes)
    D = np.clip(darkness_field, 0.0, 1.0)
    gx = sobel(D, axis=1)
    gy = sobel(D, axis=0)
    edges = np.clip(np.hypot(gx, gy) * 0.55, 0.0, 0.48)
    D_etched = np.clip(D * 0.90 + edges, 0.0, 1.0)

    # Organic burin flow warp so engraving lines breathe like hand-cut steel plates
    warp = (fbm2d((H, W), scale=140.0, octaves=2, seed=seed + 29) - 0.5) * 8.5

    # Primary curved horizontal-wave burin family
    phi1 = (yy + 10.5 * np.sin(xx / 185.0 + 0.4) + 4.0 * np.cos(xx / 73.0) + warp) / line_pitch
    wave1 = 0.5 + 0.5 * np.cos(2.0 * np.pi * phi1)  # 0..1 ridges
    # Anti-aliased line coverage proportional to D_etched
    duty1 = np.clip(D_etched * 1.06 - 0.03, 0.0, 0.96)
    aa = 0.16
    stroke1 = np.clip((duty1 - wave1 + aa) / (2.0 * aa), 0.0, 1.0)

    # Secondary 36-degree cross-hatch burin family in mid-to-deep shadows
    rot = xx * 0.5878 + yy * 0.8090
    phi2 = (rot + 8.0 * np.sin((xx - yy) / 160.0) - warp * 0.7) / (line_pitch * 1.12)
    wave2 = 0.5 + 0.5 * np.cos(2.0 * np.pi * phi2)
    duty2 = np.clip((D_etched - 0.34) * 1.25, 0.0, 0.88)
    stroke2 = np.clip((duty2 - wave2 + aa) / (2.0 * aa), 0.0, 1.0)

    # Tertiary fine stipple/mezzo-tint in deepest shadows (>0.68)
    phi3 = (xx * 0.8090 - yy * 0.5878) / (line_pitch * 0.95)
    wave3 = 0.5 + 0.5 * np.cos(2.0 * np.pi * phi3)
    duty3 = np.clip((D_etched - 0.64) * 1.45, 0.0, 0.75)
    stroke3 = np.clip((duty3 - wave3 + aa) / (2.0 * aa), 0.0, 1.0)

    if not dark_paper:
        # Blend subtle polychrome intaglio wash into paper inside vignette
        wash_strength = (0.34 + 0.22 * (1.0 - D)) * vignette_mask
        canvas = paper * (1.0 - wash_strength[:, :, None]) + wash_rgb * wash_strength[:, :, None]

        # Apply primary + cross-hatch steel ink strokes masked by vignette
        ink_cov1 = stroke1 * vignette_mask * 0.88
        ink_cov2 = np.maximum(stroke2 * 0.78, stroke3 * 0.65) * vignette_mask
        canvas = canvas * (1.0 - ink_cov1[:, :, None]) + ink1[None, None, :] * ink_cov1[:, :, None]
        canvas = canvas * (1.0 - ink_cov2[:, :, None]) + ink2[None, None, :] * ink_cov2[:, :, None]
    else:
        # Nocturne reverse plate: luminous silver/gold/cyan burin lines engraved onto deep midnight stock!
        L = 1.0 - D  # Lightness field
        L_etched = np.clip(L * 0.90 + edges * 0.85, 0.0, 1.0)
        nduty1 = np.clip(L_etched * 1.05 - 0.04, 0.0, 0.95)
        nstroke1 = np.clip((nduty1 - wave1 + aa) / (2.0 * aa), 0.0, 1.0)
        nduty2 = np.clip((L_etched - 0.38) * 1.25, 0.0, 0.85)
        nstroke2 = np.clip((nduty2 - wave2 + aa) / (2.0 * aa), 0.0, 1.0)

        wash_strength = 0.42 * vignette_mask
        canvas = paper * (1.0 - wash_strength[:, :, None]) + wash_rgb * wash_strength[:, :, None]
        cov1 = nstroke1 * vignette_mask * 0.86
        cov2 = nstroke2 * vignette_mask * 0.72
        canvas = canvas * (1.0 - cov1[:, :, None]) + ink1[None, None, :] * cov1[:, :, None]
        canvas = canvas * (1.0 - cov2[:, :, None]) + ink2[None, None, :] * cov2[:, :, None]

    return Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

# =============================================================================
# 3. ORNATE BANKNOTE BORDER, POLYMER CONSTELLATION WINDOW & BAROQUE REAL QR SEAL
# =============================================================================
def draw_spiro_medallion(draw, cx, cy, rad, ink_hex, acc_hex, fill_hex, year_txt=None):
    # Scalloped 16-lobe guilloche outer aura
    for loop_scale, col, w in [(1.02, ink_hex, 3), (0.90, acc_hex, 2)]:
        R = rad * loop_scale
        r = R * (3.0 / 16.0)
        d = R * 0.25
        pts = []
        for i in range(721):
            t = (i / 720.0) * 6.0 * math.pi
            x = cx + (R - r) * math.cos(t) + d * math.cos(((R - r) / r) * t)
            y = cy + (R - r) * math.sin(t) - d * math.sin(((R - r) / r) * t)
            pts.append((x, y))
        draw.line(pts, fill=hex_rgba(col, 220), width=w)
    draw.ellipse([cx - rad * 0.64, cy - rad * 0.64, cx + rad * 0.64, cy + rad * 0.64],
                 fill=hex_rgba(fill_hex, 245), outline=hex_rgba(ink_hex, 255), width=4)
    draw.ellipse([cx - rad * 0.55, cy - rad * 0.55, cx + rad * 0.55, cy + rad * 0.55],
                 outline=hex_rgba(acc_hex, 220), width=2)
    # Inner 12-petal floral lathe
    R2, r2, d2 = rad * 0.46, rad * 0.46 * (1.0 / 6.0), rad * 0.22
    pts2 = []
    for i in range(361):
        t = (i / 360.0) * 2.0 * math.pi
        x = cx + (R2 - r2) * math.cos(t) + d2 * math.cos(((R2 - r2) / r2) * t)
        y = cy + (R2 - r2) * math.sin(t) - d2 * math.sin(((R2 - r2) / r2) * t)
        pts2.append((x, y))
    draw.line(pts2, fill=hex_rgba(ink_hex, 190), width=2)
    if year_txt:
        f_y = fnt(FONT_SERIF, 28)
        bb = draw.textbbox((0, 0), year_txt, font=f_y)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.ellipse([cx - 38, cy - 22, cx + 38, cy + 22], fill=hex_rgba(fill_hex, 250), outline=hex_rgba(ink_hex, 220), width=2)
        draw.text((cx - tw / 2, cy - th / 2 - 3), year_txt, font=f_y, fill=hex_rgba(ink_hex, 255))

def draw_braided_guilloche_border(im, ink_hex, acc_hex, paper_hex, margin=54, band=74):
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Outer & inner crisp steel frame rules
    d.rectangle([margin, margin, W - margin, H - margin], outline=hex_rgba(ink_hex, 255), width=5)
    d.rectangle([margin + 9, margin + 9, W - margin - 9, H - margin - 9], outline=hex_rgba(ink_hex, 210), width=2)

    # Solid engraved border trough with braided sinusoidal cables
    inner = margin + band
    # Fill border bands subtly
    trough_col = hex_rgba(ink_hex, 225)
    # Top & Bottom bands
    d.rectangle([margin + 12, margin + 12, W - margin - 12, inner], fill=trough_col)
    d.rectangle([margin + 12, H - inner, W - margin - 12, H - margin - 12], fill=trough_col)
    # Left & Right bands
    d.rectangle([margin + 12, inner, inner, H - inner], fill=trough_col)
    d.rectangle([W - inner, inner, W - margin - 12, H - inner], fill=trough_col)

    # Carve fine ivory & gold sinusoidal guilloche braids inside all 4 border bands!
    ivory = hex_rgba(paper_hex, 215)
    gold = hex_rgba(acc_hex, 210)
    yc_top = (margin + 12 + inner) / 2.0
    yc_bot = (H - inner + H - margin - 12) / 2.0
    amp = (band - 22) * 0.42
    for ph_i in range(6):
        ph = ph_i * (math.pi / 3.0)
        col = ivory if ph_i % 2 == 0 else gold
        pts_t, pts_b = [], []
        for x in range(margin + 14, W - margin - 12, 6):
            off = amp * math.sin(x * 0.055 + ph)
            pts_t.append((x, yc_top + off))
            pts_b.append((x, yc_bot + off))
        d.line(pts_t, fill=col, width=2)
        d.line(pts_b, fill=col, width=2)

    xc_left = (margin + 12 + inner) / 2.0
    xc_right = (W - inner + W - margin - 12) / 2.0
    for ph_i in range(6):
        ph = ph_i * (math.pi / 3.0)
        col = ivory if ph_i % 2 == 0 else gold
        pts_l, pts_r = [], []
        for y in range(inner, H - inner + 4, 6):
            off = amp * math.sin(y * 0.055 + ph)
            pts_l.append((xc_left + off, y))
            pts_r.append((xc_right + off, y))
        d.line(pts_l, fill=col, width=2)
        d.line(pts_r, fill=col, width=2)

    # Inner dentil chain bead border
    d.rectangle([inner, inner, W - inner, H - inner], outline=hex_rgba(ink_hex, 255), width=4)
    d.rectangle([inner + 8, inner + 8, W - inner - 8, H - inner - 8], outline=hex_rgba(acc_hex, 210), width=2)
    for x in range(inner + 14, W - inner - 14, 14):
        d.ellipse([x - 3, inner + 2, x + 3, inner + 8], outline=hex_rgba(paper_hex, 220), width=1)
        d.ellipse([x - 3, H - inner - 8, x + 3, H - inner - 2], outline=hex_rgba(paper_hex, 220), width=1)
    for y in range(inner + 14, H - inner - 14, 14):
        d.ellipse([inner + 2, y - 3, inner + 8, y + 3], outline=hex_rgba(paper_hex, 220), width=1)
        d.ellipse([W - inner - 8, y - 3, W - inner - 2, y + 3], outline=hex_rgba(paper_hex, 220), width=1)

    # 3 Scalloped Corner Spirograph Rosettes (Noggles-free; lower-right holds Baroque QR Seal)
    c_off = margin + band // 2
    for (cx, cy), yr in [
        ((c_off, c_off), "2027"),
        ((W - c_off, c_off), None),
        ((c_off, H - c_off), "CC0"),
        ((W - c_off, H - c_off), None),
    ]:
        if cx > W // 2 and cy > H // 2:
            continue  # Lower-right is reserved for the Baroque Jewel QR Seal!
        draw_spiro_medallion(d, cx, cy, 74, ink_hex, acc_hex, paper_hex, year_txt=yr)

    im.alpha_composite(ov)

def draw_iridescent_polymer_strip(im, x_center, y_top, y_bot, strip_w, ink_hex, acc_hex, dark_mode=False):
    """
    Translucent iridescent polymer hologram strip & geodesic astrolabe mandala
    inspired by Swiss Franc / Canadian polymer windows and our Golden Slam / Pavilion plates.
    """
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Subtle vertical rainbow pastel interference shimmer
    stops = ["#c4b5fd", "#93c5fd", "#6ee7b7", "#fde68a", "#fbcfe8", "#a5b4fc"]
    x0, x1 = int(x_center - strip_w // 2), int(x_center + strip_w // 2)
    cy_mid = (y_top + y_bot) // 2
    bulge_r = int(strip_w * 0.72)

    for y in range(y_top, y_bot):
        t = ((y - y_top) / max(1, y_bot - y_top)) * (len(stops) - 1)
        idx = min(len(stops) - 2, int(t))
        fr = t - idx
        c1, c2 = hex_rgb(stops[idx]), hex_rgb(stops[idx + 1])
        r = int(c1[0] + (c2[0] - c1[0]) * fr)
        g = int(c1[1] + (c2[1] - c1[1]) * fr)
        b = int(c1[2] + (c2[2] - c1[2]) * fr)
        # Widens gracefully around center mandala
        dy = abs(y - cy_mid)
        extra = int(38 * math.exp(-((dy / 165.0) ** 2)))
        alpha = 72 if not dark_mode else 58
        d.line([(x0 - extra, y), (x1 + extra, y)], fill=(r, g, b, alpha), width=1)

    # Fine vertical security hairlines & micro-dots
    for dx in [-strip_w // 2, -strip_w // 2 + 8, strip_w // 2 - 8, strip_w // 2]:
        pts = []
        for y in range(y_top, y_bot, 8):
            dy = abs(y - cy_mid)
            extra = 38 * math.exp(-((dy / 165.0) ** 2))
            sgn = -1 if dx < 0 else 1
            pts.append((x_center + dx + sgn * extra, y))
        d.line(pts, fill=hex_rgba(acc_hex, 155), width=2)

    # Geodesic dotted mandala & sacred astrolabe rings in center of polymer window
    for rad_ring in range(28, bulge_r + 36, 18):
        n_dots = max(12, int(rad_ring * 0.55))
        for k in range(n_dots):
            ang = (2.0 * math.pi * k) / n_dots + rad_ring * 0.03
            px = x_center + rad_ring * math.cos(ang)
            py = cy_mid + rad_ring * math.sin(ang)
            col = stops[(k + rad_ring // 18) % len(stops)]
            d.ellipse([px - 2.2, py - 2.2, px + 2.2, py + 2.2], fill=hex_rgba(col, 205))
    # Geodesic 40-hole pickleball sphere constellation (NO Noggles!)
    d.ellipse([x_center - 86, cy_mid - 86, x_center + 86, cy_mid + 86], outline=hex_rgba(ink_hex, 165), width=2)
    for k in range(12):
        a1 = k * math.pi / 6.0
        a2 = ((k + 5) % 12) * math.pi / 6.0
        d.line([(x_center + 84 * math.cos(a1), cy_mid + 84 * math.sin(a1)),
                (x_center + 84 * math.cos(a2), cy_mid + 84 * math.sin(a2))],
               fill=hex_rgba(acc_hex, 115), width=1)

    im.alpha_composite(ov)

def draw_real_baroque_qr_seal(im, cx, cy, qr_url, ink_hex, acc_hex, paper_hex):
    """
    Draws an ornate baroque filigree / acanthus guilloche jewel cartouche
    housing a 100% REAL ISO/IEC 18004 scannable QR code!
    """
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    box_half = 128
    # Outer baroque scalloped rosette & corner acanthus volutes
    for ang_deg in range(0, 360, 15):
        ang = math.radians(ang_deg)
        r_lobe = 178 if ang_deg % 45 == 0 else (164 if ang_deg % 30 == 0 else 154)
        lx = cx + r_lobe * math.cos(ang)
        ly = cy + r_lobe * math.sin(ang)
        rad_c = 28 if ang_deg % 45 == 0 else 18
        d.ellipse([lx - rad_c, ly - rad_c, lx + rad_c, ly + rad_c],
                  fill=hex_rgba(paper_hex, 250), outline=hex_rgba(ink_hex, 240), width=3)
        d.ellipse([lx - rad_c + 6, ly - rad_c + 6, lx + rad_c - 6, ly + rad_c - 6],
                  outline=hex_rgba(acc_hex, 220), width=2)

    # Ornate multi-bezel jewel plaque
    d.rounded_rectangle([cx - box_half - 30, cy - box_half - 30, cx + box_half + 30, cy + box_half + 30],
                        radius=28, fill=hex_rgba(ink_hex, 255), outline=hex_rgba(acc_hex, 255), width=5)
    d.rounded_rectangle([cx - box_half - 18, cy - box_half - 18, cx + box_half + 18, cy + box_half + 18],
                        radius=20, fill=hex_rgba(paper_hex, 255), outline=hex_rgba(acc_hex, 240), width=3)
    # Pure high-contrast ivory quiet-zone for instant iPhone camera QR scanning
    ivory_qr = "#faf7f0"
    d.rounded_rectangle([cx - box_half - 6, cy - box_half - 6, cx + box_half + 6, cy + box_half + 6],
                        radius=12, fill=hex_rgba(ivory_qr, 255), outline=hex_rgba(ink_hex, 220), width=2)

    # Generate REAL scannable QR matrix!
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=1,
    )
    qr.add_data(qr_url)
    qr.make(fit=True)
    mat = qr.get_matrix()
    N = len(mat)
    qr_span = box_half * 2 - 12
    cell = qr_span / float(N)
    x_start = cx - qr_span / 2.0
    y_start = cy - qr_span / 2.0

    # Use dark intaglio ink so contrast against #faf7f0 is > 10:1 (guaranteed camera scan)
    qr_ink = hex_rgba(ink_hex, 255) if sum(hex_rgb(ink_hex)) < 340 else (20, 28, 44, 255)
    for r in range(N):
        for c in range(N):
            if mat[r][c]:
                px0 = x_start + c * cell
                py0 = y_start + r * cell
                d.rectangle([px0, py0, px0 + cell * 0.94, py0 + cell * 0.94], fill=qr_ink)

    im.alpha_composite(ov)

def draw_title_and_footer_plaques(im, title, subtitle, serial, coords_line, ink_hex, acc_hex, paper_hex, dark_mode=False):
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    plaque_bg = hex_rgba(paper_hex if not dark_mode else "#111827", 248)
    text_main = hex_rgba(ink_hex if not dark_mode else "#f8fafc", 255)
    text_acc = hex_rgba(acc_hex, 255)

    # Top Architectural Title Cartouche
    f_title = fnt(FONT_SERIF, 40)
    bb = d.textbbox((0, 0), title, font=f_title)
    tw = bb[2] - bb[0]
    pw = max(tw + 130, 860)
    px0, px1 = W // 2 - pw // 2, W // 2 + pw // 2
    py0, py1 = 84, 166
    # Stepped side ears
    d.polygon([(px0 - 34, (py0 + py1) // 2), (px0, py0 + 8), (px0, py1 - 8)], fill=text_acc)
    d.polygon([(px1 + 34, (py0 + py1) // 2), (px1, py0 + 8), (px1, py1 - 8)], fill=text_acc)
    d.rounded_rectangle([px0, py0, px1, py1], radius=16, fill=plaque_bg, outline=text_main, width=4)
    d.rounded_rectangle([px0 + 7, py0 + 7, px1 - 7, py1 - 7], radius=11, outline=text_acc, width=2)
    d.text((W // 2 - tw // 2, py0 + 18), title, font=f_title, fill=text_main)

    # Upper-right Serial & Series Provenance Stamp inside crisp engraved cartouche pill
    f_ser_lbl = fnt(FONT_SANS, 19)
    f_ser = fnt(FONT_MONO, 32)
    sx, sy = 1285, 190
    d.rounded_rectangle([sx - 18, sy - 10, sx + 470, sy + 72], radius=12,
                        fill=hex_rgba(paper_hex if not dark_mode else "#0f172a", 232),
                        outline=text_acc, width=2)
    d.text((sx, sy), "SERIES 2027 · NOUNS MONEY ARCHIVE", font=f_ser_lbl, fill=text_main)
    ser_col = text_acc if dark_mode else hex_rgba("#8a5a10" if sum(hex_rgb(acc_hex)) > 500 else acc_hex, 255)
    d.text((sx, sy + 26), serial, font=f_ser, fill=ser_col)

    # Micro poetic inscription above bottom border
    f_coord = fnt(FONT_SANS, 21)
    bbc = d.textbbox((0, 0), coords_line, font=f_coord)
    cw = bbc[2] - bbc[0]
    cx_line = 1080 - cw // 2
    d.rounded_rectangle([cx_line - 18, H - 208, cx_line + cw + 18, H - 172], radius=8,
                        fill=hex_rgba(paper_hex if not dark_mode else "#0d131f", 218))
    d.text((cx_line, H - 203), coords_line, font=f_coord, fill=text_main)

    # Bottom Ribbon Plaque ("NOT LEGAL TENDER. JUST TENDER." + Subtitle)
    f_bot = fnt(FONT_SERIF, 29)
    bot_txt = f"{subtitle}  ·  NOT LEGAL TENDER. JUST TENDER."
    bbb = d.textbbox((0, 0), bot_txt, font=f_bot)
    btw = bbb[2] - bbb[0]
    bx0 = 1060 - btw // 2 - 44
    bx1 = 1060 + btw // 2 + 44
    by0, by1 = H - 148, H - 84
    d.polygon([(bx0 - 28, (by0 + by1) // 2), (bx0, by0 + 6), (bx0, by1 - 6)], fill=text_acc)
    d.polygon([(bx1 + 28, (by0 + by1) // 2), (bx1, by0 + 6), (bx1, by1 - 6)], fill=text_acc)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=plaque_bg, outline=text_main, width=4)
    d.rounded_rectangle([bx0 + 6, by0 + 6, bx1 - 6, by1 - 6], radius=8, outline=text_acc, width=2)
    d.text((1060 - btw // 2, by0 + 15), bot_txt, font=f_bot, fill=text_main)

    im.alpha_composite(ov)

# =============================================================================
# 4. FOURTEEN BESPOKE SANCTUARY SCENE GENERATORS (CONTINUOUS-TONE 3D HEIGHTFIELDS!)
# =============================================================================
def base_vignette_mask(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Centered around (1210, 620), softly feathered before polymer strip (x~460) and border (140)
    nx = (xx - 1225.0) / 775.0
    ny = (yy - 620.0) / 455.0
    r2 = (np.abs(nx) ** 3.2 + np.abs(ny) ** 3.2) ** (1.0 / 3.2)
    mask = np.clip((1.06 - r2) / 0.24, 0.0, 1.0)
    # Extra soft fade on left where polymer hologram sits
    left_fade = np.clip((xx - 435.0) / 155.0, 0.0, 1.0)
    return mask * left_fade

def add_celestial_arcs(im, cx, cy, radii, ink_hex, acc_hex, alpha=120):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for idx, r in enumerate(radii):
        col = ink_hex if idx % 2 == 0 else acc_hex
        d.arc([cx - r, cy - r, cx + r, cy + r], start=185, end=352, fill=hex_rgba(col, alpha), width=2)
        for k in range(5):
            ang = math.radians(200 + k * 32 + idx * 9)
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            if 160 < px < 2040 and 160 < py < 1060:
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=hex_rgba(col, alpha + 45))
    # Subtle tangent transit rays
    for ang_d in [-18, -7, 6]:
        a = math.radians(ang_d)
        d.line([(cx - 100, cy + 80), (cx + 1250 * math.cos(a), cy + 1250 * math.sin(a))],
               fill=hex_rgba(acc_hex, alpha // 2), width=2)
    im.alpha_composite(ov)

def build_scene_field(scene_kind, W, H, seed):
    """
    Constructs rich continuous-tone darkness D(x,y) in [0,1] and RGB wash(x,y)
    for 14 distinct poetic, aspirational sanctuaries.
    """
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    n1 = fbm2d((H, W), scale=120.0, octaves=4, seed=seed)
    n2 = fbm2d((H, W), scale=36.0, octaves=3, seed=seed + 5)
    n3 = fbm2d((H, W), scale=12.0, octaves=2, seed=seed + 11)

    D = np.zeros((H, W), dtype=np.float32)
    wash = np.zeros((H, W, 3), dtype=np.float32)

    def mix_wash(top_hex, mid_hex, bot_hex, mid_v=0.52):
        ct = np.array(hex_rgb(top_hex), dtype=np.float32)
        cm = np.array(hex_rgb(mid_hex), dtype=np.float32)
        cb = np.array(hex_rgb(bot_hex), dtype=np.float32)
        t1 = np.clip(v / mid_v, 0.0, 1.0)[:, :, None]
        t2 = np.clip((v - mid_v) / (1.0 - mid_v), 0.0, 1.0)[:, :, None]
        w = ct[None, None, :] * (1.0 - t1) + cm[None, None, :] * t1
        w = np.where(v[:, :, None] > mid_v, cm[None, None, :] * (1.0 - t2) + cb[None, None, :] * t2, w)
        return w

    if scene_kind == "cathedral_first_light":
        # 1. Towering Palladian stone colonnade arches, golden dawn sunbeams, coastal headlands & baseline court!
        wash = mix_wash("#9bb8d3", "#f6c28b", "#d4a373", 0.54)
        sun_x, sun_y = 1040.0, 565.0
        dist_sun = np.hypot(xx - sun_x, yy - sun_y)
        # Sky & clouds with crepuscular rays
        ang = np.arctan2(yy - sun_y, xx - sun_x)
        rays = 0.5 + 0.5 * np.cos(ang * 13.0 + np.sin(ang * 5.0))
        sky_dark = 0.42 * (1.0 - np.exp(-dist_sun / 560.0)) + 0.18 * n1 - 0.16 * rays * np.exp(-dist_sun / 750.0)
        D = np.clip(sky_dark, 0.04, 0.72)
        D = np.where(dist_sun < 58.0, 0.03, D)
        # Distant misty coastal headland ridge visible through arches above horizon
        distant_headland = 605.0 + 38.0 * np.sin(xx / 220.0 + 0.8) + 20.0 * n2
        D = np.where((yy > distant_headland) & (yy <= 665.0), 0.34 + 0.12 * n2, D)

        # Shimmering Pacific horizon & gentle surf (v > 0.54)
        horizon = 665.0
        water = yy > horizon
        wy = np.maximum(1.0, yy - horizon)
        swell = np.sin(950.0 / (wy + 18.0) * 6.5 + xx * 0.018 + n2 * 4.5)
        sun_glint = np.exp(-(((xx - sun_x) / (95.0 + wy * 0.75)) ** 2))
        water_dark = 0.36 + 0.22 * swell * (1.0 - 0.5 * sun_glint) - 0.32 * sun_glint + 0.12 * n3
        D = np.where(water, water_dark, D)

        # Perspective Court Sanctuary terrace in foreground (yy > 760)
        terrace = yy > 765.0
        ty = np.maximum(1.0, yy - 765.0)
        stone_tex = 0.44 + 0.14 * n2 + 0.08 * n3 - 0.20 * sun_glint
        cx_court = 1210.0
        dx_c = (xx - cx_court) / (0.45 + ty / 260.0)
        on_court = (yy > 805.0) & (yy < 995.0) & (np.abs(dx_c) < 340.0)
        court_lines = (
            (np.abs(np.abs(dx_c) - 335.0) < 5.5) |
            (np.abs(yy - 810.0) < 4.5) |
            (np.abs(yy - 990.0) < 5.5) |
            (np.abs(yy - 878.0) < 4.0) |
            (np.abs(yy - 922.0) < 4.0) |
            ((np.abs(dx_c) < 4.5) & ((yy < 878.0) | (yy > 922.0)))
        ) & on_court
        net_band = (yy > 892.0) & (yy < 912.0) & (np.abs(dx_c) < 355.0)
        D = np.where(terrace, stone_tex, D)
        D = np.where(on_court, 0.52 + 0.08 * n3 - 0.16 * sun_glint, D)
        D = np.where(court_lines, 0.06, D)
        D = np.where(net_band, 0.76, D)

        # Monumental Classical Palladian Colonnade with Molded Cornice, Roof Balustrade & Central Pediment!
        col_centers = [635.0, 865.0, 1095.0, 1325.0, 1555.0, 1785.0]
        arch_y = 455.0
        arch_r = 94.0
        pediment_top = 245.0 + np.abs(xx - 1210.0) * 0.16
        in_pediment = (xx > 850.0) & (xx < 1570.0) & (yy > pediment_top) & (yy <= 305.0)
        balustrade_top = (xx > 590.0) & (xx < 1830.0) & (yy > 282.0) & (yy <= 305.0) & (((xx % 28.0) < 11.0) | (yy < 289.0))
        in_arcade_box = ((xx > 588.0) & (xx < 1832.0) & (yy > 305.0) & (yy < 785.0)) | in_pediment | balustrade_top
        cornice_mold = (xx > 576.0) & (xx < 1844.0) & ((np.abs(yy - 308.0) < 6.0) | (np.abs(yy - 326.0) < 4.0))
        open_bay = np.zeros((H, W), dtype=bool)
        pillar_shade = np.zeros((H, W), dtype=np.float32)
        for idx_c in range(len(col_centers) - 1):
            bx = 0.5 * (col_centers[idx_c] + col_centers[idx_c + 1])
            in_rect = (np.abs(xx - bx) < arch_r) & (yy >= arch_y) & (yy < 785.0)
            in_semicircle = (np.hypot(xx - bx, yy - arch_y) < arch_r) & (yy < arch_y)
            open_bay |= (in_rect | in_semicircle)
        for cx_p in col_centers:
            rel = (xx - cx_p) / 22.0
            pillar_shade = np.where((np.abs(rel) < 1.3) & (yy > 326.0), 0.52 + 0.34 * np.clip(rel, -1.0, 1.0) + 0.08 * np.sin(rel * 12.0), pillar_shade)
        spandrel = in_arcade_box & (~open_bay)
        arch_wall = 0.60 + 0.16 * n2 + 0.08 * np.sin(yy * 0.18)
        D = np.where(spandrel, np.where(pillar_shade > 0, pillar_shade, arch_wall), D)
        D = np.where(cornice_mold, 0.24, D)
        for cx_p in col_centers:
            sh_x = cx_p + (yy - 775.0) * 0.58
            in_sh = (yy > 775.0) & (np.abs(xx - sh_x) < 22.0)
            D = np.where(in_sh & (~court_lines), np.clip(D + 0.24, 0.0, 0.92), D)

    elif scene_kind == "marine_layer_nocturne":
        # 2. Moody 10:14 PM Nocturne: dark plate! Note: for dark_paper=True, D=0 means BRIGHT silver/gold burin lines, D=1 means deep dark sky!
        wash = mix_wash("#0c1629", "#172a45", "#1e293b", 0.58)
        # Starry upper sky fading into luminous drifting Pacific fog bank
        D = 0.84 - 0.18 * n1
        # Single warm tungsten court floodlight pole at (1460, 390) casting a dramatic volumetric cone through the fog!
        lx, ly = 1480.0, 380.0
        dx_l = xx - lx
        dy_l = np.maximum(1.0, yy - ly)
        cone_ang = np.abs(dx_l + dy_l * 0.38) / (26.0 + dy_l * 0.56)
        beam = np.exp(-(cone_ang ** 2.0)) * np.exp(-dy_l / 680.0) * (yy > ly)
        # Rolling marine fog billow bank at mid-horizon (y ~ 550..740)
        fog_wave = np.exp(-(((yy - (625.0 + 45.0 * n1 - 25.0 * np.sin(xx / 210.0))) / 95.0) ** 2)) * (0.45 + 0.55 * n2)
        D = D - 0.48 * fog_wave - 0.66 * beam

        # Wet night court asphalt glistening under the single lamp (yy > 770)
        court_area = yy > 770.0
        ty = np.maximum(1.0, yy - 770.0)
        cx_c = 1230.0
        dx_c = (xx - cx_c) / (0.48 + ty / 240.0)
        wet_refl = beam * (0.65 + 0.35 * np.sin(yy * 0.25 + n3 * 4.0))
        D = np.where(court_area, 0.78 - 0.62 * wet_refl - 0.12 * n2, D)
        on_c = (yy > 810.0) & (yy < 995.0) & (np.abs(dx_c) < 350.0)
        c_lines = (
            (np.abs(np.abs(dx_c) - 345.0) < 5.5) |
            (np.abs(yy - 815.0) < 4.5) |
            (np.abs(yy - 990.0) < 5.5) |
            (np.abs(yy - 880.0) < 4.0) |
            (np.abs(yy - 924.0) < 4.0) |
            ((np.abs(dx_c) < 4.5) & ((yy < 880.0) | (yy > 924.0)))
        ) & on_c
        D = np.where(c_lines, 0.08, D)
        # Lamp post & luminaire head
        pole = (np.abs(xx - lx) < 5.0) & (yy > ly) & (yy < 840.0)
        lamp_glow = np.hypot(xx - (lx - 14.0), yy - ly) < 20.0
        D = np.where(pole, 0.25, D)
        D = np.where(lamp_glow, 0.02, D)
        # Silhouette of coastal Torrey pine / cypress bluff on left (x ~ 540..840)
        tree_h = 460.0 + 140.0 * np.exp(-(((xx - 680.0) / 130.0) ** 2)) + 55.0 * n2
        bluff = (xx < 880.0) & (yy > 980.0 - (880.0 - xx) * 0.42 + 22.0 * n2)
        canopy = (np.hypot((xx - 690.0) * 0.75, yy - 540.0) < 155.0 + 45.0 * n2) & (n3 > 0.32)
        trunk = (np.abs(xx - (695.0 + (yy - 560.0) * 0.12)) < 11.0) & (yy > 540.0) & (yy < 850.0)
        D = np.where(bluff | canopy | trunk, 0.90 - 0.12 * n3, D)
        # Warm amber wash inside floodlight cone
        amber = np.array(hex_rgb("#f59e0b"), dtype=np.float32)
        wash = wash * (1.0 - 0.45 * beam[:, :, None]) + amber[None, None, :] * (0.45 * beam[:, :, None])
        D = np.clip(D, 0.02, 0.96)

    elif scene_kind == "breach_in_the_wall":
        # 3. Comfortably Numb Reverse: Monumental weathered brick wall opening via a broken Gothic/keystone arch
        # onto calm ocean swells, a distant ship's smoke plume on the horizon, and twin converging searchlights!
        wash = mix_wash("#334155", "#94a3b8", "#475569", 0.56)
        crim = np.array(hex_rgb("#991b1b"), dtype=np.float32)
        # Distant horizon sky + twin Pink Floyd stadium searchlights crossing high in the night mist
        s1 = np.exp(-(((xx - 920.0 + (yy - 680.0) * 0.52) / (34.0 + np.abs(680.0 - yy) * 0.16)) ** 2))
        s2 = np.exp(-(((xx - 1520.0 - (yy - 680.0) * 0.54) / (34.0 + np.abs(680.0 - yy) * 0.16)) ** 2))
        beams = np.clip(s1 + s2, 0.0, 1.1)
        sky = 0.58 + 0.16 * n1 - 0.42 * beams
        # Horizon at y=675, calm dark ocean waves below
        horiz = 675.0
        wy = np.maximum(1.0, yy - horiz)
        waves = 0.48 + 0.24 * np.sin(800.0 / (wy + 16.0) * 7.0 + xx * 0.02 + n2 * 4.0) - 0.24 * np.exp(-(((xx - 1220.0) / 180.0) ** 2))
        D = np.where(yy > horiz, waves, sky)

        # Distant ship silhouette & drifting smoke plume on the horizon ("distant ship smoke on the horizon")
        ship_x = 1235.0
        ship = (np.abs(xx - ship_x) < 26.0) & (yy > horiz - 14.0) & (yy <= horiz + 3.0)
        mast = (np.abs(xx - ship_x + 4.0) < 3.0) & (yy > horiz - 30.0) & (yy <= horiz - 10.0)
        # Drifting smoke trail curving gently up-right
        sm_y = np.maximum(0.0, (horiz - 16.0) - yy)
        sm_center = ship_x + 8.0 + 0.65 * sm_y + 22.0 * np.sin(sm_y / 38.0)
        smoke = np.exp(-(((xx - sm_center) / (14.0 + sm_y * 0.28)) ** 2)) * np.exp(-sm_y / 190.0) * (yy < horiz - 12.0)
        D = np.where(ship | mast, 0.92, D)
        D = np.clip(D + 0.34 * smoke * (0.6 + 0.5 * n2), 0.04, 0.96)

        # Monumental Running-Bond Brick Wall surrounding a dramatic breached central archway!
        arch_cx, arch_cy = 1220.0, 560.0
        # Jagged brick-stepped breach contour!
        brick_h, brick_w = 34.0, 88.0
        row_idx = np.floor(yy / brick_h)
        stagger = (row_idx % 2) * (brick_w * 0.5)
        mortar_y = (yy % brick_h) < 4.0
        mortar_x = ((xx + stagger) % brick_w) < 4.5
        # Quantize breach edge along brick steps for authentic crumbling masonry!
        qx = np.floor((xx + stagger) / (brick_w * 0.5)) * (brick_w * 0.5) - stagger
        qy = row_idx * brick_h
        breach_rad = 295.0 + 38.0 * (n2 - 0.5)
        in_opening = (
            ((np.hypot((qx - arch_cx) * 0.92, qy - arch_cy) < breach_rad) & (qy <= arch_cy + 40.0)) |
            ((np.abs(qx - arch_cx) < breach_rad * 0.96 + (qy - arch_cy) * 0.14) & (qy > arch_cy + 40.0))
        )
        is_wall = ~in_opening
        # Stone brick shading: light cool ash brick faces with deep engraved mortar & weathered relief
        brick_tone = 0.24 + 0.18 * n2 + 0.10 * n3 + 0.14 * ((np.sin(row_idx * 3.7 + np.floor((xx + stagger) / brick_w) * 7.1)) * 0.5 + 0.5)
        brick_tone = np.where(mortar_y | mortar_x, 0.86, brick_tone)
        # 3D thickness return along inner edge of breached wall!
        thickness_rim = (~in_opening) & (
            (np.hypot((qx - arch_cx) * 0.92, qy - arch_cy) < breach_rad + 36.0) |
            ((np.abs(qx - arch_cx) < breach_rad * 0.96 + (qy - arch_cy) * 0.14 + 36.0) & (qy > arch_cy + 40.0))
        )
        D = np.where(is_wall, brick_tone, D)
        D = np.where(thickness_rim, np.clip(brick_tone + 0.26, 0.0, 0.95), D)
        wash = np.where(thickness_rim[:, :, None], wash * 0.7 + crim[None, None, :] * 0.3, wash)

    elif scene_kind == "echo_soundstage":
        # 4. Nocturne: The Empty Soundstage After the Encore — overhead spotlight + concentric gated-reverb floor waves
        wash = mix_wash("#090d16", "#132038", "#1e1b4b", 0.60)
        sx_spot, sy_spot = 1220.0, 180.0
        dy = np.maximum(1.0, yy - sy_spot)
        cone = np.exp(-(((xx - sx_spot) / (32.0 + dy * 0.44)) ** 2))
        # Subtle secondary side-stage beams
        cone_l = 0.45 * np.exp(-(((xx - (880.0 + dy * 0.28)) / (24.0 + dy * 0.25)) ** 2))
        cone_r = 0.45 * np.exp(-(((xx - (1560.0 - dy * 0.28)) / (24.0 + dy * 0.25)) ** 2))
        total_light = np.clip(cone + cone_l + cone_r, 0.0, 1.15)
        # Acoustic concentric standing-wave rings radiating across the stage floor (yy > 700)
        stage = yy > 690.0
        ell_r = np.hypot((xx - 1220.0) * 0.55, (yy - 855.0) * 1.85)
        ripples = 0.5 + 0.5 * np.cos(ell_r * 0.19)
        stage_d = 0.86 - 0.58 * total_light - 0.32 * ripples * np.exp(-ell_r / 420.0)
        sky_d = 0.90 - 0.64 * total_light * (0.75 + 0.25 * n1)
        D = np.where(stage, stage_d, sky_d)
        # Amphitheater tiered colonnade arcs in background darkness
        for tier_y in [580.0, 625.0, 668.0]:
            arc_y = tier_y + 38.0 * ((xx - 1220.0) / 650.0) ** 2
            D = np.where(np.abs(yy - arc_y) < 3.5, 0.28, D)
        cyan = np.array(hex_rgb("#38bdf8"), dtype=np.float32)
        wash = wash * (1.0 - 0.42 * total_light[:, :, None]) + cyan[None, None, :] * (0.42 * total_light[:, :, None])
        D = np.clip(D, 0.03, 0.96)

    elif scene_kind == "california_poppy_coast":
        # 5. Botanical California Poppies foreground framing Palos Verdes / Pacific sea cliffs & golden surf!
        wash = mix_wash("#93c5fd", "#fed7aa", "#fb923c", 0.55)
        sun_x, sun_y = 1660.0, 480.0
        d_sun = np.hypot(xx - sun_x, yy - sun_y)
        D = 0.34 * (1.0 - np.exp(-d_sun / 520.0)) + 0.14 * n1
        D = np.where(d_sun < 76.0, 0.03, D)  # Glowing Pacific sun disc

        # Layered coastal headlands sweeping from left into the sea
        cliff1 = 470.0 + 185.0 * ((xx - 450.0) / 1150.0) + 42.0 * n1
        cliff2 = 540.0 + 210.0 * ((xx - 450.0) / 950.0) + 35.0 * n2
        in_c1 = (yy > cliff1) & (yy < 660.0) & (xx < 1520.0)
        in_c2 = (yy > cliff2) & (xx < 1260.0)
        D = np.where(in_c1, 0.48 + 0.18 * n2, D)
        # Ocean & white-water surf lines (yy > 620)
        ocean = (yy > 620.0) & (~in_c2)
        wy = np.maximum(1.0, yy - 620.0)
        breakers = np.sin(720.0 / (wy + 15.0) * 7.5 + xx * 0.015 + n2 * 5.0)
        glint = np.exp(-(((xx - sun_x) / (85.0 + wy * 0.6)) ** 2))
        D = np.where(ocean, 0.44 + 0.25 * breakers - 0.30 * glint, D)
        D = np.where(in_c2, 0.56 + 0.22 * n2 + 0.08 * n3, D)

        # Sculpted Botanical California Poppy Blossoms in left-foreground bluff!
        poppy_col = np.array(hex_rgb("#f97316"), dtype=np.float32)
        for px, py, pr in [(740, 770, 92), (915, 845, 105), (630, 880, 78), (1085, 915, 84), (820, 940, 74)]:
            # Stem
            stem = (np.abs(xx - (px - (yy - py) * 0.18 + 8.0 * np.sin(yy / 28.0))) < 4.5) & (yy > py) & (yy < 1060)
            D = np.where(stem, 0.78, D)
            # 4 silky cup petals with radial botanical vein striations!
            dx_p, dy_p = xx - px, (yy - py) * 1.18
            rp = np.hypot(dx_p, dy_p)
            ap = np.arctan2(dy_p, dx_p)
            petal_r = pr * (0.78 + 0.22 * np.cos(ap * 4.0))
            in_poppy = rp < petal_r
            veins = 0.5 + 0.5 * np.cos(ap * 28.0)
            p_dark = 0.16 + 0.26 * (rp / pr) + 0.14 * veins
            stamen = rp < pr * 0.20
            D = np.where(in_poppy, np.where(stamen, 0.74, p_dark), D)
            wash = np.where(in_poppy[:, :, None], poppy_col[None, None, :], wash)

    elif scene_kind == "eucalyptus_canyon":
        # 6. PVTC / Peninsula Sanctuary: Towering coastal eucalyptus grove with filtered morning sunbeams
        wash = mix_wash("#d1fae5", "#fde68a", "#a7f3d0", 0.52)
        # Volumetric forest light beams slanting at 28 deg from upper-left
        beam_coord = xx * 0.82 - yy * 0.57
        sunbeams = 0.5 + 0.5 * np.sin(beam_coord / 58.0 + n1 * 2.5)
        D = 0.48 + 0.22 * n1 - 0.28 * sunbeams

        # Distant misty canyon hills
        hill = 560.0 + 55.0 * np.sin(xx / 280.0) + 35.0 * n2
        D = np.where(yy > hill, 0.54 + 0.18 * n2 - 0.18 * sunbeams, D)

        # Serene canyon racquet pavilion lawn in sunlit clearing (yy > 790)
        clearing = (yy > 790.0) & (xx > 830.0) & (xx < 1660.0)
        D = np.where(clearing, 0.30 + 0.12 * n3 - 0.12 * sunbeams, D)
        # Subtle stone balustrade & net line
        D = np.where((np.abs(yy - 875.0) < 6.0) & (xx > 920.0) & (xx < 1560.0), 0.74, D)

        # Towering peeling-bark Eucalyptus trunks framing left & right!
        for tx, tw, lean in [(620.0, 44.0, 0.06), (760.0, 30.0, -0.04), (1680.0, 48.0, -0.07), (1540.0, 26.0, 0.05)]:
            tc = tx + (yy - 600.0) * lean + 14.0 * np.sin(yy / 140.0)
            rel = (xx - tc) / tw
            on_trunk = np.abs(rel) < 1.0
            # Characteristic eucalyptus ribbon-peeling bark texture!
            bark = 0.34 + 0.38 * np.clip(rel, -0.8, 1.0) + 0.18 * np.sin(yy * 0.09 + rel * 5.0 + n2 * 4.0)
            D = np.where(on_trunk, bark, D)
        # Hanging sickle-leaf eucalyptus foliage clusters along top arch
        foliage_zone = (yy < 410.0 + 130.0 * ((xx - 1180.0) / 620.0) ** 2 + 55.0 * n2)
        D = np.where(foliage_zone & (n3 > 0.28), 0.64 + 0.22 * n2, D)

    elif scene_kind == "mosaic_hop_conservatory":
        # 7. Mayberry IPA / Craft Hospitality Reverse: Victorian wrought-iron glasshouse conservatory + Mosaic hop bines
        wash = mix_wash("#fef3c7", "#fde68a", "#bbf7d0", 0.55)
        # Vaulted glasshouse barrel ribs radiating in perspective!
        vx, vy = 1220.0, 680.0
        dx, dy = xx - vx, yy - vy
        rad_v = np.hypot(dx, dy * 1.25)
        ang_v = np.arctan2(dy, dx)
        D = 0.18 + 0.16 * n1
        # Iron conservatory arch ribs & glass mullions
        arch_ribs = np.zeros((H, W), dtype=bool)
        for r_arch in [260.0, 390.0, 530.0, 680.0]:
            arch_ribs |= (np.abs(rad_v - r_arch) < 5.5) & (yy < 740.0)
        spoke_ribs = (np.abs(np.sin(ang_v * 14.0)) < 0.045) & (yy < 740.0) & (rad_v > 140.0)
        D = np.where(arch_ribs | spoke_ribs, 0.72, D)

        # Checkerboard stone conservatory floor in perspective (yy > 740)
        fl = yy > 740.0
        fy = np.maximum(1.0, yy - 740.0)
        fx = (xx - vx) / (0.35 + fy / 180.0)
        tiles = ((np.floor(fx / 95.0) + np.floor(750.0 / (fy + 35.0))) % 2) == 0
        D = np.where(fl, np.where(tiles, 0.34, 0.58) + 0.08 * n3, D)

        # Detailed Botanical Mosaic Hop Cones (Humulus lupulus) climbing left & right foreground columns!
        hop_green = np.array(hex_rgb("#16a34a"), dtype=np.float32)
        for hx, hy, hr in [(650, 440, 56), (710, 560, 62), (635, 685, 58), (745, 780, 52),
                           (1750, 430, 58), (1685, 555, 64), (1765, 675, 54)]:
            # Pine-cone / layered bract geometry of a hop cone!
            dx_h, dy_h = (xx - hx) / (hr * 0.72), (yy - hy) / hr
            in_cone = (dx_h ** 2 + dy_h ** 2) < 1.0
            bracts = 0.5 + 0.5 * np.cos(dy_h * 14.0 - np.abs(dx_h) * 6.0)
            cone_d = 0.28 + 0.32 * bracts + 0.22 * dx_h
            D = np.where(in_cone, cone_d, D)
            wash = np.where(in_cone[:, :, None], hop_green[None, None, :] * 0.55 + wash * 0.45, wash)

    elif scene_kind == "dawn_roastery_courtyard":
        # 8. Coffee & Morning Scrip: Warm terracotta Mediterranean pergola arcade, rising steam arabesques & morning shadows
        wash = mix_wash("#fde68a", "#fdba74", "#d6c2a8", 0.50)
        D = 0.22 + 0.14 * n1
        # Slatted timber pergola overhead casting rhythmic diagonal morning sun-stripes!
        pergola = (yy < 360.0) & (((xx + yy * 0.6) % 68.0) < 22.0)
        D = np.where(pergola, 0.68 + 0.10 * n3, D)

        # Terracotta courtyard wall & three arched windows in background
        wall_zone = (yy >= 360.0) & (yy < 735.0)
        win_open = np.zeros((H, W), dtype=bool)
        for wx in [860.0, 1220.0, 1580.0]:
            win_open |= ((np.abs(xx - wx) < 95.0) & (yy > 470.0) & (yy < 735.0)) | (np.hypot(xx - wx, yy - 470.0) < 95.0)
        sun_stripes = 0.16 * (((xx - yy * 0.75) % 74.0) < 34.0).astype(np.float32)
        D = np.where(wall_zone & (~win_open), 0.48 + 0.12 * n2 - sun_stripes, D)
        D = np.where(wall_zone & win_open, 0.20 + 0.14 * n1, D)

        # Foreground stone table & delicate rising espresso steam arabesque ribbons!
        D = np.where(yy >= 735.0, 0.54 + 0.14 * n2 - sun_stripes, D)
        # Engraved ceramic vessel silhouette (no logos/faces) at center-left foreground (x=1040, y=855)
        cup = (np.abs(xx - 1040.0) < 76.0 - (yy - 810.0) * 0.28) & (yy > 810.0) & (yy < 915.0)
        saucer = (np.hypot((xx - 1040.0) * 0.45, yy - 920.0) < 55.0)
        D = np.where(cup | saucer, 0.30 + 0.28 * ((xx - 1040.0) / 80.0), D)
        # Poetic rising steam calligraphy spirals
        for ph_s, amp_s in [(0.0, 42.0), (1.9, 55.0), (3.7, 34.0)]:
            sy_rel = np.maximum(0.0, 795.0 - yy)
            sx_cur = 1040.0 + amp_s * np.sin(sy_rel / 62.0 + ph_s) + sy_rel * 0.16
            steam_rib = np.exp(-(((xx - sx_cur) / (11.0 + sy_rel * 0.04)) ** 2)) * np.exp(-sy_rel / 420.0) * (yy < 800.0)
            D = np.clip(D - 0.26 * steam_rib, 0.04, 0.94)

    elif scene_kind == "deep_space_telemetry":
        # 9. Network El Segundo / Telemetry Nocturne: Parabolic radio telescope dish aimed into concentric star-trails!
        wash = mix_wash("#0f172a", "#1e1b4b", "#312e81", 0.58)
        # Polaris celestial pole at (1460, 355) with concentric engraved star-trail arcs!
        px_p, py_p = 1480.0, 350.0
        rp = np.hypot(xx - px_p, yy - py_p)
        ap = np.arctan2(yy - py_p, xx - px_p)
        trails = (np.abs(np.sin(rp * 0.14)) > 0.92) & (np.sin(ap * 5.0 + rp * 0.07) > 0.15)
        D = 0.88 - 0.16 * n1
        D = np.where(trails, 0.14, D)

        # Coastal sand dunes & Pacific horizon at night (yy > 760)
        dune = 770.0 + 42.0 * np.sin(xx / 230.0) + 24.0 * n2
        D = np.where(yy > dune, 0.82 - 0.22 * np.sin(yy * 0.18 + n2 * 3.0), D)

        # Monumental Parabolic Telemetry Dish at (930, 580) tilted 38 deg toward Polaris!
        dx_d = (xx - 930.0) * 0.78 + (yy - 565.0) * 0.62
        dy_d = -(xx - 930.0) * 0.62 + (yy - 565.0) * 0.78
        dish_bowl = (np.hypot(dx_d * 1.95, dy_d) < 250.0) & (dx_d < 48.0)
        dish_ribs = (np.abs(np.sin(dy_d * 0.08)) > 0.88) | (np.abs(np.sin(dx_d * 0.11)) > 0.88)
        D = np.where(dish_bowl, np.where(dish_ribs, 0.16, 0.44 + 0.25 * (dy_d / 250.0)), D)
        # Feedhorn tripod struts & focal beacon
        fx_f, fy_f = 1065.0, 455.0
        for sy_base in [380.0, 565.0, 725.0]:
            sx_base = 860.0 + (sy_base - 565.0) * 0.42
            # Line distance to strut
            vx_s, vy_s = fx_f - sx_base, fy_f - sy_base
            elen = max(1.0, math.hypot(vx_s, vy_s))
            t_proj = np.clip(((xx - sx_base) * vx_s + (yy - sy_base) * vy_s) / (elen ** 2), 0.0, 1.0)
            dist_s = np.hypot(xx - (sx_base + t_proj * vx_s), yy - (sy_base + t_proj * vy_s))
            D = np.where(dist_s < 4.0, 0.14, D)
        D = np.where(np.hypot(xx - fx_f, yy - fy_f) < 13.0, 0.03, D)
        # Pedestal tower
        ped = (np.abs(xx - 905.0) < 32.0 + (yy - 650.0) * 0.16) & (yy > 650.0) & (yy < 840.0)
        D = np.where(ped, 0.56, D)
        violet = np.array(hex_rgb("#818cf8"), dtype=np.float32)
        wash = wash * 0.72 + violet[None, None, :] * 0.28
        D = np.clip(D, 0.03, 0.96)

    elif scene_kind == "redwood_amphitheater":
        # 10. Good Feels / Cathedral of Sequoias: Giant old-growth coastal redwoods & volumetric shafts of forest light
        wash = mix_wash("#fef9c3", "#bbf7d0", "#86efac", 0.54)
        ang_ray = (xx - 1180.0) / np.maximum(180.0, yy + 60.0)
        rays = np.exp(-((np.sin(ang_ray * 9.0)) ** 2) * 3.5) * np.exp(-np.abs(ang_ray) * 0.9)
        D = 0.56 + 0.18 * n1 - 0.40 * rays

        # Giant fluted Sequoia Sempervirens trunks receding in misty depth!
        trunks = [
            (590.0, 72.0, 0.82), (775.0, 46.0, 0.68), (945.0, 28.0, 0.52),
            (1490.0, 30.0, 0.54), (1665.0, 50.0, 0.70), (1835.0, 76.0, 0.84)
        ]
        for tx, tw, darkness_base in trunks:
            rel = (xx - tx) / tw
            # Fluted redwood buttress flare near forest floor (yy > 760)
            flare = 1.0 + 0.35 * np.clip((yy - 720.0) / 280.0, 0.0, 1.0) ** 2
            on_t = np.abs(rel) < flare
            flutes = 0.14 * np.sin(rel / flare * 16.0 + n3 * 2.0)
            lit_edge = -0.22 * np.exp(-(((np.abs(rel) - flare * 0.85) / 0.18) ** 2))
            D = np.where(on_t, np.clip(darkness_base + flutes + lit_edge, 0.12, 0.94), D)

        # Sun-dappled fern clearing & tranquil forest meadow at base (yy > 820)
        floor_z = yy > 820.0
        ferns = 0.44 + 0.24 * np.sin(xx * 0.09 + yy * 0.14 + n2 * 6.0) - 0.24 * rays
        D = np.where(floor_z, np.clip(ferns, 0.14, 0.88), D)

    elif scene_kind == "tidal_bathymetry":
        # 11. Heavy Money / Pacific Whale Bankroll: Fine hydrographic bathymetric contour sea chart & deep ocean swell
        wash = mix_wash("#bae6fd", "#7dd3fc", "#0284c7", 0.58)
        # Bathymetric depth field (Catalina trench canyon!)
        trench = (
            0.55 * np.exp(-(((xx - 1180.0 + 180.0 * np.sin(yy / 210.0)) / 320.0) ** 2))
            + 0.35 * n1 + 0.15 * n2
        )
        # Crisp engraved isobath contour lines every 0.065 depth interval!
        contours = np.abs((trench * 15.0) - np.round(trench * 15.0)) < 0.11
        major_contours = np.abs((trench * 5.0) - np.round(trench * 5.0)) < 0.08
        D = 0.18 + 0.52 * trench
        D = np.where(contours, np.clip(D + 0.24, 0.0, 0.92), D)
        D = np.where(major_contours, 0.88, D)

        # Rhumb-line compass rose radiating from (1540, 420)
        dx_r, dy_r = xx - 1540.0, yy - 420.0
        rr = np.hypot(dx_r, dy_r)
        ar = np.arctan2(dy_r, dx_r)
        rhumbs = (np.abs(np.sin(ar * 16.0)) < 0.018) & (rr > 55.0) & (rr < 880.0)
        compass_ring = (np.abs(rr - 135.0) < 4.0) | (np.abs(rr - 115.0) < 2.5)
        star_pts = rr < (115.0 * (0.35 + 0.65 * np.abs(np.cos(ar * 4.0)) ** 3))
        D = np.where(rhumbs | compass_ring, 0.78, D)
        D = np.where(star_pts, np.where(np.sin(ar * 8.0) > 0, 0.84, 0.12), D)

    elif scene_kind == "sovereign_vault_rotunda":
        # 12. 5K/10K Treasury Bankroll: Coffered Pantheon dome oculus pouring a single shaft of light onto marble floor
        wash = mix_wash("#e2e8f0", "#fef3c7", "#cbd5e1", 0.52)
        oc_x, oc_y = 1220.0, 255.0
        # Dome ceiling hemisphere (yy < 680) with perspective coffered recessed panels!
        dx_o, dy_o = xx - oc_x, np.maximum(1.0, yy - oc_y)
        r_dome = np.hypot(dx_o * 0.72, dy_o)
        ang_d = np.arctan2(dy_o, dx_o)
        in_dome = (yy < 685.0) & (np.hypot((xx - 1220.0) * 0.78, yy - 685.0) < 520.0)
        # Coffer grid in polar dome coordinates
        rib_rad = np.abs(np.sin(ang_d * 18.0)) < 0.14
        rib_lat = np.abs(np.sin(r_dome * 0.055)) < 0.22
        coffer_d = np.where(rib_rad | rib_lat, 0.36, 0.68) * (0.55 + 0.45 * (yy / 685.0))
        oculus_open = np.hypot((xx - oc_x) * 0.8, yy - (oc_y + 30.0)) < 85.0
        D = 0.68 + 0.12 * n2
        D = np.where(in_dome, coffer_d, D)
        D = np.where(oculus_open, 0.04, D)

        # Rotunda Corinthian pilasters below cornice (685..850)
        rotunda_wall = (yy >= 685.0) & (yy < 845.0) & (np.abs(xx - 1220.0) < 650.0)
        pilasters = np.abs(np.sin((xx - 1220.0) * 0.032)) > 0.78
        D = np.where(rotunda_wall, np.where(pilasters, 0.34, 0.64), D)

        # Geometric radially inlaid marble floor (yy >= 845)
        fl = yy >= 845.0
        fy = np.maximum(1.0, yy - 845.0)
        fx = (xx - 1220.0) / (0.4 + fy / 160.0)
        checker = ((np.floor(fx / 85.0) + np.floor(520.0 / (fy + 25.0))) % 2) == 0
        D = np.where(fl, np.where(checker, 0.26, 0.58), D)

        # Dramatic volumetric shaft of sunlight pouring from the oculus down to an illuminated ellipse on the floor!
        beam_cx = oc_x + (yy - oc_y) * 0.18
        beam = np.exp(-(((xx - beam_cx) / (72.0 + (yy - oc_y) * 0.11)) ** 2)) * (yy > oc_y)
        D = np.clip(D - 0.46 * beam, 0.03, 0.94)

    elif scene_kind == "uncharted_atoll":
        # 13. Treasure Island x Frontier AI: 18th-century copperplate volcanic island atoll, reef hachures & sextant arcs
        wash = mix_wash("#fef3c7", "#fde68a", "#bae6fd", 0.56)
        # Vintage sea-chart water hachures around an elevated volcanic crescent island!
        ix, iy = 1190.0, 625.0
        r_isl = np.hypot((xx - ix) * 0.82, (yy - iy) * 1.15)
        ang_i = np.arctan2(yy - iy, xx - ix)
        # Crescent lagoon shape!
        elev = (
            1.15 * np.exp(-((r_isl / 260.0) ** 2))
            - 0.85 * np.exp(-(((np.hypot(xx - (ix + 55.0), yy - (iy + 35.0))) / 115.0) ** 2))
            + 0.28 * (n2 - 0.5)
        )
        is_land = elev > 0.34
        # Concentric coastal ripple lines surrounding coastline (classic 1780 Admiralty copperplate engraving style!)
        coast_dist = np.clip((0.34 - elev) * 18.0, 0.0, 6.0)
        coast_ripples = (coast_dist > 0.0) & (coast_dist < 2.8) & (np.abs(np.sin(coast_dist * 9.5)) > 0.72)
        # Mountain ridge relief shading on island (light from NW)
        gx_e = sobel(elev, axis=1)
        gy_e = sobel(elev, axis=0)
        hill_shade = np.clip(0.46 + 0.32 * (gx_e + gy_e), 0.14, 0.88)
        sea_base = 0.16 + 0.08 * n1 + 0.14 * (np.abs(np.sin(yy * 0.22 + n3 * 2.0)) > 0.86)
        D = np.where(is_land, hill_shade, sea_base)
        D = np.where(coast_ripples, 0.68, D)
        # Engraved latitude/longitude meridian grid & sextant rose
        grid_lines = ((np.abs((xx - 520.0) % 240.0) < 2.0) | (np.abs((yy - 220.0) % 190.0) < 2.0)) & (~is_land)
        D = np.where(grid_lines, 0.56, D)

    elif scene_kind == "twilight_rose_promenade":
        # 14. DEDICATED REVERSE FOR MORGAN ("Twenty Years & Counting"):
        # Two intertwined Monterey cypress trees on a romantic coastal bluff promenade above a tranquil rose-silver sea!
        wash = mix_wash("#c4b5fd", "#fbcfe8", "#fde68a", 0.54)
        sun_x, sun_y = 1260.0, 635.0
        d_sun = np.hypot(xx - sun_x, (yy - sun_y) * 1.35)
        D = 0.38 * (1.0 - np.exp(-d_sun / 560.0)) + 0.12 * n1
        # Soft twilight sun setting into calm silver-rose ocean at y=650
        D = np.where(np.hypot(xx - sun_x, yy - sun_y) < 68.0, 0.03, D)
        horiz = 650.0
        wy = np.maximum(1.0, yy - horiz)
        shimmer = np.exp(-(((xx - sun_x) / (75.0 + wy * 0.68)) ** 2))
        waves = 0.38 + 0.18 * np.sin(820.0 / (wy + 16.0) * 6.5 + xx * 0.016 + n2 * 3.5) - 0.32 * shimmer
        D = np.where(yy > horiz, waves, D)

        # Sweeping coastal bluff stone promenade & warm lantern balustrade curving from foreground left
        bluff_y = 755.0 + 145.0 * ((xx - 520.0) / 1200.0) + 18.0 * np.sin(xx / 180.0)
        on_bluff = yy > bluff_y
        balustrade = (yy > bluff_y - 26.0) & (yy <= bluff_y) & (((xx % 36.0) < 12.0) | (yy < bluff_y - 19.0))
        D = np.where(on_bluff, 0.46 + 0.16 * n2 - 0.14 * shimmer, D)
        D = np.where(balustrade, 0.74, D)

        # Two gracefully leaning, intertwined Monterey Cypress silhouettes sharing one windswept canopy!
        t1_x = 765.0 + (790.0 - yy) * 0.24 + 18.0 * np.sin(yy / 85.0)
        t2_x = 895.0 - (790.0 - yy) * 0.16 - 14.0 * np.sin(yy / 90.0)
        trunk1 = (np.abs(xx - t1_x) < 18.0 - (790.0 - yy) * 0.025) & (yy > 430.0) & (yy < 825.0)
        trunk2 = (np.abs(xx - t2_x) < 17.0 - (790.0 - yy) * 0.025) & (yy > 440.0) & (yy < 835.0)
        # Sculpted horizontal windswept cypress cloud pads!
        canopy = np.zeros((H, W), dtype=bool)
        for cx_c, cy_c, rx_c, ry_c in [
            (860, 385, 195, 46), (740, 430, 145, 38), (985, 425, 155, 40), (875, 335, 145, 36)
        ]:
            canopy |= (((xx - cx_c) / rx_c) ** 2 + ((yy - cy_c) / ry_c) ** 2) < (0.85 + 0.35 * n2)
        D = np.where(trunk1 | trunk2, 0.78 + 0.10 * n3, D)
        D = np.where(canopy & (n3 > 0.22), 0.70 + 0.18 * n2, D)

    return np.clip(D, 0.0, 1.0), np.clip(wash, 0.0, 255.0)

# =============================================================================
# 5. MASTER CATALOG OF 14 NEWLY ENGRAVED NOGGLES-FREE SANCTUARY BACKS
#    (+ 1 NEW VERTICAL 9:16 CHAMPIONS OCULUS BACK = 15 PLATES!)
# =============================================================================
REVERSE_SPECS = [
    {
        "id": "back-first-light",
        "artifact_jpg": "reverse_sanctuary_first_light_2027.jpg",
        "scene": "cathedral_first_light",
        "title": "THE CATHEDRAL OF FIRST LIGHT · 6:15 AM",
        "subtitle": "BEFORE THE FIRST SERVE · DEW ON THE BASELINE",
        "serial": "NM-2027-DAWN-001",
        "coords": "ORIGINAL COASTAL SANCTUARY · FIRST LIGHT COLONNADE",
        "paper": "#f6f0e2", "ink": "#1f3a52", "ink2": "#142638", "accent": "#b47b2a",
        "dark": False, "seed": 101,
    },
    {
        "id": "back-marine-sanctuary",
        "artifact_jpg": "reverse_sanctuary_marine_layer_2027.jpg",
        "scene": "marine_layer_nocturne",
        "title": "THE MARINE LAYER SANCTUARY · 10:14 PM",
        "subtitle": "ONE FLOODLIGHT LEFT ON ABOVE THE PACIFIC FOG",
        "serial": "NM-2027-SANCTUARY-014",
        "coords": "PACIFIC BLUFF NOCTURNE · AFTER-HOURS ARCHIVE",
        "paper": "#0c1320", "ink": "#cbd5e1", "ink2": "#fcd34d", "accent": "#f59e0b",
        "dark": True, "seed": 202,
    },
    {
        "id": "back-breach-horizon",
        "artifact_jpg": "reverse_sanctuary_breach_horizon_1979.jpg",
        "scene": "breach_in_the_wall",
        "title": "THE BREACH IN THE WALL · HORIZON",
        "subtitle": "DISTANT SHIP SMOKE ON THE HORIZON · 1979 TRIBUTE",
        "serial": "NM-1979-CNUMB-622",
        "coords": "OPEN ARCHWAY BEYOND THE MASONRY · TWO BEAMS IN THE MIST",
        "paper": "#f2f1ed", "ink": "#1e2430", "ink2": "#7f1d1d", "accent": "#991b1b",
        "dark": False, "seed": 1979,
    },
    {
        "id": "back-echo-stage",
        "artifact_jpg": "reverse_sanctuary_echo_soundstage_2027.jpg",
        "scene": "echo_soundstage",
        "title": "THE MIDNIGHT SOUNDSTAGE · ENCORE",
        "subtitle": "STANDING WAVES AFTER THE CROWD GOES HOME",
        "serial": "NM-2027-STAGE-081",
        "coords": "ACOUSTIC RESONANCE CHAMBER · CHIAROSCURO ARCHIVE",
        "paper": "#0a0f1c", "ink": "#e2e8f0", "ink2": "#7dd3fc", "accent": "#38bdf8",
        "dark": True, "seed": 1981,
    },
    {
        "id": "back-california-poppy-coast",
        "artifact_jpg": "reverse_sanctuary_poppy_headlands_2027.jpg",
        "scene": "california_poppy_coast",
        "title": "PACIFIC HEADLANDS & WILD POPPY BLUFF",
        "subtitle": "ESCHSCHOLZIA CALIFORNICA · GOLDEN SWELL",
        "serial": "NM-2027-CALIF-310",
        "coords": "COASTLINES CONNECT US · SOUTHERN CALIFORNIA ARCHIVE",
        "paper": "#f7f1e3", "ink": "#19384a", "ink2": "#7c2d12", "accent": "#d97706",
        "dark": False, "seed": 310,
    },
    {
        "id": "back-eucalyptus-canyon",
        "artifact_jpg": "reverse_sanctuary_eucalyptus_grove_2027.jpg",
        "scene": "eucalyptus_canyon",
        "title": "THE EUCALYPTUS CANYON GROVE",
        "subtitle": "MORNING SUNLIGHT THROUGH COASTAL TIMBER",
        "serial": "NM-2027-GROVE-961",
        "coords": "PENINSULA CANYON CLEARING · QUIET HERITAGE EDITION",
        "paper": "#f4f1e4", "ink": "#173d2b", "ink2": "#11291e", "accent": "#a17424",
        "dark": False, "seed": 1961,
    },
    {
        "id": "back-mosaic-hop-conservatory",
        "artifact_jpg": "reverse_sanctuary_hop_conservatory_2027.jpg",
        "scene": "mosaic_hop_conservatory",
        "title": "THE GLASSHOUSE HOP CONSERVATORY",
        "subtitle": "MOSAIC BINES & CAST-IRON BARREL VAULTS",
        "serial": "NM-2027-HOPS-140",
        "coords": "BOTANICAL BREWHOUSE STUDY · MAIN STREET HOSPITALITY",
        "paper": "#f7f1e1", "ink": "#1c3b27", "ink2": "#422006", "accent": "#b45309",
        "dark": False, "seed": 140,
    },
    {
        "id": "back-dawn-roastery-courtyard",
        "artifact_jpg": "reverse_sanctuary_dawn_courtyard_2027.jpg",
        "scene": "dawn_roastery_courtyard",
        "title": "THE SEVEN O'CLOCK PERGOLA COURTYARD",
        "subtitle": "FIRST POUR · LONG SHADOWS ON TERRACOTTA",
        "serial": "NM-2027-CAFE-700",
        "coords": "DAWN PATROL HOSPITALITY · MORNING STEAM STUDY",
        "paper": "#f7efe2", "ink": "#3b2316", "ink2": "#1f120b", "accent": "#b45309",
        "dark": False, "seed": 700,
    },
    {
        "id": "back-deep-space-dish",
        "artifact_jpg": "reverse_sanctuary_telemetry_array_2027.jpg",
        "scene": "deep_space_telemetry",
        "title": "THE COASTAL TELEMETRY ARRAY · 33.91° N",
        "subtitle": "LISTENING TO THE PACIFIC MERIDIAN",
        "serial": "NM-2027-ESC-534",
        "coords": "33.9192° N  118.4165° W · CELESTIAL EPHEMERIS ARCHIVE",
        "paper": "#0b1020", "ink": "#cbd5e1", "ink2": "#a5b4fc", "accent": "#818cf8",
        "dark": True, "seed": 534,
    },
    {
        "id": "back-redwood-amphitheater",
        "artifact_jpg": "reverse_sanctuary_redwood_clearing_2027.jpg",
        "scene": "redwood_amphitheater",
        "title": "THE OLD-GROWTH SEQUOIA CLEARING",
        "subtitle": "STILLNESS IN THE CATHEDRAL OF GIANTS",
        "serial": "NM-2027-GROVE-500",
        "coords": "COASTAL REDWOOD SANCTUARY · GOOD VIBES ARCHIVE",
        "paper": "#f5f1e4", "ink": "#18392b", "ink2": "#292524", "accent": "#85641e",
        "dark": False, "seed": 500,
    },
    {
        "id": "back-tidal-bathymetry",
        "artifact_jpg": "reverse_sanctuary_catalinatrench_2027.jpg",
        "scene": "tidal_bathymetry",
        "title": "PACIFIC CHANNEL HYDROGRAPHIC CHART",
        "subtitle": "ISOBATH CONTOURS & COMPASS RHUMB LINES",
        "serial": "NM-2027-DEEP-1000",
        "coords": "DEEP WATER RESERVE · NAUTICAL SURVEY PLATE",
        "paper": "#f2f3ec", "ink": "#0f3147", "ink2": "#081c2b", "accent": "#0284c7",
        "dark": False, "seed": 1000,
    },
    {
        "id": "back-sovereign-vault-rotunda",
        "artifact_jpg": "reverse_sanctuary_rotunda_oculus_2027.jpg",
        "scene": "sovereign_vault_rotunda",
        "title": "THE ROTUNDA OF QUIET PROMISES",
        "subtitle": "COFFERED OCULUS · LIGHT ON INLAID MARBLE",
        "serial": "NM-2027-TREAS-5000",
        "coords": "ARCHITECTURAL TREASURY STUDY · SERIES 2027",
        "paper": "#f5f1e6", "ink": "#1e293b", "ink2": "#0f172a", "accent": "#a16207",
        "dark": False, "seed": 5000,
    },
    {
        "id": "back-uncharted-atoll",
        "artifact_jpg": "reverse_sanctuary_navigators_atoll_2027.jpg",
        "scene": "uncharted_atoll",
        "title": "THE NAVIGATOR'S ATOLL & SEXTANT ROSE",
        "subtitle": "TRADE WINDS · LAGOON SOUNDINGS · 2027",
        "serial": "NM-2027-ATOLL-777",
        "coords": "IMAGINED ARCHIPELAGO · FRONTIER CARTOGRAPHY PLATE",
        "paper": "#f6eedc", "ink": "#292524", "ink2": "#451a03", "accent": "#b45309",
        "dark": False, "seed": 777,
    },
    {
        "id": "back-twilight-rose-promenade",
        "artifact_jpg": "reverse_sanctuary_twenty_year_promenade.jpg",
        "scene": "twilight_rose_promenade",
        "title": "THE TWENTY-YEAR PROMENADE · TWILIGHT",
        "subtitle": "TWO CYPRESS TREES ABOVE AN ENDLESS HORIZON",
        "serial": "MM-20YRS-FOREVER",
        "coords": "DEDICATED TO MORGAN · TWENTY YEARS & COUNTING",
        "paper": "#f8f1eb", "ink": "#3b1d36", "ink2": "#1e1b4b", "accent": "#be185d",
        "dark": False, "seed": 2020,
    },
]

def render_horizontal_reverse(spec):
    W, H = 2240, 1260
    vmask = base_vignette_mask(W, H)
    D, wash = build_scene_field(spec["scene"], W, H, spec["seed"])
    im = render_steel_engraved_plate(
        W, H, D, wash, spec["paper"], spec["ink"], spec["ink2"],
        vmask, seed=spec["seed"], line_pitch=4.8, dark_paper=spec["dark"]
    )
    add_celestial_arcs(im, 910, 560, [340, 395, 455], spec["ink"], spec["accent"], alpha=105 if not spec["dark"] else 85)
    draw_iridescent_polymer_strip(im, x_center=345, y_top=142, y_bot=H - 142, strip_w=190,
                                  ink_hex=spec["ink"], acc_hex=spec["accent"], dark_mode=spec["dark"])
    draw_braided_guilloche_border(im, spec["ink"] if not spec["dark"] else "#334155",
                                  spec["accent"], spec["paper"], margin=44, band=70)
    qr_url = f"https://nouns-money-court-reserve.mhoydich.workers.dev/#back={spec['id']}&s={spec['serial']}"
    draw_real_baroque_qr_seal(im, cx=W - 242, cy=H - 242, qr_url=qr_url,
                              ink_hex=spec["ink"] if not spec["dark"] else "#1e293b",
                              acc_hex=spec["accent"], paper_hex="#f7f2e7")
    draw_title_and_footer_plaques(im, spec["title"], spec["subtitle"], spec["serial"], spec["coords"],
                                  spec["ink"], spec["accent"], spec["paper"], dark_mode=spec["dark"])

    rgb = im.convert("RGB")
    art_path = os.path.join(ARTIFACT_DIR, spec["artifact_jpg"])
    ed_path = os.path.join(EDITIONS_DIR, spec["artifact_jpg"])
    webp_path = os.path.join(SITE_ASSETS, f"{spec['id']}.webp")
    rgb.save(art_path, "JPEG", quality=94)
    rgb.save(ed_path, "JPEG", quality=94)
    rgb.resize((1280, 720), Image.LANCZOS).save(webp_path, "WEBP", quality=90)
    print(f"[REVERSE] Minted {spec['id']} -> {webp_path}")
    return rgb

# =============================================================================
# 6. VERTICAL 9:16 NOGGLES-FREE REVERSE #2 ("back-champions-oculus")
# =============================================================================
def render_vertical_oculus_reverse():
    # Render horizontal engraving first at 1260x2240 directly!
    W, H = 1260, 2240
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - 630.0) / 480.0
    ny = (yy - 1140.0) / 860.0
    r2 = (np.abs(nx) ** 3.4 + np.abs(ny) ** 3.4) ** (1.0 / 3.4)
    vmask = np.clip((1.05 - r2) / 0.22, 0.0, 1.0)

    n1 = fbm2d((H, W), scale=110.0, octaves=4, seed=2027)
    n2 = fbm2d((H, W), scale=32.0, octaves=3, seed=2029)

    # Soaring vertical pantheon colonnade + celestial zenith astrolabe oculus!
    wash = np.zeros((H, W, 3), dtype=np.float32)
    c_top = np.array(hex_rgb("#1e1b4b"), dtype=np.float32)
    c_mid = np.array(hex_rgb("#312e81"), dtype=np.float32)
    c_bot = np.array(hex_rgb("#fbbf24"), dtype=np.float32)
    v = yy / float(H)
    wash = c_top[None, None, :] * (1.0 - v[:, :, None]) + (c_mid[None, None, :] * 0.65 + c_bot[None, None, :] * 0.35) * v[:, :, None]

    # Nocturne golden/silver burin lines on deep royal-indigo archive sheet
    oc_x, oc_y = 630.0, 620.0
    ro = np.hypot(xx - oc_x, yy - oc_y)
    ao = np.arctan2(yy - oc_y, xx - oc_x)
    rose_petals = (np.abs(np.sin(ao * 12.0 + ro * 0.015)) > 0.88) & (ro < 430.0) & (ro > 70.0)
    rings = (np.abs(np.sin(ro * 0.055)) > 0.90) & (ro < 450.0)
    beam = np.exp(-(((xx - 630.0) / (75.0 + np.maximum(0.0, yy - oc_y) * 0.22)) ** 2)) * (yy > oc_y)

    D = 0.88 - 0.16 * n1 - 0.52 * beam
    D = np.where(rose_petals | rings, 0.14, D)
    D = np.where(ro < 68.0, 0.05, D)

    # Soaring twin palm & fluted classical colonnade rising from lower stadium court (yy > 1180)
    for px_col in [250.0, 365.0, 895.0, 1010.0]:
        rel = (xx - px_col) / 28.0
        on_c = (np.abs(rel) < 1.0) & (yy > 1060.0) & (yy < 1840.0)
        D = np.where(on_c, 0.32 + 0.32 * np.abs(rel) + 0.08 * np.sin(rel * 12.0), D)
    # Perspective Championship Center Court at base (yy > 1520)
    ty = np.maximum(1.0, yy - 1520.0)
    dx_c = (xx - 630.0) / (0.42 + ty / 320.0)
    on_court = (yy > 1545.0) & (yy < 1860.0) & (np.abs(dx_c) < 310.0)
    clines = (
        (np.abs(np.abs(dx_c) - 305.0) < 5.5) |
        (np.abs(yy - 1550.0) < 5.0) |
        (np.abs(yy - 1855.0) < 6.0) |
        (np.abs(yy - 1675.0) < 4.5) |
        (np.abs(yy - 1730.0) < 4.5) |
        ((np.abs(dx_c) < 5.0) & ((yy < 1675.0) | (yy > 1730.0)))
    ) & on_court
    D = np.where(yy > 1500.0, 0.72 - 0.44 * beam + 0.10 * n2, D)
    D = np.where(clines, 0.08, D)

    im = render_steel_engraved_plate(
        W, H, np.clip(D, 0.02, 0.96), wash, "#0e1326", "#fde68a", "#cbd5e1",
        vmask, seed=2027, line_pitch=4.8, dark_paper=True
    )
    draw_braided_guilloche_border(im, "#312e81", "#fbbf24", "#0e1326", margin=42, band=64)
    # Upper-left Polymer Hologram Window
    draw_iridescent_polymer_strip(im, x_center=265, y_top=240, y_bot=640, strip_w=140,
                                  ink_hex="#fde68a", acc_hex="#fbbf24", dark_mode=True)
    # Real Baroque QR Seal at lower-right
    qr_url = "https://nouns-money-court-reserve.mhoydich.workers.dev/#back=back-champions-oculus&s=CAPA-2027-OCULUS"
    draw_real_baroque_qr_seal(im, cx=W - 245, cy=H - 255, qr_url=qr_url,
                              ink_hex="#1e1b4b", acc_hex="#fbbf24", paper_hex="#f8f4e8")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_t = fnt(FONT_SERIF, 36)
    f_s = fnt(FONT_MONO, 30)
    f_m = fnt(FONT_SANS, 20)
    d.rounded_rectangle([165, 84, W - 165, 162], radius=14, fill=hex_rgba("#0e1326", 245), outline=hex_rgba("#fbbf24", 255), width=4)
    txt = "CHAMPIONS OCULUS · 2027"
    bb = d.textbbox((0, 0), txt, font=f_t)
    d.text((W // 2 - (bb[2] - bb[0]) // 2, 103), txt, font=f_t, fill=hex_rgba("#fef3c7", 255))
    d.text((170, 1940), "SERIES 2027 · TOUR ARCHIVE", font=f_m, fill=hex_rgba("#cbd5e1", 240))
    d.text((170, 1972), "CAPA-2027-OCULUS", font=f_s, fill=hex_rgba("#fbbf24", 255))
    d.text((170, 2020), "NOT LEGAL TENDER. JUST TENDER.", font=f_m, fill=hex_rgba("#fef3c7", 230))
    im.alpha_composite(ov)

    rgb = im.convert("RGB")
    rgb.save(os.path.join(ARTIFACT_DIR, "reverse_vertical_champions_oculus_2027.jpg"), "JPEG", quality=94)
    rgb.save(os.path.join(EDITIONS_DIR, "reverse_vertical_champions_oculus_2027.jpg"), "JPEG", quality=94)
    rgb.resize((720, 1280), Image.LANCZOS).save(os.path.join(SITE_ASSETS, "back-champions-oculus.webp"), "WEBP", quality=90)
    print("[VERTICAL REVERSE] Minted back-champions-oculus")

# =============================================================================
# 7. PINK FLOYD — "COMFORTABLY NUMB · 1979 (THE WALL)" CC0 NOUN TRIBUTE SCRIP
#    + "MAIN STREET ATM DISPENSER · SERIES I" CC0 NOUN SCRIP!
# =============================================================================
def render_comfortably_numb_tribute():
    W, H = 2240, 1260
    # Authentic CC0 @nouns/assets Noun: head-wall (219) + glasses-square-red (15) + body-foggrey (8) + accessory-lp (66)!
    noun_im = build_cc0_noun_png("noun_comfortably_numb_wall", head_idx=219, glasses_idx=15, body_idx=8, acc_idx=66, target_px=640)

    # Engraved Cool Stone Ash Running-Bond Brick Matrix ("The Wall") with Twin Stadium Spotlights!
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n_stone = fbm2d((H, W), scale=28.0, octaves=3, seed=1979)
    n_fine = fbm2d((H, W), scale=7.0, octaves=2, seed=622)

    brick_h, brick_w = 68.0, 176.0
    row = np.floor(yy / brick_h)
    stag = (row % 2) * (brick_w * 0.5)
    my = (yy % brick_h)
    mx = ((xx + stag) % brick_w)
    is_mortar = (my < 6.0) | (mx < 6.5)
    bevel_hi = ((my >= 6.0) & (my < 11.0)) | ((mx >= 6.5) & (mx < 11.5))
    bevel_lo = (my > brick_h - 6.0) | (mx > brick_w - 6.5)

    # Per-brick subtle luminance variation like the Spotify Canvas wall in Mike's screenshot!
    b_hash = np.sin(row * 12.9898 + np.floor((xx + stag) / brick_w) * 78.233) * 43758.5453
    b_var = (b_hash - np.floor(b_hash) - 0.5) * 22.0

    base_grey = 186.0 + b_var + (n_stone - 0.5) * 24.0 + (n_fine - 0.5) * 14.0
    base_grey = np.where(bevel_hi, base_grey + 18.0, base_grey)
    base_grey = np.where(bevel_lo, base_grey - 22.0, base_grey)
    base_grey = np.where(is_mortar, 54.0 + n_fine * 18.0, base_grey)

    # Dramatic chiaroscuro radial spotlight around the central portrait & twin Gilmour guitar-solo beams!
    dist_c = np.hypot((xx - 920.0) * 0.85, yy - 635.0)
    vign = np.clip(1.18 - dist_c / 1080.0, 0.36, 1.08)
    beam1 = np.exp(-(((xx - 920.0 + (yy - 635.0) * 0.65) / 145.0) ** 2)) * 26.0
    beam2 = np.exp(-(((xx - 920.0 - (yy - 635.0) * 0.65) / 145.0) ** 2)) * 26.0
    lum = np.clip(base_grey * vign + beam1 + beam2, 20.0, 244.0)

    rgb_arr = np.stack([lum * 0.99, lum * 1.00, lum * 1.03], axis=-1)
    im = Image.fromarray(np.clip(rgb_arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    ink = "#181b22"
    crimson = "#991b1b"
    bright_red = "#dc2626"
    silver = "#f1f5f9"

    # Acoustic guitar sustain sinusoidal standing waves & hypotrochoid halo woven across the bricks!
    for idx_w in range(-18, 19):
        ph = idx_w * 0.14
        yb = H * 0.52 + idx_w * 16
        pts = []
        for x in range(60, W - 60, 18):
            t = x / float(W)
            y = yb + 68.0 * math.sin(t * math.pi * 3.5 + ph) + 26.0 * math.cos(t * math.pi * 8.0 - ph)
            pts.append((x, y))
        col_w = hex_rgba(crimson, 62) if abs(idx_w) < 6 else hex_rgba(ink, 45)
        d.line(pts, fill=col_w, width=2)

    # Outer architectural steel border
    d.rectangle([42, 42, W - 42, H - 42], outline=hex_rgba(ink, 255), width=9)
    d.rectangle([58, 58, W - 58, H - 58], outline=hex_rgba(crimson, 235), width=4)
    d.rectangle([70, 70, W - 70, H - 70], outline=hex_rgba(ink, 190), width=2)

    # Central Guilloche Portrait Medallion framing our exact CC0 head-wall Noun!
    cx_p, cy_p = 920, 645
    for rad_s, col_s, lp in [(420, crimson, 16), (392, ink, 12)]:
        r_in = rad_s * 0.19
        d_off = rad_s * 0.28
        pts = []
        for i in range(901):
            t = (i / 900.0) * lp * 2 * math.pi
            pts.append((cx_p + (rad_s - r_in) * math.cos(t) + d_off * math.cos(((rad_s - r_in) / r_in) * t),
                        cy_p + (rad_s - r_in) * math.sin(t) - d_off * math.sin(((rad_s - r_in) / r_in) * t)))
        d.line(pts, fill=hex_rgba(col_s, 185), width=3)

    d.ellipse([cx_p - 348, cy_p - 348, cx_p + 348, cy_p + 348], fill=hex_rgba("#202530", 246), outline=hex_rgba(crimson, 255), width=8)
    d.ellipse([cx_p - 332, cy_p - 332, cx_p + 332, cy_p + 332], outline=hex_rgba("#e2e8f0", 210), width=3)
    # Concentric vinyl LP / radar rings behind CC0 brick-wall Noun
    for rr in range(110, 325, 36):
        d.ellipse([cx_p - rr, cy_p - rr, cx_p + rr, cy_p + rr], outline=hex_rgba(bright_red if rr == 218 else "#64748b", 95), width=2)

    im.alpha_composite(ov)

    # Paste exact pixel-art CC0 head-wall Noun clipped cleanly inside the portrait circle!
    mask_c = Image.new("L", (640, 640), 0)
    ImageDraw.Draw(mask_c).ellipse([4, 4, 636, 636], fill=255)
    noun_clipped = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
    noun_clipped.paste(noun_im, (0, 0), noun_im)
    im.paste(noun_clipped, (cx_p - 320, cy_p - 305), mask_c)

    # Holographic Dark-Wall / Crimson-Prism Security Foil Strip at right fifth (x=1730)
    strip_w = 132
    strip = Image.new("RGBA", (strip_w, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    stops = ["#1e293b", "#991b1b", "#ef4444", "#f8fafc", "#38bdf8", "#991b1b", "#0f172a"]
    for y in range(H):
        t = (y / float(H)) * (len(stops) - 1)
        idx = min(len(stops) - 2, int(t))
        fr = t - idx
        c1, c2 = hex_rgb(stops[idx]), hex_rgb(stops[idx + 1])
        sh = int(22 * math.sin(y * 0.032))
        r = max(0, min(255, int(c1[0] + (c2[0] - c1[0]) * fr + sh)))
        g = max(0, min(255, int(c1[1] + (c2[1] - c1[1]) * fr + sh)))
        b = max(0, min(255, int(c1[2] + (c2[2] - c1[2]) * fr + sh)))
        sd.line([(0, y), (strip_w, y)], fill=(r, g, b, 236))
    sd.line([(0, 0), (0, H)], fill=hex_rgba(ink, 255), width=5)
    sd.line([(strip_w - 3, 0), (strip_w - 3, H)], fill=hex_rgba(ink, 255), width=5)
    f_fb = fnt(FONT_MONO, 22)
    for k in range(7):
        cy_f = 135 + k * 195
        lbl = "1979" if k % 2 == 0 else "6:22"
        bb = sd.textbbox((0, 0), lbl, font=f_fb)
        tw = bb[2] - bb[0]
        sd.rounded_rectangle([strip_w // 2 - tw // 2 - 12, cy_f - 20, strip_w // 2 + tw // 2 + 12, cy_f + 20],
                             radius=8, fill=(15, 23, 42, 228), outline=hex_rgba("#fca5a5", 220), width=2)
        sd.text((strip_w // 2 - tw // 2, cy_f - 14), lbl, font=f_fb, fill=(255, 255, 255, 255))
    im.alpha_composite(strip, (1725, 0))

    # Crisp Typography, Crimson Calligraphic Plaque, Corner Denomination Rosettes ("79") & Matching Serials!
    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)

    # 4 Corner Denomination Rosettes ("79")
    for rx, ry in [(168, 168), (W - 168, 168), (168, H - 168), (W - 168, H - 168)]:
        d2.ellipse([rx - 86, ry - 86, rx + 86, ry + 86], fill=hex_rgba("#181b22", 248), outline=hex_rgba(crimson, 255), width=6)
        d2.ellipse([rx - 74, ry - 74, rx + 74, ry + 74], outline=hex_rgba(silver, 210), width=2)
        fn = fnt(FONT_SERIF, 78)
        bb = d2.textbbox((0, 0), "79", font=fn)
        d2.text((rx - (bb[2] - bb[0]) // 2, ry - (bb[3] - bb[1]) // 2 - 8), "79", font=fn, fill=hex_rgba(silver, 255))

    # Top Title Banner
    d2.rounded_rectangle([340, 82, 1590, 174], radius=16, fill=hex_rgba("#181b22", 246), outline=hex_rgba(crimson, 255), width=5)
    f_top = fnt(FONT_SERIF, 44)
    top_str = "COMFORTABLY NUMB · 1979 TRIBUTE"
    bbt = d2.textbbox((0, 0), top_str, font=f_top)
    d2.text((965 - (bbt[2] - bbt[0]) // 2, 102), top_str, font=f_top, fill=hex_rgba("#f8fafc", 255))

    # Left Calligraphic Wall Inscription Card (echoing "Hello?" & crimson script on grey bricks!)
    d2.rounded_rectangle([118, 435, 535, 815], radius=18, fill=hex_rgba("#f8fafc", 236), outline=hex_rgba(ink, 255), width=4)
    d2.rounded_rectangle([128, 445, 525, 805], radius=12, outline=hex_rgba(crimson, 230), width=2)
    f_hello = fnt(FONT_SERIF_ITAL, 54)
    f_quote = fnt(FONT_SERIF, 24)
    f_meta = fnt(FONT_MONO, 21)
    d2.text((152, 468), "Hello?", font=f_hello, fill=hex_rgba(crimson, 255))
    d2.text((152, 542), "IS THERE ANYBODY", font=f_quote, fill=hex_rgba(ink, 255))
    d2.text((152, 574), "IN THERE?", font=f_quote, fill=hex_rgba(ink, 255))
    d2.line([(152, 622), (495, 622)], fill=hex_rgba(crimson, 190), width=3)
    d2.text((152, 642), "TRACK · 06:22 · SIDE 3", font=f_meta, fill=hex_rgba("#334155", 255))
    d2.text((152, 676), "CC0 HEAD-WALL · #219", font=f_meta, fill=hex_rgba("#334155", 255))
    d2.text((152, 710), "SOLO I & II · GILMOUR", font=f_meta, fill=hex_rgba(crimson, 255))
    d2.text((152, 748), "NOUNS MONEY MUSIC", font=f_meta, fill=hex_rgba(ink, 255))

    # Right Callout Pill (left of foil strip)
    d2.rounded_rectangle([1310, 470, 1690, 785], radius=18, fill=hex_rgba("#181b22", 242), outline=hex_rgba(crimson, 255), width=4)
    d2.text((1338, 498), "DISTANT SHIP", font=fnt(FONT_SERIF, 30), fill=hex_rgba("#f8fafc", 255))
    d2.text((1338, 536), "SMOKE ON THE", font=fnt(FONT_SERIF, 30), fill=hex_rgba("#f8fafc", 255))
    d2.text((1338, 574), "HORIZON", font=fnt(FONT_SERIF, 30), fill=hex_rgba("#fca5a5", 255))
    d2.line([(1338, 624), (1662, 624)], fill=hex_rgba(crimson, 220), width=2)
    d2.text((1338, 646), "SPOTIFY · 5HNCy40N", font=f_meta, fill=hex_rgba("#cbd5e1", 255))
    d2.text((1338, 682), "79 ART & COURT UNITS", font=f_meta, fill=hex_rgba("#fca5a5", 255))
    d2.text((1338, 718), "SERIES 2027 · LA", font=f_meta, fill=hex_rgba("#cbd5e1", 255))

    # Dual Matching Serials
    f_ser = fnt(FONT_MONO, 34)
    d2.rounded_rectangle([300, 210, 690, 266], radius=10, fill=hex_rgba("#f8fafc", 232), outline=hex_rgba(ink, 220), width=2)
    d2.text((322, 220), "PF-1979-CNUMB-622", font=f_ser, fill=hex_rgba(crimson, 255))
    d2.rounded_rectangle([1270, 965, 1665, 1022], radius=10, fill=hex_rgba("#f8fafc", 232), outline=hex_rgba(ink, 220), width=2)
    d2.text((1292, 975), "PF-1979-CNUMB-622", font=f_ser, fill=hex_rgba(ink, 255))

    # Bottom Motto Plaque
    d2.rounded_rectangle([350, H - 156, 1590, H - 84], radius=14, fill=hex_rgba("#181b22", 248), outline=hex_rgba(crimson, 255), width=4)
    f_mot = fnt(FONT_SERIF, 27)
    mot = "THERE IS NO PAIN YOU ARE RECEDING  ·  NOT LEGAL TENDER. JUST TENDER."
    bbm = d2.textbbox((0, 0), mot, font=f_mot)
    d2.text((970 - (bbm[2] - bbm[0]) // 2, H - 135), mot, font=f_mot, fill=hex_rgba("#f8fafc", 255))

    im.alpha_composite(ov2)
    rgb = im.convert("RGB")
    rgb.save(os.path.join(ARTIFACT_DIR, "edition_pink_floyd_comfortably_numb_1979.jpg"), "JPEG", quality=94)
    rgb.save(os.path.join(EDITIONS_DIR, "edition_pink_floyd_comfortably_numb_1979.jpg"), "JPEG", quality=94)
    rgb.resize((1280, 720), Image.LANCZOS).save(os.path.join(SITE_ASSETS, "comfortably-numb.webp"), "WEBP", quality=90)
    print("[TRIBUTE OBVERSE] Minted comfortably-numb -> assets/comfortably-numb.webp")

if __name__ == "__main__":
    import sys
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    if not only or "tribute" in only:
        render_comfortably_numb_tribute()
    for sp in REVERSE_SPECS:
        if not only or sp["id"] in only or "all" in only:
            render_horizontal_reverse(sp)
    if not only or "vertical" in only or "all" in only:
        render_vertical_oculus_reverse()
