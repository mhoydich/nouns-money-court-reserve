#!/usr/bin/env python3
"""
Builds The Hoydich Press — New Formats Lab bundle (5 brand-new physical formats from Nano Banana 3):
  1. El Segundo Local Post — 6-Stamp Perforated Sheet (16:9)
  2. Pacific Tide 10 — Vertical Swiss-Style Polymer Banknote (9:16)
  3. Rec Park Nocturne 25 — Vertical Obsidian & Gold Court Note (9:16)
  4. Sunday Night Listening Room — Engraved Concert Ticket & Stub (16:9)
  5. El Segundo Local Commerce Tokens — 4-Coin Brass & Silver Foundry Proof (16:9)

Writes WebPs, 1200x630 OG cards, a 5-page Print Proof PDF (dist/ + Artifacts), and merges into catalog.json & unfurls.json.
"""
import json
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import SITE_DIR, SITE_ASSETS, FONT_SERIF, FONT_MONO, fnt

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
OG_DIR = os.path.join(SITE_ASSETS, "og")
DIST_DIR = os.path.join(SITE_DIR, "dist")

ITEMS = [
    ("press-es-local-post-stamps", "es_local_post_stamp_sheet_1797830472890.jpg",
     "El Segundo Local Post · 6-Stamp Perforated Sheet", "1¢–50¢", "POST-90245-MH", "landscape",
     "Six intaglio commemorative stamps on gummed-style cotton paper: Water Tower, Blue Butterfly, 1925 Cinema & Pipe Organ, Pour-Over Coffee, Pickleball, and Pacific Sunset Wave. Collectible cinderella art stamps — not USPS postage."),
    ("press-vertical-pacific-tide-10", "vertical_pacific_tide_10_1797830446008.jpg",
     "Pacific Tide · 10 Vertical Swiss-Style Coastal Note", "10", "TIDE-010-2027", "vertical",
     "Vertical 9:16 polymer-window banknote concept honoring El Segundo's 33.92°N 118.42°W coastline — engraved California brown pelican, tide waveforms, and holographic foil ribbon."),
    ("press-vertical-night-court-25", "vertical_night_court_25_1797830449705.jpg",
     "Rec Park Nocturne · 25 Vertical Architectural Note", "25", "CRT-025-2027", "vertical",
     "Vertical 9:16 obsidian-and-gold architectural specimen depicting Rec Park pickleball courts under evening floodlights with electric chartreuse shadow numerals and silver security strip."),
    ("press-listening-room-ticket", "midnight_sound_ticket_1979_1797830441026.jpg",
     "Admit One · Sunday Night Listening Room Stub", "ADMIT 1", "SND-1979-MH", "landscape",
     "1970s-meets-2027 engraved admission pass with perforated tear-off stub, glowing vacuum tubes, and vinyl tonearm medallion — 'No Phones · Good Speakers · El Segundo, CA'."),
    ("press-local-brass-tokens", "el_segundo_brass_tokens_1797830445227.jpg",
     "El Segundo Local Commerce · 4-Coin Foundry Proof", "4 COINS", "MINT-90245-MH", "landscape",
     "Numismatic proof plate for four struck antique-brass & satin-silver 32mm neighborhood tokens: One Coffee (Main St), One Pint (El Segundo), One Game (Rec Park), and One Hop (Froggos Club)."),
]

def save_og(slug, im, title, serial, denom):
    W, H = 1200, 630
    c = Image.new("RGB", (W, H), (16, 15, 14))
    d = ImageDraw.Draw(c)
    d.rectangle([24, 20, W - 24, H - 20], outline=(68, 62, 54), width=2)
    d.text((48, 42), "THE HOYDICH PRESS · NEW FORMATS LAB · EL SEGUNDO · MH", fill=(230, 190, 106), font=fnt(FONT_MONO, 15))
    d.text((W - 48, 42), serial, fill=(168, 162, 152), font=fnt(FONT_MONO, 15), anchor="ra")

    thumb = im.copy()
    thumb.thumbnail((880, 415), Image.LANCZOS)
    px = (W - thumb.width) // 2
    py = 86 + (415 - thumb.height) // 2
    c.paste(thumb, (px, py))
    d.rectangle([px - 1, py - 1, px + thumb.width + 1, py + thumb.height + 1], outline=(230, 190, 106), width=2)

    d.text((48, H - 82), title[:56], fill=(248, 245, 238), font=fnt(FONT_SERIF, 27))
    d.text((48, H - 44), f"FORMAT: {denom}  ·  STAMPS, VERTICAL NOTES, ENGRAVED TICKETS & STRUCK TOKENS", fill=(168, 162, 152), font=fnt(FONT_MONO, 13))
    c.save(os.path.join(OG_DIR, f"{slug}.jpg"), "JPEG", quality=90)

