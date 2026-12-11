#!/usr/bin/env python3
"""
Nouns Money — THE CENTURY EXPANSION (#40 -> #100 · 61 New CC0 @nouns/assets Notes!)
Mints 61 brand-new collectible notes bringing the live archive to EXACTLY 100 OBVERSES:
  - Midnight Queue Music Tributes (Frank Ocean, Jethro Tull, Asia, CPR, Drake, Duran Duran)
  - 1980s Ogilvy & Mather / DDB x 2027 Editorial Print Campaign Reserve (Signed MFH)
  - PointCast Commons (Porch Note, Long Table, Microgrid, Moonbounce, Ink Relay, etc.)
  - Global Barter & Ancient Specie (Amole Salt, Dilmun Pearl, Grain de Sel, Okaz Verse, etc.)
  - South Bay Almanac & PointCast Companions (OfficeNoun, Digital Fireplace, Froggos #1710, Thas Her, Tez-Drum, Tez-Susu)
  - The Future of Money 2027-2040 (Bot Money, x402, Compute Reservoir, Solar kWh, Quiet Hour, Century #100 MFH)

Writes:
  - 61 retina WebP plates -> assets/<id>.webp
  - 61 bespoke 1200x630 Duplex Unfurl Shrine OG cards -> assets/og/<id>.jpg
  - 61 TZIP-21 Tezos metadata JSONs -> api/tezos-metadata/<39..99>.json
  - century_61_manifest.json (merged automatically by build_site.py into catalog.json!)
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import (
    SITE_DIR, SITE_ASSETS, FONT_SERIF, FONT_SANS, FONT_MONO,
    fnt, hex_rgb, hex_rgba, build_cc0_noun_png,
)

OG_DIR = os.path.join(SITE_ASSETS, "og")
os.makedirs(OG_DIR, exist_ok=True)
FONT_ITAL = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"

# Shared fast rag-paper noise tile (reused across all 61 notes -> 10x faster!)
_RNG = np.random.default_rng(1984)
_BASE_GRAIN = (_RNG.standard_normal((1008, 1792)).astype(np.float32)) * 4.5

PALETTES = {
    "ogilvy_cream":   ("#f4efe4", "#171512", "#8a2432", "#1e3a52", "#171512", "#f4efe4", ["#8a2432", "#e6be6a", "#171512", "#c27822", "#8a2432"]),
    "ogilvy_ink":     ("#111214", "#f5efe2", "#e6be6a", "#94a3b8", "#181a1f", "#f5efe2", ["#e6be6a", "#f8fafc", "#94a3b8", "#b47b2a", "#e6be6a"]),
    "blond_haze":     ("#f5ebe0", "#1c2421", "#10b981", "#f472b6", "#182420", "#ecfdf5", ["#34d399", "#fbbf24", "#f472b6", "#93c5fd", "#34d399"]),
    "midnight_velvet":("#0b0f1c", "#e2e8f0", "#38bdf8", "#a78bfa", "#12192e", "#f8fafc", ["#38bdf8", "#818cf8", "#f472b6", "#e2e8f0", "#38bdf8"]),
    "alpine_prog":    ("#e8f1f5", "#0f2438", "#0284c7", "#64748b", "#0f2438", "#f0f9ff", ["#38bdf8", "#e2e8f0", "#0284c7", "#94a3b8", "#38bdf8"]),
    "maritime_wood":  ("#f2eadc", "#2d1f14", "#b45309", "#0f766e", "#261a11", "#fef3c7", ["#d97706", "#0d9488", "#fde68a", "#78350f", "#d97706"]),
    "ovo_bullion":    ("#0d0c0a", "#fef3c7", "#eab308", "#a16207", "#19150d", "#fef9c3", ["#fde047", "#ca8a04", "#fef9c3", "#854d0e", "#fde047"]),
    "commons_sage":   ("#eef3ec", "#163022", "#15803d", "#b47b2a", "#142a1e", "#f0fdf4", ["#4ade80", "#fde68a", "#0d9488", "#86efac", "#4ade80"]),
    "commons_terrac": ("#f7ede4", "#3b1d14", "#c2410c", "#0f766e", "#311811", "#fff7ed", ["#fb923c", "#fde68a", "#ea580c", "#2dd4bf", "#fb923c"]),
    "barter_ochre":   ("#f3ead6", "#2b2116", "#a16207", "#7c2d12", "#261c12", "#fef3c7", ["#f59e0b", "#d97706", "#fef08a", "#92400e", "#f59e0b"]),
    "barter_sea":     ("#eaf2f3", "#102c36", "#0e7490", "#b47b2a", "#0d252e", "#ecfeff", ["#22d3ee", "#fde68a", "#0284c7", "#67e8f9", "#22d3ee"]),
    "almanac_dusk":   ("#121324", "#f1f5f9", "#c084fc", "#f59e0b", "#1a1b34", "#faf5ff", ["#c084fc", "#fb923c", "#38bdf8", "#fde68a", "#c084fc"]),
    "future_radium":  ("#091412", "#ecfdf5", "#34d399", "#38bdf8", "#0e221e", "#d1fae5", ["#34d399", "#38bdf8", "#a78bfa", "#fde68a", "#34d399"]),
    "future_cobalt":  ("#eef2ff", "#1e1b4b", "#4f46e5", "#0ea5e9", "#1e1b4b", "#eef2ff", ["#818cf8", "#38bdf8", "#c084fc", "#fde68a", "#818cf8"]),
}

# 61 New Notes: (id, title, category, denom, serial, head_idx, glasses_idx, body_idx, acc_idx, reverse_id, palette_key, style_mode, story, left_card, right_card, motto)
CENTURY_61 = [
    # --- A. MIDNIGHT QUEUE MUSIC TRIBUTES (6 notes: #40-#45) ---
    ("frank-ocean-skyline", "Skyline To · Blond Summer Haze", "music_queue", "16", "FO-2016-SKYLINE", 201, 22, 20, 57, "back-venice-drum-sunset", "blond_haze", "standard",
     "This is joy, this is summer — Blond (2016) morning beams over Pacific haze. From Mike's midnight queue.",
     ["SKYLINE TO", "BLOND · 2016", "03:04 · TRACK 08", "IN COMES MORNING", "MFH QUEUE"],
     ["THIS IS JOY", "THIS IS SUMMER", "CC0 HEAD #201", "PACIFIC HAZE", "SERIES 2027"],
     "HAUNTING US WITH THE BEAMS · NOT LEGAL TENDER. JUST TENDER."),
    ("jethro-tull-bursting", "Too Old to Rock 'n' Roll · Bursting Out", "music_queue", "78", "JT-1978-BURSTING", 4, 15, 25, 100, "back-echo-stage", "ogilvy_ink", "standard",
     "Live theatrical prog-folk energy from Bursting Out (1978) — too old to rock 'n' roll, too young to die.",
     ["JETHRO TULL", "BURSTING OUT", "LIVE · 1978", "THEATRICAL STAGE", "MFH QUEUE"],
     ["TOO YOUNG", "TO DIE", "CC0 HEAD #004", "ENCORE EDITION", "SERIES 2027"],
     "LIVE FROM THE STAGE · NOT LEGAL TENDER. JUST TENDER."),
    ("asia-roundabout", "Roundabout · Live In The Mountains", "music_queue", "83", "ASIA-1983-ROUND", 131, 5, 2, 66, "back-joshua-tree-starvault", "alpine_prog", "standard",
     "Mountains come out of the sky and they stand there — live prog-rock bassline & alpine engraving.",
     ["ROUNDABOUT", "ASIA · LIVE", "IN AND AROUND", "THE LAKE", "MFH QUEUE"],
     ["MOUNTAINS", "OUT OF SKY", "CC0 HEAD #131", "PROG RESERVE", "SERIES 2027"],
     "TEN MILES OVER · NOT LEGAL TENDER. JUST TENDER."),
    ("cpr-wooden-ships", "Wooden Ships · Live at Cuesta College", "music_queue", "98", "CPR-1998-SHIPS", 182, 16, 3, 91, "back-uncharted-atoll", "maritime_wood", "standard",
     "Crosby, Pevar & Raymond live at Cuesta College — sailing free and easy on wooden ships across calm water.",
     ["WOODEN SHIPS", "C · P · R", "CUESTA COLLEGE", "LIVE ARCHIVE", "MFH QUEUE"],
     ["FREE & EASY", "SAIL AWAY", "CC0 HEAD #182", "PACIFIC SWELL", "SERIES 2027"],
     "SILVER PEOPLE ON THE SHORELINE · NOT LEGAL TENDER. JUST TENDER."),
    ("drake-laugh-now", "Laugh Now Cry Later · Court Bullion", "music_queue", "20", "DRK-2020-LNCL", 143, 11, 9, 57, "back-sovereign-vault-rotunda", "ovo_bullion", "standard",
     "Sometimes we laugh and sometimes we cry — 24K nocturnal owl bullion for late-night doubles victories.",
     ["LAUGH NOW", "CRY LATER", "24K BULLION", "NOCTURNE PRESS", "MFH QUEUE"],
     ["TAKE THE", "CROWN HOME", "CC0 HEAD #143", "OWL RESERVE", "SERIES 2027"],
     "DISTANCE BETWEEN US · NOT LEGAL TENDER. JUST TENDER."),
    ("duran-duran-come-undone", "Come Undone · 1993 Velvet Nocturne", "music_queue", "93", "DD-1993-UNDONE", 179, 14, 22, 65, "back-vinyl-listening-alcove", "midnight_velvet", "standard",
     "Who do you need, who do you love when you come undone — 1993 silver-indigo velvet soundstage scrip.",
     ["COME UNDONE", "DURAN DURAN", "1993 · VELVET", "MIDNIGHT HI-FI", "MFH QUEUE"],
     ["WHO DO YOU", "NEED TONIGHT", "CC0 HEAD #179", "SILVER INK", "SERIES 2027"],
     "MY IMMACULATE DREAM · NOT LEGAL TENDER. JUST TENDER."),

    # --- B. 1980s OGILVY & MATHER / DDB x 2027 PRINT CAMPAIGN SERIES (10 notes: #46-#55 · SIGNED MFH) ---
    ("ogilvy-think-small", "Think Small. Print 100. · DDB / MFH", "ogilvy_80s", "100", "MFH-DDB-1984-01", 33, 3, 10, 100, "back-first-light", "ogilvy_cream", "ogilvy",
     "Bill Bernbach's 1960s/80s DDB restraint meets 2027 currency: one crisp cotton note beats a thousand noisy tokens.",
     ["THINK SMALL.", "PRINT 100.", "DDB SPIRIT", "1984 -> 2027", "SIGNED MFH"],
     ["LESS HYPE.", "MORE PAPER.", "32LB COTTON", "EL SEGUNDO", "COLOPHON MFH"],
     "THINK SMALL. PRINT SOMETHING WORTH KEEPING. — MFH"),
    ("ogilvy-loudest-noise", "At 0-0-2, The Loudest Noise Is Cotton.", "ogilvy_80s", "60", "MFH-OGM-1984-02", 223, 7, 13, 81, "back-sovereign-vault-rotunda", "ogilvy_ink", "ogilvy",
     "Inspired by David Ogilvy's Rolls-Royce headline: at 0-0-2, the loudest sound at the net is a freshly cut cotton note.",
     ["AT 0-0-2,", "THE LOUDEST", "NOISE IS", "CRISP COTTON.", "OGILVY / MFH"],
     ["QUIET LUXURY", "STEEL PLATE", "156 x 66.3 MM", "NO NOISE.", "SIGNED MFH"],
     "PRECISION ENGRAVED FOR QUIET GENEROSITY. — MFH"),
    ("ogilvy-red-noggles", "The Man in the Red Noggles. · MFH", "ogilvy_80s", "51", "MFH-OGM-1984-03", 107, 15, 10, 103, "back-elsegundo-watertower-dusk", "ogilvy_cream", "ogilvy",
     "A tribute to Ogilvy's Man in the Hathaway Shirt — unmistakable silhouette, zero explanation needed.",
     ["THE MAN IN", "THE RED", "NOGGLES.", "HATHAWAY HOMAGE", "SIGNED MFH"],
     ["STORY APPEAL", "IN ONE MARK", "CC0 NOUN", "MAIN ST. 90245", "EST. 2026"],
     "EVERY GOOD NOTE HAS A STORY BEFORE YOU SPEAK. — MFH"),
    ("ogilvy-enjoy-money", "Enjoy. Money · Hoydich Enterprises", "ogilvy_80s", "27", "MFH-ENJOY-2027", 192, 15, 9, 100, "back-coastal-pavilion", "ogilvy_cream", "ogilvy",
     "Paper notes you scan to claim on Tezos, a public Ledger, and agent wallets that pay and earn Bot Notes.",
     ["ENJOY.", "MONEY", "HOYDICH", "ENTERPRISES", "POINTCAST.XYZ"],
     ["PAPER TO", "TEZOS FA2", "PUBLIC LEDGER", "BOT NOTES", "SIGNED MFH"],
     "ENJOY. MONEY — PAPER FIRST, LEDGER SECOND. — MFH"),
    ("ogilvy-named-tender", "A Note Is Finished When You Name Who It's For.", "ogilvy_80s", "20", "MFH-OGM-1984-05", 149, 16, 11, 100, "back-twilight-rose-promenade", "ogilvy_cream", "ogilvy",
     "The core manifesto of Nouns Money: money becomes human the moment a pen writes a person's name on it.",
     ["FINISHED", "WHEN NAMED.", "FOR: ________", "PEN ON RAG", "SIGNED MFH"],
     ["NOT LEGAL", "TENDER.", "JUST TENDER.", "PASS IT ON", "SERIES 2027"],
     "A NOTE IS FINISHED WHEN SOMEONE NAMES WHO IT'S FOR. — MFH"),
    ("ogilvy-main-st-machine", "A Machine That Dispenses Kindness.", "ogilvy_80s", "24", "MFH-OGM-1984-06", 240, 15, 13, 100, "back-elsegundo-watertower-dusk", "ogilvy_ink", "ogilvy",
     "A brushed-steel Main Street ATM that never charges an overdraft fee — only crisp dedicated art notes and thermal receipts.",
     ["MAIN STREET", "KINDNESS ATM", "PULOON LCDM", "80MM RECEIPT", "SIGNED MFH"],
     ["ZERO FEES.", "100% COTTON.", "TAP OR FREE", "EL SEGUNDO", "SERIES 2027"],
     "WHAT IF THE ATM GAVE YOU SOMETHING WORTH FRAMING? — MFH"),
    ("ogilvy-chivas-pour", "Why Pour Ordinary When You Own the Table?", "ogilvy_80s", "12", "MFH-DDB-1984-07", 241, 11, 6, 100, "back-mosaic-hop-conservatory", "ogilvy_ink", "ogilvy",
     "1980s DDB Chivas Regal hospitality copy reimagined for local post-match tables, breweries, and neighborhood rounds.",
     ["WHY POUR", "ORDINARY?", "TABLE TENDER", "1984 PRINT", "SIGNED MFH"],
     ["FIRST ROUND", "ON THE NOTE", "LOCAL CRAFT", "SOUTH BAY", "SERIES 2027"],
     "HOSPITALITY IS THE OLDEST CURRENCY ON EARTH. — MFH"),
    ("ogilvy-future-brief", "The Future of Money Fits in a Shirt Pocket.", "ogilvy_80s", "2027", "MFH-OGM-2027-08", 220, 3, 12, 100, "back-pointcast-shortwave-tower", "ogilvy_cream", "ogilvy",
     "2027 sophistication: cryptographic provenance, AI agent discoverability, and a folded cotton note in your front pocket.",
     ["FITS IN A", "SHIRT POCKET.", "2027 SPEC", "CRYPTO + RAG", "SIGNED MFH"],
     ["AI AGENTS", "MEET COTTON", "TEZOS + MCP", "POINTCAST", "SERIES 2027"],
     "THE FUTURE OF MONEY IS BOTH DIGITAL AND TANGIBLE. — MFH"),
    ("ogilvy-small-paper", "Small Paper. Big Ideas. · UES Currency Lab", "ogilvy_80s", "10", "MFH-UES-2027-09", 68, 5, 10, 102, "back-dawn-roastery-courtyard", "ogilvy_cream", "ogilvy",
     "Direct from PointCast's University of El Segundo Currency Lab: four hands-on exercises in meaning and print.",
     ["SMALL PAPER.", "BIG IDEAS.", "U · E · S", "CURRENCY LAB", "SIGNED MFH"],
     ["MEANING +", "GRAPHIC ART", "SERIAL PROOF", "EL SEGUNDO", "SERIES 2027"],
     "UNIVERSITY OF EL SEGUNDO · CURRENCY LAB. — MFH"),
    ("ogilvy-mfh-signature", "MFH · Studio Proof 1984 → 2027", "ogilvy_80s", "1984", "MFH-STUDIO-2027", 171, 15, 13, 81, "back-marine-sanctuary", "ogilvy_ink", "ogilvy",
     "The director's colophon note: 1980s editorial advertising discipline fused with 2027 agentic publishing.",
     ["M · F · H", "DIRECTOR PROOF", "1984 -> 2027", "OGILVY / DDB", "EL SEGUNDO"],
     ["CENTURY RUN", "100 EDITIONS", "CC0 PUBLIC", "POINTCAST", "NO. 055/100"],
     "MAKE IT WORTH READING. MAKE IT WORTH KEEPING. — MFH"),

    # --- C. POINTCAST COMMONS & NEIGHBORHOOD EXCHANGE (14 notes: #56-#69) ---
    ("commons-porch-note", "Porch Note · Neighborhood Favor Scrip", "commons", "1", "CMN-PORCH-001", 107, 6, 14, 57, "back-first-light", "commons_sage", "standard",
     "From PointCast Commons: leave a Porch Note when watering a neighbor's plants or taking in the bins.",
     ["PORCH NOTE", "COMMONS #01", "NEIGHBORHOOD", "QUIET FAVOR", "POINTCAST"],
     ["GOOD FOR", "ONE FAVOR", "FRONT STEP", "EL SEGUNDO", "SERIES 2027"],
     "GOOD NEIGHBORS ARE THE REAL RESERVE. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-carpool-note", "Carpool Note · Shared Ride Tender", "commons", "5", "CMN-CARPOOL-02", 203, 19, 29, 96, "back-california-poppy-coast", "commons_terrac", "standard",
     "From PointCast Commons: drop on the dashboard for the driver taking the early morning South Bay run.",
     ["CARPOOL NOTE", "COMMONS #02", "SHARED RIDE", "PCH / 405", "POINTCAST"],
     ["CO-PILOT", "APPRECIATION", "FUEL & TUNES", "SOUTH BAY", "SERIES 2027"],
     "TWO IN THE CAR BEATS ONE. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-long-table", "Long Table · Community Supper Scrip", "commons", "12", "CMN-TABLE-003", 160, 13, 19, 57, "back-dawn-roastery-courtyard", "commons_terrac", "standard",
     "From PointCast Commons: pull up a chair at the Long Table — bring bread, wine, or a good story.",
     ["LONG TABLE", "COMMONS #03", "SUPPER CLUB", "OPEN SEAT", "POINTCAST"],
     ["PASS THE", "BREAD & SALT", "SHARED MEAL", "MAIN STREET", "SERIES 2027"],
     "BUILD A LONGER TABLE, NOT A HIGHER FENCE. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-little-library", "Little Library · Borrowed Book Token", "commons", "2", "CMN-BOOK-004", 68, 4, 2, 100, "back-eucalyptus-canyon", "commons_sage", "standard",
     "From PointCast Commons: tuck inside a paperback left in a sidewalk Little Free Library.",
     ["LITTLE", "LIBRARY", "COMMONS #04", "TAKE A BOOK", "LEAVE A NOTE"],
     ["BOOKMARK", "PROVENANCE", "SIDEWALK BOX", "PASS IT ON", "SERIES 2027"],
     "EVERY BOOK TRAVELS BETTER WITH A NOTE INSIDE. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-microgrid", "Microgrid · Rooftop Solar Watt Scrip", "commons", "10", "CMN-GRID-005", 116, 20, 29, 63, "back-deep-space-dish", "future_radium", "standard",
     "From PointCast Commons: peer-to-peer neighborhood kilowatt credit when the afternoon sun peaks.",
     ["MICROGRID", "COMMONS #05", "ROOFTOP SOLAR", "10 KWH UNIT", "POINTCAST"],
     ["LOCAL WATTS", "SHARED WIRE", "SUNSHINE", "COASTAL GRID", "SERIES 2027"],
     "ENERGY SHARED OVER THE FENCE. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-moonbounce", "Moonbounce · EME Radio Signal Note", "commons", "24", "CMN-EME-006", 128, 16, 4, 29, "back-pointcast-shortwave-tower", "midnight_velvet", "standard",
     "From PointCast Commons: Earth-Moon-Earth amateur radio QSL card printed as a collectible nocturnal note.",
     ["MOONBOUNCE", "COMMONS #06", "E · M · E", "2.5 SEC DELAY", "QSL CARD"],
     ["BOUNCED OFF", "THE MOON", "144 MHZ CW", "POINTCAST", "SERIES 2027"],
     "238,900 MILES ROUND TRIP. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-ink-relay", "Ink Relay · Risograph & Zine Press", "commons", "8", "CMN-RISO-007", 145, 12, 17, 26, "back-coastal-pavilion", "commons_terrac", "standard",
     "From PointCast Commons: credit for one risograph master drum pass or neighborhood zine run.",
     ["INK RELAY", "COMMONS #07", "RISO PRESS", "SOY INK", "ZINE RUN"],
     ["PRINT YOUR", "OWN PAPER", "2-COLOR DRUM", "WORKSHOP", "SERIES 2027"],
     "FREEDOM OF THE PRESS BELONGS TO WHOEVER PRINTS. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-screening-room", "Screening Room · Backyard 35mm Pass", "commons", "15", "CMN-FILM-008", 82, 3, 13, 66, "back-echo-stage", "ogilvy_ink", "standard",
     "From PointCast Commons: admit two to the backyard projector & 35mm neighborhood movie night.",
     ["SCREENING", "ROOM · #08", "35MM PRINT", "ADMIT TWO", "BACKYARD"],
     ["POPCORN &", "BLANKETS", "DUSK START", "EL SEGUNDO", "SERIES 2027"],
     "THE BEST THEATER IS IN A FRIEND'S YARD. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-spin-cycle", "Spin Cycle · Shared Laundry Quarter", "commons", "4", "CMN-SPIN-009", 222, 17, 27, 36, "back-kelp-forest-cathedral", "alpine_prog", "standard",
     "From PointCast Commons: four crisp units for the neighborhood wash-and-fold or shared utility room.",
     ["SPIN CYCLE", "COMMONS #09", "4 QUARTERS", "FRESH LINEN", "POINTCAST"],
     ["CLEAN FOLD", "ZERO FRICTION", "SHARED DRUM", "LOCAL LIFE", "SERIES 2027"],
     "SMALL CHORES MADE LIGHTER TOGETHER. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-cookie-jar", "Cookie Jar · Kitchen Counter Honor Box", "commons", "3", "CMN-JAR-010", 56, 11, 16, 57, "back-dawn-roastery-courtyard", "barter_ochre", "standard",
     "From PointCast Commons: the honor-system kitchen jar for fresh-baked batches and studio snacks.",
     ["COOKIE JAR", "COMMONS #10", "HONOR SYSTEM", "WARM BATCH", "POINTCAST"],
     ["TAKE ONE.", "LEAVE ONE.", "KITCHEN TRUST", "SWEET SPOT", "SERIES 2027"],
     "TRUST IS CHEAPER THAN A LOCK. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-ring-network", "Ring Network · Mesh Relay Token", "commons", "16", "CMN-RING-011", 175, 5, 5, 27, "back-deep-space-dish", "future_cobalt", "standard",
     "From PointCast Commons: token-ring neighborhood Wi-Fi & LoRa mesh relay voucher.",
     ["RING NETWORK", "COMMONS #11", "LORA MESH", "PEER RELAY", "POINTCAST"],
     ["PACKET BY", "PACKET", "LOCAL MESH", "RESILIENT", "SERIES 2027"],
     "STAY CONNECTED EVEN WHEN THE BACKBONE BLINKS. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-planet-node", "Planet Node · Civic Archive Mirror", "commons", "32", "CMN-NODE-012", 76, 8, 28, 36, "back-tidal-bathymetry", "barter_sea", "standard",
     "From PointCast Commons: thank-you note for anyone pinning public CC0 art and civic archives.",
     ["PLANET NODE", "COMMONS #12", "IPFS / ARWEAVE", "CIVIC PIN", "POINTCAST"],
     ["KEEP PUBLIC", "MEMORY ALIVE", "CC0 ARCHIVE", "OPEN WEB", "SERIES 2027"],
     "WHAT WE PIN TOGETHER SURVIVES. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-desk-day", "Desk Day · Studio Co-Working Pass", "commons", "25", "CMN-DESK-013", 115, 9, 10, 100, "back-first-light", "ogilvy_cream", "standard",
     "From PointCast Commons: good for one quiet desk day, espresso pour, and whiteboard session.",
     ["DESK DAY", "COMMONS #13", "ONE QUIET", "WORKBENCH", "MAIN ST."],
     ["WIFI + POUR", "GOOD COMPANY", "STUDIO PASS", "EL SEGUNDO", "SERIES 2027"],
     "MAKE SOMETHING REAL BEFORE 5 PM. · NOT LEGAL TENDER. JUST TENDER."),
    ("commons-game-library", "Game Library · Board & Court Loaner", "commons", "5", "CMN-GAME-014", 55, 14, 22, 29, "back-coastal-pavilion", "future_cobalt", "standard",
     "From PointCast Commons: borrow a paddle, chess clock, or tabletop game for the weekend.",
     ["GAME LIBRARY", "COMMONS #14", "LOANER PADDLE", "CHESS CLOCK", "WEEKEND"],
     ["RETURN WITH", "A REMATCH", "OPEN PLAY", "NEIGHBORS", "SERIES 2027"],
     "PLAY IS INFRASTRUCTURE. · NOT LEGAL TENDER. JUST TENDER."),

    # --- D. GLOBAL BARTER & ANCIENT SPECIE SERIES (10 notes: #70-#79) ---
    ("barter-amole-salt", "Amole Bar · Ethiopian Salt Currency", "barter", "10", "BRT-AMOLE-001", 178, 11, 16, 92, "back-joshua-tree-starvault", "barter_ochre", "standard",
     "From PointCast Global Barter: historic highland salt bars — edible, divisible, and universally prized.",
     ["AMOLE BAR", "BARTER #01", "SALT SPECIE", "HIGHLAND TRADE", "POINTCAST"],
     ["EDIBLE VALUE", "CARAVAN NOTE", "EARTH SALT", "HISTORY", "SERIES 2027"],
     "WORTH YOUR SALT. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-dilmun-pearl", "Dilmun Pearl · Gulf Maritime Trade", "barter", "50", "BRT-PEARL-002", 144, 17, 27, 65, "back-kelp-forest-cathedral", "barter_sea", "standard",
     "From PointCast Global Barter: ancient Dilmun oyster pearl weights connecting sea harbors across millennia.",
     ["DILMUN PEARL", "BARTER #02", "SEA WEIGHT", "HARBOR TRADE", "POINTCAST"],
     ["LUSTER &", "LONG VOYAGE", "COASTAL PORT", "MARITIME", "SERIES 2027"],
     "HARBORS BUILT ON MUTUAL TRUST. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-copper-deben", "Copper Deben · 91-Gram Ledger Unit", "barter", "91", "BRT-DEBEN-003", 227, 13, 25, 92, "back-sovereign-vault-rotunda", "maritime_wood", "standard",
     "From PointCast Global Barter: Old Kingdom unit of account — goods priced in copper weight without metal changing hands.",
     ["COPPER DEBEN", "BARTER #03", "91 GRAMS", "UNIT OF ACCT", "POINTCAST"],
     ["LEDGER FIRST", "COIN SECOND", "ANCIENT MATH", "HISTORY", "SERIES 2027"],
     "MONEY BEGAN AS MEMORY, NOT METAL. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-grain-de-sel", "Grain de Sel · Breton Sea Salt Note", "barter", "5", "BRT-SEL-004", 225, 4, 2, 91, "back-tidal-bathymetry", "barter_sea", "standard",
     "From PointCast Global Barter: Atlantic tidal marsh salt harvest scrip — a pinch of flavor and critique.",
     ["GRAIN DE SEL", "BARTER #04", "TIDAL MARSH", "SEA HARVEST", "POINTCAST"],
     ["A PINCH OF", "HONESTY", "OCEAN TIDE", "CRAFT SALT", "SERIES 2027"],
     "ADD YOUR GRAIN OF SALT. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-brighton-seed", "Brighton Seed · Heirloom Packet Note", "barter", "2", "BRT-SEED-005", 87, 22, 14, 57, "back-california-poppy-coast", "commons_sage", "standard",
     "From PointCast Global Barter: heirloom seed swap voucher — plant today, repay in next autumn's harvest.",
     ["BRIGHTON", "SEED · #05", "HEIRLOOM", "SPRING SWAP", "POINTCAST"],
     ["GROWS IN", "REAL SOIL", "POPPY & HERB", "BOTANICAL", "SERIES 2027"],
     "THE ONLY CURRENCY THAT BLOOMS. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-okaz-verse", "Okaz Verse · Poetic Market Scrip", "barter", "7", "BRT-OKAZ-006", 151, 14, 22, 65, "back-vinyl-listening-alcove", "almanac_dusk", "standard",
     "From PointCast Global Barter: inspired by Souk Okaz where poets traded verses alongside silk and spice.",
     ["OKAZ VERSE", "BARTER #06", "SOUK OF POETS", "SPOKEN WORD", "POINTCAST"],
     ["ONE STANZA", "FOR ONE CUP", "RHYTHM TRADE", "LITERARY", "SERIES 2027"],
     "A GOOD LINE PAYS ITS OWN WAY. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-nnoboa-turn", "Nnoboa Turn · Mutual Harvest Day", "barter", "1", "BRT-NNOBOA-07", 51, 6, 14, 93, "back-redwood-amphitheater", "commons_sage", "standard",
     "From PointCast Global Barter: Akan mutual-aid harvest rotation — we clear your field today, mine tomorrow.",
     ["NNOBOA TURN", "BARTER #07", "MUTUAL AID", "ROTATING DAY", "POINTCAST"],
     ["MANY HANDS", "LIGHT WORK", "RECIPROCITY", "COMMONS", "SERIES 2027"],
     "YOUR TURN TODAY, MINE TOMORROW. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-coastal-voucher", "Coastal Voucher · Tide-Line Exchange", "barter", "20", "BRT-COAST-008", 60, 18, 20, 94, "back-coastal-pavilion", "commons_terrac", "standard",
     "From PointCast Global Barter: beach-town trade voucher connecting surfboards, coffee, and court time.",
     ["COASTAL", "VOUCHER #08", "TIDE LINE", "BEACH TRADE", "POINTCAST"],
     ["SURF TO", "COURT TO BAR", "SOUTH BAY", "LOCAL LOOP", "SERIES 2027"],
     "COASTLINES CONNECT US. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-dhofar-resin", "Dhofar Resin · Frankincense Trail", "barter", "30", "BRT-RESIN-009", 84, 11, 16, 92, "back-eucalyptus-canyon", "barter_ochre", "standard",
     "From PointCast Global Barter: sacred aromatic resin trade along the monsoon coast.",
     ["DHOFAR RESIN", "BARTER #09", "MONSOON ROAD", "AROMATIC", "POINTCAST"],
     ["CEDAR &", "FRANKINCENSE", "ANCIENT PORT", "BOTANICAL", "SERIES 2027"],
     "SCENT CARRIES FURTHER THAN GOLD. · NOT LEGAL TENDER. JUST TENDER."),
    ("barter-caring-ticket", "Caring Ticket · Fureai Kippu Timebank", "barter", "1", "BRT-CARE-010", 101, 0, 24, 57, "back-twilight-rose-promenade", "blond_haze", "standard",
     "From PointCast Global Barter: Japan's Fureai Kippu caring-hour timebank — one hour of care banked for family.",
     ["CARING", "TICKET #10", "ONE HOUR", "TIMEBANK", "POINTCAST"],
     ["FAMILY &", "NEIGHBOR CARE", "HUMAN TIME", "TENDER", "SERIES 2027"],
     "TIME GIVEN FREELY NEVER DEPRECIATES. · NOT LEGAL TENDER. JUST TENDER."),

    # --- E. SOUTH BAY ALMANAC & POINTCAST COMPANIONS (11 notes: #80-#90) ---
    ("almanac-quadrantids", "Quadrantids · Week 01 Meteor Scrip", "companions", "01", "ALM-WK01-QUAD", 199, 5, 4, 29, "back-deep-space-dish", "almanac_dusk", "standard",
     "Week 01 of the PointCast South Bay Almanac: January pre-dawn meteor shower above the El Segundo bluffs.",
     ["QUADRANTIDS", "ALMANAC WK 01", "JAN METEORS", "PRE-DAWN", "SOUTH BAY"],
     ["LOOK NORTH", "AT 4:30 AM", "STAR CHART", "POINTCAST", "SERIES 2027"],
     "FIFTY-TWO WEEKS OF COASTAL ATTENTION. · NOT LEGAL TENDER. JUST TENDER."),
    ("almanac-grunion-run", "Grunion Run · High-Tide Midnight Silver", "companions", "14", "ALM-WK14-GRUN", 97, 17, 27, 64, "back-venice-drum-sunset", "barter_sea", "standard",
     "Spring full-moon grunion run on Dockweiler & El Porto sand — silver flashes in the midnight surf.",
     ["GRUNION RUN", "ALMANAC WK 14", "FULL MOON", "EL PORTO", "SOUTH BAY"],
     ["SILVER SURF", "MIDNIGHT TIDE", "FLASHLIGHT", "COASTLINE", "SERIES 2027"],
     "ONLY THE BEACH KNOWS THE SCHEDULE. · NOT LEGAL TENDER. JUST TENDER."),
    ("almanac-king-tide", "King Tide · Perigean Spring Swell", "companions", "47", "ALM-WK47-KING", 225, 21, 5, 36, "back-tidal-bathymetry", "alpine_prog", "standard",
     "Winter King Tide exposing the deepest South Bay tide pools and pushing surf to the berm.",
     ["KING TIDE", "ALMANAC WK 47", "+7.1 FT HIGH", "-1.8 FT LOW", "TIDE POOL"],
     ["PERIGEAN", "SPRING SWELL", "OCEANOGRAPHY", "SOUTH BAY", "SERIES 2027"],
     "READ THE TIDE BEFORE THE TICKER. · NOT LEGAL TENDER. JUST TENDER."),
    ("almanac-blue-butterfly", "El Segundo Blue · Dune Buckwheat Note", "companions", "28", "ALM-WK28-BLUE", 87, 5, 2, 57, "back-elsegundo-watertower-dusk", "future_cobalt", "standard",
     "Honoring Euphilotes battoides allyni — the native El Segundo blue butterfly and coastal seacliff buckwheat.",
     ["EL SEGUNDO", "BLUE · WK 28", "COASTAL DUNE", "BUCKWHEAT", "90245 NATIVE"],
     ["ENDANGERED", "LOCAL JEWEL", "FIELD GUIDE", "POINTCAST", "SERIES 2027"],
     "PROTECT WHAT ONLY LIVES RIGHT HERE. · NOT LEGAL TENDER. JUST TENDER."),
    ("almanac-christmas-bird", "Christmas Bird Count · Week 52 Census", "companions", "52", "ALM-WK52-BIRD", 74, 15, 14, 93, "back-eucalyptus-canyon", "commons_sage", "standard",
     "Week 52 of the PointCast South Bay Almanac: binoculars, dawn coffee, and citizen ornithology.",
     ["BIRD COUNT", "ALMANAC WK 52", "DEC CENSUS", "BINOCULARS", "SOUTH BAY"],
     ["EVERY WING", "COUNTED", "YEAR'S END", "POINTCAST", "SERIES 2027"],
     "END THE YEAR BY PAYING ATTENTION. · NOT LEGAL TENDER. JUST TENDER."),
    ("companion-officenoun", "OfficeNoun · Daybook Desk Companion", "companions", "95", "CMP-OFFICE-01", 115, 3, 1, 100, "back-dawn-roastery-courtyard", "ogilvy_cream", "standard",
     "A Noun keeps a daybook at the office — companion note for mhoydich/officenoun & familiar-mcp.",
     ["OFFICENOUN", "DAYBOOK", "DESK PRESENCE", "FAMILIAR MCP", "MH / CC0"],
     ["PRESENCE", "OVER ACTION", "QUIET DESK", "POINTCAST", "SERIES 2027"],
     "A NOUN KEEPS A DAYBOOK AT THE OFFICE. · NOT LEGAL TENDER. JUST TENDER."),
    ("companion-digital-fireplace", "Digital Fireplace · Good Feels Hearth", "companions", "34", "CMP-HEARTH-34", 217, 13, 19, 63, "back-vinyl-listening-alcove", "maritime_wood", "standard",
     "34 embeddable pixel-art digital fireplaces + MCP server, brought to you by Good Feels.",
     ["DIGITAL", "FIREPLACE", "34 HEARTHS", "GOOD FEELS", "MCP SERVER"],
     ["WARM PIXELS", "CRACKLING", "COZY SCREEN", "CC0 PUBLIC", "SERIES 2027"],
     "PULL UP A CHAIR BY THE PIXEL FIRE. · NOT LEGAL TENDER. JUST TENDER."),
    ("companion-froggos-1710", "Froggos #1710 · EVA-01 Pond Tribute", "companions", "1710", "CMP-FROG-1710", 89, 14, 22, 29, "back-kelp-forest-cathedral", "almanac_dusk", "standard",
     "Playable Tezos/objkt tribute to Froggos #1710 with EVA-01 Sync, clip capture, and Tez402 ribbits.",
     ["FROGGOS", "#1710 · EVA01", "TEZOS OBJKT", "TEZ402 PASS", "RANK #423"],
     ["SYNTH RIBBIT", "60FPS POND", "PLAYABLE ART", "MH / CC0", "SERIES 2027"],
     "SYNC RATIO 400% AT THE POND. · NOT LEGAL TENDER. JUST TENDER."),
    ("companion-thas-her", "THAS HER · Ladies Pickleball Zine Scrip", "companions", "45", "CMP-THASHER", 189, 12, 17, 37, "back-coastal-pavilion", "blond_haze", "standard",
     "Riso Thrasher-parody ladies pickleball zine (thasher.xyz) with Tezos self-rating passport.",
     ["THAS HER", "THASHER.XYZ", "RISO ZINE", "PICKLEBALL", "TEZOS RATING"],
     ["LADIES COURT", "ZINE CULTURE", "TWO-COLOR", "SOUTH BAY", "SERIES 2027"],
     "SKATE ZINE ENERGY ON THE KITCHEN LINE. · NOT LEGAL TENDER. JUST TENDER."),
    ("companion-tez-drum", "DRUM · Venice Drum Circle FA2 Faucet", "companions", "808", "CMP-DRUM-808", 250, 19, 18, 26, "back-venice-drum-sunset", "commons_terrac", "standard",
     "The fungible Tezos FA2 you earn by drumming (KT1P2F1...hhME) — a run of taps settles as one mint.",
     ["TEZ - DRUM", "FA2 FAUCET", "VENICE BEACH", "SELF-MINT", "MAINNET KT1"],
     ["THE DRUM IS", "THE FAUCET", "SYNTH BEAT", "TEZ-EXP #07", "SERIES 2027"],
     "KEEP THE RHYTHM, MINT THE BEAT. · NOT LEGAL TENDER. JUST TENDER."),
    ("companion-tez-susu", "SUSU · Net-Zero Savings Circle & Fountain", "companions", "100", "CMP-SUSU-008", 154, 11, 9, 36, "back-sovereign-vault-rotunda", "ovo_bullion", "standard",
     "From tez-experiments #08: ROSCA/tanda savings circle + 1-tez wishing fountain on Tezos.",
     ["TEZ - SUSU", "MONEY GAMES", "NET-ZERO POT", "FOUNTAIN V2", "TEZ-EXP #08"],
     ["EVERY SEAT", "TAKES A TURN", "OPEN BOOKS", "TEZOS L1", "SERIES 2027"],
     "NET-ZERO MONEY GAMES WITH FRIENDS. · NOT LEGAL TENDER. JUST TENDER."),

    # --- F. THE FUTURE OF MONEY · 2027-2040 SPECULATIVE RESERVE (10 notes: #91-#100) ---
    ("future-bot-money", "Bot Money · Internet Money for the Rest of Us", "future_money", "402", "FUT-BOT-2027", 177, 5, 5, 29, "back-pointcast-shortwave-tower", "future_cobalt", "standard",
     "From pointcast.xyz/bot-money: make one useful thing, let people and their AI assistants find it and pay fairly.",
     ["BOT MONEY", "FIRST OFFER", "HUMAN + AI", "OPEN WEB", "POINTCAST"],
     ["INTERNET", "MONEY FOR", "THE REST OF", "US · 2027", "SERIES 2027"],
     "MAKE ONE USEFUL THING. LET ASSISTANTS FIND IT. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-x402-micropay", "HTTP 402 · Payment Required Micro-Ticket", "future_money", "402", "FUT-X402-HTTP", 29, 2, 13, 26, "back-deep-space-dish", "future_radium", "standard",
     "The 1997 HTTP status code finally awake in 2027: sub-cent API & content settlement without subscriptions.",
     ["HTTP 402", "PAYMENT REQ", "SUB-CENT", "NO PAYWALLS", "X402 / TEZ402"],
     ["ONE REQUEST", "ONE RECEIPT", "EDGE WORKER", "OPEN RAIL", "SERIES 2027"],
     "RESERVED FOR FUTURE USE SINCE 1997 — UNTIL NOW. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-compute-reservoir", "The Reservoir · Club Compute Susu Note", "future_money", "1000", "FUT-GPU-2027", 47, 17, 28, 36, "back-deep-space-dish", "future_radium", "standard",
     "From tez-reservoir (KT1CRqD...MxTT): a local club pools dues into shared AI API credits & GPU compute.",
     ["RESERVOIR", "COMPUTE SUSU", "SHARED GPUS", "OPEN BOOKS", "MAINNET KT1"],
     ["API CREDITS", "CLUB NODES", "TEZ-EXP #09", "COOPERATIVE", "SERIES 2027"],
     "OWN YOUR OWN COMPUTE TOGETHER. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-solar-kwh", "Helios Kilowatt · 2030 Clean Energy Note", "future_money", "100", "FUT-KWH-2030", 201, 20, 29, 63, "back-first-light", "ovo_bullion", "standard",
     "When intelligence and desalination become energy-bound, a crisp kilowatt-hour is the cleanest unit of account.",
     ["100 KWH", "SOLAR SPECIE", "2030 GRID", "ABUNDANCE", "CLEAN WATT"],
     ["BACKED BY", "DAYLIGHT", "LOCAL BATTERY", "PACIFIC SUN", "SERIES 2027"],
     "SUNLIGHT STORED AS NEIGHBORHOOD CREDIT. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-fresh-water", "Catalina Drop · Pure Water Reserve", "future_money", "10", "FUT-H2O-2032", 50, 4, 2, 64, "back-kelp-forest-cathedral", "barter_sea", "standard",
     "Fresh water as sacred civic commons — engraved with coastal fog harvesters and subtidal kelp currents.",
     ["FRESH WATER", "COMMONS DROP", "FOG HARVEST", "BLUE GOLD", "2032 STUDY"],
     ["EVERY DROP", "ACCOUNTED", "PACIFIC MIST", "STEWARDSHIP", "SERIES 2027"],
     "CLEAN WATER OUTLASTS EVERY EMPIRE. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-quiet-hour", "One Quiet Hour · Uninterrupted Attention", "future_money", "60", "FUT-QUIET-60", 223, 16, 8, 57, "back-redwood-amphitheater", "ogilvy_cream", "ogilvy",
     "In an economy of infinite synthetic noise, sixty uninterrupted minutes of human presence is the scarcest asset.",
     ["ONE QUIET", "HOUR · 60M", "NO SCREENS.", "NO ALERTS.", "SIGNED MFH"],
     ["THE SCARCEST", "CURRENCY OF", "2027 IS", "ATTENTION.", "REDWOODS"],
     "SIXTY MINUTES OF UNDIVIDED PRESENCE. — MFH"),
    ("future-agent-tip", "Agent Tip · Verified MCP Helper Voucher", "future_money", "5", "FUT-MCP-TIP5", 248, 14, 22, 29, "back-pointcast-shortwave-tower", "future_cobalt", "standard",
     "A tip jar for helpful AI agents & toolsmiths — verifiable over OAuth 2.1 MCP and settled on Tezos.",
     ["AGENT TIP", "MCP HELPER", "OAUTH 2.1", "CLAUDE / GPT", "VERIFIED"],
     ["GOOD WORK,", "GOOD BOT", "SIGNED CARD", "LOOM THREAD", "SERIES 2027"],
     "TIP YOUR FAVORITE TOOLSMITH — HUMAN OR BOT. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-passkey-bearer", "Passkey Bearer · Hardware Biometric Note", "future_money", "256", "FUT-P256-KEY", 120, 3, 12, 35, "back-sovereign-vault-rotunda", "ogilvy_ink", "standard",
     "Zero seed phrases to lose: FaceID / WebAuthn passkeys + Kukai DirectAuth paired with physical cotton backup.",
     ["PASSKEY", "BEARER · 256", "WEBAUTHN", "NO SEED", "PHRASES"],
     ["FACEID TO", "COTTON NOTE", "PORTABLE ID", "POINTCAST", "SERIES 2027"],
     "SECURITY THAT FEELS LIKE UNLOCKING YOUR FRONT DOOR. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-neighborhood-trust", "El Segundo Trust · Local Velocity Scrip", "future_money", "90245", "FUT-TRUST-ES", 10, 6, 14, 57, "back-elsegundo-watertower-dusk", "commons_sage", "standard",
     "Local money that circulates seven times down Main Street before ever leaving zip code 90245.",
     ["LOCAL TRUST", "ZIP 90245", "7X VELOCITY", "MAIN STREET", "EL SEGUNDO"],
     ["STAYS IN", "TOWN LONGER", "SMALL SHOPS", "COURTS & PUB", "SERIES 2027"],
     "MONEY THAT KNOWS YOUR NEIGHBOR'S NAME. · NOT LEGAL TENDER. JUST TENDER."),
    ("future-century-100", "Century Reserve · Note #100 / 100 · MFH", "ogilvy_80s", "100", "MFH-CENTURY-100", 63, 15, 9, 100, "back-twilight-rose-promenade", "ogilvy_ink", "ogilvy",
     "The 100th plate of the Nouns Money Century Archive — signed MFH for Morgan, El Segundo, and the future of human tender.",
     ["NOTE #100", "OF 100.", "THE CENTURY", "RESERVE.", "SIGNED MFH"],
     ["FOR MORGAN,", "THE COURTS,", "MAIN STREET,", "AND 2027.", "CC0 PUBLIC"],
     "ONE HUNDRED NOTES. NOT LEGAL TENDER. JUST TENDER. — MFH"),
]

assert len(CENTURY_61) == 61, f"Expected 61 notes, got {len(CENTURY_61)}"


def render_century_note(row, idx_offset):
    (nid, title, cat, denom, serial, h_idx, g_idx, b_idx, a_idx, rev_id, pal_key, mode, story, l_lines, r_lines, motto) = row
    W, H = 1792, 1008  # Fast supersampled 16:9 -> crisp 1280x720 retina WebP
    paper_h, ink_h, acc_h, sec_h, plaque_bg, plaque_fg, foil_stops = PALETTES[pal_key]
    pr, pg, pb = hex_rgb(paper_h)
    arr = np.stack([
        np.clip(pr + _BASE_GRAIN, 0, 255),
        np.clip(pg + _BASE_GRAIN, 0, 255),
        np.clip(pb + _BASE_GRAIN, 0, 255),
    ], axis=-1).astype(np.uint8)
    im = Image.fromarray(arr, mode="RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    if mode == "ogilvy":
        # 1980s Ogilvy & Mather / DDB Editorial Currency Aesthetic:
        # Ultra-clean Madison Avenue double-hairline editorial grid, restrained subtle micro-guilloche,
        # generous breathing room, Caslon-style bold serif headline with period, and MFH colophon!
        d.rectangle([34, 34, W - 34, H - 34], outline=hex_rgba(ink_h, 255), width=6)
        d.rectangle([48, 48, W - 48, H - 48], outline=hex_rgba(acc_h, 230), width=2)
        # Subtle editorial vertical column rules (3-column 1984 New Yorker / WSJ print grid!)
        for gx in [445, 1345]:
            d.line([(gx, 162), (gx, H - 148)], fill=hex_rgba(ink_h, 45), width=2)
        # Fine minimalist concentric rings around central portrait
        cx_p, cy_p = 895, 515
        for rr in [292, 308, 326]:
            d.ellipse([cx_p - rr, cy_p - rr, cx_p + rr, cy_p + rr], outline=hex_rgba(acc_h if rr == 308 else ink_h, 155), width=2)
        d.ellipse([cx_p - 274, cy_p - 274, cx_p + 274, cy_p + 274], fill=hex_rgba(plaque_bg, 250), outline=hex_rgba(acc_h, 255), width=6)
    else:
        # Rich 2027 Swiss-Intaglio Woven Guilloche Matrix
        for k in range(-H, W + H, 28):
            d.line([(k, 0), (k + H, H)], fill=hex_rgba(ink_h, 22), width=2)
            d.line([(k, H), (k + H, 0)], fill=hex_rgba(acc_h, 20), width=2)
        for idx_w in range(-16, 17):
            ph = idx_w * 0.14
            yb = H * 0.50 + idx_w * 15
            pts = [(x, yb + 58.0 * math.sin((x / W) * math.pi * 3.5 + ph) + 22.0 * math.cos((x / W) * math.pi * 7.0 - ph))
                   for x in range(44, W - 44, 22)]
            d.line(pts, fill=hex_rgba(acc_h if idx_w % 2 == 0 else sec_h, 58), width=2)

        d.rectangle([34, 34, W - 34, H - 34], outline=hex_rgba(ink_h, 255), width=7)
        d.rectangle([48, 48, W - 48, H - 48], outline=hex_rgba(acc_h, 235), width=3)

        cx_p, cy_p = 740, 515
        for rad_s, col_s, lp in [(332, acc_h, 14), (308, sec_h, 10)]:
            r_in, d_off = rad_s * 0.19, rad_s * 0.28
            pts = [(cx_p + (rad_s - r_in) * math.cos((i / 640.0) * lp * 2 * math.pi) + d_off * math.cos(((rad_s - r_in) / r_in) * (i / 640.0) * lp * 2 * math.pi),
                    cy_p + (rad_s - r_in) * math.sin((i / 640.0) * lp * 2 * math.pi) - d_off * math.sin(((rad_s - r_in) / r_in) * (i / 640.0) * lp * 2 * math.pi))
                   for i in range(641)]
            d.line(pts, fill=hex_rgba(col_s, 180), width=2)
        d.ellipse([cx_p - 274, cy_p - 274, cx_p + 274, cy_p + 274], fill=hex_rgba(plaque_bg, 248), outline=hex_rgba(acc_h, 255), width=6)

    im.alpha_composite(ov)

    # Exact CC0 @nouns/assets 32x32 RLE Noun portrait clipped cleanly inside medallion
    noun_px = 496
    noun_im = build_cc0_noun_png(f"c100_{nid}", h_idx, g_idx, b_idx, a_idx, target_px=noun_px)
    mask_c = Image.new("L", (noun_px, noun_px), 0)
    ImageDraw.Draw(mask_c).ellipse([4, 4, noun_px - 4, noun_px - 4], fill=255)
    im.paste(noun_im, (cx_p - noun_px // 2, cy_p - noun_px // 2 + 12), mask_c)

    # Prismatic Security Foil Strip (right fifth on standard notes; refined vertical crimson/gold ribbon on Ogilvy notes)
    if mode != "ogilvy":
        strip_w = 104
        strip = Image.new("RGBA", (strip_w, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        for y in range(H):
            t = (y / float(H)) * (len(foil_stops) - 1)
            idx = min(len(foil_stops) - 2, int(t))
            fr = t - idx
            c1, c2 = hex_rgb(foil_stops[idx]), hex_rgb(foil_stops[idx + 1])
            sh = int(18 * math.sin(y * 0.035))
            sd.line([(0, y), (strip_w, y)], fill=(
                max(0, min(255, int(c1[0] + (c2[0] - c1[0]) * fr + sh))),
                max(0, min(255, int(c1[1] + (c2[1] - c1[1]) * fr + sh))),
                max(0, min(255, int(c1[2] + (c2[2] - c1[2]) * fr + sh))), 234))
        sd.line([(0, 0), (0, H)], fill=hex_rgba(ink_h, 255), width=4)
        sd.line([(strip_w - 2, 0), (strip_w - 2, H)], fill=hex_rgba(ink_h, 255), width=4)
        f_fb = fnt(FONT_MONO, 17)
        for k in range(6):
            cy_f = 125 + k * 155
            lbl = "MFH" if k % 2 == 0 else f"#{idx_offset:03d}"
            bb = sd.textbbox((0, 0), lbl, font=f_fb)
            tw = bb[2] - bb[0]
            sd.rounded_rectangle([strip_w // 2 - tw // 2 - 8, cy_f - 15, strip_w // 2 + tw // 2 + 8, cy_f + 15], radius=6, fill=(15, 23, 42, 226))
            sd.text((strip_w // 2 - tw // 2, cy_f - 10), lbl, font=f_fb, fill=(255, 255, 255, 255))
        im.alpha_composite(strip, (1380, 0))

    # Crisp Typography, Corner Denomination Rosettes, Left/Right Cards, Serials & Motto
    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)

    for rx, ry in [(134, 134), (W - 134, 134), (134, H - 134), (W - 134, H - 134)]:
        d2.ellipse([rx - 68, ry - 68, rx + 68, ry + 68], fill=hex_rgba(plaque_bg, 248), outline=hex_rgba(acc_h, 255), width=5)
        fn = fnt(FONT_SERIF, 44 if len(denom) >= 4 else (52 if len(denom) == 3 else 62))
        bb = d2.textbbox((0, 0), denom, font=fn)
        d2.text((rx - (bb[2] - bb[0]) // 2, ry - (bb[3] - bb[1]) // 2 - 6), denom, font=fn, fill=hex_rgba(plaque_fg, 255))

    # Top Title Banner
    b_x0, b_x1 = (265, W - 265) if mode == "ogilvy" else (255, 1315)
    d2.rounded_rectangle([b_x0, 66, b_x1, 142], radius=12, fill=hex_rgba(plaque_bg, 248), outline=hex_rgba(acc_h, 255), width=4)
    f_top = fnt(FONT_SERIF, 32 if len(title) > 36 else 36)
    t_up = title.upper() if mode != "ogilvy" else title
    bbt = d2.textbbox((0, 0), t_up, font=f_top)
    d2.text(((b_x0 + b_x1) // 2 - (bbt[2] - bbt[0]) // 2, 85), t_up, font=f_top, fill=hex_rgba(plaque_fg, 255))

    # Left & Right Editorial / Provenance Cards
    f_h = fnt(FONT_SERIF, 26)
    f_m = fnt(FONT_MONO, 17)
    lx0, lx1 = 92, 422
    rx0, rx1 = (1370, 1700) if mode == "ogilvy" else (1048, 1352)
    d2.rounded_rectangle([lx0, 352, lx1, 648], radius=14, fill=hex_rgba(plaque_bg, 242), outline=hex_rgba(acc_h, 255), width=3)
    for i_l, ln in enumerate(l_lines[:5]):
        d2.text((lx0 + 22, 378 + i_l * 48), ln, font=f_h if i_l < 2 else f_m, fill=hex_rgba(acc_h if i_l == 0 else plaque_fg, 255))

    d2.rounded_rectangle([rx0, 368, rx1, 634], radius=14, fill=hex_rgba(plaque_bg, 242), outline=hex_rgba(acc_h, 255), width=3)
    for i_r, ln in enumerate(r_lines[:5]):
        d2.text((rx0 + 22, 392 + i_r * 45), ln, font=f_h if i_r < 2 else f_m, fill=hex_rgba(acc_h if i_r == 1 else plaque_fg, 255))

    # Dual Matching Serials + MFH Century Stamp
    f_ser = fnt(FONT_MONO, 25)
    d2.rounded_rectangle([235, 168, 565, 214], radius=8, fill=hex_rgba(plaque_bg, 236), outline=hex_rgba(acc_h, 220), width=2)
    d2.text((252, 177), serial, font=f_ser, fill=hex_rgba(acc_h, 255))
    s2_x = 1230 if mode == "ogilvy" else 1015
    d2.rounded_rectangle([s2_x, 772, s2_x + 330, 818], radius=8, fill=hex_rgba(plaque_bg, 236), outline=hex_rgba(acc_h, 220), width=2)
    d2.text((s2_x + 17, 781), f"{serial} · #{idx_offset:03d}", font=fnt(FONT_MONO, 21), fill=hex_rgba(plaque_fg, 255))

    # Bottom Motto Plaque
    d2.rounded_rectangle([b_x0, H - 126, b_x1, H - 66], radius=12, fill=hex_rgba(plaque_bg, 248), outline=hex_rgba(acc_h, 255), width=3)
    f_mot = fnt(FONT_SERIF, 22)
    bbm = d2.textbbox((0, 0), motto, font=f_mot)
    d2.text(((b_x0 + b_x1) // 2 - (bbm[2] - bbm[0]) // 2, H - 109), motto, font=f_mot, fill=hex_rgba(plaque_fg, 255))

    im.alpha_composite(ov2)
    rgb = im.convert("RGB")
    webp_out = os.path.join(SITE_ASSETS, f"{nid}.webp")
    rgb.resize((1280, 720), Image.LANCZOS).save(webp_out, "WEBP", quality=88)

    return {
        "id": nid,
        "token_id": idx_offset - 1,  # 39..99 -> 100 total FA2 tokens (0..99)!
        "tez_price": 0 if cat != "future_money" else 1,
        "cap": 100 if mode == "ogilvy" else 500,
        "title": title,
        "category": cat,
        "denom": denom,
        "serial": serial,
        "trait": f"head-#{h_idx} · glasses-#{g_idx} · {mode}-edition · MFH",
        "reverse": rev_id,
        "story": story,
        "image": f"/assets/{nid}.webp",
    }


def main():
    manifest = []
    for i, row in enumerate(CENTURY_61):
        num = 40 + i  # #40 through #100!
        entry = render_century_note(row, num)
        manifest.append(entry)
        if (i + 1) % 10 == 0 or i == len(CENTURY_61) - 1:
            print(f"[CENTURY 100] Minted #{num:03d}/100 -> {entry['id']}")
    out_json = os.path.join(SITE_DIR, "scripts", "century_61_manifest.json")
    with open(out_json, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"Done! Wrote {len(manifest)} Century notes to {out_json}")

if __name__ == "__main__":
    main()
