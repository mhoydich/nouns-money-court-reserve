#!/usr/bin/env python3
"""
Builds the complete Nouns Money — Court & Sanctuary Scrip Archive site,
machine-readable STYLE_CATALOG (catalog.json), and updated Noggles-free
300-DPI Duplex FedEx Office (Kinko's) Print Master PDF.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
SITE_DIR = "/home/antigravity/nouns-money-site"
ASSETS_DIR = os.path.join(SITE_DIR, "assets")
DIST_DIR = os.path.join(SITE_DIR, "dist")
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(DIST_DIR, exist_ok=True)

CATALOG = {
    "project": "Nouns Money — Court, Sanctuary & Local Scrip Archive",
    "handle": "@nounsmoneyxyz",
    "motto": "not legal tender. just tender.",
    "finishing_rule": "A note is finished when someone names who it's for.",
    "license": "CC0-1.0",
    "series": "SERIES 2027 · EL SEGUNDO & LOS ANGELES",
    "style_laws": {
        "obverse_main": "Authentic 32x32 @nouns/assets CC0 RLE pixel character + square Noggles preserved at exact integer pixel scale inside mathematical spirograph guilloche, cotton/carbon weave, corner denomination rosettes, and holographic foil strip.",
        "reverse_back": "Strictly ZERO Noggles, ZERO characters, ZERO form boxes. Pure fine-art intaglio engraving of original, aspirational, emotionally moving court sanctuaries with baroque jewel-framed QR seal, unique serial identifier, polymer constellation window, and series stamp.",
        "duplex_geometry": "Centered 1x3 column of 6.00x3.37 inch notes on 8.5x11 US Letter Portrait (symmetric 1.25 inch left/right margins) for zero-offset Long-Edge duplexing at FedEx Office (Kinko's)."
    },
    "reverses": [
        {"id": "back-marine-sanctuary", "title": "The Marine Layer Sanctuary · 10:14 PM", "serial": "NM-2027-SANCTUARY-014", "orientation": "horizontal", "mood": "One floodlight left on above the Pacific fog.", "image": "/assets/back-marine-sanctuary.webp"},
        {"id": "back-first-light", "title": "The Cathedral of First Light · 6:15 AM", "serial": "NM-2027-DAWN-001", "orientation": "horizontal", "mood": "Before the first serve · dew on the baseline.", "image": "/assets/back-first-light.webp"},
        {"id": "back-celestial-prism", "title": "Celestial Observatory Nocturne", "serial": "NM-2027-LA-00108", "orientation": "horizontal", "mood": "Seven-band harmonic wave field around a quiet night court.", "image": "/assets/back-celestial-prism.webp"},
        {"id": "back-coastal-pavilion", "title": "Pacific Twilight Pavilion", "serial": "NM-2027-ES-90245", "orientation": "horizontal", "mood": "Golden-hour coastal horizon & palm silhouettes.", "image": "/assets/back-coastal-pavilion.webp"},
        {"id": "back-golden-slam", "title": "Golden Slam Astrolabe Colonnade", "serial": "GS-2027-CA-00500", "orientation": "vertical", "mood": "Sacred-geometry rose window over an aspirational palm stadium.", "image": "/assets/back-golden-slam.webp"}
    ],
    "notes": [
        # Dedication
        {"id": "for-morgan", "title": "Twenty Years & Counting · For Morgan", "category": "dedication", "denom": "20+", "serial": "MM-20YRS-FOREVER", "trait": "head-cherry · hip-rose noggles · heart-bling", "reverse": "back-first-light", "story": "Minted for Morgan — best mixed-doubles partner in life for over 20 years.", "image": "/assets/for-morgan.webp"},
        # Music & Moody Nocturnes
        {"id": "phil-collins", "title": "Talk to Me · In the Air Tonight", "category": "moody", "denom": "81", "serial": "PC-1981-TALKTOME", "trait": "head-cordlessphone · smoke noggles · vinyl-lp", "reverse": "back-marine-sanctuary", "story": "Chiaroscuro spotlight & concentric gated-reverb drum waves for late-night court conversations.", "image": "/assets/phil-collins.webp"},
        {"id": "pink-floyd", "title": "Dark Side of the Dink · Prism Edition", "category": "moody", "denom": "100", "serial": "PF-1973-2027-LA", "trait": "head-pyramid · black-rgb noggles · rainbow-steps", "reverse": "back-celestial-prism", "story": "A single white pickleball beam refracting into a 7-color woven guilloche spectrum.", "image": "/assets/pink-floyd.webp"},
        {"id": "moody-fog", "title": "Marine Layer · Last Game at 9:58 PM", "category": "moody", "denom": "50", "serial": "MDY-2158-FOG-CA", "trait": "head-moon · deep-teal noggles · dusk-gradient", "reverse": "back-marine-sanctuary", "story": "Coastal fog rolling over the fence while one warm tungsten court lamp still hums.", "image": "/assets/moody-fog.webp"},
        {"id": "moody-rain", "title": "Velvet Rain · Squeegee & Stay", "category": "moody", "denom": "20", "serial": "MDY-RAIN-0020-LA", "trait": "head-cloud · smoke noggles · rain-drops", "reverse": "back-marine-sanctuary", "story": "For the crew that rolls the wet asphalt dry and plays one more to eleven.", "image": "/assets/moody-rain.webp"},
        {"id": "la-sunset", "title": "Los Angeles · Endless Golden Hour", "category": "moody", "denom": "100", "serial": "LA-310-213-SUNSET", "trait": "head-sunset · sunset-noggles", "reverse": "back-celestial-prism", "story": "South Bay to Griffith — 256 courts under Pacific violet-amber skies.", "image": "/assets/la-sunset.webp"},
        # El Segundo & South Bay Clubs
        {"id": "es-clubs", "title": "El Segundo Winner & Wager Scrip", "category": "clubs", "denom": "20", "serial": "ES-90245-SMASH", "trait": "head-bear · court-green noggles · gold-ingot", "reverse": "back-coastal-pavilion", "story": "Honoring California SMASH (815 N Nash), Fenix luxury court craft, and Recreation Park Courts.", "image": "/assets/es-clubs.webp"},
        {"id": "network-es", "title": "Network El Segundo · Series I", "category": "clubs", "denom": "100", "serial": "ESC-2027-0001-MH", "trait": "head-satellite · blue noggles · 3x3-matrix", "reverse": "back-celestial-prism", "story": "PointCast ESC #534AB7 aerospace radar & coastal grid tender (33.9192° N, 118.4165° W).", "image": "/assets/network-es.webp"},
        {"id": "pvtc", "title": "Palos Verdes Tennis Club · PVTC", "category": "clubs", "denom": "100", "serial": "PVTC-1961-PVE-CA", "trait": "head-fir · grass noggles · club-insignia", "reverse": "back-first-light", "story": "Peninsula eucalyptus & Paseo del Campo heritage racquet & pickleball scrip (Est. 1961).", "image": "/assets/pvtc.webp"},
        {"id": "sbtc", "title": "South Bay Tennis & Pickleball Center", "category": "clubs", "denom": "50", "serial": "SBTC-25924-TORR", "trait": "head-gameball · blue noggles · league-stripes", "reverse": "back-first-light", "story": "25924 Rolling Hills Rd, Torrance — 9 dedicated & 28 blended South Bay courts.", "image": "/assets/sbtc.webp"},
        # Hospitality Scrips (Coffee, Mayberry IPA, Happy Hour, Good Feels)
        {"id": "mayberry-ipa", "title": "El Segundo Brewing · Mayberry IPA Scrip", "category": "scrips", "denom": "9", "serial": "ESBC-140MAIN-72", "trait": "head-beer · honey noggles · mosaic-hop-leaf", "reverse": "back-first-light", "story": "140 Main St · Mosaic West Coast IPA (7.2% ABV) · Good for one cold post-match pint.", "image": "/assets/mayberry-ipa.webp"},
        {"id": "coffee-scrip", "title": "Dawn Patrol · Morning Coffee Scrip", "category": "scrips", "denom": "7", "serial": "CAFE-0700AM-ES", "trait": "head-mug · smoke noggles", "reverse": "back-first-light", "story": "First game at 7:00 AM — runner-up buys the cortados and cold brews.", "image": "/assets/coffee-scrip.webp"},
        {"id": "happy-hour", "title": "Apres-Court · Happy Hour Tab Scrip", "category": "scrips", "denom": "25", "serial": "HH-5PM-CLUB-TAB", "trait": "head-wine · hip-rose noggles · sunset", "reverse": "back-coastal-pavilion", "story": "5:00 PM sunset doubles — good for the first round at The Kitchen bar.", "image": "/assets/happy-hour.webp"},
        {"id": "good-feels", "title": "Good Feels × Good Vibes Reserve", "category": "scrips", "denom": "25", "serial": "GF-GV-500MG-CA", "trait": "head-pineapple · watermelon noggles", "reverse": "back-first-light", "story": "Sparkling Blood Orange & Pineapple Mango seltzer bubbles + fast-acting Good Vibes syrup waves.", "image": "/assets/good-feels.webp"},
        # Vertical 9:16 Golden Slam & CAPA 2027 Tour Bonds
        {"id": "slam-500", "title": "500 Golden Slam Reserve Bond", "category": "bonds", "denom": "500", "serial": "GS-500-040000N", "trait": "head-crown · honey noggles · gold-ingot", "reverse": "back-golden-slam", "vertical": True, "story": "Swiss-Franc vertical 9:16 championship bond with translucent polymer pickleball court window.", "image": "/assets/slam-500.webp"},
        {"id": "capa-2027", "title": "CAPA 2027 Champions Pass & Schedule Bond", "category": "bonds", "denom": "2027", "serial": "CAPA-2027-TOC", "trait": "head-goldcoin · honey noggles · insignia", "reverse": "back-golden-slam", "vertical": True, "story": "Full 2027 SoCal circuit: Corona · Spring · Orange County · Riverside · LA Championship · Summer · Inland Empire · TOC.", "image": "/assets/capa-2027.webp"},
        {"id": "slam-1000", "title": "1,000 Golden Pickle (11-0 Shutout Bond)", "category": "bonds", "denom": "1000", "serial": "GP-1000-1100-N", "trait": "head-pickle · red noggles · $-bling", "reverse": "back-golden-slam", "vertical": True, "story": "Unlocked only when a team wins an official game 11-0.", "image": "/assets/slam-1000.webp"},
        {"id": "slam-777", "title": "777 Court Sovereign (5-Win Streak Bond)", "category": "bonds", "denom": "777", "serial": "KOC-777-0005-N", "trait": "head-goldcoin · honey noggles", "reverse": "back-golden-slam", "vertical": True, "story": "Awarded for holding Court #1 for five consecutive challenge games.", "image": "/assets/slam-777.webp"},
        {"id": "slam-250", "title": "250 ATP Miracle Bounty Bond", "category": "bonds", "denom": "250", "serial": "ATP-250-0020-N", "trait": "head-flamingo · frog-green noggles", "reverse": "back-golden-slam", "vertical": True, "story": "Minted on witness sign-off of a clean Around-The-Post winner.", "image": "/assets/slam-250.webp"},
        # Teams & Collector Worlds
        {"id": "the-squeeze", "title": "The Squeeze · Team Reserve Scrip", "category": "worlds", "denom": "50", "serial": "SQZ-2027-011S", "trait": "head-watermelon · yellow noggles · checkers", "reverse": "back-first-light", "story": "Apply Kitchen Pressure — zesty citrus-watermelon intaglio compression waves.", "image": "/assets/the-squeeze.webp"},
        {"id": "team-eleven", "title": "Team Eleven · Game Point Reserve", "category": "worlds", "denom": "11", "serial": "ELV-0011-0011-LA", "trait": "head-diamond-blue · light-grey noggles", "reverse": "back-celestial-prism", "story": "First to Eleven, Win by Two — brushed platinum & raw T700 diagonal carbon weave.", "image": "/assets/team-eleven.webp"},
        {"id": "baddies", "title": "Baddies · LA Court Royalty Scrip", "category": "worlds", "denom": "100", "serial": "BAD-2027-LA-099", "trait": "head-cherry · hip-rose noggles · heart-bling", "reverse": "back-celestial-prism", "story": "Serve Looks, Take the Pot — Westside espresso-noir & rose-gold spirograph lacework.", "image": "/assets/baddies.webp"},
        {"id": "court-fire", "title": "Court Fire · Hands Battle Reserve", "category": "worlds", "denom": "50", "serial": "CFR-2027-999F", "trait": "head-volcano · yellow-orange noggles", "reverse": "back-celestial-prism", "story": "Heat in the Kitchen — charred carbon weave & molten solar-flare lathework.", "image": "/assets/court-fire.webp"},
        {"id": "candy-crush", "title": "Sugar Crush · Sweet Spot Reserve", "category": "worlds", "denom": "25", "serial": "CND-2027-777S", "trait": "head-cotton-candy · pink-magenta noggles", "reverse": "back-first-light", "story": "Spun-sugar cotton guilloche, translucent sour-gummy spheres, and candy-striped foil.", "image": "/assets/candy-crush.webp"},
        {"id": "treasure-ai", "title": "Treasure Island × Frontier AI Doubloon", "category": "worlds", "denom": "500", "serial": "TI-AI-2027-CA", "trait": "head-pirateship · honey noggles · gold-anchor", "reverse": "back-first-light", "story": "X Marks the Kitchen — nautical chart engraved with Antigravity, Claude, and ChatGPT navigator houses.", "image": "/assets/treasure-ai.webp"},
        # Heavy Money ("Lots of Money") Bankrolls
        {"id": "whale-1000", "title": "1,000 Pacific Whale Bankroll", "category": "bankroll", "denom": "1000", "serial": "WHALE-1000-STACK", "trait": "head-whale-alive · fullblack noggles · $-bling", "reverse": "back-marine-sanctuary", "story": "Abyssal emerald-black high-roller stack for championship money games.", "image": "/assets/whale-1000.webp"},
        {"id": "safe-5000", "title": "5,000 Iron Vault Safe Reserve", "category": "bankroll", "denom": "5000", "serial": "VAULT-5000-BULLION", "trait": "head-wallsafe · honey noggles · gold-ingot", "reverse": "back-celestial-prism", "story": "Gunmetal steel & 24K bullion combination escrow locked until match point.", "image": "/assets/safe-5000.webp"},
        {"id": "treasury-10000", "title": "10,000 Grand Radium Treasury", "category": "bankroll", "denom": "10000", "serial": "TREAS-10000-RADIUM", "trait": "head-bank · red noggles · chain-logo", "reverse": "back-celestial-prism", "story": "Uranium-green radium security threads & sovereign 24K marble engraving.", "image": "/assets/treasury-10000.webp"},
        # Core 1-100 Court Denominations
        {"id": "dink-100", "title": "100 Sovereign Pickle Reserve", "category": "core", "denom": "100", "serial": "PB-100-CC0-001", "trait": "head-pickle · red noggles · $-bling", "reverse": "back-celestial-prism", "story": "Crossed raw T700 woven carbon paddles & golden pickle centerpiece.", "image": "/assets/dink-100.webp"},
        {"id": "dink-50", "title": "50 Speed-Up Lightning Banger", "category": "core", "denom": "50", "serial": "PB-050-050-050", "trait": "head-lightning-bolt · black-rgb noggles", "reverse": "back-first-light", "story": "Volt-yellow shockwave guilloche for fast hands at the NVZ line.", "image": "/assets/dink-50.webp"},
        {"id": "dink-20", "title": "20 Around-The-Post Flamingo", "category": "core", "denom": "20", "serial": "ATP-020-CC0-20N", "trait": "head-flamingo · green noggles · sun-tee", "reverse": "back-coastal-pavilion", "story": "Terracotta clay & coastal teal curving around the net post.", "image": "/assets/dink-20.webp"},
        {"id": "dink-10", "title": "10 The Kitchen · Non-Volley Zone", "category": "core", "denom": "10", "serial": "NVZ-2027-010K", "trait": "head-chefhat · orange noggles · checks", "reverse": "back-first-light", "story": "Stay Out of the Kitchen — chef-hat CC0 Noun over baseline geometry.", "image": "/assets/dink-10.webp"},
        {"id": "dink-5", "title": "5 Erne Tiger · Woolweave", "category": "core", "denom": "5", "serial": "PB-005-00005N", "trait": "head-tiger · blue noggles · woolweave", "reverse": "back-coastal-pavilion", "story": "Tournament cobalt blue & bicolor woolweave sweater.", "image": "/assets/dink-5.webp"},
        {"id": "dink-2", "title": "2 Lucky 0-0-2 Deuce Note", "category": "core", "denom": "2", "serial": "PB-002-002-002", "trait": "head-capybara · watermelon noggles", "reverse": "back-first-light", "story": "Every pickleball game begins with 0-0-2 — the lucky court two-dollar bill.", "image": "/assets/dink-2.webp"},
        {"id": "dink-1", "title": "1 Kitchen Frog · 1/n Reserve", "category": "core", "denom": "1", "serial": "PB-001-10001A", "trait": "head-frog · red noggles · 1/n", "reverse": "back-first-light", "story": "Classic emerald court single carrying the 1/n Nouns emblem.", "image": "/assets/dink-1.webp"}
    ],
    "stickers": [
        {"file": "/assets/stickers/01_pickled_11_0.png", "label": "PICKLED 11-0"},
        {"file": "/assets/stickers/02_002_run_it.png", "label": "0-0-2 RUN IT"},
        {"file": "/assets/stickers/03_out_the_kitchen.png", "label": "KITCHEN FAULT!"},
        {"file": "/assets/stickers/04_pay_up_dink.png", "label": "PAY UP · MESH ME"},
        {"file": "/assets/stickers/05_ok_banger.png", "label": "OK BANGER"},
        {"file": "/assets/stickers/06_nasty_erne.png", "label": "NASTY ERNE!"},
        {"file": "/assets/stickers/07_atp_god.png", "label": "AROUND THE POST"},
        {"file": "/assets/stickers/08_king_of_court.png", "label": "KING OF COURT"},
        {"file": "/assets/stickers/09_lob_crime.png", "label": "LOB CRIME"},
        {"file": "/assets/stickers/10_net_shark.png", "label": "POACH SHARK"},
        {"file": "/assets/stickers/11_court_ruled.png", "label": "OVERRULED!"},
        {"file": "/assets/stickers/12_dink_vibes.png", "label": "COURT VIBES"}
    ]
}

with open(os.path.join(SITE_DIR, "catalog.json"), "w") as f:
    json.dump(CATALOG, f, indent=2)

# =============================================================================
# REBUILD 300-DPI DUPLEX KINKO'S MASTER PDF USING ONLY NOGGLES-FREE SANCTUARY BACKS!
# =============================================================================
PAGE_W, PAGE_H = 2550, 3300
f_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 24)

def crop_ticks(d, x, y, w, h):
    L, G, c = 32, 10, "#475569"
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        px = x if sx < 0 else x + w
        py = y if sy < 0 else y + h
        d.line([(px + sx * G, py), (px + sx * (G + L), py)], fill=c, width=2)
        d.line([(px, py + sy * G), (px, py + sy * (G + L))], fill=c, width=2)

def duplex_page(img_files, header):
    p = Image.new("RGB", (PAGE_W, PAGE_H), "#ffffff")
    d = ImageDraw.Draw(p)
    d.text((375, 48), header, font=f_mono, fill="#334155")
    bw, bh = 1800, 1012
    x0 = (PAGE_W - bw) // 2
    for i, path in enumerate(img_files):
        im = Image.open(path).convert("RGB")
        if im.height > im.width:
            im = im.transpose(Image.ROTATE_90)
        im = im.resize((bw, bh), Image.LANCZOS)
        y0 = 110 + i * (bh + 56)
        p.paste(im, (x0, y0))
        crop_ticks(d, x0, y0, bw, bh)
    return p

A = lambda name: os.path.join(ARTIFACT_DIR, name)
b_dawn = A("reverse_sanctuary_first_light_2027.jpg")
b_fog = A("reverse_sanctuary_marine_layer_2027.jpg")
b_prism = A("reverse_back_nocturne_prism_2027.jpg")
b_slam = A("reverse_back_golden_slam_2027_1796913874364.jpg")

pages = [
    duplex_page([A("edition_for_morgan_20_years.jpg"), A("edition_elsegundo_brewing_mayberry_ipa.jpg"), A("edition_elsegundo_clubs_scrip_1796913893745.jpg")],
                "SHEET 1 FRONT · FOR MORGAN / MAYBERRY IPA / EL SEGUNDO CLUBS · 100% ACTUAL SIZE · FLIP LONG EDGE"),
    duplex_page([b_dawn, b_dawn, b_dawn],
                "SHEET 1 BACK (NOGGLES-FREE SANCTUARY DUPLEX) · THE CATHEDRAL OF FIRST LIGHT 6:15 AM"),
    duplex_page([A("edition_pink_floyd_prism_1796913886490.jpg"), A("edition_phil_collins_talk_to_me.jpg"), A("edition_network_elsegundo_1796913997343.jpg")],
                "SHEET 2 FRONT · PINK FLOYD / PHIL COLLINS TALK TO ME / NETWORK EL SEGUNDO · 100% ACTUAL SIZE"),
    duplex_page([b_prism, b_fog, b_prism],
                "SHEET 2 BACK (NOGGLES-FREE NOCTURNE DUPLEX) · MARINE LAYER & CELESTIAL OBSERVATORY"),
    duplex_page([A("cc0_noun_dink_500_vertical_1796770477978.jpg"), A("edition_capa_2027_schedule_1796913876702.jpg"), A("edition_treasure_island_ai_2027.jpg")],
                "SHEET 3 FRONT · 500 GOLDEN SLAM / CAPA 2027 SCHEDULE / TREASURE ISLAND AI · 100% ACTUAL SIZE"),
    duplex_page([b_slam, b_slam, b_dawn],
                "SHEET 3 BACK (NOGGLES-FREE SANCTUARY DUPLEX) · GOLDEN SLAM ASTROLABE & FIRST LIGHT"),
]

pdf_out = os.path.join(DIST_DIR, "Nouns_Money_2027_Duplex_Kinkos_300DPI.pdf")
pages[0].save(pdf_out, "PDF", resolution=300.0, save_all=True, append_images=pages[1:])
pages[0].save(os.path.join(ARTIFACT_DIR, "Nouns_Money_2027_Duplex_Kinkos_300DPI.pdf"), "PDF", resolution=300.0, save_all=True, append_images=pages[1:])
print("Saved Noggles-free 300-DPI Duplex Master PDF:", pdf_out, f"({os.path.getsize(pdf_out)/1024/1024:.2f} MB)")