def main():
    pdf_pages = []
    DPI = 200
    PW, PH = int(11 * DPI), int(8.5 * DPI)  # Landscape 11x8.5" proof folio

    cat_p = os.path.join(SITE_DIR, "catalog.json")
    with open(cat_p) as f:
        cat = json.load(f)
    unf_p = os.path.join(SITE_DIR, "unfurls.json")
    with open(unf_p) as f:
        unf = json.load(f)

    ex_n = {n["id"] for n in cat["notes"]}
    ex_s = {s.get("slug") for s in unf["shrines"]}
    tid = len(cat["notes"])

    for slug, fname, title, denom, serial, orient, story in ITEMS:
        im = Image.open(os.path.join(ART_DIR, fname)).convert("RGB")
        im.save(os.path.join(SITE_ASSETS, f"{slug}.webp"), "WEBP", quality=92, method=6)
        save_og(slug, im, title, serial, denom)

        # Build clean landscape 11x8.5" press proof sheet
        pg = Image.new("RGB", (PW, PH), (245, 241, 232))
        pd = ImageDraw.Draw(pg)
        pd.rectangle([60, 56, PW - 60, PH - 56], outline=(30, 28, 25), width=2)
        pd.text((100, 92), f"THE HOYDICH PRESS · NEW FORMATS PROOF  ·  {serial}  ·  MH", fill=(140, 36, 52), font=fnt(FONT_MONO, 22))
        pd.text((100, 130), title, fill=(22, 20, 18), font=fnt(FONT_SERIF, 40))
        fit = im.copy()
        fit.thumbnail((PW - 220, PH - 340), Image.LANCZOS)
        pg.paste(fit, ((PW - fit.width) // 2, 205 + ((PH - 340) - fit.height) // 2))
        pd.text((100, PH - 102), "COLLECTIBLE ART SPECIMEN · NOT LEGAL TENDER OR POSTAGE · EL SEGUNDO, CA 90245 · SIGNED MH", fill=(92, 85, 74), font=fnt(FONT_MONO, 18))
        pdf_pages.append(pg)

        if slug not in ex_n:
            cat["notes"].append({
                "id": slug,
                "title": title,
                "category": "press_formats",
                "denom": denom,
                "serial": serial,
                "tier": "VAULT",
                "trait": f"nano-banana-3 · new-format-{orient} · MH",
                "story": story,
                "file": f"/assets/{slug}.webp",
                "image": f"/assets/{slug}.webp",
                "og_image": f"/assets/og/{slug}.jpg",
                "orientation": orient,
                "vertical": orient == "vertical",
                "reverse": "back-first-light",
                "token_id": tid,
            })
            tid += 1
        if slug not in ex_s:
            unf["shrines"].append({
                "slug": slug,
                "title": f"{title} — The Hoydich Press",
                "description": story,
                "image": f"/assets/og/{slug}.jpg",
                "og_image": f"/assets/og/{slug}.jpg",
                "serial": serial,
                "denom": denom,
                "category": "press_formats",
            })

    # Hero OG for /press
    save_og("press-new-formats", Image.open(os.path.join(ART_DIR, ITEMS[0][1])).convert("RGB"),
            "The Hoydich Press · Stamps, Vertical Notes, Stubs & Tokens", "PRESS-2027-MH", "5 FORMATS")

    for dst in [os.path.join(DIST_DIR, "Hoydich_Press_New_Formats_300DPI.pdf"),
                os.path.join(ART_DIR, "Hoydich_Press_New_Formats_300DPI.pdf")]:
        pdf_pages[0].save(dst, "PDF", resolution=float(DPI), save_all=True, append_images=pdf_pages[1:])

    unf["count"] = len(unf["shrines"])
    with open(cat_p, "w") as f:
        json.dump(cat, f, indent=2)
    with open(unf_p, "w") as f:
        json.dump(unf, f, indent=2)
    print(f"Built 5 New Formats + 5-page PDF -> catalog.json: {len(cat['notes'])} | unfurls: {unf['count']}")

if __name__ == "__main__":
    main()
