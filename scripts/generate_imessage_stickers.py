#!/usr/bin/env python3
"""
Generates 12 transparent die-cut 512x512 PNG iMessage stickers from authentic
CC0 @nouns/assets RLE traits, with thick white vinyl peel borders, drop shadows,
40-hole perforated pickleball medallions, and court callout pills.
Also composites a 4x3 showcase sheet for previewing the full pack.
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BUNDLE_PATH = "/home/antigravity/dink-currency/cc0_nouns_bundle.json"
OUT_DIR = "/home/antigravity/dink-currency/imessage-stickers"
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"

os.makedirs(OUT_DIR, exist_ok=True)
bundle = json.load(open(BUNDLE_PATH))
palette = bundle["palette"]

def find_part(cat, name):
    for p in bundle[cat]:
        if p["filename"] == name:
            return p["data"]
    raise KeyError(f"{cat}/{name} not found")

def decode_rle_to_image(parts, size=352):
    """Decodes official @nouns/assets 32x32 RLE hex data into an exact crisp RGBA image."""
    scale = size // 32
    im = Image.new("RGBA", (32 * scale, 32 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    for rle in parts:
        s = rle[2:] if rle.startswith("0x") else rle
        top = int(s[2:4], 16)
        right = int(s[4:6], 16)
        bottom = int(s[6:8], 16)
        left = int(s[8:10], 16)
        rects_hex = s[10:]
        x, y = left, top
        for i in range(0, len(rects_hex), 4):
            length = int(rects_hex[i:i+2], 16)
            color_idx = int(rects_hex[i+2:i+4], 16)
            while length > 0:
                run = min(right - x, length)
                if color_idx != 0 and palette[color_idx]:
                    c = "#" + palette[color_idx]
                    draw.rectangle(
                        [x * scale, y * scale, (x + run) * scale - 1, (y + 1) * scale - 1],
                        fill=c
                    )
                x += run
                if x == right:
                    x = left
                    y += 1
                length -= run
    return im

def draw_pickleball_badge(size, bg_hex, hole_hex):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([2, 2, size - 3, size - 3], fill=bg_hex, outline="#111827", width=4)
    cx, cy = size / 2, size / 2
    # Perforated court holes
    holes = [(0, 0, 0.11)]
    for k in range(6):
        ang = k * math.pi / 3 + 0.25
        holes.append((math.cos(ang) * 0.27, math.sin(ang) * 0.27, 0.085))
    for k in range(8):
        ang = k * math.pi / 4
        holes.append((math.cos(ang) * 0.41, math.sin(ang) * 0.41, 0.055))
    for hx, hy, hr in holes:
        r = size * hr
        px, py = cx + hx * size, cy + hy * size
        d.ellipse([px - r, py - r, px + r, py + r], fill=hole_hex)
    return im

STICKERS = [
    ("01_pickled_11_0", "PICKLED 11-0", "+100 DINK", "#065f46", "#ecfdf5", "#a3e635",
     ("body-gold", "accessory-dollar-bling", "head-pickle", "glasses-square-red")),
    ("02_002_run_it", "0-0-2 RUN IT", "2 DINK DEUCE", "#0f766e", "#f0fdfa", "#2dd4bf",
     ("body-teal", "accessory-checker-vibrant", "head-capybara", "glasses-square-watermelon")),
    ("03_out_the_kitchen", "KITCHEN FAULT!", "-10 DINK FINE", "#b91c1c", "#fef2f2", "#fb923c",
     ("body-red", "accessory-stripes-and-checks", "head-chefhat", "glasses-square-orange")),
    ("04_pay_up_dink", "PAY UP · MESH ME", "+20 DINK", "#15803d", "#f0fdf4", "#fde047",
     ("body-green", "accessory-1n", "head-frog", "glasses-square-red")),
    ("05_ok_banger", "OK BANGER", "50 DINK SPEEDUP", "#1e293b", "#fefce8", "#facc15",
     ("body-grayscale-9", "accessory-bling-sparkles", "head-lightning-bolt", "glasses-square-black-rgb")),
    ("06_nasty_erne", "NASTY ERNE!", "+5 BOUNTY", "#1d4ed8", "#eff6ff", "#38bdf8",
     ("body-computerblue", "accessory-woolweave-bicolor", "head-tiger", "glasses-square-blue-med-saturated")),
    ("07_atp_god", "AROUND THE POST", "+20 ATP POT", "#c2410c", "#fff7ed", "#2dd4bf",
     ("body-peachy-B", "accessory-glasses-logo-sun", "head-flamingo", "glasses-square-frog-green")),
    ("08_king_of_court", "KING OF COURT", "500 SLAM BOND", "#4c1d95", "#faf5ff", "#fbbf24",
     ("body-purple", "accessory-bling-gold-ingot", "head-crown", "glasses-square-honey")),
    ("09_lob_crime", "LOB CRIME", "OVERHEAD SMASH", "#9a3412", "#fff7ed", "#fde047",
     ("body-orange", "accessory-flash", "head-bomb", "glasses-square-yellow-saturated")),
    ("10_net_shark", "POACH SHARK", "NET LOCKDOWN", "#0369a1", "#f0f9ff", "#fb7185",
     ("body-blue-sky", "accessory-wave", "head-shark", "glasses-square-guava")),
    ("11_court_ruled", "OVERRULED!", "LINE WAS GOOD", "#374151", "#f9fafb", "#f87171",
     ("body-foggrey", "accessory-insignia", "head-gavel", "glasses-square-red")),
    ("12_dink_vibes", "COURT VIBES", "OPEN PLAY 5PM", "#047857", "#ecfdf5", "#fde047",
     ("body-slimegreen", "accessory-wet-money", "head-boombox", "glasses-square-teal")),
]

font_main = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 31)
font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 18)
font_sheet_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 29)
font_sheet_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 18)

rendered_stickers = []

for slug, title, sub, pill_bg, pill_fg, ball_hex, (b_name, a_name, h_name, g_name) in STICKERS:
    art = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    # Subtle woven circular backing disc behind Noun
    disc = ImageDraw.Draw(art)
    disc.ellipse([96, 52, 416, 372], fill=pill_fg, outline=pill_bg, width=8)
    # Woven guilloche rings inside disc
    for r_off in (14, 26, 38):
        disc.ellipse([96 + r_off, 52 + r_off, 416 - r_off, 372 - r_off], outline=pill_bg + "44", width=2)

    # Render exact crisp 352x352 CC0 Noun
    noun_im = decode_rle_to_image([
        find_part("bodies", b_name),
        find_part("accessories", a_name),
        find_part("heads", h_name),
        find_part("glasses", g_name),
    ], size=352)
    art.alpha_composite(noun_im, (80, 34))

    # Add 40-hole pickleball badge top-right
    ball = draw_pickleball_badge(86, ball_hex, pill_bg)
    art.alpha_composite(ball, (366, 48))

    # Add bold court callout pill banner at bottom
    d = ImageDraw.Draw(art)
    d.rounded_rectangle([38, 366, 474, 466], radius=28, fill=pill_bg, outline="#111827", width=6)
    # Sub-pill tag at top of banner
    sub_bbox = d.textbbox((0, 0), sub, font=font_sub)
    sub_w = sub_bbox[2] - sub_bbox[0]
    d.rounded_rectangle([256 - sub_w // 2 - 16, 344, 256 + sub_w // 2 + 16, 376], radius=14, fill=ball_hex, outline="#111827", width=4)
    d.text((256 - sub_w // 2, 349), sub, font=font_sub, fill="#111827")

    t_bbox = d.textbbox((0, 0), title, font=font_main)
    t_w = t_bbox[2] - t_bbox[0]
    d.text((256 - t_w // 2, 397), title, font=font_main, fill=pill_fg)

    # Create authentic thick white vinyl die-cut peel border + soft drop shadow!
    alpha = art.getchannel("A")
    border_mask = alpha.filter(ImageFilter.MaxFilter(25))
    shadow_mask = border_mask.filter(ImageFilter.GaussianBlur(8))

    final = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    shadow_layer = Image.new("RGBA", (512, 512), (15, 23, 42, 0))
    shadow_alpha = shadow_mask.point(lambda p: int(p * 0.32))
    shadow_layer.putalpha(shadow_alpha)
    final.alpha_composite(shadow_layer, (0, 10))

    white_border = Image.new("RGBA", (512, 512), (255, 255, 255, 255))
    white_border.putalpha(border_mask)
    final.alpha_composite(white_border, (0, 0))
    final.alpha_composite(art, (0, 0))

    out_file = os.path.join(OUT_DIR, f"{slug}.png")
    final.save(out_file)
    rendered_stickers.append((slug, final))

# Build 4x3 Contact Sheet for previewing all 12 die-cut iMessage stickers
sheet_w, sheet_h = 1440, 1180
sheet = Image.new("RGBA", (sheet_w, sheet_h), (244, 243, 238, 255))
sd = ImageDraw.Draw(sheet)

# Subtle dot-matrix studio backing
for gx in range(32, sheet_w, 32):
    for gy in range(110, sheet_h - 20, 32):
        sd.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(203, 213, 225, 255))

sd.rounded_rectangle([32, 24, sheet_w - 32, 98], radius=18, fill=(17, 24, 39, 255))
sd.text((58, 41), "WEAVE // DINK  ·  CC0 NOUNS iMESSAGE DIE-CUT STICKER PACK (12x PNG)", font=font_sheet_title, fill=(255, 255, 255, 255))

for idx, (slug, st_im) in enumerate(rendered_stickers):
    col = idx % 4
    row = idx // 4
    thumb = st_im.resize((320, 320), Image.LANCZOS)
    ox = 44 + col * 344
    oy = 116 + row * 344
    sheet.alpha_composite(thumb, (ox, oy))

sheet_path_workspace = os.path.join(OUT_DIR, "cc0_nouns_imessage_sticker_sheet.png")
sheet_path_artifact = os.path.join(ARTIFACT_DIR, "cc0_nouns_imessage_sticker_sheet.png")
sheet.convert("RGB").save(sheet_path_workspace, quality=95)
sheet.convert("RGB").save(sheet_path_artifact, quality=95)
print(f"Generated {len(rendered_stickers)} transparent 512x512 PNG stickers + contact sheet!")
