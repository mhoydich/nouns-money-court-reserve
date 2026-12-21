#!/usr/bin/env python3
"""
Builds the Froggos Sunday Night Money & Froggos Club asset bundle from Nano Banana 3 plates:
  - Composites a real scannable ISO QR code into the ornate baroque frame of the 7-Hop Ledger reverse
  - Exports 6 crisp WebP plates into assets/
  - Generates 1200x630 Duplex Unfurl Shrine OG cards in assets/og/
  - Generates 2-page 11x17" Duplex Cotton Print Master PDF (5 Froggos fronts + 5 7-Hop Ledger QR backs)
  - Merges the 5 Froggos notes into catalog.json & unfurls.json
"""
import json
import os
import sys
import qrcode
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import SITE_DIR, SITE_ASSETS, FONT_SERIF, FONT_MONO, fnt

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/1772bd80-8270-4310-b9d2-d5f749209f3a"
OG_DIR = os.path.join(SITE_ASSETS, "og")
DIST_DIR = os.path.join(SITE_DIR, "dist")

SRC_MAP = {
    "froggos-sunday-night-1": "froggos_sunday_night_1_1797235319222.jpg",
    "froggos-sunday-coffee-2": "froggos_sunday_coffee_2_1797826428107.jpg",
    "froggos-midnight-5": "froggos_midnight_lilypad_1797235315238.jpg",
    "froggos-club-10": "froggos_club_membership_1797235378972.jpg",
    "froggos-beach-sunset-20": "froggos_beach_sunset_20_1797826434922.jpg",
    "froggos-court-doubles-50": "froggos_court_doubles_50_1797826430868.jpg",
    "froggos-golden-bullfrog-100": "froggos_golden_bullfrog_100_1797235324076.jpg",
    "froggos-1710-eva01": "froggos_1710_eva01_1797235452017.jpg",
    "froggos-club-patron-cert": "froggos_club_art_stock_cert_1797826429094.jpg",
    "froggos-ledger-back": "froggos_club_reverse_ledger_1797235325630.jpg",
}

NOTES = [
    ("froggos-sunday-night-1", "Sunday Night Money · 1 Frog Pond Reserve", "1", "FROG-SUN-001", "ICON",
     "Pass-it-forward 1-Frog cotton banknote — deep emerald steel engraving under a crescent moon on Crane linen. Signed MH."),
    ("froggos-sunday-coffee-2", "Sunday Morning Coffee Run · 2 Frogs", "2", "FROG-AM-002", "COMMON",
     "Espresso-brown & ochre pour-over banknote for the Main Street or Smoky Hollow barista who made your morning. Signed MH."),
    ("froggos-midnight-5", "Midnight Lily Pad · 5 Frogs Sunday Night", "5", "POND-005-2027", "RARE",
     "Lantern-lit California coastal pond chorus — five hops for the neighbor, barista, or friend who made your week."),
    ("froggos-club-10", "The Froggos Club · 10-Hop Appreciation Note", "10", "CLUB-001-MH", "ICON",
     "Cannot be spent on yourself — only passed in appreciation. Two engraved frogs passing a golden lily-pad coin across El Segundo."),
    ("froggos-beach-sunset-20", "El Segundo Strand · 20 Frogs Pacific Dusk", "20", "FROG-SEA-020", "RARE",
     "Coastal teal & twilight copper banknote of a Froggo beside a vintage surfboard on El Segundo dunes watching sunset over Santa Monica Bay."),
    ("froggos-court-doubles-50", "Rec Park Doubles · 50 Frogs Court Note", "50", "FROG-CRT-050", "VAULT",
     "Court-emerald & brass steel-plate engraving of two Froggos tapping paddles across the Rec Park net under dusk floodlights."),
    ("froggos-golden-bullfrog-100", "The Golden Bullfrog · 100 Keepsake Plate", "100", "GOLD-100-7HOP", "ICON",
     "1928 Gold Certificate inspired art plate created as the commemorative keepsake for a completed 7-hop paper note — open-ended cultural value, no cash value or automated mint."),
    ("froggos-1710-eva01", "Froggos #1710 · objkt Pond Reserve (EVA-01)", "1710", "TEZ-1710-423", "VAULT",
     "Swiss-grade violet & acid-mint homage to Froggos #1710 (Rank #423 · Tezos objkt & PointCast) with holographic security thread."),
    ("froggos-club-patron-cert", "The Froggos Club · Founding Pond Patron Certificate", "ONE (1)", "POND-CERT-001", "ICON",
     "American Bank Note Co. engraved Founding Pond Patron art certificate — moss-green & copper guilloche border, blind-embossed seal, not legal tender, signed MH."),
]

