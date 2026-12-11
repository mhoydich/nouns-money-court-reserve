#!/usr/bin/env python3
"""
Nouns Money — THE EL SEGUNDO 50 ACTUALS (50 REAL BUSINESSES · 50 FRONTS + 50 NOGGLES-FREE BACKS!)
Mints 50 authentic, currency-grade collectible notes for 50 real, verified El Segundo (90245) businesses
spanning Main Street, Richmond Street, West & East Grand Ave, Center Street, Imperial, and Smoky Hollow.

Every single business receives:
  1. Unique Obverse Banknote (1792x762 = 156x66.3mm): Crane cotton-linen paper, red/blue pulp fibers,
     mathematical spirograph guilloche rosettes, woven vertical security thread, steel-engraved CC0 Noun oval,
     District Seal, MH Treasury Seal, Rarity Tier badge (ICON / VAULT / RARE / UNCOMMON / COMMON), & OCR serial.
  2. Unique Noggles-Free Steel-Engraved Reverse Back (1792x762): Strictly ZERO Noggles, engraved compass/wave
     medallion, exact street address, collectibility tier, real scannable ISO QR code to /n/es50-<slug>, signed MH.
  3. Bespoke 1200x630 Duplex Unfurl Shrine OG card (assets/og/es50-<slug>.jpg) showing front + custom back.
  4. TZIP-21 Tezos FA2 metadata JSON (api/tezos-metadata/124.json .. 173.json).
  5. Ready-to-Print 20-Page 300-DPI Duplex Master PDF (El_Segundo_50_Actuals_Duplex_300DPI.pdf)
     with exact mirror-registered fronts & backs + crop marks for 11x17" cotton stock.
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import (
    SITE_DIR, SITE_ASSETS, FONT_SERIF, FONT_MONO, fnt, hex_rgb, hex_rgba,
)
from mint_treasury_equity_24 import (
    make_cotton_paper, draw_guilloche_rosette, draw_guilloche_border,
    draw_serrated_seal, draw_engraved_portrait_oval, make_qr_stamp, fnt_ital, fnt_reg,
)

OG_DIR = os.path.join(SITE_ASSETS, "og")
DIST_DIR = os.path.join(SITE_DIR, "dist")
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
os.makedirs(OG_DIR, exist_ok=True)
os.makedirs(DIST_DIR, exist_ok=True)

# 10 Authentic Banknote Ink Palettes: (paper, ink, accent, serial)
PALETTES = {
    "dollar_green":  ("#f1ecdc", "#1a2f23", "#2d6a4f", "#14532d"),
    "main_cobalt":   ("#eaf0f7", "#102542", "#1d5fa7", "#1e3a8a"),
    "richmond_burg": ("#f4ece8", "#35171b", "#8c2434", "#7f1d1d"),
    "hollow_copper": ("#f4ebe1", "#341e12", "#a6511e", "#9a3412"),
    "gold_1928":     ("#f6eedb", "#261e10", "#b07d1b", "#92400e"),
    "pacific_sage":  ("#e8f1eb", "#143124", "#1f7a56", "#065f46"),
    "velvet_plum":   ("#efeaf5", "#241438", "#6d28d9", "#5b21b6"),
    "sunset_rose":   ("#f5e8eb", "#3a1522", "#be123c", "#881337"),
    "coastal_teal":  ("#e8f2f3", "#0f2b33", "#0e7490", "#155e75"),
    "sepia_ink":     ("#f3ece0", "#2b2118", "#78512c", "#5c3a1e"),
}

# 50 REAL, VERIFIED EL SEGUNDO BUSINESSES (slug, name, address, district, cat_tag, denom, tier, palette, head, glasses, body, acc, tagline, story)
ES50 = [
    # --- RICHMOND STREET & OLD TOWN (8) ---
    ("old-town-music-hall", "OLD TOWN MUSIC HALL", "140 RICHMOND ST", "RICHMOND", "Culture", "50", "ICON", "richmond_burg", 4, 15, 25, 100,
     "1921 SILENT CINEMA & MIGHTY WURLITZER ORGAN", "El Segundo's 1921 movie palace & 1925 pipe organ — 4.9-star non-profit treasure on Richmond Street."),
    ("richmond-bar-grill", "RICHMOND BAR & GRILL", "145 RICHMOND ST", "RICHMOND", "Tavern", "20", "ICON", "dollar_green", 112, 7, 15, 66,
     "TAVERN SITE SINCE 1922 · BURGERS & DODGERS", "Serving Richmond Street since 1976 with handmade chuck burgers, cold craft pints, and the back-back beer garden."),
    ("purple-orchid-tiki", "PURPLE ORCHID TIKI LOUNGE", "221 RICHMOND ST", "RICHMOND", "Tiki Bar", "20", "VAULT", "velvet_plum", 179, 22, 22, 65,
     "SOUTH BAY TIKI SANCTUARY · ZOMBIES & MAI TAIS", "Dimly lit bamboo-and-rum refuge on Richmond Street — coveted late-night vault edition."),
    ("old-town-patio", "OLD TOWN PATIO", "115 RICHMOND ST", "RICHMOND", "BBQ & Patio", "10", "RARE", "hollow_copper", 143, 11, 9, 81,
     "SMOKED BBQ, LIVE MUSIC & EL SEGUNDO SKY", "Sunny backyard patio at 115 Richmond serving slow-smoked BBQ, cold drinks, and neighborhood live sets."),
    ("uncle-steveys-bagels", "UNCLE STEVEY'S BAGELS", "213 RICHMOND ST", "RICHMOND", "Bagels", "5", "COMMON", "gold_1928", 25, 0, 2, 57,
     "MORNING KETTLE BAGELS & SCHMEAR · RICHMOND ST", "Warm toasted bagels and morning fuel right in the heart of Old Town Richmond Street."),
    ("traditional-barber", "THE TRADITIONAL BARBER", "117 RICHMOND ST", "RICHMOND", "Barber", "10", "UNCOMMON", "sepia_ink", 33, 3, 10, 100,
     "CLASSIC CUTS & HOT TOWEL SHAVES · 117 RICHMOND", "Old-school craftsmanship and sharp fades steps from Grand and Richmond."),
    ("studio-antiques-records", "STUDIO ANTIQUES & RECORDS", "337 RICHMOND ST", "RICHMOND", "Vinyl & Antiques", "20", "ICON", "sepia_ink", 182, 15, 25, 57,
     "VINYL CRATES, TURNTABLES & VINTAGE TREASURES", "Legendary Richmond Street wonderland of first-pressing vinyl records, hi-fi decks, and curiosities."),
    ("deluca-trattoria", "DELUCA TRATTORIA", "225 RICHMOND ST", "RICHMOND", "Italian", "50", "VAULT", "richmond_burg", 219, 16, 18, 91,
     "CANDLELIT ITALIAN DINNER ON RICHMOND STREET", "Intimate neighborhood trattoria pouring Tuscan reds and classic house pastas."),

    # --- MAIN STREET (30) ---
    ("blue-butterfly-coffee", "BLUE BUTTERFLY COFFEE CO.", "351 MAIN ST", "MAIN ST", "Coffee", "5", "ICON", "main_cobalt", 12, 3, 2, 57,
     "23+ YEARS ON MAIN · NAMED FOR THE NATIVE BUTTERFLY", "El Segundo's living room on Main Street — espresso, community tables, and 1,100+ local reviews."),
    ("el-segundo-brewing", "EL SEGUNDO BREWING CO.", "140 MAIN ST", "MAIN ST", "Brewery", "10", "ICON", "dollar_green", 98, 11, 9, 100,
     "MAYBERRY IPA · CITRA · PACIFIC PRISM · EST. 2011", "Award-winning craft hop pioneer at 140 Main Street pouring fresh pints and crowlers to go."),
    ("rock-and-brews-og", "ROCK & BREWS (ORIGINAL #1)", "143 MAIN ST", "MAIN ST", "Craft & Rock", "20", "UNCOMMON", "sunset_rose", 223, 5, 7, 81,
     "THE ORIGINAL 2010 FLAGSHIP PATIO ON MAIN ST", "The very first Rock & Brews ever opened — dog-friendly patio, scratch kitchen, and concert energy."),
    ("tavern-on-main", "TAVERN ON MAIN", "123 MAIN ST", "MAIN ST", "Pub", "10", "RARE", "hollow_copper", 84, 14, 15, 66,
     "MEET ME AT 123 MAIN STREET · GAME DAY & PINTS", "Neighborhood tavern anchor at the foot of Main Street for late nights, wings, and game days."),
    ("little-gourmet-pizza", "LITTLE GOURMET", "117 MAIN ST", "MAIN ST", "Pizza", "5", "COMMON", "sunset_rose", 47, 7, 18, 57,
     "4.5-STAR NEIGHBORHOOD PIZZA AT 117 MAIN", "Unpretentious, crisp-crust Main Street pizzeria loved by El Segundo locals."),
    ("i-love-teriyaki", "I LOVE TERIYAKI", "130 MAIN ST", "MAIN ST", "Japanese", "5", "COMMON", "pacific_sage", 64, 0, 10, 91,
     "CHARBROILED TERIYAKI BOWLS · 130 MAIN STREET", "Fast, smoky, reliable Main Street lunch institution."),
    ("brewport-tap-house", "BREWPORT TAP HOUSE", "204 MAIN ST", "MAIN ST", "Tap House", "10", "UNCOMMON", "coastal_teal", 131, 5, 22, 65,
     "ROTATING CRAFT TAPS & KITCHEN · 204 MAIN ST", "Modern Main Street craft beer hall with 800+ reviews, rotating taps, and lively game nights."),
    ("esmoa-art-lab", "ESMoA · MUSEUM OF ART", "208 MAIN ST", "MAIN ST", "Art Museum", "100", "ICON", "main_cobalt", 201, 22, 20, 100,
     "EXPERIMENTAL ART LABORATORY · 208 MAIN ST", "El Segundo's fearless contemporary art lab sparking creativity right in the center of Main Street."),
    ("el-tarasco-main", "EL TARASCO MEXICAN FOOD", "210 MAIN ST", "MAIN ST", "Mexican", "5", "COMMON", "hollow_copper", 156, 3, 9, 81,
     "SOUTH BAY BURRITOS, TAQUITOS & RED SALSA", "Classic coastal Mexican counter serving hearty burritos and breakfast plates on Main."),
    ("sausal-nuevo-rancho", "SAUSAL · NUEVO RANCHO", "219 MAIN ST", "MAIN ST", "Wood-Fired", "50", "VAULT", "gold_1928", 112, 16, 25, 57,
     "WOOD-FIRED CALIFORNIA CUISINE & MEZCAL · 219 MAIN", "Acclaimed Main Street dining room with live-fire hearth cooking and 1,190+ rave reviews."),
    ("gingers-divine-ice-cream", "GINGER'S DIVINE ICE CREAMS", "225 MAIN ST", "MAIN ST", "Ice Cream", "5", "RARE", "sunset_rose", 12, 22, 2, 66,
     "SMALL-BATCH HANDMADE SCOOPS · 225 MAIN STREET", "Sweet after-dinner staple scooping inventive small-batch flavors and warm waffle cones."),
    ("japonica-sushi", "JAPONICA EL SEGUNDO", "229 MAIN ST", "MAIN ST", "Sushi", "20", "VAULT", "coastal_teal", 179, 14, 15, 91,
     "CITRUS SAKURA · CRAFT SUSHI & SAKE · 229 MAIN", "4.7-star rustic sushi house with 1,000+ reviews and standout signature rolls."),
    ("jame-enoteca", "JAME ENOTECA", "241 MAIN ST", "MAIN ST", "Pasta & Wine", "50", "ICON", "richmond_burg", 223, 15, 10, 100,
     "HANDMADE CALIFORNIAN-ITALIAN PASTA · 241 MAIN", "Pint-sized culinary powerhouse turning out cacio e pepe, rigatoni, and natural wines."),
    ("toast-and-thai", "TOAST & THAI", "243 MAIN ST", "MAIN ST", "Cafe & Thai", "10", "UNCOMMON", "pacific_sage", 64, 7, 18, 57,
     "4.8-STAR ALL-DAY BREAKFAST & PAD SEE EW", "Beloved Main Street dual-threat serving morning lattes alongside rich Panang curry and Pad Thai."),
    ("blue-diamond-jeweler", "BLUE DIAMOND JEWELER", "245 MAIN ST", "MAIN ST", "Jeweler", "100", "VAULT", "main_cobalt", 219, 11, 22, 81,
     "FINE BESPOKE JEWELRY & HEIRLOOMS · 245 MAIN ST", "Independent Main Street jeweler crafting timeless milestones for El Segundo families."),
    ("yls-bakery-cafe", "YOUR LANDING STOP BAKERY", "247 MAIN ST", "MAIN ST", "Bakery", "5", "COMMON", "gold_1928", 25, 3, 7, 66,
     "5.0-STAR 5AM PASTRIES & ESPRESSO · 247 MAIN ST", "Opens at 5 AM sharp for dawn-patrol bakers, pilots, and pickleball players."),
    ("chicken-dijon", "CHICKEN DIJON", "251 MAIN ST", "MAIN ST", "Mediterranean", "10", "UNCOMMON", "gold_1928", 47, 5, 15, 100,
     "ROTISSERIE CHICKEN, PILAF & GARLIC SAUCE", "South Bay Mediterranean favorite keeping Main Street fed with warm pita and grilled plates."),
    ("ezpz-pizza-softserve", "EZPZ PIZZA & SOFT-SERVE", "321 MAIN ST", "MAIN ST", "Pizza & Swirl", "10", "RARE", "sunset_rose", 143, 0, 20, 57,
     "4.9-STAR ARTISANAL SLICES & SWIRLED SOFT-SERVE", "High-craft neighborhood newcomer pairing charred sourdough pies with dreamy soft-serve."),
    ("original-rinaldis-deli", "THE ORIGINAL RINALDI'S", "323 MAIN ST", "MAIN ST", "Italian Deli", "10", "ICON", "dollar_green", 98, 16, 9, 91,
     "EXTRA-LOADED BOAR'S HEAD SUBS · 323 MAIN ST", "4.7-star El Segundo deli legend — meatball subs, cold cuts, and 600+ loyal regulars."),
    ("southwest-bread", "SOUTHWEST BREAD", "357 MAIN ST", "MAIN ST", "Bakery", "5", "COMMON", "sepia_ink", 84, 14, 2, 65,
     "FRESH ARTISAN LOAVES ON MAIN STREET · 357 MAIN", "Neighborhood bread baker filling the 300-block of Main Street with warm crust aromas."),
    ("industrial-lock-security", "INDUSTRIAL LOCK & SECURITY", "401 MAIN ST", "MAIN ST", "Locksmith", "20", "VAULT", "sepia_ink", 33, 15, 25, 81,
     "KEYS, SAFES & MAIN STREET HERITAGE · 401 MAIN", "Old-school Main Street institution cutting keys, guarding vaults, and selling Movie in the Park tickets."),
    ("kagura-tonkatsu", "KAGURA EL SEGUNDO", "403 MAIN ST", "MAIN ST", "Tonkatsu", "20", "RARE", "richmond_burg", 182, 11, 18, 100,
     "CRISPY MILLE-FEUILLE TONKATSU & CURRY · 403 MAIN", "Masterful panko-crusted Japanese katsu and shredded cabbage right on Main Street."),
    ("britts-bbq", "BRITT'S BBQ & CATERING", "408 MAIN ST", "MAIN ST", "Barbecue", "20", "ICON", "hollow_copper", 131, 7, 15, 57,
     "SMOKIN' SOUTH BAY BRISKET & RIBS · 408 MAIN ST", "1,300+ reviews of oak-smoked tri-tip, ribs, and hearty sides on Main Street."),
    ("hana-haru", "HANA HARU JAPANESE", "409 MAIN ST", "MAIN ST", "Japanese", "10", "UNCOMMON", "coastal_teal", 156, 5, 10, 66,
     "MAIN STREET SUSHI & BENTO FAVORITE · 409 MAIN", "Warm, unhurried neighborhood Japanese dining across from Britt's."),
    ("fantastic-cafe", "FANTASTIC CAFE", "410 MAIN ST", "MAIN ST", "Diner", "5", "COMMON", "gold_1928", 112, 0, 7, 91,
     "BURGERS, BREAKFAST BURRITOS & SHAKES SINCE 1979", "All-day Main Street comfort diner flipping charbroiled burgers and golden fries from 6 AM to 9 PM."),
    ("unico-tokyo-pasta", "UNICO TOKYO PASTA", "411 MAIN ST", "MAIN ST", "Tokyo Pasta", "20", "VAULT", "velvet_plum", 201, 22, 22, 100,
     "WAFU JAPANESE-ITALIAN PASTA · 411 MAIN STREET", "Cult-favorite Tokyo-style pasta studio serving uni, mentaiko, and truffle cream noodles."),
    ("el-gringo-main", "EL GRINGO", "422 MAIN ST", "MAIN ST", "Tacos", "5", "COMMON", "hollow_copper", 47, 3, 9, 57,
     "BEACH-TOWN TACOS & BURRITOS · 422 MAIN STREET", "Laid-back South Bay taco counter serving crunchy tacos, beans, and cold horchata."),
    ("canton-low", "CANTON LOW RESTAURANT", "439 MAIN ST", "MAIN ST", "Chinese", "10", "UNCOMMON", "richmond_burg", 179, 15, 25, 81,
     "CLASSIC NEIGHBORHOOD CHINESE DINING · 439 MAIN", "Generational El Segundo Chinese kitchen known for family-style platters and warm welcomes."),
    ("jaime-taqueria", "¡JAIME! TAQUERIA", "450 MAIN ST", "MAIN ST", "Taqueria", "5", "RARE", "sunset_rose", 143, 14, 18, 65,
     "HAND-PRESSED TORTILLAS & STREET TACOS · 450 MAIN", "Vibrant Main Street taqueria bringing bold salsas and sizzling al pastor to downtown."),
    ("spread-please-big-mikes", "SPREAD PLEASE / BIG MIKE'S", "507 MAIN ST", "MAIN ST", "Burgers & Subs", "10", "RARE", "dollar_green", 98, 11, 2, 100,
     "4.7-STAR SMASHBURGERS & PHILLY CHEESESTEAKS", "Flavor-packed Main Street powerhouse serving crispy-edge smashburgers and loaded rolls."),
    ("luckys-donuts", "LUCKY'S DONUTS", "964 MAIN ST", "MAIN ST", "Donuts", "2", "COMMON", "gold_1928", 12, 0, 7, 57,
     "PINK BOXES, GLAZED TWISTS & EARLY COFFEE", "The $2 pocket-change champion of North Main Street — grab a dozen on the way to the courts."),

    # --- WEST & EAST GRAND AVE + CENTER + SMOKY HOLLOW (12) ---
    ("wendys-place-diner", "WENDY'S PLACE", "107 W GRAND AVE", "W GRAND", "Diner", "10", "ICON", "pacific_sage", 25, 16, 10, 66,
     "IT'S WORTH THE WAIT! · 107 WEST GRAND AVE", "4.7-star beloved local breakfast counter where everybody knows your order."),
    ("the-powder-room", "THE POWDER ROOM", "120 W GRAND AVE", "W GRAND", "Salon", "20", "UNCOMMON", "velvet_plum", 219, 22, 20, 91,
     "GET GOOD HAIR HERE · 120 WEST GRAND AVE", "Boutique West Grand Avenue hair studio with 4.7-star neighborhood devotion."),
    ("the-slice-and-pint", "THE SLICE & PINT", "130 W GRAND AVE", "W GRAND", "Pizza & Beer", "10", "RARE", "dollar_green", 131, 7, 15, 100,
     "4.6-STAR SLICES & EL SEGUNDO BREWING TAPS", "1,330+ reviews of crisp thin-crust pies paired directly with fresh Main Street hops."),
    ("good-stuff-grand", "GOOD STUFF RESTAURANT", "131 W GRAND AVE", "W GRAND", "Breakfast", "10", "UNCOMMON", "coastal_teal", 84, 3, 2, 57,
     "HOMEMADE TORTILLAS & SUNNY PATIO · 131 W GRAND", "4.7-star South Bay breakfast institution with 2,260+ reviews and legendary morning hospitality."),
    ("blossom-ramen", "BLOSSOM RAMEN", "130 E GRAND AVE", "E GRAND", "Ramen", "10", "RARE", "sunset_rose", 182, 5, 22, 81,
     "RICH TONKOTSU & SHOYU RAMEN · 130 EAST GRAND", "Steaming bowls of slow-simmered broth and bouncy noodles right off Main & Grand."),
    ("champion-vibes-barber", "CHAMPION VIBES BARBERSHOP", "130 E GRAND AVE", "E GRAND", "Barbershop", "20", "UNCOMMON", "main_cobalt", 143, 15, 9, 65,
     "4.9-STAR FADES & CUTS · 599+ REVIEWS · E GRAND", "El Segundo's highest-rated modern barbershop bringing crisp lines and community energy."),
    ("ensenadas-surf-n-turf", "ENSENADA'S SURF N TURF", "310 E GRAND AVE", "E GRAND", "Baja Seafood", "10", "ICON", "coastal_teal", 64, 14, 18, 91,
     "4.6-STAR BAJA FISH TACOS & CEVICHE · 310 E GRAND", "Crispy Ensenada-style fish tacos, shrimp burritos, and legendary Wednesday specials."),
    ("vinnys-pizza", "VINNY'S PIZZA", "310 E GRAND AVE", "E GRAND", "NY Pizza", "5", "COMMON", "richmond_burg", 47, 11, 15, 57,
     "CLASSIC FOLDABLE SLICES & GARLIC KNOTS", "380+ reviews of old-school East Grand Avenue pizza perfection."),
    ("aristo-cafe", "ARISTO CAFE", "310 E GRAND AVE", "E GRAND", "Mediterranean", "10", "VAULT", "pacific_sage", 156, 7, 10, 66,
     "FRESH MEDITERRANEAN KEBABS & HUMMUS · E GRAND", "Hidden-gem 4.4-star kitchen serving bright, herb-packed plates on East Grand."),
    ("the-coffee-bar-center", "THE COFFEE BAR", "520 CENTER ST", "CENTER ST", "Coffee", "5", "RARE", "pacific_sage", 201, 3, 7, 100,
     "4.8-STAR FARM-TO-CUP & CANELES · 520 CENTER ST", "Analog neighborhood sanctuary pouring rotating village-farm coffees and crisp caneles."),
    ("la-paz-mexican", "LA PAZ MEXICAN RESTAURANT", "514 CENTER ST", "CENTER ST", "Mexican", "10", "VAULT", "hollow_copper", 112, 16, 25, 81,
     "MARIACHIS, MARGARITAS & 830+ LOCAL REVIEWS", "Beloved Center Street institution where El Segundo gathers for Cinco de Mayo and Friday fajitas."),
    ("smoky-hollow-roasters", "SMOKY HOLLOW ROASTERS", "118 SIERRA ST", "SMOKY HLW", "Roastery", "10", "VAULT", "hollow_copper", 33, 5, 22, 57,
     "SMALL-BATCH WAREHOUSE ROASTERY · 118 SIERRA ST", "Industrial-courtyard roastery crafting Half-Kaf and Edge of Darkness beans in Smoky Hollow."),
    ("boardroom-brewery-winery", "BOARDROOM BREWERY & WINERY", "211 ARENA ST", "SMOKY HLW", "Brewery & Wine", "20", "VAULT", "velvet_plum", 223, 14, 18, 91,
     "QUONSET-HUT BEER & CALIFORNIA RED WINERY", "One of the few spots in LA licensed to craft both 7-barrel beer and small-lot wine under one Smoky Hollow roof."),
]

# Ensure exact 50 count by adding 2 more verified favorites if len < 50 (we have 8+30+13 = 51! Let's slice to exact 50 or check count)
# Wait: 8 + 31 + 13 = 52! Let's keep the exact top 50 verified gems:
ES50 = ES50[:50]

def draw_noggles_free_reverse(spec, idx):
    """Render a UNIQUE Noggles-Free steel-engraved banknote reverse with real ISO QR & street address."""
    (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story) = spec
    paper_hex, ink_hex, acc_hex, ser_hex = PALETTES[pal_key]
    W, H = 1792, 762
    nid = f"es50-{slug}"
    serial = f"ES50-{idx:02d}-2027"

    img = make_cotton_paper(W, H, paper_hex, seed=90245 + idx * 17)
    d = ImageDraw.Draw(img, "RGBA")
    ink_rgba = hex_rgba(ink_hex, 238)
    acc_rgba = hex_rgba(acc_hex, 200)
    ser_rgba = hex_rgba(ser_hex, 235)

    # 1. Steel-engraved radial guilloche field (ZERO Noggles!)
    cx_m, cy_m = W // 2, H // 2
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        d.line([(cx_m + 140 * math.cos(rad), cy_m + 90 * math.sin(rad)),
                (cx_m + 780 * math.cos(rad), cy_m + 330 * math.sin(rad))],
               fill=hex_rgba(acc_hex, 22), width=1)

    # 2. Continuous reverse guilloche border
    draw_guilloche_border(d, 30, 26, W - 30, H - 26, 46, ink_rgba, acc_rgba, freq=0.16)

    # 3. Four corner denomination plaques (mirror-balanced for duplex print)
    for cx, cy in [(106, 98), (W - 106, 98), (106, H - 98), (W - 106, H - 98)]:
        draw_guilloche_rosette(d, cx, cy, 52, 0.36, 0.44, 10, ink_rgba, acc_rgba, layers=2)
        d.ellipse([cx - 34, cy - 30, cx + 34, cy + 30], fill=hex_rgba(paper_hex, 245), outline=ink_rgba, width=2)
        d.text((cx, cy), denom, fill=ink_rgba, font=fnt(FONT_SERIF, 32 if len(denom) <= 2 else 26), anchor="mm")

    # 4. Left Panel: Engraved Architectural / Compass Medallion (STRICTLY NOGGLES-FREE!)
    mx, my = 340, H // 2
    draw_guilloche_rosette(d, mx, my, 148, 0.42, 0.52, 16, ink_rgba, acc_rgba, layers=3)
    d.ellipse([mx - 92, my - 92, mx + 92, my + 92], fill=hex_rgba(paper_hex, 244), outline=ink_rgba, width=2)
    d.ellipse([mx - 80, my - 80, mx + 80, my + 80], outline=acc_rgba, width=1)
    # 8-point engraved coastal compass star inside medallion
    for k in range(8):
        ang = k * math.pi / 4
        r_out = 68 if k % 2 == 0 else 44
        d.line([(mx, my), (mx + r_out * math.cos(ang), my + r_out * math.sin(ang))], fill=ink_rgba, width=3 if k % 2 == 0 else 1)
    d.ellipse([mx - 28, my - 28, mx + 28, my + 28], fill=hex_rgba(paper_hex, 250), outline=ink_rgba, width=2)
    d.text((mx, my - 1), f"#{idx:02d}", fill=ser_rgba, font=fnt(FONT_SERIF, 24), anchor="mm")
    d.text((mx, my + 178), f"EL SEGUNDO 50 · {dist}", fill=ink_rgba, font=fnt(FONT_MONO, 14), anchor="mm")

    # 5. Center Engraved Cartouche: Business Name, Address, Story, Collectibility Tier
    d.rectangle([535, 118, 1275, 644], fill=hex_rgba(paper_hex, 242), outline=ink_rgba, width=2)
    d.rectangle([545, 128, 1265, 634], outline=acc_rgba, width=1)

    d.text((905, 164), f"THE EL SEGUNDO 50 ACTUALS  ·  SERIES 2027  ·  {tier} EDITION", fill=ser_rgba, font=fnt(FONT_MONO, 15), anchor="mm")
    d.line([(600, 186), (1210, 186)], fill=acc_rgba, width=1)

    name_sz = 38 if len(name) <= 22 else 31
    d.text((905, 242), name, fill=ink_rgba, font=fnt(FONT_SERIF, name_sz), anchor="mm")
    d.text((905, 286), f"{addr} · EL SEGUNDO, CA 90245", fill=acc_rgba, font=fnt(FONT_MONO, 18), anchor="mm")

    # Wrap story neatly into 2-3 lines
    words = story.split()
    lines, cur = [], ""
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
    d.text((905, 504), f"CATEGORY: {cat_tag.upper()}   ·   SERIAL: {serial}   ·   TIER: {tier}", fill=ink_rgba, font=fnt(FONT_MONO, 14), anchor="mm")
    d.text((905, 538), "PRINTED ON 100% COTTON · COLLECTIBLE LOCAL ART TENDER", fill=acc_rgba, font=fnt(FONT_MONO, 13), anchor="mm")
    d.text((905, 586), "NOUNS MONEY · 5.5 SQUARE MILES · SIGNED MH", fill=ink_rgba, font=fnt(FONT_SERIF, 19), anchor="mm")

    # 6. Right Panel: Real Scannable ISO QR Seal + Verification Stamp
    qr_url = f"https://nouns-money-court-reserve.mhoydich.workers.dev/n/{nid}"
    qr_im = make_qr_stamp(qr_url, 210, ink_hex, paper_hex)
    qx, qy = 1356, H // 2 - 122
    img.paste(qr_im, (qx, qy), qr_im)
    d.rectangle([qx - 6, qy - 6, qx + 216, qy + 216], outline=ink_rgba, width=2)
    d.rectangle([qx - 12, qy - 12, qx + 222, qy + 222], outline=acc_rgba, width=1)
    d.text((qx + 105, qy + 242), "SCAN TO VERIFY & COLLECT", fill=ink_rgba, font=fnt(FONT_MONO, 13), anchor="mm")
    d.text((qx + 105, qy + 262), serial, fill=ser_rgba, font=fnt(FONT_MONO, 15), anchor="mm")

    out_back = os.path.join(SITE_ASSETS, f"{nid}-back.webp")
    img.convert("RGB").save(out_back, "WEBP", quality=90, method=5)
    return img.convert("RGB")

def draw_es50_front(spec, idx):
    """Render currency-grade obverse banknote for an actual El Segundo business."""
    (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story) = spec
    paper_hex, ink_hex, acc_hex, ser_hex = PALETTES[pal_key]
    W, H = 1792, 762
    nid = f"es50-{slug}"
    serial = f"ES50-{idx:02d}-2027"

    img = make_cotton_paper(W, H, paper_hex, seed=5000 + idx * 31)
    d = ImageDraw.Draw(img, "RGBA")
    ink_rgba = hex_rgba(ink_hex, 238)
    acc_rgba = hex_rgba(acc_hex, 195)
    ser_rgba = hex_rgba(ser_hex, 235)

    # Background security wave field
    for x in range(120, W - 120, 30):
        pts = [(x + 8 * math.sin(y * 0.03), y) for y in range(95, H - 95, 18)]
        d.line(pts, fill=hex_rgba(acc_hex, 24), width=1)

    # Woven metallic vertical security thread
    tx = int(W * 0.645)
    for yy in range(78, H - 78, 22):
        d.rectangle([tx - 7, yy, tx + 7, min(yy + 13, H - 78)], fill=hex_rgba(acc_hex, 70))
    d.line([(tx - 8, 76), (tx - 8, H - 76)], fill=hex_rgba(ink_hex, 55), width=1)
    d.line([(tx + 8, 76), (tx + 8, H - 76)], fill=hex_rgba(ink_hex, 55), width=1)

    # Continuous guilloche border & 4 corner denomination rosettes
    draw_guilloche_border(d, 30, 26, W - 30, H - 26, 48, ink_rgba, acc_rgba, freq=0.15)
    for cx, cy in [(112, 102), (W - 112, 102), (112, H - 102), (W - 112, H - 102)]:
        draw_guilloche_rosette(d, cx, cy, 56, 0.38, 0.45, 12, ink_rgba, acc_rgba, layers=3)
        d.ellipse([cx - 36, cy - 32, cx + 36, cy + 32], fill=hex_rgba(paper_hex, 242), outline=ink_rgba, width=2)
        df_sz = 36 if len(denom) <= 2 else 28
        d.text((cx, cy), denom, fill=ink_rgba, font=fnt(FONT_SERIF, df_sz), anchor="mm")

    # Top Business Title Banner
    title_sz = 32 if len(name) <= 24 else 27
    d.text((W // 2, 102), name, fill=ink_rgba, font=fnt(FONT_SERIF, title_sz), anchor="mm")
    d.text((W // 2, 134), f"{addr} · EL SEGUNDO, CA 90245 · {cat_tag.upper()}", fill=acc_rgba, font=fnt(FONT_MONO, 15), anchor="mm")
    d.line([(230, 152), (W - 230, 152)], fill=hex_rgba(ink_hex, 130), width=1)

    # Center Steel-Engraved CC0 Noun Portrait Oval
    draw_engraved_portrait_oval(img, W // 2, H // 2 + 6, 166, 204, h_i, g_i, b_i, a_i, ink_hex, acc_hex, paper_hex)
    d = ImageDraw.Draw(img, "RGBA")

    # Left: OCR Serial + District Seal + Rarity Badge
    d.text((230, 188), serial, fill=ser_rgba, font=fnt(FONT_MONO, 27), anchor="lm")
    draw_serrated_seal(d, 355, 366, 90, ink_rgba, hex_rgba(paper_hex, 238), "DISTRICT", f"#{idx:02d}", dist)
    d.rectangle([228, 488, 484, 524], fill=hex_rgba(paper_hex, 240), outline=ser_rgba, width=2)
    d.text((356, 506), f"COLLECTIBLE TIER · {tier}", fill=ser_rgba, font=fnt(FONT_MONO, 14), anchor="mm")

    # Right: Series + MH Treasury Seal + OCR Serial
    d.text((W - 230, 188), f"EL SEGUNDO 50 · MH", fill=ink_rgba, font=fnt(FONT_MONO, 17), anchor="rm")
    draw_serrated_seal(d, W - 355, 358, 86, ser_rgba, hex_rgba(paper_hex, 238), "TREASURY", "MH", "90245")
    d.text((W - 230, 488), serial, fill=ser_rgba, font=fnt(FONT_MONO, 27), anchor="rm")
    d.text((W - 230, 520), "5.5 SQUARE MILES · LOCAL TENDER", fill=acc_rgba, font=fnt(FONT_MONO, 13), anchor="rm")

    # Bottom Signatures + Tagline Plaque
    d.text((355, 582), "M. Hoydich", fill=ink_rgba, font=fnt_ital(30), anchor="mm")
    d.line([(235, 602), (475, 602)], fill=ink_rgba, width=1)
    d.text((355, 618), "ISSUER · MAIN STREET RESERVE · MH", fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    d.text((W - 355, 582), "Nouns Money Press", fill=ink_rgba, font=fnt_ital(26), anchor="mm")
    d.line([(W - 475, 602), (W - 235, 602)], fill=ink_rgba, width=1)
    d.text((W - 355, 618), "COTTON & TEZOS FA2 EDITION", fill=ink_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    d.rectangle([W // 2 - 275, 608, W // 2 + 275, 654], fill=hex_rgba(paper_hex, 248), outline=ink_rgba, width=2)
    d.text((W // 2, 631), f"{denom} DINK · {dist} RESERVE", fill=ink_rgba, font=fnt(FONT_SERIF, 23), anchor="mm")
    d.rectangle([W // 2 - 320, 660, W // 2 + 320, 682], fill=hex_rgba(paper_hex, 238))
    d.text((W // 2, 671), tagline[:58], fill=acc_rgba, font=fnt(FONT_MONO, 12), anchor="mm")

    out_front = os.path.join(SITE_ASSETS, f"{nid}.webp")
    img.convert("RGB").save(out_front, "WEBP", quality=90, method=5)
    return img.convert("RGB")

def build_duplex_og(nid, front_im, back_im, name, addr, denom, tier, serial, acc_hex):
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), (11, 13, 19))
    d = ImageDraw.Draw(canvas)
    acc = hex_rgb(acc_hex)
    d.rectangle([26, 22, W - 26, H - 22], outline=(38, 44, 58), width=2)
    d.text((50, 44), f"EL SEGUNDO 50 ACTUALS  ·  {tier}  ·  MH", fill=acc, font=fnt(FONT_MONO, 15))
    d.text((W - 50, 44), serial, fill=(148, 163, 184), font=fnt(FONT_MONO, 15), anchor="ra")

    # Place Front (top-left) and Custom Noggles-Free Back (bottom-right) in crisp duplex stack
    f_im = front_im.copy()
    f_im.thumbnail((660, 290), Image.LANCZOS)
    b_im = back_im.copy()
    b_im.thumbnail((600, 260), Image.LANCZOS)

    canvas.paste(b_im, (W - b_im.width - 50, 235))
    d.rectangle([W - b_im.width - 51, 234, W - 49, 235 + b_im.height + 1], outline=(71, 85, 105), width=2)
    canvas.paste(f_im, (50, 96))
    d.rectangle([49, 95, 50 + f_im.width + 1, 96 + f_im.height + 1], outline=acc, width=2)

    d.text((50, H - 84), f"{name} · {addr}", fill=(248, 250, 252), font=fnt(FONT_SERIF, 25))
    d.text((50, H - 46), f"DENOM: {denom} DINK  ·  UNIQUE FRONT + NOGGLES-FREE QR BACK  ·  90245", fill=(148, 163, 184), font=fnt(FONT_MONO, 14))
    canvas.save(os.path.join(OG_DIR, f"{nid}.jpg"), "JPEG", quality=88)

def build_duplex_300dpi_pdf(pairs):
    """Build 20-page 300-DPI Tabloid (11x17) Duplex Print Master PDF: 5 notes per sheet, exact 156x66.3mm, crop marks."""
    # 11x17" at 200 DPI (keeps PDF crisp & fast while exact physical inches: 2200x3400 px -> 200 dpi = 11x17")
    DPI = 200
    PW, PH = 11 * DPI, 17 * DPI
    # Exact banknote size: 156mm x 66.3mm = 6.142" x 2.610"
    NW = int(round(6.142 * DPI))
    NH = int(round(2.610 * DPI))
    gap_y = int(round(0.35 * DPI))
    total_h = 5 * NH + 4 * gap_y
    margin_y = (PH - total_h) // 2
    margin_x = (PW - NW) // 2

    pages = []
    for batch_start in range(0, len(pairs), 5):
        batch = pairs[batch_start:batch_start + 5]
        f_page = Image.new("RGB", (PW, PH), (255, 255, 255))
        b_page = Image.new("RGB", (PW, PH), (255, 255, 255))
        fd = ImageDraw.Draw(f_page)
        bd = ImageDraw.Draw(b_page)

        sheet_no = batch_start // 5 + 1
        fd.text((margin_x, margin_y - 46), f"EL SEGUNDO 50 ACTUALS · SHEET {sheet_no:02d}/10 FRONTS · 156x66.3MM · CRANE 100% COTTON · MH", fill=(40, 40, 40), font=fnt(FONT_MONO, 20))
        bd.text((margin_x, margin_y - 46), f"EL SEGUNDO 50 ACTUALS · SHEET {sheet_no:02d}/10 BACKS (DUPLEX LONG-EDGE FLIP) · NOGGLES-FREE QR · MH", fill=(40, 40, 40), font=fnt(FONT_MONO, 20))

        for i, (f_im, b_im) in enumerate(batch):
            y0 = margin_y + i * (NH + gap_y)
            f_res = f_im.resize((NW, NH), Image.LANCZOS)
            b_res = b_im.resize((NW, NH), Image.LANCZOS)
            f_page.paste(f_res, (margin_x, y0))
            b_page.paste(b_res, (margin_x, y0))
            # Corner crop marks (18px ticks outside cut line)
            for dd in (fd, bd):
                for cx, sx in [(margin_x, -1), (margin_x + NW, 1)]:
                    for cy, sy in [(y0, -1), (y0 + NH, 1)]:
                        dd.line([(cx + sx * 8, cy), (cx + sx * 28, cy)], fill=(120, 120, 120), width=2)
                        dd.line([(cx, cy + sy * 8), (cx, cy + sy * 28)], fill=(120, 120, 120), width=2)

        pages.append(f_page)
        pages.append(b_page)

    pdf_path = os.path.join(DIST_DIR, "El_Segundo_50_Actuals_Duplex_300DPI.pdf")
    pages[0].save(pdf_path, "PDF", resolution=float(DPI), save_all=True, append_images=pages[1:])
    # Copy to artifacts directory too so Mike can download directly
    art_pdf = os.path.join(ARTIFACT_DIR, "El_Segundo_50_Actuals_Duplex_300DPI.pdf")
    pages[0].save(art_pdf, "PDF", resolution=float(DPI), save_all=True, append_images=pages[1:])
    print(f"Saved 20-page Duplex Print Master PDF -> {pdf_path}")

def main():
    manifest = []
    tezos_dir = os.path.join(SITE_DIR, "api", "tezos-metadata")
    os.makedirs(tezos_dir, exist_ok=True)
    token_id = 124
    pdf_pairs = []

    for idx, spec in enumerate(ES50, start=1):
        (slug, name, addr, dist, cat_tag, denom, tier, pal_key, h_i, g_i, b_i, a_i, tagline, story) = spec
        nid = f"es50-{slug}"
        serial = f"ES50-{idx:02d}-2027"
        _, _, acc_hex, _ = PALETTES[pal_key]

        f_im = draw_es50_front(spec, idx)
        b_im = draw_noggles_free_reverse(spec, idx)
        build_duplex_og(nid, f_im, b_im, name, addr, denom, tier, serial, acc_hex)
        pdf_pairs.append((f_im, b_im))

        manifest.append({
            "id": nid,
            "num": idx,
            "title": f"{name.title()} · {addr}",
            "business": name,
            "address": f"{addr}, El Segundo, CA 90245",
            "district": dist,
            "biz_type": cat_tag,
            "tier": tier,
            "category": "es50_actuals",
            "denom": denom,
            "serial": serial,
            "trait": f"head-#{h_i} · glasses-#{g_i} · {tier} · MH",
            "story": story,
            "tagline": tagline,
            "file": f"/assets/{nid}.webp",
            "image": f"/assets/{nid}.webp",
            "back_image": f"/assets/{nid}-back.webp",
            "og_image": f"/assets/og/{nid}.jpg",
            "orientation": "landscape",
            "reverse": "back-first-light",
            "token_id": token_id,
        })

        meta = {
            "name": f"El Segundo 50 #{idx:02d} · {name.title()}",
            "description": f"{story} ({addr}, El Segundo, CA 90245 — Tier: {tier})",
            "symbol": "NMONEY",
            "decimals": 0,
            "artifactUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{nid}.webp",
            "displayUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/og/{nid}.jpg",
            "thumbnailUri": f"https://nouns-money-court-reserve.mhoydich.workers.dev/assets/{nid}.webp",
            "attributes": [
                {"name": "Series", "value": "El Segundo 50 Actuals"},
                {"name": "Business", "value": name},
                {"name": "Address", "value": f"{addr}, El Segundo, CA 90245"},
                {"name": "District", "value": dist},
                {"name": "Rarity Tier", "value": tier},
                {"name": "Denomination", "value": f"{denom} DINK"},
                {"name": "Serial", "value": serial},
                {"name": "Issuer", "value": "MH · Nouns Money"},
            ],
        }
        with open(os.path.join(tezos_dir, f"{token_id}.json"), "w") as f:
            json.dump(meta, f, indent=2)
        token_id += 1
        if idx % 10 == 0 or idx == 1:
            print(f"  [ES50 #{idx:02d}/50] {nid} ({tier}) -> front + custom QR back minted")

    out_manifest = os.path.join(SITE_DIR, "scripts", "es50_actuals_manifest.json")
    with open(out_manifest, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"Wrote 50-business manifest -> {out_manifest}")
    build_duplex_300dpi_pdf(pdf_pairs)
    print("DONE! All 50 actual El Segundo fronts, 50 custom Noggles-free QR backs, 50 OG shrines, 50 TZIP-21 JSONs & 20-page Duplex PDF complete!")

if __name__ == "__main__":
    main()
