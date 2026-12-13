#!/usr/bin/env python3
"""
Nouns Money — BICENTENNIAL 26 (#175 -> #200) + BLIND-PACK ENVELOPE & MERCHANT COUNTER TENT KIT
1. Mints 26 final real-world South Bay & El Segundo Civic + Bicentennial Chase notes (bringing archive to EXACTLY 200 OBVERSES):
   - 10 El Segundo Civic & Hidden Landmarks (Rec Park, Farmers Market, The Strand, Library, Water Tower, Herald, etc.)
   - 10 South Bay Coastal Neighbors (MB Pier, Hermosa Pier, King Harbor, Point Vicente, LAX Theme Building, El Porto, etc.)
   - 6 Bicentennial Chase & Genesis Notes (Golden Ticket, ATM Genesis Key, Crane Cotton Proof, Tezos 200, Morgan #199, Bicentennial #200 MH)
   Each gets BOTH a currency-grade obverse AND a unique Noggles-free steel-engraved QR back + Duplex OG card + TZIP-21 JSON.
2. Generates 2 Real-World Physical Rollout Print Kits (PDFs in dist/ and Artifacts):
   - El_Segundo_50_BlindPack_Envelope_300DPI.pdf (2-up wax-seal glassine pack belly-band & sleeve with rarity odds & QR to /passport)
   - El_Segundo_50_Merchant_Counter_Kit_300DPI.pdf (5x7 Ogilvy-style counter tent & merchant handshake one-sheet)
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import (
    SITE_DIR, SITE_ASSETS, FONT_SERIF, FONT_MONO, fnt, hex_rgb, hex_rgba,
)
from mint_treasury_equity_24 import (
    make_cotton_paper, draw_guilloche_rosette, draw_guilloche_border,
    draw_serrated_seal, draw_engraved_portrait_oval, make_qr_stamp, fnt_ital, fnt_reg,
)
from mint_es50_actuals import PALETTES, build_duplex_og

OG_DIR = os.path.join(SITE_ASSETS, "og")
DIST_DIR = os.path.join(SITE_DIR, "dist")
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
os.makedirs(OG_DIR, exist_ok=True)
os.makedirs(DIST_DIR, exist_ok=True)

# 26 New Notes (#175 -> #200)
# (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story)
BICENTENNIAL_26 = [
    # --- A. EL SEGUNDO CIVIC & HIDDEN LANDMARKS (10: #175-#184) ---
    ("es-rec-park-courts", "EL SEGUNDO REC PARK", "401 SHELDON ST", "CIVIC", "Courts & Park", "10", "ICON", "dollar_green", 25, 0, 2, 57,
     "PICKLEBALL, TENNIS & SUMMER NIGHTS · REC PARK", "The beating heart of El Segundo athletics at 401 Sheldon Street — where crisp cotton court notes first changed hands."),
    ("es-farmers-market", "EL SEGUNDO FARMERS MARKET", "MAIN ST & HOLLY AVE", "CIVIC", "Market", "5", "COMMON", "pacific_sage", 64, 3, 10, 66,
     "THURSDAYS 3 TO 7 PM · FRESH PRODUCE & FLOWERS", "Weekly Main Street ritual of stone fruit, warm sourdough, live acoustic music, and neighbors catching up."),
    ("es-beach-strand", "EL SEGUNDO BEACH & STRAND", "VISTA DEL MAR", "COASTAL", "Beach", "20", "RARE", "coastal_teal", 131, 5, 18, 91,
     "OUR VERY OWN STRETCH OF PACIFIC SAND", "Wide-open South Bay surf, marine-layer dawns, and salt air five minutes west of Main Street."),
    ("es-public-library", "EL SEGUNDO PUBLIC LIBRARY", "111 W MARIPOSA AVE", "CIVIC", "Library", "5", "UNCOMMON", "main_cobalt", 33, 7, 15, 100,
     "LIBRARY PARK · QUIET PAGES & SHADE TREES", "Beloved civic sanctuary overlooking Library Park — free knowledge, local history, and summer concerts."),
    ("es-water-tower", "EL SEGUNDO WATER TOWER", "5.5 SQUARE MILES", "CIVIC", "Landmark", "20", "VAULT", "sepia_ink", 84, 15, 25, 81,
     "THE SILHOUETTE THAT WELCOMES YOU HOME", "Standing watch over El Segundo's 5.5 square miles — an unmistakable dusk landmark from every court in town."),
    ("es-herald-press", "EL SEGUNDO HERALD", "500 CENTER ST", "CIVIC", "Newspaper", "10", "RARE", "sepia_ink", 112, 16, 9, 57,
     "HOMETOWN NEWSPRINT SINCE 1911 · 500 CENTER ST", "Over a century of El Segundo stories, high school scores, and local civic ink."),
    ("es-smoky-hollow-alleys", "SMOKY HOLLOW DISTRICT", "SIERRA & ARENA ST", "SMOKY HLW", "Creative Zone", "20", "VAULT", "hollow_copper", 143, 11, 22, 65,
     "ROASTERS, ROCKETS, ROBOTICS & ART STUDIOS", "Historic brick warehouses reborn as El Segundo's maker, roastery, and hard-tech creative quarter."),
    ("es-the-lakes-golf", "THE LAKES AT EL SEGUNDO", "400 S SEPULVEDA BLVD", "CIVIC", "Night Golf", "10", "UNCOMMON", "pacific_sage", 98, 14, 7, 100,
     "9-HOLE NIGHT-LIT PAR-3 & DRIVING RANGE", "South Bay twilight wedges under the floodlights with jets climbing over the Pacific."),
    ("es-auto-driving-museum", "ZIMMERMAN AUTO MUSEUM", "610 LAIRPORT ST", "CIVIC", "Classic Cars", "50", "VAULT", "richmond_burg", 182, 22, 20, 81,
     "CLASSIC CHROME & SUNDAY CRUISES · 610 LAIRPORT", "Where visitors don't just look at vintage Packards and Mustangs — they ride in them on Sundays."),
    ("es-blue-butterfly-dunes", "BLUE BUTTERFLY PRESERVE", "LAX COASTAL DUNES", "COASTAL", "Sanctuary", "50", "ICON", "main_cobalt", 12, 3, 2, 91,
     "FIRST INSECT ON THE FEDERAL ENDANGERED LIST", "Coastal buckwheat dunes protecting El Segundo's iridescent blue butterfly namesake."),

    # --- B. SOUTH BAY COASTAL NEIGHBORS (10: #185-#194) ---
    ("sb-manhattan-pier", "MANHATTAN BEACH PIER", "MANHATTAN BEACH", "SOUTH BAY", "Pier", "20", "ICON", "coastal_teal", 201, 5, 18, 57,
     "ROUNDHOUSE AQUARIUM & SUNSET PILINGS", "Classic concrete pier jutting into the Pacific — morning surfers, sunset walkers, and volleyball courts."),
    ("sb-hermosa-pier", "HERMOSA BEACH PIER", "HERMOSA BEACH", "SOUTH BAY", "Pier", "20", "RARE", "sunset_rose", 179, 22, 15, 66,
     "PIER PLAZA · SURF, JAZZ & STRAND BREEZES", "Two square miles of sand, beach volleyball legends, and warm summer evenings on Pier Ave."),
    ("sb-king-harbor", "REDONDO KING HARBOR", "REDONDO BEACH", "SOUTH BAY", "Harbor", "20", "UNCOMMON", "main_cobalt", 156, 7, 10, 91,
     "SAILBOAT MASTS, PELICANS & MARINA DUSK", "Working South Bay harbor where outrigger canoes launch at dawn past the breakwater."),
    ("sb-point-vicente", "POINT VICENTE LIGHTHOUSE", "RANCHO PALOS VERDES", "SOUTH BAY", "Lighthouse", "50", "VAULT", "gold_1928", 219, 16, 25, 100,
     "1926 CLIFFTOP BEACON & GRAY WHALE MIGRATION", "White stucco lighthouse perched high on the Palos Verdes cliffs guiding Pacific mariners since 1926."),
    ("sb-the-strand-22", "THE STRAND BIKE PATH", "22 MILES COASTAL", "SOUTH BAY", "Bike Path", "22", "ICON", "pacific_sage", 47, 14, 2, 57,
     "22 MILES OF OCEANFRONT CRUISERS & SUNSHINE", "From El Segundo past Manhattan, Hermosa, and Redondo — the greatest coastal ribbon in California."),
    ("sb-dockweiler-bonfire", "DOCKWEILER BONFIRE PITS", "PACIFIC DUSK", "COASTAL", "Bonfire", "10", "COMMON", "hollow_copper", 143, 11, 9, 81,
     "WOODSMOKE, SPARKS & JETLIGHTS OVER WATER", "Warm cedar fires right on the sand as evening flights rise over Santa Monica Bay."),
    ("sb-lax-theme-building", "LAX THEME BUILDING", "1961 GOOGIE ICON", "AVIATION", "Architecture", "100", "VAULT", "velvet_plum", 223, 15, 22, 100,
     "PARABOLIC ARCHES OF 1961 SPACE-AGE LOS ANGELES", "Jet-age Googie masterpiece bordering El Segundo — retro-futurism cast in white steel and concrete."),
    ("sb-el-porto-break", "EL PORTO SURF BREAK", "NORTH MANHATTAN", "COASTAL", "Surf", "10", "RARE", "coastal_teal", 131, 0, 7, 65,
     "DAWN PATROL CANYON SWELLS & WETSUITS", "Just south of the El Segundo border — punchy beach-break peaks from the underwater canyon."),
    ("sb-malaga-cove", "MALAGA COVE PLAZA", "PALOS VERDES ESTATES", "SOUTH BAY", "Plaza", "50", "VAULT", "sepia_ink", 182, 3, 18, 91,
     "1920S MEDITERRANEAN ARCHES & NEPTUNE FOUNTAIN", "Quiet eucalyptus-scented plaza overlooking the entire Santa Monica Bay curve."),
    ("sb-aerospace-corridor", "AVIATION BLVD SPIRIT", "EL SEGUNDO AEROSPACE", "AVIATION", "Aerospace", "100", "ICON", "main_cobalt", 33, 16, 25, 100,
     "SATELLITES, ROCKETS & SKUNK WORKS LEGACY", "From Douglas Aircraft to modern orbital startups — El Segundo builds things that fly."),

    # --- C. BICENTENNIAL CHASE & GENESIS NOTES (6: #195-#200) ---
    ("chase-golden-ticket", "GLASSINE BLIND-PACK GOLDEN TICKET", "EL SEGUNDO 50 CHASE", "VAULT", "Golden Ticket", "500", "ICON", "gold_1928", 12, 22, 20, 100,
     "REDEEMABLE FOR ONE FULL FRAMED 50-NOTE PROOF SHEET", "Tucked into 1 of every 50 wax-sealed glassine blind packs — the ultimate South Bay treasure hunt."),
    ("chase-atm-genesis", "MAIN STREET ATM GENESIS KEY", "SERIAL ATM-001 · PULOON", "HARDWARE", "ATM Key", "100", "VAULT", "dollar_green", 98, 11, 9, 57,
     "156x66.3MM CASSETTE · RASPBERRY PI 5 + RS-232", "Commemorating the first physical Nouns Money Main Street ATM dispenser built in El Segundo."),
    ("chase-crane-cotton-proof", "CRANE 100% COTTON PRESS PROOF", "32LB LINEN · 300 DPI", "PRESS", "Printer Proof", "100", "RARE", "sepia_ink", 84, 15, 15, 66,
     "REGISTRATION MARKS, BURIN LINES & RAG FIBERS", "Pressman's proof celebrating real ink pressed into 100% cotton-rag paper you can snap between your fingers."),
    ("chase-tezos-bicentennial", "TEZOS FA2 BICENTENNIAL LEDGER", "200 ON-CHAIN PLATES", "TEZOS", "On-Chain", "200", "VAULT", "velvet_plum", 201, 14, 22, 91,
     "PROOF-OF-STAKE PROVENANCE · TZIP-21 #000 TO #199", "Bridging tactile cotton banknotes to energy-efficient Tezos FA2 permanence and Kukai Sign-In."),
    ("chase-morgan-21", "TWENTY-ONE YEARS & COUNTING · MORGAN", "FOREVER MIXED DOUBLES", "DEDICATION", "For Morgan", "21+", "ICON", "sunset_rose", 12, 3, 2, 57,
     "NOTE #199 OF 200 · FOR MORGAN, ALWAYS · MH", "The companion bicentennial dedication to Note #001 — twenty-plus years of laughter, courts, and home."),
    ("bicentennial-200-mh", "BICENTENNIAL RESERVE · NOTE #200", "EL SEGUNDO, CA · 90245", "RESERVE", "Finale #200", "200", "ICON", "gold_1928", 219, 16, 10, 100,
     "TWO HUNDRED NOTES · NOT LEGAL TENDER. JUST TENDER. · MH", "The 200th plate of the Nouns Money Bicentennial Archive — El Segundo's 5.5 square miles in cotton and ink."),
]

def draw_note_front(spec, plate_num):
    (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story) = spec
    paper_hex, ink_hex, acc_hex, ser_hex = PALETTES[pal_key]
    W, H = 1792, 762
    serial = f"NM-{plate_num:03d}-2027"

    img = make_cotton_paper(W, H, paper_hex, seed=20000 + plate_num * 43)
    d = ImageDraw.Draw(img, "RGBA")
    ink_rgba = hex_rgba(ink_hex, 238)
    acc_rgba = hex_rgba(acc_hex, 195)
    ser_rgba = hex_rgba(ser_hex, 235)

    for x in range(120, W - 120, 30):
        pts = [(x + 8 * math.sin(y * 0.03), y) for y in range(95, H - 95, 18)]
        d.line(pts, fill=hex_rgba(acc_hex, 24), width=1)

    tx = int(W * 0.645)
    for yy in range(78, H - 78, 22):
        d.rectangle([tx - 7, yy, tx + 7, min(yy + 13, H - 78)], fill=hex_rgba(acc_hex, 70))
    d.line([(tx - 8, 76), (tx - 8, H - 76)], fill=hex_rgba(ink_hex, 55), width=1)
    d.line([(tx + 8, 76), (tx + 8, H - 76)], fill=hex_rgba(ink_hex, 55), width=1)

    draw_guilloche_border(d, 30, 26, W - 30, H - 26, 48, ink_rgba, acc_rgba, freq=0.15)
    for cx, cy in [(112, 102), (W - 112, 102), (112, H - 102), (W - 112, H - 102)]:
        draw_guilloche_rosette(d, cx, cy, 56, 0.38, 0.45, 12, ink_rgba, acc_rgba, layers=3)
        d.ellipse([cx - 36, cy - 32, cx + 36, cy + 32], fill=hex_rgba(paper_hex, 242), outline=ink_rgba, width=2)
        df_sz = 36 if len(denom) <= 2 else 28
        d.text((cx, cy), denom, fill=ink_rgba, font=fnt(FONT_SERIF, df_sz), anchor="mm")

    title_sz = 31 if len(name) <= 26 else 25
    d.text((W // 2, 102), name, fill=ink_rgba, font=fnt(FONT_SERIF, title_sz), anchor="mm")
    d.text((W // 2, 134), f"{addr} · SOUTH BAY & EL SEGUNDO · {cat_tag.upper()}", fill=acc_rgba, font=fnt(FONT_MONO, 15), anchor="mm")
    d.line([(230, 152), (W - 230, 152)], fill=hex_rgba(ink_hex, 130), width=1)

    draw_engraved_portrait_oval(img, W // 2, H // 2 + 6, 166, 204, h_i, g_i, b_i, a_i, ink_hex, acc_hex, paper_hex)
    d = ImageDraw.Draw(img, "RGBA")

    d.text((230, 188), serial, fill=ser_rgba, font=fnt(FONT_MONO, 27), anchor="lm")
    draw_serrated_seal(d, 355, 366, 90, ink_rgba, hex_rgba(paper_hex, 238), "PLATE", f"#{plate_num}", dist)
    d.rectangle([228, 488, 484, 524], fill=hex_rgba(paper_hex, 240), outline=ser_rgba, width=2)
    d.text((356, 506), f"BICENTENNIAL · {tier}", fill=ser_rgba, font=fnt(FONT_MONO, 14), anchor="mm")

    d.text((W - 230, 188), "BICENTENNIAL 200 · MH", fill=ink_rgba, font=fnt(FONT_MONO, 17), anchor="rm")
    draw_serrated_seal(d, W - 355, 358, 86, ser_rgba, hex_rgba(paper_hex, 238), "TREASURY", "MH", "90245")
    d.text((W - 230, 488), serial, fill=ser_rgba, font=fnt(FONT_MONO, 27), anchor="rm")
    d.text((W - 230, 520), "NOT LEGAL TENDER. JUST TENDER.", fill=acc_rgba, font=fnt(FONT_MONO, 13), anchor="rm")

    d.text((355, 582), "M. Hoydich", fill=ink_rgba, font=fnt_ital(30), anchor="mm")
    d.line([(235, 602), (475, 602)], fill=ink_rgba, width=1)
    d.text((355, 618), "ISSUER · THE HOYDICH PRESS · MH", fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    d.text((W - 355, 582), "Nouns Money Press", fill=ink_rgba, font=fnt_ital(26), anchor="mm")
    d.line([(W - 475, 602), (W - 235, 602)], fill=ink_rgba, width=1)
    d.text((W - 355, 618), "COTTON & TEZOS FA2 EDITION", fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    d.rectangle([W // 2 - 275, 608, W // 2 + 275, 654], fill=hex_rgba(paper_hex, 248), outline=ink_rgba, width=2)
    d.text((W // 2, 631), f"{denom} · PLATE #{plate_num} OF 200", fill=ink_rgba, font=fnt(FONT_SERIF, 23), anchor="mm")
    d.rectangle([W // 2 - 330, 660, W // 2 + 330, 682], fill=hex_rgba(paper_hex, 238))
    d.text((W // 2, 671), tagline[:60], fill=acc_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    img.convert("RGB").save(os.path.join(SITE_ASSETS, f"{slug}.webp"), "WEBP", quality=90, method=5)
    return img.convert("RGB")

def draw_note_back(spec, plate_num):
    (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story) = spec
    paper_hex, ink_hex, acc_hex, ser_hex = PALETTES[pal_key]
    W, H = 1792, 762
    serial = f"NM-{plate_num:03d}-2027"

    img = make_cotton_paper(W, H, paper_hex, seed=77000 + plate_num * 19)
    d = ImageDraw.Draw(img, "RGBA")
    ink_rgba = hex_rgba(ink_hex, 238)
    acc_rgba = hex_rgba(acc_hex, 200)
    ser_rgba = hex_rgba(ser_hex, 235)

    cx_m, cy_m = W // 2, H // 2
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        d.line([(cx_m + 140 * math.cos(rad), cy_m + 90 * math.sin(rad)),
                (cx_m + 780 * math.cos(rad), cy_m + 330 * math.sin(rad))],
               fill=hex_rgba(acc_hex, 22), width=1)

    draw_guilloche_border(d, 30, 26, W - 30, H - 26, 46, ink_rgba, acc_rgba, freq=0.16)
    for cx, cy in [(106, 98), (W - 106, 98), (106, H - 98), (W - 106, H - 98)]:
        draw_guilloche_rosette(d, cx, cy, 52, 0.36, 0.44, 10, ink_rgba, acc_rgba, layers=2)
        d.ellipse([cx - 34, cy - 30, cx + 34, cy + 30], fill=hex_rgba(paper_hex, 245), outline=ink_rgba, width=2)
        d.text((cx, cy), denom, fill=ink_rgba, font=fnt(FONT_SERIF, 30 if len(denom) <= 2 else 24), anchor="mm")

    mx, my = 340, H // 2
    draw_guilloche_rosette(d, mx, my, 148, 0.42, 0.52, 16, ink_rgba, acc_rgba, layers=3)
    d.ellipse([mx - 92, my - 92, mx + 92, my + 92], fill=hex_rgba(paper_hex, 244), outline=ink_rgba, width=2)
    for k in range(8):
        ang = k * math.pi / 4
        r_out = 68 if k % 2 == 0 else 44
        d.line([(mx, my), (mx + r_out * math.cos(ang), my + r_out * math.sin(ang))], fill=ink_rgba, width=3 if k % 2 == 0 else 1)
    d.ellipse([mx - 32, my - 32, mx + 32, my + 32], fill=hex_rgba(paper_hex, 250), outline=ink_rgba, width=2)
    d.text((mx, my - 1), f"#{plate_num}", fill=ser_rgba, font=fnt(FONT_SERIF, 21), anchor="mm")
    d.text((mx, my + 178), f"BICENTENNIAL · {dist}", fill=ink_rgba, font=fnt(FONT_MONO, 14), anchor="mm")

    d.rectangle([535, 118, 1275, 644], fill=hex_rgba(paper_hex, 242), outline=ink_rgba, width=2)
    d.rectangle([545, 128, 1265, 634], outline=acc_rgba, width=1)
    d.text((905, 164), f"NOUNS MONEY BICENTENNIAL  ·  PLATE #{plate_num}/200  ·  {tier}", fill=ser_rgba, font=fnt(FONT_MONO, 15), anchor="mm")
    d.line([(600, 186), (1210, 186)], fill=acc_rgba, width=1)

    name_sz = 36 if len(name) <= 24 else 28
    d.text((905, 242), name, fill=ink_rgba, font=fnt(FONT_SERIF, name_sz), anchor="mm")
    d.text((905, 286), f"{addr} · EL SEGUNDO & SOUTH BAY, CA", fill=acc_rgba, font=fnt(FONT_MONO, 17), anchor="mm")

    words, lines, cur = story.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 52:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    yy = 344
    for ln in lines[:3]:
        d.text((905, yy), ln, fill=ink_rgba, font=fnt_ital(22), anchor="mm")
        yy += 32

    d.line([(620, 474), (1190, 474)], fill=hex_rgba(ink_hex, 120), width=1)
    d.text((905, 504), f"SERIES: BICENTENNIAL 200   ·   SERIAL: {serial}   ·   TIER: {tier}", fill=ink_rgba, font=fnt(FONT_MONO, 14), anchor="mm")
    d.text((905, 538), "PRINTED ON 100% COTTON · NOGGLES-FREE STEEL ENGRAVED BACK", fill=acc_rgba, font=fnt(FONT_MONO, 13), anchor="mm")
    d.text((905, 586), "THE HOYDICH PRESS · EL SEGUNDO · SIGNED MH", fill=ink_rgba, font=fnt(FONT_SERIF, 19), anchor="mm")

    qr_url = f"https://nouns-money-court-reserve.mhoydich.workers.dev/n/{slug}"
    qr_im = make_qr_stamp(qr_url, 210, ink_hex, paper_hex)
    qx, qy = 1356, H // 2 - 122
    img.paste(qr_im, (qx, qy), qr_im)
    d.rectangle([qx - 6, qy - 6, qx + 216, qy + 216], outline=ink_rgba, width=2)
    d.text((qx + 105, qy + 242), "SCAN TO VERIFY & COLLECT", fill=ink_rgba, font=fnt(FONT_MONO, 13), anchor="mm")
    d.text((qx + 105, qy + 262), serial, fill=ser_rgba, font=fnt(FONT_MONO, 15), anchor="mm")

    img.convert("RGB").save(os.path.join(SITE_ASSETS, f"{slug}-back.webp"), "WEBP", quality=90, method=5)
    return img.convert("RGB")

def build_blindpack_and_counter_pdfs():
    """Generate 2 real-world physical rollout PDFs: Blind-Pack Envelope Jacket + 5x7 Merchant Counter Tent."""
    # 1. BLIND-PACK ENVELOPE JACKET (8.5 x 11" at 200 DPI -> 1700 x 2200, 2-up belly-band jackets)
    DPI = 200
    W, H = int(8.5 * DPI), int(11 * DPI)
    page = make_cotton_paper(W, H, "#f4efe4", seed=198401).convert("RGB")
    d = ImageDraw.Draw(page)

    for idx, y0 in enumerate([120, 1140]):
        bx0, by0, bx1, by1 = 110, y0, W - 110, y0 + 900
        d.rectangle([bx0, by0, bx1, by1], outline=(22, 20, 18), width=3)
        d.rectangle([bx0 + 14, by0 + 14, bx1 - 14, by1 - 14], outline=(140, 36, 52), width=2)
        # Fold score lines (dashed)
        for fy in [by0 + 200, by1 - 200]:
            for xx in range(bx0, bx1, 22):
                d.line([(xx, fy), (xx + 11, fy)], fill=(150, 140, 125), width=1)

        d.text((W // 2, by0 + 78), "WAX-SEAL FLAP  ·  FOLD ON DASHED LINE  ·  CONTAINS 5 NUMBERED COTTON NOTES", fill=(120, 110, 96), font=fnt(FONT_MONO, 17), anchor="mm")
        d.text((W // 2, by0 + 260), "THE EL SEGUNDO 50 ACTUALS · SERIES 2027", fill=(140, 36, 52), font=fnt(FONT_MONO, 22), anchor="mm")
        d.text((W // 2, by0 + 345), "Five crisp cotton notes.", fill=(22, 20, 18), font=fnt(FONT_SERIF, 64), anchor="mm")
        d.text((W // 2, by0 + 412), "Fifty real El Segundo businesses.", fill=(22, 20, 18), font=fnt_ital(42), anchor="mm")
        d.line([(360, by0 + 460), (W - 360, by0 + 460)], fill=(22, 20, 18), width=2)
        d.text((W // 2, by0 + 506), "PACK ODDS:  10 COMMON  ·  10 UNCOMMON  ·  10 RARE  ·  9 VAULT  ·  11 ICON", fill=(22, 20, 18), font=fnt(FONT_MONO, 19), anchor="mm")
        d.text((W // 2, by0 + 544), "1-IN-50 PACKS CONTAINS THE GOLDEN TICKET (FULL FRAMED 50-NOTE PROOF SHEET)", fill=(146, 64, 14), font=fnt(FONT_MONO, 17), anchor="mm")

        qr_im = make_qr_stamp("https://nouns-money-court-reserve.mhoydich.workers.dev/passport", 140, "#161412", "#f4efe4")
        page.paste(qr_im, (bx1 - 210, by1 - 180))
        d.text((bx0 + 60, by1 - 125), "SCAN TO OPEN YOUR 90245 COLLECTOR PASSPORT", fill=(22, 20, 18), font=fnt(FONT_MONO, 19), anchor="lm")
        d.text((bx0 + 60, by1 - 85), "NOT LEGAL TENDER. JUST TENDER. · PRINTED IN EL SEGUNDO · SIGNED MH", fill=(92, 85, 74), font=fnt(FONT_MONO, 16), anchor="lm")

    for dst in [os.path.join(DIST_DIR, "El_Segundo_50_BlindPack_Envelope_300DPI.pdf"),
                os.path.join(ARTIFACT_DIR, "El_Segundo_50_BlindPack_Envelope_300DPI.pdf")]:
        page.save(dst, "PDF", resolution=float(DPI))

    # 2. MERCHANT COUNTER TENT & HANDSHAKE ONE-SHEET (2-page 8.5 x 11" PDF)
    p1 = make_cotton_paper(W, H, "#f4efe4", seed=198402).convert("RGB")
    d1 = ImageDraw.Draw(p1)
    # 5x7" Counter Card centered on page (1000 x 1400 px at 200 DPI)
    cx0, cy0, cx1, cy1 = (W - 1080) // 2, (H - 1480) // 2, (W + 1080) // 2, (H + 1480) // 2
    d1.rectangle([cx0, cy0, cx1, cy1], outline=(22, 20, 18), width=4)
    d1.rectangle([cx0 + 22, cy0 + 22, cx1 - 22, cy1 - 22], outline=(140, 36, 52), width=2)
    d1.text((W // 2, cy0 + 110), "OFFICIAL EL SEGUNDO 50 COLLECTIBLE SITE", fill=(140, 36, 52), font=fnt(FONT_MONO, 22), anchor="mm")
    d1.line([(cx0 + 120, cy0 + 148), (cx1 - 120, cy0 + 148)], fill=(22, 20, 18), width=2)
    d1.text((W // 2, cy0 + 260), "This shop has", fill=(22, 20, 18), font=fnt(FONT_SERIF, 72), anchor="mm")
    d1.text((W // 2, cy0 + 340), "its own money.", fill=(22, 20, 18), font=fnt_ital(72), anchor="mm")
    d1.text((W // 2, cy0 + 460), "We are one of 50 real El Segundo businesses", fill=(70, 64, 56), font=fnt_reg(32), anchor="mm")
    d1.text((W // 2, cy0 + 506), "featured in The El Segundo 50 Actuals —", fill=(70, 64, 56), font=fnt_reg(32), anchor="mm")
    d1.text((W // 2, cy0 + 552), "a neighborhood cotton-paper collectible series.", fill=(70, 64, 56), font=fnt_reg(32), anchor="mm")

    qr_big = make_qr_stamp("https://nouns-money-court-reserve.mhoydich.workers.dev/elsegundo-50", 360, "#161412", "#f4efe4")
    p1.paste(qr_big, (W // 2 - 180, cy0 + 640))
    d1.rectangle([W // 2 - 188, cy0 + 632, W // 2 + 188, cy0 + 1008], outline=(22, 20, 18), width=3)
    d1.text((W // 2, cy0 + 1056), "SCAN TO VIEW ALL 50 SHOPS & OPEN YOUR PASSPORT", fill=(22, 20, 18), font=fnt(FONT_MONO, 20), anchor="mm")
    d1.text((W // 2, cy0 + 1110), "nouns-money-court-reserve.mhoydich.workers.dev/passport", fill=(29, 78, 137), font=fnt(FONT_MONO, 19), anchor="mm")
    d1.line([(cx0 + 140, cy1 - 210), (cx1 - 140, cy1 - 210)], fill=(180, 170, 155), width=2)
    d1.text((W // 2, cy1 - 145), "Not legal tender. Just tender.", fill=(22, 20, 18), font=fnt_ital(34), anchor="mm")
    d1.text((W // 2, cy1 - 85), "EL SEGUNDO, CALIFORNIA · 5.5 SQUARE MILES · SIGNED MH", fill=(100, 92, 80), font=fnt(FONT_MONO, 18), anchor="mm")

    # Page 2: Merchant Handshake One-Sheet
    p2 = make_cotton_paper(W, H, "#f4efe4", seed=198403).convert("RGB")
    d2 = ImageDraw.Draw(p2)
    d2.rectangle([90, 90, W - 90, H - 90], outline=(22, 20, 18), width=3)
    d2.text((150, 160), "A NOTE TO OUR MAIN STREET & EL SEGUNDO NEIGHBORS", fill=(140, 36, 52), font=fnt(FONT_MONO, 22))
    d2.text((150, 225), "We printed a collectible banknote", fill=(22, 20, 18), font=fnt(FONT_SERIF, 58))
    d2.text((150, 295), "for your shop. (No strings attached.)", fill=(22, 20, 18), font=fnt_ital(52))
    d2.line([(150, 380), (W - 150, 380)], fill=(22, 20, 18), width=2)

    bullets = [
        ("1. ZERO COST. ZERO APP. ZERO HARDWARE.",
         "We are neighbors in 90245 celebrating 50 real El Segundo independents — from Main St\nand Richmond St to Grand Ave and Smoky Hollow. Keep these crisp cotton notes for free."),
        ("2. PURE COLLECTIBLE FIRST — FUNCTION WHENEVER YOU WANT.",
         "Neighbors collect, trade, and frame all 50 notes. Every back has a scannable QR code\npointing straight to your shop's address, story, and the 50-stop walking passport."),
        ("3. OPTIONAL COUNTER MAGIC (ZERO 3% CARD FEES).",
         "If you ever want to accept your shop's note for a $5 pour-over, $10 pint, or VIP perk,\nor issue a $100 Art Stock Certificate with 4 tear-off coupons, just say the word."),
        ("4. LET'S MAKE ALL 5.5 SQUARE MILES FAMOUS.",
         "Put the 5x7 card on Page 1 by your register or tape Note #1 next to your espresso\nmachine. Reach out anytime — Mike Hoydich (MH) · El Segundo, CA."),
    ]
    yy = 450
    for head, body in bullets:
        d2.text((150, yy), head, fill=(140, 36, 52), font=fnt(FONT_MONO, 24))
        yy += 46
        for line in body.split("\n"):
            d2.text((150, yy), line, fill=(38, 34, 30), font=fnt_reg(28))
            yy += 42
        yy += 46

    d2.text((150, H - 180), "M. Hoydich (MH) · The Hoydich Press · El Segundo, CA 90245", fill=(22, 20, 18), font=fnt_ital(34))

    for dst in [os.path.join(DIST_DIR, "El_Segundo_50_Merchant_Counter_Kit_300DPI.pdf"),
                os.path.join(ARTIFACT_DIR, "El_Segundo_50_Merchant_Counter_Kit_300DPI.pdf")]:
        p1.save(dst, "PDF", resolution=float(DPI), save_all=True, append_images=[p2])
    print("Saved BlindPack Envelope PDF + Merchant Counter Kit PDF -> dist/ and Artifacts!")

def main():
    manifest = []
    tezos_dir = os.path.join(SITE_DIR, "api", "tezos-metadata")
    os.makedirs(tezos_dir, exist_ok=True)

    for offset, spec in enumerate(BICENTENNIAL_26):
        plate_num = 175 + offset
        token_id = 174 + offset
        (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story) = spec
        serial = f"NM-{plate_num:03d}-2027"
        _, _, acc_hex, _ = PALETTES[pal_key]

        f_im = draw_note_front(spec, plate_num)
        b_im = draw_note_back(spec, plate_num)
        build_duplex_og(slug, f_im, b_im, name, addr, denom, tier, serial, acc_hex)

        manifest.append({
            "id": slug,
            "num": plate_num,
            "title": f"{name.title()} · #{plate_num}/200",
            "business": name,
            "address": addr,
            "district": dist,
            "biz_type": cat_tag,
            "tier": tier,
            "category": "bicentennial_200",
            "denom": denom,
            "serial": serial,
            "trait": f"head-#{h_i} · glasses-#{g_i} · bicentennial-{tier} · MH",
            "story": story,
            "tagline": tagline,
            "file": f"/assets/{slug}.webp",
            "image": f"/assets/{slug}.webp",
            "back_image": f"/assets/{slug}-back.webp",
            "og_image": f"/assets/og/{slug}.jpg",
            "orientation": "landscape",
            "reverse": "back-first-light",
            "token_id": token_id,
        })

        meta = {
            "name": f"Nouns Money Bicentennial #{plate_num:03d}/200 · {name.title()}",
            "description": f"{story} ({addr} — Tier: {tier})",
            "symbol": "NMONEY",
            "decimals": 0,
            "artifactUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{slug}.webp",
            "displayUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/og/{slug}.jpg",
            "thumbnailUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{slug}.webp",
            "attributes": [
                {"name": "Series", "value": "Bicentennial 200 · South Bay & El Segundo"},
                {"name": "Plate", "value": f"#{plate_num} / 200"},
                {"name": "Location", "value": addr},
                {"name": "Rarity Tier", "value": tier},
                {"name": "Issuer", "value": "MH · The Hoydich Press"},
            ],
        }
        with open(os.path.join(tezos_dir, f"{token_id}.json"), "w") as f:
            json.dump(meta, f, indent=2)
        if plate_num in (175, 185, 195, 200):
            print(f"  [BICENTENNIAL #{plate_num}/200] {slug} ({tier}) -> front + custom QR back minted")

    out_m = os.path.join(SITE_DIR, "scripts", "bicentennial_26_manifest.json")
    with open(out_m, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"Wrote 26 Bicentennial notes -> {out_m}")
    build_blindpack_and_counter_pdfs()
    print("DONE! 200/200 Bicentennial Edition + Blind-Pack Envelope PDF + Merchant Counter Kit PDF complete!")

if __name__ == "__main__":
    main()