def main():
    imgs = {}
    for slug, fname in SRC_MAP.items():
        p = os.path.join(ART_DIR, fname)
        im = Image.open(p).convert("RGB")
        # Composite real scannable ISO QR into the ornate baroque square frame on the 7-Hop Ledger back!
        if slug == "froggos-ledger-back":
            w, h = im.size
            qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
            qr.add_data("https://nouns-money-court-reserve.mhoydich.workers.dev/froggos")
            qr.make(fit=True)
            qim = qr.make_image(fill_color="#1f3327", back_color="#f5efdf").convert("RGB")
            # The baroque square frame sits cleanly around x=[0.745*w .. 0.875*w], y=[0.382*h .. 0.614*h]
            q_size = int(h * 0.215)
            qim = qim.resize((q_size, q_size), Image.NEAREST)
            qx = int(w * 0.810 - q_size // 2)
            qy = int(h * 0.498 - q_size // 2)
            im.paste(qim, (qx, qy))
        out_webp = os.path.join(SITE_ASSETS, f"{slug}.webp")
        im.save(out_webp, "WEBP", quality=92, method=6)
        imgs[slug] = im
        print(f"  Saved {out_webp} ({im.size[0]}x{im.size[1]})")

    back_im = imgs["froggos-ledger-back"]

    # Build 1200x630 Duplex OG cards for each Froggos note + hero /froggos OG card
    def save_og(out_name, f_im, title, serial, denom):
        W, H = 1200, 630
        c = Image.new("RGB", (W, H), (10, 18, 15))
        d = ImageDraw.Draw(c)
        d.rectangle([24, 20, W - 24, H - 20], outline=(42, 74, 58), width=2)
        d.text((48, 42), "SUNDAY NIGHT MONEY · THE FROGGOS CLUB · EL SEGUNDO · MH", fill=(134, 239, 172), font=fnt(FONT_MONO, 15))
        d.text((W - 48, 42), serial, fill=(187, 214, 198), font=fnt(FONT_MONO, 15), anchor="ra")

        fi = f_im.copy()
        fi.thumbnail((650, 360), Image.LANCZOS)
        bi = back_im.copy()
        bi.thumbnail((560, 310), Image.LANCZOS)
        c.paste(bi, (W - bi.width - 48, 205))
        d.rectangle([W - bi.width - 49, 204, W - 47, 205 + bi.height + 1], outline=(74, 118, 94), width=2)
        c.paste(fi, (48, 92))
        d.rectangle([47, 91, 48 + fi.width + 1, 92 + fi.height + 1], outline=(134, 239, 172), width=2)

        d.text((48, H - 84), title[:54], fill=(244, 239, 228), font=fnt(FONT_SERIF, 27))
        d.text((48, H - 46), f"DENOM: {denom}  ·  CANNOT BE SPENT ON YOURSELF — ONLY PASSED IN APPRECIATION", fill=(167, 203, 182), font=fnt(FONT_MONO, 13))
        c.save(os.path.join(OG_DIR, f"{out_name}.jpg"), "JPEG", quality=90)

    for slug, title, denom, serial, tier, story in NOTES:
        save_og(slug, imgs[slug], title, serial, denom)
    save_og("froggos-sunday-night", imgs["froggos-club-10"], "Sunday Night Money · The Froggos Club (El Segundo)", "CLUB-001-MH", "7-HOP")

    # Build 4-Page 11x17" Duplex Cotton Print Master PDF (up to 5 Froggos Fronts + 5 7-Hop Ledger QR Backs per sheet)
    DPI = 200
    PW, PH = 11 * DPI, 17 * DPI
    NW, NH = int(round(6.142 * DPI)), int(round(2.610 * DPI))
    gap_y = int(round(0.35 * DPI))
    margin_y = (PH - (5 * NH + 4 * gap_y)) // 2
    margin_x = (PW - NW) // 2
    b_res = back_im.resize((NW, NH), Image.LANCZOS)

    pdf_pages = []
    for s_idx, start in enumerate(range(0, len(NOTES), 5), start=1):
        batch = NOTES[start:start + 5]
        fp = Image.new("RGB", (PW, PH), (255, 255, 255))
        bp = Image.new("RGB", (PW, PH), (255, 255, 255))
        fd, bd = ImageDraw.Draw(fp), ImageDraw.Draw(bp)
        fd.text((margin_x, margin_y - 46), f"SUNDAY NIGHT MONEY · FROGGOS CLUB · SHEET {s_idx:02d} FRONTS · 156x66.3MM · CRANE COTTON · MH", fill=(30, 45, 36), font=fnt(FONT_MONO, 19))
        bd.text((margin_x, margin_y - 46), f"SUNDAY NIGHT MONEY · SHEET {s_idx:02d} 7-HOP APPRECIATION LEDGER BACKS (LONG-EDGE) · MH", fill=(30, 45, 36), font=fnt(FONT_MONO, 19))
        for i, (slug, *_rest) in enumerate(batch):
            y0 = margin_y + i * (NH + gap_y)
            fp.paste(imgs[slug].resize((NW, NH), Image.LANCZOS), (margin_x, y0))
            bp.paste(b_res, (margin_x, y0))
            for dd in (fd, bd):
                for cx, sx in [(margin_x, -1), (margin_x + NW, 1)]:
                    for cy, sy in [(y0, -1), (y0 + NH, 1)]:
                        dd.line([(cx + sx * 8, cy), (cx + sx * 28, cy)], fill=(120, 120, 120), width=2)
                        dd.line([(cx, cy + sy * 8), (cx, cy + sy * 28)], fill=(120, 120, 120), width=2)
        pdf_pages.extend([fp, bp])

    for dst in [os.path.join(DIST_DIR, "Froggos_Sunday_Night_Money_Duplex_300DPI.pdf"),
                os.path.join(ART_DIR, "Froggos_Sunday_Night_Money_Duplex_300DPI.pdf")]:
        pdf_pages[0].save(dst, "PDF", resolution=float(DPI), save_all=True, append_images=pdf_pages[1:])
    print(f"Saved {len(pdf_pages)}-page Froggos Duplex Cotton Print PDF!")

    # Merge 5 Froggos notes into catalog.json & unfurls.json
    cat_p = os.path.join(SITE_DIR, "catalog.json")
    with open(cat_p) as f:
        cat = json.load(f)
    existing = {n["id"] for n in cat["notes"]}
    tid = len(cat["notes"])
    for slug, title, denom, serial, tier, story in NOTES:
        if slug not in existing:
            cat["notes"].append({
                "id": slug,
                "title": title,
                "category": "froggos_club",
                "denom": denom,
                "serial": serial,
                "tier": tier,
                "trait": f"nano-banana-3 · froggos-club · {tier} · MH",
                "story": story,
                "file": f"/assets/{slug}.webp",
                "image": f"/assets/{slug}.webp",
                "back_image": "/assets/froggos-ledger-back.webp",
                "og_image": f"/assets/og/{slug}.jpg",
                "orientation": "landscape",
                "reverse": "back-kelp-forest-cathedral",
                "token_id": tid,
            })
            tid += 1
    with open(cat_p, "w") as f:
        json.dump(cat, f, indent=2)

    unf_p = os.path.join(SITE_DIR, "unfurls.json")
    with open(unf_p) as f:
        unf = json.load(f)
    ex_s = {s.get("slug") for s in unf["shrines"]}
    for slug, title, denom, serial, tier, story in NOTES:
        if slug not in ex_s:
            unf["shrines"].append({
                "slug": slug,
                "title": f"{title} — Sunday Night Money",
                "description": story,
                "image": f"/assets/og/{slug}.jpg",
                "og_image": f"/assets/og/{slug}.jpg",
                "serial": serial,
                "denom": denom,
                "category": "froggos_club",
            })
    unf["count"] = len(unf["shrines"])
    with open(unf_p, "w") as f:
        json.dump(unf, f, indent=2)
    print(f"Merged 5 Froggos notes -> catalog.json: {len(cat['notes'])} | unfurls: {unf['count']}")

if __name__ == "__main__":
    main()
