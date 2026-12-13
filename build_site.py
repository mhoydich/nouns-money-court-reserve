#!/usr/bin/env python3
"""
Builds the complete Nouns Money — Court, Sanctuary & ATM Archive:
  1. catalog.json (36 CC0 Noun Obverse Notes + 18 Noggles-Free Intaglio Sanctuary Reverses + Tezos FA2 terms)
  2. 40 Bespoke 1200x630 Duplex Gallery Unfurl Shrine Cards (/assets/og/<slug>.jpg)
     for iMessage, X/Twitter, Slack, and Farcaster Frame vNext unfurls!
  3. .well-known/loom.json + unfurls.json for PointCast Loom & URL Unfurl Shrine federation
  4. TWO 300-DPI Center-Locked Duplex Print Master PDFs:
     - dist/Nouns_Money_2027_Duplex_Kinkos_300DPI.pdf (6.00" x 3.37" Collector Edition, 8 pages)
     - dist/Nouns_Money_ATM_Cassette_156x66mm_300DPI.pdf (156 x 66.3 mm = 6.14" x 2.61" Puloon LCDM / Hyosung CDU ATM Cassette Spec!)
"""
import json
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
SITE_DIR = "/home/antigravity/nouns-money-site"
ASSETS_DIR = os.path.join(SITE_DIR, "assets")
OG_DIR = os.path.join(ASSETS_DIR, "og")
DIST_DIR = os.path.join(SITE_DIR, "dist")
WELL_KNOWN_DIR = os.path.join(SITE_DIR, ".well-known")
for d in [ASSETS_DIR, OG_DIR, DIST_DIR, WELL_KNOWN_DIR]:
    os.makedirs(d, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

CATALOG = {
    "project": "Nouns Money — Court, Sanctuary, Local Scrip & ATM Archive",
    "handle": "@nounsmoneyxyz",
    "motto": "not legal tender. just tender.",
    "finishing_rule": "A note is finished when someone names who it's for.",
    "license": "CC0-1.0",
    "series": "SERIES 2027 · EL SEGUNDO & LOS ANGELES",
    "tezos": {
        "symbol": "NMONEY",
        "standard": "FA2 (TZIP-12 + TZIP-16 + TZIP-21)",
        "contract_source": "/contracts/nouns_money_fa2.py",
        "entrypoint": "mint_dedicated",
        "mainnet": "",
        "shadownet": "",
        "shadownet_rpc": "https://rpc.shadownet.teztnets.com",
        "mainnet_rpc": "https://mainnet.ecadinfra.com",
        "wallet_recommendation": "Kukai (DirectAuth Google/Apple/X -> tz2) via Beacon v4 / PointCast Auth Session Bridge",
        "loom_topic": "#nouns-money",
    },
    "style_laws": {
        "obverse_main": "Authentic 32x32 @nouns/assets CC0 RLE pixel character + square Noggles preserved at exact integer pixel scale inside mathematical spirograph guilloche, cotton/carbon weave, corner denomination rosettes, and holographic foil strip.",
        "reverse_back": "Strictly ZERO Noggles, ZERO characters, ZERO utilitarian form boxes. Fine-art steel-plate burin line-engraving of original, aspirational, emotionally moving sanctuaries with baroque jewel-framed ISO-scannable QR seal, unique serial identifier, polymer constellation window, and series stamp.",
        "duplex_geometry": "Centered 1x3 column on 8.5x11 US Letter Portrait (symmetric left/right margins) for zero-offset Long-Edge duplexing — available in 6.00x3.37 in Collector trim AND 156x66.3 mm (6.14x2.61 in) Physical ATM Cassette trim."
    },
    "reverses": [
        {"id": "back-twilight-rose-promenade", "title": "The Twenty-Year Promenade · Twilight", "serial": "MM-20YRS-FOREVER", "orientation": "horizontal", "mood": "Two intertwined Monterey cypress trees above a tranquil silver-rose horizon — dedicated to Morgan.", "image": "/assets/back-twilight-rose-promenade.webp"},
        {"id": "back-breach-horizon", "title": "The Breach in the Wall · Horizon (1979)", "serial": "NM-1979-CNUMB-622", "orientation": "horizontal", "mood": "Open stone archway beyond the masonry · distant ship smoke on the horizon & twin beams in the mist.", "image": "/assets/back-breach-horizon.webp"},
        {"id": "back-first-light", "title": "The Cathedral of First Light · 6:15 AM", "serial": "NM-2027-DAWN-001", "orientation": "horizontal", "mood": "Palladian stone colonnade arches, golden dawn sunbeams & morning dew on the baseline.", "image": "/assets/back-first-light.webp"},
        {"id": "back-marine-sanctuary", "title": "The Marine Layer Sanctuary · 10:14 PM", "serial": "NM-2027-SANCTUARY-014", "orientation": "horizontal", "mood": "One warm tungsten floodlight left on above the rolling Pacific fog bank.", "image": "/assets/back-marine-sanctuary.webp"},
        {"id": "back-echo-stage", "title": "The Midnight Soundstage · Encore", "serial": "NM-2027-STAGE-081", "orientation": "horizontal", "mood": "Chiaroscuro overhead spotlight & concentric acoustic standing waves after the crowd goes home.", "image": "/assets/back-echo-stage.webp"},
        {"id": "back-california-poppy-coast", "title": "Pacific Headlands & Wild Poppy Bluff", "serial": "NM-2027-CALIF-310", "orientation": "horizontal", "mood": "Blooming California poppies framing dramatic coastal bluffs and golden Pacific surf.", "image": "/assets/back-california-poppy-coast.webp"},
        {"id": "back-eucalyptus-canyon", "title": "The Eucalyptus Canyon Grove", "serial": "NM-2027-GROVE-961", "orientation": "horizontal", "mood": "Slanting morning sunlight through peeling-bark coastal eucalyptus trunks.", "image": "/assets/back-eucalyptus-canyon.webp"},
        {"id": "back-mosaic-hop-conservatory", "title": "The Glasshouse Hop Conservatory", "serial": "NM-2027-HOPS-140", "orientation": "horizontal", "mood": "Climbing Mosaic hop cones inside a vaulted cast-iron botanical glasshouse.", "image": "/assets/back-mosaic-hop-conservatory.webp"},
        {"id": "back-dawn-roastery-courtyard", "title": "The Seven O'Clock Pergola Courtyard", "serial": "NM-2027-CAFE-700", "orientation": "horizontal", "mood": "Rhythmic morning pergola sun-stripes and rising espresso steam arabesques.", "image": "/assets/back-dawn-roastery-courtyard.webp"},
        {"id": "back-deep-space-dish", "title": "The Coastal Telemetry Array · 33.91° N", "serial": "NM-2027-ESC-534", "orientation": "horizontal", "mood": "Parabolic radio dish aimed into concentric Polaris star-trails above coastal dunes.", "image": "/assets/back-deep-space-dish.webp"},
        {"id": "back-redwood-amphitheater", "title": "The Old-Growth Sequoia Clearing", "serial": "NM-2027-GROVE-500", "orientation": "horizontal", "mood": "Cathedral shafts of forest light descending through giant coastal redwoods.", "image": "/assets/back-redwood-amphitheater.webp"},
        {"id": "back-tidal-bathymetry", "title": "Pacific Channel Hydrographic Chart", "serial": "NM-2027-DEEP-1000", "orientation": "horizontal", "mood": "Engraved Catalina Channel isobath depth contours and 32-point compass rhumb lines.", "image": "/assets/back-tidal-bathymetry.webp"},
        {"id": "back-sovereign-vault-rotunda", "title": "The Rotunda of Quiet Promises", "serial": "NM-2027-TREAS-5000", "orientation": "horizontal", "mood": "Coffered Pantheon dome oculus pouring a single beam of light onto inlaid marble.", "image": "/assets/back-sovereign-vault-rotunda.webp"},
        {"id": "back-uncharted-atoll", "title": "The Navigator's Atoll & Sextant Rose", "serial": "NM-2027-ATOLL-777", "orientation": "horizontal", "mood": "18th-century copperplate volcanic lagoon sea chart, trade-wind hachures & meridians.", "image": "/assets/back-uncharted-atoll.webp"},
        {"id": "back-coastal-pavilion", "title": "Pacific Twilight Pavilion", "serial": "NM-2027-ES-90245", "orientation": "horizontal", "mood": "Golden-hour coastal court pavilion, palm silhouettes & water tower horizon.", "image": "/assets/back-coastal-pavilion.webp"},
        {"id": "back-celestial-prism", "title": "Celestial Observatory Nocturne", "serial": "NM-2027-LA-00108", "orientation": "horizontal", "mood": "Seven-band harmonic wave field around a quiet night observatory.", "image": "/assets/back-celestial-prism.webp"},
        {"id": "back-golden-slam", "title": "Golden Slam Astrolabe Colonnade", "serial": "GS-2027-CA-00500", "orientation": "vertical", "mood": "Sacred-geometry rose window over an aspirational palm stadium (9:16 vertical).", "image": "/assets/back-golden-slam.webp"},
        {"id": "back-champions-oculus", "title": "Champions Oculus · Vertical Tour Sanctuary", "serial": "CAPA-2027-OCULUS", "orientation": "vertical", "mood": "Zenith celestial astrolabe oculus pouring light onto a colonnaded center court (9:16 vertical).", "image": "/assets/back-champions-oculus.webp"},
        {"id": "back-elsegundo-watertower-dusk", "title": "Coastal Water Tower & Evening Dunes", "serial": "NM-2027-ES-TOWER", "orientation": "horizontal", "mood": "Riveted steel coastal water tower rising over sea-grass dunes and twilight Pacific clouds.", "image": "/assets/back-elsegundo-watertower-dusk.webp"},
        {"id": "back-pointcast-shortwave-tower", "title": "The Shortwave Broadcast Lattice · Dusk", "serial": "NM-2027-CAST-0697", "orientation": "horizontal", "mood": "Guyed shortwave mast radiating concentric skywave ionospheric arcs across the Pacific.", "image": "/assets/back-pointcast-shortwave-tower.webp"},
        {"id": "back-joshua-tree-starvault", "title": "High-Desert Yucca & Milky Way Vault", "serial": "NM-2027-MOJAVE-760", "orientation": "horizontal", "mood": "Sculpted desert Joshua tree silhouette and boulders beneath a sweeping Milky Way river of stars.", "image": "/assets/back-joshua-tree-starvault.webp"},
        {"id": "back-kelp-forest-cathedral", "title": "Catalina Kelp Forest Sunbeams", "serial": "NM-2027-KELP-033", "orientation": "horizontal", "mood": "Giant Pacific kelp columns ascending toward refracted morning ocean caustics.", "image": "/assets/back-kelp-forest-cathedral.webp"},
        {"id": "back-vinyl-listening-alcove", "title": "The Midnight Hi-Fi Listening Alcove", "serial": "NM-2027-HIFI-339", "orientation": "horizontal", "mood": "Warm walnut acoustic slats, dual multicell horn flares, and harmonic standing waves.", "image": "/assets/back-vinyl-listening-alcove.webp"},
        {"id": "back-venice-drum-sunset", "title": "Low-Tide Mirror Sand & Rhythm Circle", "serial": "NM-2027-DRUM-310", "orientation": "horizontal", "mood": "Wet low-tide beach reflecting glowing sunset clouds and concentric acoustic cadence rings.", "image": "/assets/back-venice-drum-sunset.webp"}
    ],
    "notes": [
        # Dedication & Music Tributes
        {"id": "for-morgan", "token_id": 0, "tez_price": 0, "cap": 200, "title": "Twenty Years & Counting · For Morgan", "category": "dedication", "denom": "20+", "serial": "MM-20YRS-FOREVER", "trait": "head-cherry · hip-rose noggles · heart-bling", "reverse": "back-twilight-rose-promenade", "story": "Minted for Morgan — best mixed-doubles partner in life for over 20 years.", "image": "/assets/for-morgan.webp"},
        {"id": "comfortably-numb", "token_id": 1, "tez_price": 0, "cap": 1979, "title": "Comfortably Numb · 1979 Wall Tribute", "category": "moody", "denom": "79", "serial": "PF-1979-CNUMB-622", "trait": "head-wall (#219) · red noggles · vinyl-lp", "reverse": "back-breach-horizon", "story": "Hello? Is there anybody in there? Engraved stone brick masonry, crimson calligraphy, twin stadium beams & distant ship smoke on the horizon (Spotify · 5HNCy40Ni5BZJFw1TKzRsC).", "image": "/assets/comfortably-numb.webp"},
        {"id": "phil-collins", "token_id": 2, "tez_price": 0, "cap": 500, "title": "Talk to Me · In the Air Tonight", "category": "moody", "denom": "81", "serial": "PC-1981-TALKTOME", "trait": "head-cordlessphone · smoke noggles · vinyl-lp", "reverse": "back-echo-stage", "story": "Chiaroscuro spotlight & concentric gated-reverb drum waves for late-night court conversations.", "image": "/assets/phil-collins.webp"},
        {"id": "pink-floyd", "token_id": 3, "tez_price": 0, "cap": 500, "title": "Dark Side of the Dink · Prism Edition", "category": "moody", "denom": "100", "serial": "PF-1973-2027-LA", "trait": "head-pyramid · black-rgb noggles · rainbow-steps", "reverse": "back-celestial-prism", "story": "A single white pickleball beam refracting into a 7-color woven guilloche spectrum.", "image": "/assets/pink-floyd.webp"},
        {"id": "moody-fog", "token_id": 4, "tez_price": 0, "cap": 500, "title": "Marine Layer · Last Game at 9:58 PM", "category": "moody", "denom": "50", "serial": "MDY-2158-FOG-CA", "trait": "head-moon · deep-teal noggles · dusk-gradient", "reverse": "back-marine-sanctuary", "story": "Coastal fog rolling over the fence while one warm tungsten court lamp still hums.", "image": "/assets/moody-fog.webp"},
        {"id": "moody-rain", "token_id": 5, "tez_price": 0, "cap": 500, "title": "Velvet Rain · Squeegee & Stay", "category": "moody", "denom": "20", "serial": "MDY-RAIN-0020-LA", "trait": "head-cloud · smoke noggles · rain-drops", "reverse": "back-vinyl-listening-alcove", "story": "For the crew that rolls the wet asphalt dry and plays one more to eleven.", "image": "/assets/moody-rain.webp"},
        {"id": "la-sunset", "token_id": 6, "tez_price": 0, "cap": 1000, "title": "Los Angeles · Endless Golden Hour", "category": "moody", "denom": "100", "serial": "LA-310-213-SUNSET", "trait": "head-sunset · sunset-noggles", "reverse": "back-joshua-tree-starvault", "story": "South Bay to Griffith & Mojave — 256 courts under California twilight skies.", "image": "/assets/la-sunset.webp"},
        # El Segundo, Main St. ATM & South Bay Clubs
        {"id": "atm-main-street", "token_id": 36, "tez_price": 0, "cap": 0, "title": "Main Street ATM Dispenser · Series I", "category": "clubs", "denom": "275", "serial": "ATM-275MAIN-2027", "trait": "head-vending-machine (#240) · black noggles · rainbow-walk", "reverse": "back-elsegundo-watertower-dusk", "story": "Celebrating the first physical Nouns Money Puloon LCDM dispenser — 156×66.3mm 32lb cotton notes & 80mm thermal receipts.", "image": "/assets/atm-main-street.webp"},
        {"id": "pointcast-shortwave", "token_id": 37, "tez_price": 0, "cap": 0, "title": "PointCast Shortwave & Loom Scrip", "category": "clubs", "denom": "339", "serial": "PC-LOOM-0339-ESC", "trait": "head-boombox (#20) · blue noggles · vinyl-lp", "reverse": "back-pointcast-shortwave-tower", "story": "Human + AI broadcast note linking PointCast Listening Room (0339), Shortwave, and Loom #nouns-money.", "image": "/assets/pointcast-shortwave.webp"},
        {"id": "es-clubs", "token_id": 7, "tez_price": 0, "cap": 0, "title": "El Segundo Winner & Wager Scrip", "category": "clubs", "denom": "20", "serial": "ES-90245-SMASH", "trait": "head-bear · court-green noggles · gold-ingot", "reverse": "back-coastal-pavilion", "story": "Honoring California SMASH (815 N Nash), Fenix luxury court craft, and Recreation Park Courts.", "image": "/assets/es-clubs.webp"},
        {"id": "network-es", "token_id": 8, "tez_price": 1, "cap": 534, "title": "Network El Segundo · Series I", "category": "clubs", "denom": "100", "serial": "ESC-2027-0001-MH", "trait": "head-satellite · blue noggles · 3x3-matrix", "reverse": "back-deep-space-dish", "story": "PointCast ESC #534AB7 aerospace radar & coastal grid tender (33.9192° N, 118.4165° W).", "image": "/assets/network-es.webp"},
        {"id": "pvtc", "token_id": 9, "tez_price": 0, "cap": 500, "title": "Palos Verdes Tennis Club · PVTC", "category": "clubs", "denom": "100", "serial": "PVTC-1961-PVE-CA", "trait": "head-fir · grass noggles · club-insignia", "reverse": "back-eucalyptus-canyon", "story": "Peninsula eucalyptus & Paseo del Campo heritage racquet & pickleball scrip (Est. 1961).", "image": "/assets/pvtc.webp"},
        {"id": "sbtc", "token_id": 10, "tez_price": 0, "cap": 500, "title": "South Bay Tennis & Pickleball Center", "category": "clubs", "denom": "50", "serial": "SBTC-25924-TORR", "trait": "head-gameball · blue noggles · league-stripes", "reverse": "back-california-poppy-coast", "story": "25924 Rolling Hills Rd, Torrance — 9 dedicated & 28 blended South Bay courts.", "image": "/assets/sbtc.webp"},
        # Hospitality Scrips
        {"id": "mayberry-ipa", "token_id": 11, "tez_price": 0, "cap": 0, "title": "El Segundo Brewing · Mayberry IPA Scrip", "category": "scrips", "denom": "9", "serial": "ESBC-140MAIN-72", "trait": "head-beer · honey noggles · mosaic-hop-leaf", "reverse": "back-mosaic-hop-conservatory", "story": "140 Main St · Mosaic West Coast IPA (7.2% ABV) · Good for one cold post-match pint.", "image": "/assets/mayberry-ipa.webp"},
        {"id": "coffee-scrip", "token_id": 12, "tez_price": 0, "cap": 0, "title": "Dawn Patrol · Morning Coffee Scrip", "category": "scrips", "denom": "7", "serial": "CAFE-0700AM-ES", "trait": "head-mug · smoke noggles", "reverse": "back-dawn-roastery-courtyard", "story": "First game at 7:00 AM — runner-up buys the cortados and cold brews.", "image": "/assets/coffee-scrip.webp"},
        {"id": "happy-hour", "token_id": 13, "tez_price": 0, "cap": 0, "title": "Apres-Court · Happy Hour Tab Scrip", "category": "scrips", "denom": "25", "serial": "HH-5PM-CLUB-TAB", "trait": "head-wine · hip-rose noggles · sunset", "reverse": "back-vinyl-listening-alcove", "story": "5:00 PM sunset doubles — good for the first round at The Kitchen bar.", "image": "/assets/happy-hour.webp"},
        {"id": "good-feels", "token_id": 14, "tez_price": 0, "cap": 500, "title": "Good Feels × Good Vibes Reserve", "category": "scrips", "denom": "25", "serial": "GF-GV-500MG-CA", "trait": "head-pineapple · watermelon noggles", "reverse": "back-redwood-amphitheater", "story": "Sparkling Blood Orange & Pineapple Mango seltzer bubbles + fast-acting Good Vibes syrup waves.", "image": "/assets/good-feels.webp"},
        # Vertical 9:16 Golden Slam & CAPA 2027 Tour Bonds
        {"id": "slam-500", "token_id": 15, "tez_price": 2, "cap": 500, "title": "500 Golden Slam Reserve Bond", "category": "bonds", "denom": "500", "serial": "GS-500-040000N", "trait": "head-crown · honey noggles · gold-ingot", "reverse": "back-golden-slam", "vertical": True, "story": "Swiss-Franc vertical 9:16 championship bond with translucent polymer pickleball court window.", "image": "/assets/slam-500.webp"},
        {"id": "capa-2027", "token_id": 16, "tez_price": 2, "cap": 2027, "title": "CAPA 2027 Champions Pass & Schedule Bond", "category": "bonds", "denom": "2027", "serial": "CAPA-2027-TOC", "trait": "head-goldcoin · honey noggles · insignia", "reverse": "back-champions-oculus", "vertical": True, "story": "Full 2027 SoCal circuit: Corona · Spring · Orange County · Riverside · LA Championship · Summer · Inland Empire · TOC.", "image": "/assets/capa-2027.webp"},
        {"id": "slam-1000", "token_id": 17, "tez_price": 3, "cap": 110, "title": "1,000 Golden Pickle (11-0 Shutout Bond)", "category": "bonds", "denom": "1000", "serial": "GP-1000-1100-N", "trait": "head-pickle · red noggles · $-bling", "reverse": "back-champions-oculus", "vertical": True, "story": "Unlocked only when a team wins an official game 11-0.", "image": "/assets/slam-1000.webp"},
        {"id": "slam-777", "token_id": 18, "tez_price": 2, "cap": 777, "title": "777 Court Sovereign (5-Win Streak Bond)", "category": "bonds", "denom": "777", "serial": "KOC-777-0005-N", "trait": "head-goldcoin · honey noggles", "reverse": "back-golden-slam", "vertical": True, "story": "Awarded for holding Court #1 for five consecutive challenge games.", "image": "/assets/slam-777.webp"},
        {"id": "slam-250", "token_id": 19, "tez_price": 1, "cap": 250, "title": "250 ATP Miracle Bounty Bond", "category": "bonds", "denom": "250", "serial": "ATP-250-0020-N", "trait": "head-flamingo · frog-green noggles", "reverse": "back-champions-oculus", "vertical": True, "story": "Minted on witness sign-off of a clean Around-The-Post winner.", "image": "/assets/slam-250.webp"},
        # Teams, Tezos Passport & Collector Worlds
        {"id": "tezos-passport", "token_id": 38, "tez_price": 0, "cap": 0, "title": "Tezos Passport · Kukai & FA2 Reserve", "category": "worlds", "denom": "402", "serial": "XTZ-FA2-TEZ402", "trait": "head-wallet (#220) · teal noggles · blue-checkers", "reverse": "back-venice-drum-sunset", "story": "The wallet is a passport — Kukai DirectAuth tz2 social login, SmartPy v0.24.1 dedicated FA2, tez-rally & Tez402.", "image": "/assets/tezos-passport.webp"},
        {"id": "the-squeeze", "token_id": 20, "tez_price": 0, "cap": 500, "title": "The Squeeze · Team Reserve Scrip", "category": "worlds", "denom": "50", "serial": "SQZ-2027-011S", "trait": "head-watermelon · yellow noggles · checkers", "reverse": "back-mosaic-hop-conservatory", "story": "Apply Kitchen Pressure — zesty citrus-watermelon intaglio compression waves.", "image": "/assets/the-squeeze.webp"},
        {"id": "team-eleven", "token_id": 21, "tez_price": 0, "cap": 1111, "title": "Team Eleven · Game Point Reserve", "category": "worlds", "denom": "11", "serial": "ELV-0011-0011-LA", "trait": "head-diamond-blue · light-grey noggles", "reverse": "back-deep-space-dish", "story": "First to Eleven, Win by Two — brushed platinum & raw T700 diagonal carbon weave.", "image": "/assets/team-eleven.webp"},
        {"id": "baddies", "token_id": 22, "tez_price": 0, "cap": 500, "title": "Baddies · LA Court Royalty Scrip", "category": "worlds", "denom": "100", "serial": "BAD-2027-LA-099", "trait": "head-cherry · hip-rose noggles · heart-bling", "reverse": "back-twilight-rose-promenade", "story": "Serve Looks, Take the Pot — Westside espresso-noir & rose-gold spirograph lacework.", "image": "/assets/baddies.webp"},
        {"id": "court-fire", "token_id": 23, "tez_price": 0, "cap": 500, "title": "Court Fire · Hands Battle Reserve", "category": "worlds", "denom": "50", "serial": "CFR-2027-999F", "trait": "head-volcano · yellow-orange noggles", "reverse": "back-echo-stage", "story": "Heat in the Kitchen — charred carbon weave & molten solar-flare lathework.", "image": "/assets/court-fire.webp"},
        {"id": "candy-crush", "token_id": 24, "tez_price": 0, "cap": 500, "title": "Sugar Crush · Sweet Spot Reserve", "category": "worlds", "denom": "25", "serial": "CND-2027-777S", "trait": "head-cotton-candy · pink-magenta noggles", "reverse": "back-california-poppy-coast", "story": "Spun-sugar cotton guilloche, translucent sour-gummy spheres, and candy-striped foil.", "image": "/assets/candy-crush.webp"},
        {"id": "treasure-ai", "token_id": 25, "tez_price": 1, "cap": 500, "title": "Treasure Island × Frontier AI Doubloon", "category": "worlds", "denom": "500", "serial": "TI-AI-2027-CA", "trait": "head-pirateship · honey noggles · gold-anchor", "reverse": "back-uncharted-atoll", "story": "X Marks the Kitchen — nautical chart engraved with Antigravity, Claude, and ChatGPT navigator houses.", "image": "/assets/treasure-ai.webp"},
        # Heavy Money Bankrolls
        {"id": "whale-1000", "token_id": 26, "tez_price": 2, "cap": 250, "title": "1,000 Pacific Whale Bankroll", "category": "bankroll", "denom": "1000", "serial": "WHALE-1000-STACK", "trait": "head-whale-alive · fullblack noggles · $-bling", "reverse": "back-kelp-forest-cathedral", "story": "Abyssal emerald-black high-roller stack backed by Catalina Kelp Forest Sunbeams.", "image": "/assets/whale-1000.webp"},
        {"id": "safe-5000", "token_id": 27, "tez_price": 3, "cap": 100, "title": "5,000 Iron Vault Safe Reserve", "category": "bankroll", "denom": "5000", "serial": "VAULT-5000-BULLION", "trait": "head-wallsafe · honey noggles · gold-ingot", "reverse": "back-tidal-bathymetry", "story": "Gunmetal steel & 24K bullion combination escrow locked until match point.", "image": "/assets/safe-5000.webp"},
        {"id": "treasury-10000", "token_id": 28, "tez_price": 5, "cap": 50, "title": "10,000 Grand Radium Treasury", "category": "bankroll", "denom": "10000", "serial": "TREAS-10000-RADIUM", "trait": "head-bank · red noggles · chain-logo", "reverse": "back-sovereign-vault-rotunda", "story": "Uranium-green radium security threads & sovereign 24K marble engraving.", "image": "/assets/treasury-10000.webp"},
        # Core 1-100 Court Denominations
        {"id": "dink-100", "token_id": 29, "tez_price": 1, "cap": 0, "title": "100 Sovereign Pickle Reserve", "category": "core", "denom": "100", "serial": "PB-100-CC0-001", "trait": "head-pickle · red noggles · $-bling", "reverse": "back-sovereign-vault-rotunda", "story": "Crossed raw T700 woven carbon paddles & golden pickle centerpiece.", "image": "/assets/dink-100.webp"},
        {"id": "dink-50", "token_id": 30, "tez_price": 0, "cap": 0, "title": "50 Speed-Up Lightning Banger", "category": "core", "denom": "50", "serial": "PB-050-050-050", "trait": "head-lightning-bolt · black-rgb noggles", "reverse": "back-echo-stage", "story": "Volt-yellow shockwave guilloche for fast hands at the NVZ line.", "image": "/assets/dink-50.webp"},
        {"id": "dink-20", "token_id": 31, "tez_price": 0, "cap": 0, "title": "20 Around-The-Post Flamingo", "category": "core", "denom": "20", "serial": "ATP-020-CC0-20N", "trait": "head-flamingo · green noggles · sun-tee", "reverse": "back-california-poppy-coast", "story": "Terracotta clay & coastal teal curving around the net post.", "image": "/assets/dink-20.webp"},
        {"id": "dink-10", "token_id": 32, "tez_price": 0, "cap": 0, "title": "10 The Kitchen · Non-Volley Zone", "category": "core", "denom": "10", "serial": "NVZ-2027-010K", "trait": "head-chefhat · orange noggles · checks", "reverse": "back-dawn-roastery-courtyard", "story": "Stay Out of the Kitchen — chef-hat CC0 Noun over baseline geometry.", "image": "/assets/dink-10.webp"},
        {"id": "dink-5", "token_id": 33, "tez_price": 0, "cap": 0, "title": "5 Erne Tiger · Woolweave", "category": "core", "denom": "5", "serial": "PB-005-00005N", "trait": "head-tiger · blue noggles · woolweave", "reverse": "back-coastal-pavilion", "story": "Tournament cobalt blue & bicolor woolweave sweater.", "image": "/assets/dink-5.webp"},
        {"id": "dink-2", "token_id": 34, "tez_price": 0, "cap": 0, "title": "2 Lucky 0-0-2 Deuce Note", "category": "core", "denom": "2", "serial": "PB-002-002-002", "trait": "head-capybara · watermelon noggles", "reverse": "back-first-light", "story": "Every pickleball game begins with 0-0-2 — the lucky court two-dollar bill.", "image": "/assets/dink-2.webp"},
        {"id": "dink-1", "token_id": 35, "tez_price": 0, "cap": 0, "title": "1 Kitchen Frog · 1/n Reserve", "category": "core", "denom": "1", "serial": "PB-001-10001A", "trait": "head-frog · red noggles · 1/n", "reverse": "back-first-light", "story": "Classic emerald court single carrying the 1/n Nouns emblem.", "image": "/assets/dink-1.webp"}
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

CENTURY_MANIFEST = os.path.join(SITE_DIR, "scripts", "century_61_manifest.json")
if os.path.exists(CENTURY_MANIFEST):
    with open(CENTURY_MANIFEST) as cf:
        extra_notes = json.load(cf)
    existing_ids = {n["id"] for n in CATALOG["notes"]}
    for en in extra_notes:
        if en["id"] not in existing_ids:
            CATALOG["notes"].append(en)
    print(f"Merged Century 61 manifest -> Total catalog notes: {len(CATALOG['notes'])} | Reverses: {len(CATALOG['reverses'])}")

TREASURY_MANIFEST = os.path.join(SITE_DIR, "scripts", "treasury_equity_24_manifest.json")
if os.path.exists(TREASURY_MANIFEST):
    with open(TREASURY_MANIFEST) as tf:
        extra_te = json.load(tf)
    existing_ids = {n["id"] for n in CATALOG["notes"]}
    for en in extra_te:
        if en["id"] not in existing_ids:
            CATALOG["notes"].append(en)
    print(f"Merged Treasury & Equity 24 manifest -> Total catalog notes: {len(CATALOG['notes'])} | Reverses: {len(CATALOG['reverses'])}")

ES50_MANIFEST = os.path.join(SITE_DIR, "scripts", "es50_actuals_manifest.json")
if os.path.exists(ES50_MANIFEST):
    with open(ES50_MANIFEST) as ef:
        extra_es50 = json.load(ef)
    existing_ids = {n["id"] for n in CATALOG["notes"]}
    for en in extra_es50:
        if en["id"] not in existing_ids:
            CATALOG["notes"].append(en)
    print(f"Merged El Segundo 50 Actuals manifest -> Total catalog notes: {len(CATALOG['notes'])} | Reverses: {len(CATALOG['reverses'])}")

BICENT_MANIFEST = os.path.join(SITE_DIR, "scripts", "bicentennial_26_manifest.json")
if os.path.exists(BICENT_MANIFEST):
    with open(BICENT_MANIFEST) as bf:
        extra_200 = json.load(bf)
    existing_ids = {n["id"] for n in CATALOG["notes"]}
    for en in extra_200:
        if en["id"] not in existing_ids:
            CATALOG["notes"].append(en)
    print(f"Merged Bicentennial 26 manifest -> Total catalog notes: {len(CATALOG['notes'])} | Reverses: {len(CATALOG['reverses'])}")

with open(os.path.join(SITE_DIR, "catalog.json"), "w") as f:
    json.dump(CATALOG, f, indent=2)

# =============================================================================
# 2. GENERATE 40 BESPOKE 1200x630 DUPLEX GALLERY UNFURL SHRINE CARDS (/assets/og/)
# =============================================================================
f_kicker = ImageFont.truetype(FONT_MONO, 19)
f_title = ImageFont.truetype(FONT_SERIF, 40)
f_sub = ImageFont.truetype(FONT_SANS, 19)
f_badge = ImageFont.truetype(FONT_MONO, 22)

rev_map = {r["id"]: r for r in CATALOG["reverses"]}

def paste_tilted_card(canvas, img_path, target_w, angle_deg, pos_xy, border_hex="#fde68a"):
    src = Image.open(img_path).convert("RGBA")
    aspect = src.height / float(src.width)
    th = int(target_w * aspect)
    card = src.resize((target_w, th), Image.LANCZOS)
    # Crisp gallery border frame
    framed = Image.new("RGBA", (target_w + 12, th + 12), border_hex)
    framed.paste(card, (6, 6))
    # Drop shadow
    sh = Image.new("RGBA", (target_w + 48, th + 48), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([18, 22, target_w + 34, th + 38], radius=10, fill=(0, 0, 0, 175))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    sh.paste(framed, (18, 16), framed)
    rot = sh.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(rot, pos_xy)

def make_duplex_og_card(slug, kicker, title, subtitle, front_webp, back_webp, serial_txt, denom_txt, accent_hex="#fbbf24"):
    W, H = 1200, 630
    bg = Image.new("RGBA", (W, H), (11, 15, 23, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([240, 70, 1000, 560], fill=(245, 185, 66, 30))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(64)))
    d = ImageDraw.Draw(bg)
    d.rectangle([18, 18, W - 18, H - 18], outline=(251, 191, 36, 125), width=2)
    d.rectangle([26, 26, W - 26, H - 26], outline=(148, 163, 184, 55), width=1)

    f_path = os.path.join(SITE_DIR, front_webp.lstrip("/"))
    b_path = os.path.join(SITE_DIR, back_webp.lstrip("/"))
    f_im = Image.open(f_path)
    is_vert = f_im.height > f_im.width

    if not is_vert:
        paste_tilted_card(bg, b_path, target_w=545, angle_deg=3.5, pos_xy=(575, 165), border_hex="#94a3b8")
        paste_tilted_card(bg, f_path, target_w=585, angle_deg=-2.4, pos_xy=(52, 148), border_hex=accent_hex)
    else:
        paste_tilted_card(bg, b_path, target_w=245, angle_deg=4.5, pos_xy=(790, 122), border_hex="#94a3b8")
        paste_tilted_card(bg, f_path, target_w=260, angle_deg=-3.0, pos_xy=(545, 108), border_hex=accent_hex)

    d = ImageDraw.Draw(bg)
    d.text((48, 42), kicker, font=f_kicker, fill=(251, 191, 36, 245))
    t_disp = title if len(title) <= 44 else title[:42] + "…"
    d.text((48, 70), t_disp, font=f_title, fill=(248, 250, 252, 255))
    if is_vert:
        words = subtitle.split()
        lines, cur = [], ""
        for w in words:
            if len(cur + " " + w) <= 34:
                cur = (cur + " " + w).strip()
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        for idx_l, ln in enumerate(lines[:5]):
            d.text((48, 175 + idx_l * 30), ln, font=f_sub, fill=(203, 213, 225, 240))

    pill_txt = f"{denom_txt} UNITS"
    bb = d.textbbox((0, 0), pill_txt, font=f_badge)
    pw = bb[2] - bb[0] + 34
    d.rounded_rectangle([W - 48 - pw, 42, W - 48, 86], radius=10, fill=(30, 41, 59, 245), outline=accent_hex, width=2)
    d.text((W - 48 - pw + 17, 51), pill_txt, font=f_badge, fill=(254, 243, 199, 255))

    d.rectangle([28, H - 72, W - 28, H - 28], fill=(15, 23, 42, 242))
    d.line([(28, H - 72), (W - 28, H - 72)], fill=(251, 191, 36, 135), width=2)
    d.text((46, H - 60), f"{serial_txt} · DUPLEX EDITION", font=f_kicker, fill=(226, 232, 240, 245))
    r_txt = "@nounsmoneyxyz · not legal tender. just tender."
    bbr = d.textbbox((0, 0), r_txt, font=f_kicker)
    d.text((W - 46 - (bbr[2] - bbr[0]), H - 60), r_txt, font=f_kicker, fill=(251, 191, 36, 245))

    out_p = os.path.join(OG_DIR, f"{slug}.jpg")
    bg.convert("RGB").save(out_p, "JPEG", quality=90)

for n in CATALOG["notes"]:
    rev = rev_map.get(n["reverse"], CATALOG["reverses"][0])
    make_duplex_og_card(
        slug=n["id"],
        kicker=f"NOUNS MONEY · {n['category'].upper()} EDITION · DUPLEX",
        title=n["title"],
        subtitle=n["story"],
        front_webp=n["image"],
        back_webp=n.get("back_image", rev["image"]),
        serial_txt=n["serial"],
        denom_txt=str(n["denom"]),
    )

# 4 Hero Collection Unfurl Shrines
make_duplex_og_card(
    "og-archive", "NOUNS MONEY · SERIES 2027 COURT & SANCTUARY ARCHIVE",
    "36 CC0 Noun Notes & 18 Sanctuary Backs",
    "Real-world pickleball & local hospitality tender from El Segundo & Los Angeles.",
    "/assets/for-morgan.webp", "/assets/back-twilight-rose-promenade.webp", "SERIES-2027-CC0", "36+18"
)
make_duplex_og_card(
    "og-atm", "NOUNS MONEY ATM · ONLINE & MAIN STREET DISPENSER",
    "Name Who It's For. Pull a Crisp Note.",
    "Tactile Web Audio bill dispenser, live ECDSA signature, scannable QR reverse & thermal receipt.",
    "/assets/mayberry-ipa.webp", "/assets/back-mosaic-hop-conservatory.webp", "NM-ATM-LIVE", "ATM", "#4ade80"
)
make_duplex_og_card(
    "og-backs", "NOGGLES-FREE REVERSE ENGRAVINGS · 18 SANCTUARIES",
    "Steel-Plate Intaglio Sanctuary Backs",
    "Original, moving coastal & architectural sanctuaries with baroque ISO-scannable QR seals.",
    "/assets/comfortably-numb.webp", "/assets/back-breach-horizon.webp", "18-PLATES", "BACKS", "#38bdf8"
)
make_duplex_og_card(
    "og-tezos", "NOUNS MONEY ON TEZOS · FA2 + KUKAI + POINTCAST LOOM",
    "Kukai Sign-In, Dedicated FA2 & Loom",
    "SmartPy v0.24.1 multi-series FA2 with Kukai session bridge and Claude/ChatGPT MCP federation.",
    "/assets/network-es.webp", "/assets/back-deep-space-dish.webp", "TEZOS-FA2", "XTZ", "#a78bfa"
)
print(f"Generated {len(os.listdir(OG_DIR))} 1200x630 Duplex Unfurl Shrine cards in assets/og/!")

# =============================================================================
# 3. POINTCAST LOOM (.well-known/loom.json) & UNFURL SHRINE MANIFEST (unfurls.json)
# =============================================================================
with open(os.path.join(WELL_KNOWN_DIR, "loom.json"), "w") as f:
    json.dump({
        "schema": "pointcast.loom-peer/v1",
        "site": "Nouns Money — Court, Sanctuary & ATM Archive",
        "origin": "https://nouns-money-court-reserve.mhoydich.workers.dev",
        "atmOrigin": "https://nouns-money-atm.mhoydich.workers.dev",
        "pointcastPath": "https://pointcast.xyz/nouns-money/court-reserve/",
        "hub": "https://pointcast.xyz/loom",
        "defaultThread": "#nouns-money",
        "mcp": "https://pointcast.xyz/api/mcp",
        "channels": ["#nouns-money", "#el-segundo", "#pickleball", "#tezos"]
    }, f, indent=2)

with open(os.path.join(SITE_DIR, "unfurls.json"), "w") as f:
    shrines = [
        {
            "slug": "nouns-money-court-reserve",
            "path": "/nouns-money/court-reserve/",
            "title": "Nouns Money — 2027 Court & Sanctuary Scrip Archive",
            "description": "36 CC0 Nouns notes + 18 Noggles-free steel-engraved sanctuary backs, 300-DPI duplex PDFs, and Tezos FA2 desk.",
            "image": "/assets/og/og-archive.jpg",
            "kind": "campaign"
        },
        {
            "slug": "nouns-money-atm",
            "path": "/nouns-money/atm/",
            "title": "Nouns Money ATM — Name Who It's For & Dispense",
            "description": "Interactive Nouns Money dispenser with Web Audio rollers, custom dedication stamp, scannable QR reverse, thermal receipt & Kukai Tezos mint.",
            "image": "/assets/og/og-atm.jpg",
            "kind": "room"
        }
    ]
    for n in CATALOG["notes"]:
        shrines.append({
            "slug": f"note-{n['id']}",
            "path": f"/n/{n['id']}",
            "title": f"{n['title']} — Nouns Money",
            "description": n["story"],
            "image": f"/assets/og/{n['id']}.jpg",
            "serial": n["serial"],
            "reverse": n["reverse"],
            "kind": "page"
        })
    json.dump({"schema": "pointcast.unfurl-shrines/v2", "count": len(shrines), "shrines": shrines}, f, indent=2)

# =============================================================================
# 4. REBUILD BOTH 300-DPI DUPLEX PRINT MASTER PDFs:
#    (A) Collector 6.00" x 3.37" (1800 x 1012 px) 8-Page Edition
#    (B) Physical ATM Cassette 156 x 66.3 mm = 6.14" x 2.61" (1843 x 783 px) Puloon/Hyosung Spec!
# =============================================================================
PAGE_W, PAGE_H = 2550, 3300
f_mono = ImageFont.truetype(FONT_MONO, 23)

def crop_ticks(d, x, y, w, h):
    L, G, c = 32, 10, "#475569"
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        px = x if sx < 0 else x + w
        py = y if sy < 0 else y + h
        d.line([(px + sx * G, py), (px + sx * (G + L), py)], fill=c, width=2)
        d.line([(px, py + sy * G), (px, py + sy * (G + L))], fill=c, width=2)
    # 50 mm (591 px @ 300 DPI) calibration ruler at bottom of sheet
    d.line([(375, PAGE_H - 52), (375 + 591, PAGE_H - 52)], fill="#0f172a", width=3)
    d.line([(375, PAGE_H - 60), (375, PAGE_H - 44)], fill="#0f172a", width=3)
    d.line([(375 + 591, PAGE_H - 60), (375 + 591, PAGE_H - 44)], fill="#0f172a", width=3)
    d.text((375 + 608, PAGE_H - 64), "50.0 mm SCALE CHECK (PRINT AT 100% ACTUAL SIZE · FLIP ON LONG EDGE)", font=ImageFont.truetype(FONT_MONO, 18), fill="#334155")

def fit_cover(im, target_w, target_h):
    # Center-fit preserving clean border geometry
    return im.resize((target_w, target_h), Image.LANCZOS)

def duplex_page(img_files, header, bw=1800, bh=1012, gap=52, y_start=104):
    p = Image.new("RGB", (PAGE_W, PAGE_H), "#ffffff")
    d = ImageDraw.Draw(p)
    d.text((354, 42), header, font=f_mono, fill="#1e293b")
    x0 = (PAGE_W - bw) // 2  # Exact symmetric left/right margin for zero-offset duplex registration!
    for i, path in enumerate(img_files):
        im = Image.open(path).convert("RGB")
        if im.height > im.width:
            im = im.transpose(Image.ROTATE_90)
        im = fit_cover(im, bw, bh)
        y0 = y_start + i * (bh + gap)
        p.paste(im, (x0, y0))
        crop_ticks(d, x0, y0, bw, bh)
    return p

A = lambda name: os.path.join(ARTIFACT_DIR, name)

collector_pages = [
    # Sheet 1: Morgan + Comfortably Numb + Mayberry IPA
    duplex_page([
        A("edition_for_morgan_20_years.jpg"),
        A("edition_pink_floyd_comfortably_numb_1979.jpg"),
        A("edition_elsegundo_brewing_mayberry_ipa.jpg"),
    ], "SHEET 1 FRONT · FOR MORGAN / COMFORTABLY NUMB 1979 / MAYBERRY IPA · 100% ACTUAL SIZE"),
    duplex_page([
        A("reverse_sanctuary_twenty_year_promenade.jpg"),
        A("reverse_sanctuary_breach_horizon_1979.jpg"),
        A("reverse_sanctuary_hop_conservatory_2027.jpg"),
    ], "SHEET 1 BACK (NOGGLES-FREE STEEL INTAGLIO) · PROMENADE / BREACH HORIZON / HOP GLASSHOUSE"),
    # Sheet 2: El Segundo Clubs + Network ES + Dawn Patrol Coffee
    duplex_page([
        A("edition_elsegundo_clubs_scrip_1796913893745.jpg"),
        A("edition_network_elsegundo_1796913997343.jpg"),
        A("edition_dawn_patrol_coffee_scrip.jpg"),
    ], "SHEET 2 FRONT · EL SEGUNDO CLUBS / NETWORK EL SEGUNDO / DAWN PATROL COFFEE · 100% SIZE"),
    duplex_page([
        A("reverse_back_la_elsegundo_2027_1796913998033.jpg"),
        A("reverse_sanctuary_telemetry_array_2027.jpg"),
        A("reverse_sanctuary_dawn_courtyard_2027.jpg"),
    ], "SHEET 2 BACK (NOGGLES-FREE STEEL INTAGLIO) · PAVILION / TELEMETRY DISH / PERGOLA COURTYARD"),
    # Sheet 3: Dark Side Prism + Phil Collins Talk to Me + PVTC
    duplex_page([
        A("edition_pink_floyd_prism_1796913886490.jpg"),
        A("edition_phil_collins_talk_to_me.jpg"),
        A("edition_pvtc_palos_verdes.jpg"),
    ], "SHEET 3 FRONT · DARK SIDE PRISM / PHIL COLLINS TALK TO ME / PVTC 1961 · 100% SIZE"),
    duplex_page([
        A("reverse_back_nocturne_prism_2027.jpg"),
        A("reverse_sanctuary_echo_soundstage_2027.jpg"),
        A("reverse_sanctuary_eucalyptus_grove_2027.jpg"),
    ], "SHEET 3 BACK (NOGGLES-FREE STEEL INTAGLIO) · OBSERVATORY / SOUNDSTAGE / EUCALYPTUS GROVE"),
    # Sheet 4: 500 Golden Slam + CAPA 2027 + Treasure Island AI (with upgraded Cathedral & Oculus!)
    duplex_page([
        A("cc0_noun_dink_500_vertical_1796770477978.jpg"),
        A("edition_capa_2027_schedule_1796913876702.jpg"),
        A("edition_treasure_island_ai_2027.jpg"),
    ], "SHEET 4 FRONT · 500 GOLDEN SLAM / CAPA 2027 SCHEDULE / TREASURE ISLAND AI · 100% SIZE"),
    duplex_page([
        A("reverse_back_golden_slam_2027_1796913874364.jpg"),
        A("reverse_vertical_champions_oculus_2027.jpg"),
        A("reverse_sanctuary_first_light_2027.jpg"),
    ], "SHEET 4 BACK (NOGGLES-FREE STEEL INTAGLIO) · GOLDEN SLAM / CHAMPIONS OCULUS / FIRST LIGHT"),
]

pdf_collector = os.path.join(DIST_DIR, "Nouns_Money_2027_Duplex_Kinkos_300DPI.pdf")
collector_pages[0].save(pdf_collector, "PDF", resolution=300.0, save_all=True, append_images=collector_pages[1:])
collector_pages[0].save(os.path.join(ARTIFACT_DIR, "Nouns_Money_2027_Duplex_Kinkos_300DPI.pdf"), "PDF", resolution=300.0, save_all=True, append_images=collector_pages[1:])
print("Saved Collector 8-Page 300-DPI Duplex Master PDF:", pdf_collector)

# (B) Physical ATM Cassette Master PDF: 156.0 x 66.3 mm = 6.142" x 2.610" = 1843 x 783 px @ 300 DPI (6 Sheets = 12 Pages = 18 Duplex Notes!)
atm_pages = [
    # ATM Sheet 1: Main St ATM + Mayberry IPA + Dawn Patrol Coffee
    duplex_page([
        A("edition_main_street_atm_dispenser_2027.jpg"),
        A("edition_elsegundo_brewing_mayberry_ipa.jpg"),
        A("edition_dawn_patrol_coffee_scrip.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · PULOON LCDM / HYOSUNG CDU) · SHEET 1 FRONT", bw=1843, bh=783, gap=140, y_start=190),
    duplex_page([
        A("reverse_sanctuary_watertower_dusk_2027.jpg"),
        A("reverse_sanctuary_hop_conservatory_2027.jpg"),
        A("reverse_sanctuary_dawn_courtyard_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · 32LB COTTON OR 95GSM YUPO) · SHEET 1 BACK", bw=1843, bh=783, gap=140, y_start=190),
    # ATM Sheet 2: For Morgan + Comfortably Numb '79 + Phil Collins Talk to Me
    duplex_page([
        A("edition_for_morgan_20_years.jpg"),
        A("edition_pink_floyd_comfortably_numb_1979.jpg"),
        A("edition_phil_collins_talk_to_me.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · PULOON LCDM / HYOSUNG CDU) · SHEET 2 FRONT", bw=1843, bh=783, gap=140, y_start=190),
    duplex_page([
        A("reverse_sanctuary_twenty_year_promenade.jpg"),
        A("reverse_sanctuary_breach_horizon_1979.jpg"),
        A("reverse_sanctuary_echo_soundstage_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · 32LB COTTON OR 95GSM YUPO) · SHEET 2 BACK", bw=1843, bh=783, gap=140, y_start=190),
    # ATM Sheet 3: El Segundo Clubs + Network El Segundo + PointCast Shortwave/Loom
    duplex_page([
        A("edition_elsegundo_clubs_scrip_1796913893745.jpg"),
        A("edition_network_elsegundo_1796913997343.jpg"),
        A("edition_pointcast_shortwave_loom_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · PULOON LCDM / HYOSUNG CDU) · SHEET 3 FRONT", bw=1843, bh=783, gap=140, y_start=190),
    duplex_page([
        A("reverse_back_la_elsegundo_2027_1796913998033.jpg"),
        A("reverse_sanctuary_telemetry_array_2027.jpg"),
        A("reverse_sanctuary_shortwave_lattice_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · 32LB COTTON OR 95GSM YUPO) · SHEET 3 BACK", bw=1843, bh=783, gap=140, y_start=190),
    # ATM Sheet 4: PVTC + SBTC + Good Feels x Good Vibes
    duplex_page([
        A("edition_pvtc_palos_verdes.jpg"),
        A("edition_south_bay_tennis_center.jpg"),
        A("edition_good_feels_good_vibes_1796913881286.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · PULOON LCDM / HYOSUNG CDU) · SHEET 4 FRONT", bw=1843, bh=783, gap=140, y_start=190),
    duplex_page([
        A("reverse_sanctuary_eucalyptus_grove_2027.jpg"),
        A("reverse_sanctuary_poppy_headlands_2027.jpg"),
        A("reverse_sanctuary_redwood_clearing_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · 32LB COTTON OR 95GSM YUPO) · SHEET 4 BACK", bw=1843, bh=783, gap=140, y_start=190),
    # ATM Sheet 5: Tezos Passport + Treasure Island AI + LA Sunset
    duplex_page([
        A("edition_tezos_kukai_passport_402.jpg"),
        A("edition_treasure_island_ai_2027.jpg"),
        A("edition_los_angeles_sunset.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · PULOON LCDM / HYOSUNG CDU) · SHEET 5 FRONT", bw=1843, bh=783, gap=140, y_start=190),
    duplex_page([
        A("reverse_sanctuary_shoreline_rhythm_2027.jpg"),
        A("reverse_sanctuary_navigators_atoll_2027.jpg"),
        A("reverse_sanctuary_joshua_starvault_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · 32LB COTTON OR 95GSM YUPO) · SHEET 5 BACK", bw=1843, bh=783, gap=140, y_start=190),
    # ATM Sheet 6: 100 Pickle + 20 Flamingo + 2 Deuce (0-0-2)
    duplex_page([
        A("cc0_noun_dink_100_1796770166819.jpg"),
        A("cc0_noun_dink_20_clean_1796770194426.jpg"),
        A("cc0_noun_dink_2_1796770470234.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · PULOON LCDM / HYOSUNG CDU) · SHEET 6 FRONT", bw=1843, bh=783, gap=140, y_start=190),
    duplex_page([
        A("reverse_sanctuary_rotunda_oculus_2027.jpg"),
        A("reverse_sanctuary_kelp_cathedral_2027.jpg"),
        A("reverse_sanctuary_first_light_2027.jpg"),
    ], "ATM CASSETTE SPEC (156.0 x 66.3 mm · 32LB COTTON OR 95GSM YUPO) · SHEET 6 BACK", bw=1843, bh=783, gap=140, y_start=190),
]
pdf_atm = os.path.join(DIST_DIR, "Nouns_Money_ATM_Cassette_156x66mm_300DPI.pdf")
atm_pages[0].save(pdf_atm, "PDF", resolution=300.0, save_all=True, append_images=atm_pages[1:])
atm_pages[0].save(os.path.join(ARTIFACT_DIR, "Nouns_Money_ATM_Cassette_156x66mm_300DPI.pdf"), "PDF", resolution=300.0, save_all=True, append_images=atm_pages[1:])
print("Saved 12-Page ATM Cassette 156x66.3mm 300-DPI Duplex PDF:", pdf_atm)

# =============================================================================
# 5. TZIP-16 CONTRACT METADATA & 39 TZIP-21 TOKEN METADATA ENDPOINTS
# =============================================================================
TZ_META_DIR = os.path.join(SITE_DIR, "api", "tezos-metadata")
os.makedirs(TZ_META_DIR, exist_ok=True)
PUBLIC_ORIGIN = "https://nouns-money-court-reserve.mhoydich.workers.dev"

with open(os.path.join(TZ_META_DIR, "contract.json"), "w") as f:
    json.dump({
        "name": "Nouns Money — Court, Sanctuary & Main St. ATM Reserve",
        "description": "39 CC0 @nouns/assets obverse notes paired with 24 strictly Noggles-free steel-plate intaglio sanctuary reverses. Not legal tender. Just tender.",
        "version": "2027.4",
        "license": {"name": "CC0-1.0"},
        "authors": ["Mike Hoydich (@mhoydich)", "Nouns Money (@nounsmoneyxyz)"],
        "homepage": "https://pointcast.xyz/nouns-money/",
        "source": {"tools": ["SmartPy 0.24.1"], "location": f"{PUBLIC_ORIGIN}/contracts/nouns_money_fa2.py"},
        "interfaces": ["TZIP-012", "TZIP-016", "TZIP-021"],
        "imageUri": f"{PUBLIC_ORIGIN}/assets/og/og-archive.jpg"
    }, f, indent=2)

for n in CATALOG["notes"]:
    rev = rev_map.get(n["reverse"], CATALOG["reverses"][0])
    tid = n["token_id"]
    tzip21 = {
        "name": f"Nouns Money · {n['title']}",
        "symbol": "NMONEY",
        "decimals": 0,
        "isBooleanAmount": False,
        "shouldPreferSymbol": False,
        "description": f"{n['story']} — Paired Noggles-free sanctuary back: {rev['title']} ({rev['serial']}). {CATALOG['motto']}",
        "minter": "tz2FjJhB1gb9Xc2qNB7QgFkdBZkGCCRMxdFw",
        "creators": ["@nounsmoneyxyz", "mhoydich"],
        "rights": "CC0-1.0 (Public Domain)",
        "artifactUri": f"{PUBLIC_ORIGIN}/n/{n['id']}",
        "displayUri": f"{PUBLIC_ORIGIN}{n['image']}",
        "thumbnailUri": f"{PUBLIC_ORIGIN}/assets/og/{n['id']}.jpg",
        "reverseUri": f"{PUBLIC_ORIGIN}{rev['image']}",
        "formats": [
            {"uri": f"{PUBLIC_ORIGIN}{n['image']}", "mimeType": "image/webp", "dimensions": {"value": "720x1280" if n.get("vertical") else "1280x720", "unit": "px"}},
            {"uri": f"{PUBLIC_ORIGIN}{rev['image']}", "mimeType": "image/webp", "dimensions": {"value": "720x1280" if rev.get("orientation") == "vertical" else "1280x720", "unit": "px"}},
            {"uri": f"{PUBLIC_ORIGIN}/assets/og/{n['id']}.jpg", "mimeType": "image/jpeg", "dimensions": {"value": "1200x630", "unit": "px"}}
        ],
        "attributes": [
            {"name": "Category", "value": n["category"]},
            {"name": "Art Units", "value": str(n["denom"])},
            {"name": "Serial Prefix", "value": n["serial"]},
            {"name": "CC0 Noun Traits", "value": n["trait"]},
            {"name": "Sanctuary Reverse", "value": rev["title"]},
            {"name": "Reverse Serial", "value": rev["serial"]},
            {"name": "ATM Cassette Spec", "value": "156.0 x 66.3 mm (Puloon LCDM / Hyosung CDU)"}
        ],
        "tags": ["nouns-money", "cc0", "pickleball", "el-segundo", "pointcast", n["category"]]
    }
    with open(os.path.join(TZ_META_DIR, f"{tid}.json"), "w") as f:
        json.dump(tzip21, f, indent=2)
print(f"Generated TZIP-16 contract.json + {len(CATALOG['notes'])} TZIP-21 token JSON files in api/tezos-metadata/!")

