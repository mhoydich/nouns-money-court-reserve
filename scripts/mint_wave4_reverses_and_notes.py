#!/usr/bin/env python3
"""
Wave 4 Expansion for Nouns Money (@nounsmoneyxyz):
  - 6 additional Noggles-free fine-art steel-plate intaglio sanctuary reverses
    (bringing the archive from 18 to 24 Noggles-free reverses — two full dozens!)
  - 3 additional CC0 @nouns/assets obverse notes celebrating Main Street ATM,
    PointCast Shortwave/Loom, and Tezos Rally/Kukai Passport (39 obverses total!).
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mint_fine_art_reverses_and_tribute import (
    ARTIFACT_DIR, EDITIONS_DIR, SITE_ASSETS,
    FONT_SERIF, FONT_SANS, FONT_MONO,
    fnt, hex_rgb, hex_rgba, fbm2d,
    build_cc0_noun_png,
    render_steel_engraved_plate,
    base_vignette_mask,
    add_celestial_arcs,
    draw_iridescent_polymer_strip,
    draw_braided_guilloche_border,
    draw_real_baroque_qr_seal,
    draw_title_and_footer_plaques,
)


def mix_wash(v, top_hex, mid_hex, bot_hex, mid_v=0.54):
    ct = np.array(hex_rgb(top_hex), dtype=np.float32)
    cm = np.array(hex_rgb(mid_hex), dtype=np.float32)
    cb = np.array(hex_rgb(bot_hex), dtype=np.float32)
    t1 = np.clip(v / mid_v, 0.0, 1.0)[:, :, None]
    t2 = np.clip((v - mid_v) / (1.0 - mid_v), 0.0, 1.0)[:, :, None]
    w = ct[None, None, :] * (1.0 - t1) + cm[None, None, :] * t1
    return np.where(v[:, :, None] > mid_v, cm[None, None, :] * (1.0 - t2) + cb[None, None, :] * t2, w)


def build_wave4_scene(kind, W, H, seed):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = yy / float(H)
    n1 = fbm2d((H, W), scale=115.0, octaves=4, seed=seed)
    n2 = fbm2d((H, W), scale=34.0, octaves=3, seed=seed + 7)
    n3 = fbm2d((H, W), scale=11.0, octaves=2, seed=seed + 13)

    if kind == "watertower_dusk":
        # 19. Coastal Water Tower silhouette rising over sea-grass dunes & evening Pacific clouds
        wash = mix_wash(v, "#93c5fd", "#fed7aa", "#d6b88d", 0.56)
        sun_x, sun_y = 880.0, 590.0
        ds = np.hypot(xx - sun_x, (yy - sun_y) * 1.25)
        # Layered evening stratocumulus cloud bands
        clouds = 0.18 * np.sin(yy / 28.0 + n1 * 4.2) * np.exp(-np.abs(yy - 440.0) / 190.0)
        D = np.clip(0.36 * (1.0 - np.exp(-ds / 560.0)) + 0.14 * n1 + clouds, 0.04, 0.74)

        # Distant calm ocean strip (630..715)
        horiz = 635.0
        wy = np.maximum(1.0, yy - horiz)
        ocean = (yy > horiz) & (yy < 735.0)
        swell = 0.38 + 0.18 * np.sin(650.0 / (wy + 12.0) * 6.0 + xx * 0.015)
        D = np.where(ocean, swell, D)

        # Rolling coastal sand dunes & sea-grass tufts (yy > dune_profile)
        dune1 = 710.0 + 38.0 * np.sin(xx / 240.0) + 22.0 * n2
        dune2 = 790.0 - 45.0 * np.cos(xx / 290.0) + 25.0 * n2
        D = np.where(yy > dune1, 0.34 + 0.20 * ((xx - 900.0) / 1100.0) + 0.12 * n2, D)
        D = np.where(yy > dune2, 0.48 + 0.16 * n2 + 0.10 * n3, D)
        # Sea-grass blades along dune crests
        grass = (np.abs(yy - dune2) < 28.0) & (np.sin(xx * 0.45 + n3 * 5.0) > 0.62)
        D = np.where(grass, 0.78, D)

        # Classic Riveted Coastal Water Tower at (1470, 385)
        tx, ty = 1470.0, 385.0
        tank_cyl = (np.abs(xx - tx) < 88.0) & (yy > ty - 55.0) & (yy < ty + 55.0)
        tank_roof = (np.abs(xx - tx) < (94.0 * np.maximum(0.0, (yy - (ty - 108.0)) / 53.0))) & (yy >= ty - 108.0) & (yy <= ty - 55.0)
        tank_bot = np.hypot((xx - tx) * 0.85, yy - (ty + 55.0)) < 75.0
        finial = (np.abs(xx - tx) < 3.0) & (yy > ty - 135.0) & (yy < ty - 105.0)
        tank_shade = 0.56 + 0.28 * ((xx - tx) / 90.0)
        D = np.where(tank_cyl | tank_roof | tank_bot | finial, np.clip(tank_shade, 0.25, 0.88), D)
        # Lattice trestle legs + cross-bracing down to y=745
        for off_top, off_bot in [(-72.0, -118.0), (-24.0, -42.0), (24.0, 42.0), (72.0, 118.0)]:
            t_leg = np.clip((yy - (ty + 55.0)) / 305.0, 0.0, 1.0)
            lx = tx + off_top * (1.0 - t_leg) + off_bot * t_leg
            on_leg = (np.abs(xx - lx) < 5.0) & (yy >= ty + 55.0) & (yy <= 755.0)
            D = np.where(on_leg, 0.82, D)
        standpipe = (np.abs(xx - tx) < 12.0) & (yy >= ty + 55.0) & (yy <= 755.0)
        girts = (yy >= ty + 95.0) & (yy <= 720.0) & (np.abs((yy - ty) % 72.0) < 4.5) & (np.abs(xx - tx) < 108.0)
        D = np.where(standpipe | girts, 0.78, D)

    elif kind == "shortwave_lattice":
        # 20. Nocturne: Guyed Shortwave Radio Broadcast Mast radiating skywave ionospheric arcs
        wash = mix_wash(v, "#090d1a", "#1e1b4b", "#312e81", 0.60)
        mx_t, my_t = 1220.0, 225.0
        rm = np.hypot(xx - mx_t, yy - my_t)
        am = np.arctan2(yy - my_t, xx - mx_t)
        # Concentric radio skywave wavefronts propagating into night sky!
        waves = (np.abs(np.sin(rm * 0.075)) > 0.91) & (yy < 750.0) & (rm > 32.0) & (rm < 680.0)
        D = 0.88 - 0.16 * n1
        D = np.where(waves, 0.14, D)
        D = np.where(rm < 18.0, 0.02, D)  # Beacon flash at mast apex

        # Tapered lattice mast + diagonal X-bracing (y=225..880)
        half_w = 10.0 + np.maximum(0.0, yy - my_t) * 0.048
        in_mast = (np.abs(xx - mx_t) < half_w) & (yy >= my_t) & (yy <= 885.0)
        truss = (
            (np.abs(np.abs(xx - mx_t) - half_w) < 4.0) |
            (np.abs(np.sin((yy - my_t) * 0.12 + (xx - mx_t) * 0.14)) > 0.86) |
            (np.abs(np.sin((yy - my_t) * 0.12 - (xx - mx_t) * 0.14)) > 0.86)
        ) & in_mast
        D = np.where(truss, 0.12, D)
        # Guy wires anchoring left & right into coastal terrace
        for anchor_x, attach_y in [(680.0, 340.0), (760.0, 510.0), (1760.0, 340.0), (1680.0, 510.0)]:
            vx_g, vy_g = anchor_x - mx_t, 875.0 - attach_y
            ln = math.hypot(vx_g, vy_g)
            tp = np.clip(((xx - mx_t) * vx_g + (yy - attach_y) * vy_g) / (ln ** 2), 0.0, 1.0)
            dg = np.hypot(xx - (mx_t + tp * vx_g), yy - (attach_y + tp * vy_g))
            D = np.where(dg < 2.6, 0.24, D)
        # Quiet coastal horizon & sea reflections below y=785
        D = np.where(yy > 785.0, 0.80 - 0.24 * np.sin(yy * 0.22 + n2 * 3.0), D)

    elif kind == "joshua_tree_starvault":
        # 21. Nocturne: High-Desert Joshua Trees & Granite Boulders under dense Milky Way arch
        wash = mix_wash(v, "#080c17", "#172554", "#451a03", 0.68)
        # Diagonal Milky Way river of light sweeping across sky
        mw_dist = ((xx - 1200.0) * 0.52 + (yy - 420.0) * 0.85) / 145.0
        milky_way = np.exp(-(mw_dist ** 2)) * (0.55 + 0.45 * n2)
        stars = (n3 > 0.83) & (yy < 740.0)
        D = 0.88 - 0.56 * milky_way - 0.12 * n1
        D = np.where(stars, 0.08, D)

        # Distant Mojave mountain range & boulder-strewn desert floor (yy > 725)
        mesa = 720.0 - 55.0 * np.exp(-(((xx - 1420.0) / 240.0) ** 2)) + 26.0 * n2
        D = np.where(yy > mesa, 0.82 - 0.22 * n2, D)
        # Sculpted monzogranite boulder mounds
        for bx, by, rx, ry in [(1520, 835, 145, 78), (1650, 865, 110, 62), (690, 870, 120, 58)]:
            in_b = (((xx - bx) / rx) ** 2 + ((yy - by) / ry) ** 2) < (0.9 + 0.22 * n2)
            D = np.where(in_b, 0.64 + 0.22 * ((yy - by) / ry), D)

        # Iconic Branched Joshua Tree Silhouette at (935, 420..885)
        segments = [
            (935, 885, 930, 560, 22),
            (930, 620, 805, 515, 15),
            (805, 515, 785, 420, 13),
            (930, 565, 1065, 470, 15),
            (1065, 470, 1095, 375, 13),
            (930, 560, 922, 395, 14),
        ]
        tree_mask = np.zeros((H, W), dtype=bool)
        spiky_crowns = np.zeros((H, W), dtype=bool)
        for x0, y0, x1, y1, rad_s in segments:
            vx_s, vy_s = x1 - x0, y1 - y0
            ln = max(1.0, math.hypot(vx_s, vy_s))
            tp = np.clip(((xx - x0) * vx_s + (yy - y0) * vy_s) / (ln ** 2), 0.0, 1.0)
            ds = np.hypot(xx - (x0 + tp * vx_s), yy - (y0 + tp * vy_s))
            tree_mask |= ds < rad_s
        for cx_k, cy_k in [(785, 412), (1095, 368), (922, 388)]:
            rk = np.hypot(xx - cx_k, yy - cy_k)
            ak = np.arctan2(yy - cy_k, xx - cx_k)
            spiky_crowns |= rk < (46.0 + 18.0 * np.cos(ak * 16.0))
        D = np.where(tree_mask | spiky_crowns, 0.94, D)

    elif kind == "kelp_forest":
        # 22. Underwater Catalina Kelp Forest rising into shimmering surface sunbeams
        wash = mix_wash(v, "#bae6fd", "#38bdf8", "#064e3b", 0.52)
        # Refracted underwater caustic sun-shafts fanning from top surface (1180, 120)
        ang_c = (xx - 1180.0) / np.maximum(140.0, yy - 80.0)
        caustics = np.exp(-((np.sin(ang_c * 11.0 + n2 * 1.4)) ** 2) * 3.8) * np.exp(-yy / 980.0)
        D = 0.58 + 0.22 * v + 0.14 * n1 - 0.44 * caustics

        # Soaring Giant Kelp (Macrocystis) columns & serrated blades!
        for kx, kw, ph in [(690, 38, 0.2), (890, 48, 1.4), (1130, 32, 2.7), (1440, 52, 0.9), (1675, 40, 2.1)]:
            stipe_x = kx + 28.0 * np.sin(yy / 125.0 + ph)
            dist_k = xx - stipe_x
            # Alternating kelp blades fanning off central stipe!
            blade_wave = kw * (0.35 + 0.65 * np.abs(np.sin(yy / 36.0 + ph)))
            on_kelp = (np.abs(dist_k) < blade_wave) & (yy > 235.0)
            rib = np.abs(dist_k) < 4.5
            D = np.where(on_kelp, np.where(rib, 0.88, 0.72 + 0.12 * np.sin(yy * 0.35)), D)

    elif kind == "vinyl_listening_alcove":
        # 23. Nocturne: Warm Walnut Acoustic Slat Alcove, Multicell Horn Flares & Lissajous Soundwaves
        wash = mix_wash(v, "#18110c", "#451a03", "#78350f", 0.56)
        # Vertical timber acoustic diffuser slats across rear wall (yy < 760)
        slats = 0.5 + 0.5 * np.cos((xx - 520.0) * (2.0 * math.pi / 28.0))
        warm_glow = np.exp(-(((xx - 1220.0) / 460.0) ** 2 + ((yy - 540.0) / 290.0) ** 2))
        D = 0.86 - 0.34 * slats * warm_glow - 0.24 * warm_glow

        # Luminous harmonic Lissajous / standing-wave curves hovering in center air!
        wave_band = np.zeros((H, W), dtype=bool)
        for amp_w, freq_w, ph_w in [(95.0, 2.5, 0.0), (72.0, 3.5, 1.1), (48.0, 5.0, 2.2)]:
            wy_curve = 525.0 + amp_w * np.sin((xx - 520.0) / 1400.0 * math.pi * freq_w + ph_w) * np.sin(np.clip((xx - 560.0) / 1320.0, 0.0, 1.0) * math.pi)
            wave_band |= np.abs(yy - wy_curve) < 4.0
        D = np.where(wave_band, 0.06, D)

        # Twin Vintage Studio Monitor Cabinets & Radial Horn Throats on left (740) & right (1700)
        for sx in [745.0, 1695.0]:
            cab = (np.abs(xx - sx) < 118.0) & (yy > 470.0) & (yy < 865.0)
            woofer = np.hypot(xx - sx, yy - 715.0)
            horn = (np.abs(xx - sx) < 88.0) & (np.abs(yy - 545.0) < 38.0)
            D = np.where(cab, 0.68, D)
            D = np.where((np.abs(woofer - 76.0) < 6.0) | (np.abs(woofer - 26.0) < 5.0), 0.14, D)
            D = np.where(horn, 0.24 + 0.18 * np.sin((xx - sx) * 0.18), D)
        D = np.where(yy >= 840.0, 0.76 - 0.22 * warm_glow, D)

    elif kind == "venice_drum_sunset":
        # 24. Low-Tide Wet Mirror Sand Shoreline & Concentric Rhythm Ripples at Sunset
        wash = mix_wash(v, "#c084fc", "#fb923c", "#fde047", 0.54)
        sun_x, sun_y = 1220.0, 595.0
        ds = np.hypot(xx - sun_x, yy - sun_y)
        # Dramatic mirrored sky above & wet low-tide sand reflection below y=615!
        horiz = 615.0
        y_mir = np.where(yy <= horiz, yy, 2.0 * horiz - yy)
        cloud_streaks = 0.20 * np.sin((horiz - y_mir) / 22.0 + n1 * 4.0)
        base_sky = 0.40 * (1.0 - np.exp(-np.hypot(xx - sun_x, y_mir - sun_y) / 560.0)) + cloud_streaks + 0.10 * n2
        D = np.clip(base_sky, 0.04, 0.78)
        D = np.where(ds < 62.0, 0.02, D)

        # Wet tidal mirror ripples & concentric acoustic rhythm rings on foreground sandbar (yy > horiz)
        wet = yy > horiz
        wy = np.maximum(1.0, yy - horiz)
        ell_r = np.hypot((xx - 1220.0) * 0.55, (yy - 835.0) * 1.9)
        rhythm_rings = 0.22 * np.cos(ell_r * 0.20) * np.exp(-ell_r / 420.0)
        surf_foam = 0.16 * np.sin(680.0 / (wy + 14.0) * 6.5 + xx * 0.015 + n3 * 3.0)
        D = np.where(wet, np.clip(D + 0.10 + rhythm_rings + surf_foam, 0.05, 0.88), D)

    return np.clip(D, 0.0, 1.0), np.clip(wash, 0.0, 255.0)


WAVE4_REVERSES = [
    {
        "id": "back-elsegundo-watertower-dusk",
        "artifact_jpg": "reverse_sanctuary_watertower_dusk_2027.jpg",
        "scene": "watertower_dusk",
        "title": "COASTAL WATER TOWER & EVENING DUNES",
        "subtitle": "SEA-GRASS BLUFFS · MAIN STREET HORIZON",
        "serial": "NM-2027-ES-TOWER",
        "coords": "ORIGINAL COASTAL DUNE STUDY · SOUTH BAY ARCHIVE",
        "paper": "#f6f0e2", "ink": "#1e3a52", "ink2": "#451a03", "accent": "#c27822",
        "dark": False, "seed": 90245,
    },
    {
        "id": "back-pointcast-shortwave-tower",
        "artifact_jpg": "reverse_sanctuary_shortwave_lattice_2027.jpg",
        "scene": "shortwave_lattice",
        "title": "THE SHORTWAVE BROADCAST LATTICE · DUSK",
        "subtitle": "SKYWAVE PROPAGATION OVER THE PACIFIC",
        "serial": "NM-2027-CAST-0697",
        "coords": "IONOSPHERIC NIGHT SIGNAL · LOOM & SHORTWAVE ARCHIVE",
        "paper": "#0a0f1e", "ink": "#e2e8f0", "ink2": "#a5b4fc", "accent": "#818cf8",
        "dark": True, "seed": 697,
    },
    {
        "id": "back-joshua-tree-starvault",
        "artifact_jpg": "reverse_sanctuary_joshua_starvault_2027.jpg",
        "scene": "joshua_tree_starvault",
        "title": "HIGH-DESERT YUCCA & MILKY WAY VAULT",
        "subtitle": "STILLNESS UNDER THE MOJAVE MERIDIAN",
        "serial": "NM-2027-MOJAVE-760",
        "coords": "DESERT NIGHT SANCTUARY · CALIFORNIA CELESTIAL PLATE",
        "paper": "#090d19", "ink": "#f1f5f9", "ink2": "#fde68a", "accent": "#f59e0b",
        "dark": True, "seed": 760,
    },
    {
        "id": "back-kelp-forest-cathedral",
        "artifact_jpg": "reverse_sanctuary_kelp_cathedral_2027.jpg",
        "scene": "kelp_forest",
        "title": "CATALINA KELP FOREST SUNBEAMS",
        "subtitle": "MACROCYSTIS COLUMNS IN MORNING TIDE",
        "serial": "NM-2027-KELP-033",
        "coords": "SUBTIDAL PACIFIC SANCTUARY · MARINE BOTANICAL PLATE",
        "paper": "#f2f5ee", "ink": "#0c3b38", "ink2": "#082433", "accent": "#0d9488",
        "dark": False, "seed": 333,
    },
    {
        "id": "back-vinyl-listening-alcove",
        "artifact_jpg": "reverse_sanctuary_listening_alcove_2027.jpg",
        "scene": "vinyl_listening_alcove",
        "title": "THE MIDNIGHT HI-FI LISTENING ALCOVE",
        "subtitle": "WALNUT SLATS & HARMONIC STANDING WAVES",
        "serial": "NM-2027-HIFI-339",
        "coords": "LISTENING ROOM SANCTUARY · ACOUSTIC ARCHIVE",
        "paper": "#120d0a", "ink": "#fde68a", "ink2": "#fed7aa", "accent": "#f59e0b",
        "dark": True, "seed": 339,
    },
    {
        "id": "back-venice-drum-sunset",
        "artifact_jpg": "reverse_sanctuary_shoreline_rhythm_2027.jpg",
        "scene": "venice_drum_sunset",
        "title": "LOW-TIDE MIRROR SAND & RHYTHM CIRCLE",
        "subtitle": "CONCENTRIC CADENCE AT PACIFIC SUNSET",
        "serial": "NM-2027-DRUM-310",
        "coords": "SHORELINE CADENCE STUDY · WEST COAST ARCHIVE",
        "paper": "#f8f0e4", "ink": "#3b1c32", "ink2": "#7c2d12", "accent": "#d97706",
        "dark": False, "seed": 3108,
    },
]


def mint_wave4_reverse(spec):
    W, H = 2240, 1260
    vmask = base_vignette_mask(W, H)
    D, wash = build_wave4_scene(spec["scene"], W, H, spec["seed"])
    im = render_steel_engraved_plate(
        W, H, D, wash, spec["paper"], spec["ink"], spec["ink2"],
        vmask, seed=spec["seed"], line_pitch=4.8, dark_paper=spec["dark"]
    )
    add_celestial_arcs(im, 910, 560, [340, 395, 455], spec["ink"], spec["accent"], alpha=100 if not spec["dark"] else 82)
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
    rgb.save(os.path.join(ARTIFACT_DIR, spec["artifact_jpg"]), "JPEG", quality=94)
    rgb.save(os.path.join(EDITIONS_DIR, spec["artifact_jpg"]), "JPEG", quality=94)
    rgb.resize((1280, 720), Image.LANCZOS).save(os.path.join(SITE_ASSETS, f"{spec['id']}.webp"), "WEBP", quality=90)
    print(f"[WAVE4 REVERSE] Minted {spec['id']}")


def mint_wave4_cc0_obverse(spec):
    W, H = 2240, 1260
    noun_im = build_cc0_noun_png(spec["noun_tag"], spec["head"], spec["glasses"], spec["body"], spec["acc"], target_px=620)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = (fbm2d((H, W), scale=9.0, octaves=2, seed=spec["seed"]) - 0.5) * 12.0
    pr, pg, pb = hex_rgb(spec["paper"])
    arr = np.stack([np.clip(pr + grain, 0, 255), np.clip(pg + grain, 0, 255), np.clip(pb + grain, 0, 255)], axis=-1)
    im = Image.fromarray(arr.astype(np.uint8), mode="RGB").convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ink, acc, sec = spec["ink"], spec["accent"], spec["sec"]

    # Woven guilloche blankets + diagonal twill security lattice
    for k in range(-H, W + H, 28):
        d.line([(k, 0), (k + H, H)], fill=hex_rgba(ink, 28), width=2)
        d.line([(k, H), (k + H, 0)], fill=hex_rgba(acc, 24), width=2)
    for idx_w in range(-22, 23):
        ph = idx_w * 0.12
        yb = H * 0.50 + idx_w * 15
        pts = [(x, yb + 74.0 * math.sin((x / W) * math.pi * 3.5 + ph) + 28.0 * math.cos((x / W) * math.pi * 7.5 - ph))
               for x in range(55, W - 55, 18)]
        d.line(pts, fill=hex_rgba(acc if idx_w % 2 == 0 else sec, 64), width=2)

    d.rectangle([42, 42, W - 42, H - 42], outline=hex_rgba(ink, 255), width=9)
    d.rectangle([58, 58, W - 58, H - 58], outline=hex_rgba(acc, 235), width=4)
    d.rectangle([70, 70, W - 70, H - 70], outline=hex_rgba(ink, 190), width=2)

    cx_p, cy_p = 920, 645
    for rad_s, col_s, lp in [(416, acc, 16), (388, sec, 12)]:
        r_in, d_off = rad_s * 0.19, rad_s * 0.28
        pts = [(cx_p + (rad_s - r_in) * math.cos((i / 900.0) * lp * 2 * math.pi) + d_off * math.cos(((rad_s - r_in) / r_in) * (i / 900.0) * lp * 2 * math.pi),
                cy_p + (rad_s - r_in) * math.sin((i / 900.0) * lp * 2 * math.pi) - d_off * math.sin(((rad_s - r_in) / r_in) * (i / 900.0) * lp * 2 * math.pi))
               for i in range(901)]
        d.line(pts, fill=hex_rgba(col_s, 195), width=3)

    d.ellipse([cx_p - 342, cy_p - 342, cx_p + 342, cy_p + 342], fill=hex_rgba(spec["med_bg"], 248), outline=hex_rgba(acc, 255), width=8)
    d.ellipse([cx_p - 326, cy_p - 326, cx_p + 326, cy_p + 326], outline=hex_rgba(sec, 215), width=3)
    im.alpha_composite(ov)

    mask_c = Image.new("L", (620, 620), 0)
    ImageDraw.Draw(mask_c).ellipse([4, 4, 616, 616], fill=255)
    im.paste(noun_im, (cx_p - 310, cy_p - 295), mask_c)

    # Holographic foil strip at x=1725
    strip_w = 132
    strip = Image.new("RGBA", (strip_w, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    stops = spec["foil"]
    for y in range(H):
        t = (y / float(H)) * (len(stops) - 1)
        idx = min(len(stops) - 2, int(t))
        fr = t - idx
        c1, c2 = hex_rgb(stops[idx]), hex_rgb(stops[idx + 1])
        sh = int(20 * math.sin(y * 0.03))
        sd.line([(0, y), (strip_w, y)], fill=(
            max(0, min(255, int(c1[0] + (c2[0] - c1[0]) * fr + sh))),
            max(0, min(255, int(c1[1] + (c2[1] - c1[1]) * fr + sh))),
            max(0, min(255, int(c1[2] + (c2[2] - c1[2]) * fr + sh))), 236))
    sd.line([(0, 0), (0, H)], fill=hex_rgba(ink, 255), width=5)
    sd.line([(strip_w - 3, 0), (strip_w - 3, H)], fill=hex_rgba(ink, 255), width=5)
    f_fb = fnt(FONT_MONO, 21)
    for k in range(7):
        cy_f = 135 + k * 195
        lbl = spec["badge_a"] if k % 2 == 0 else spec["badge_b"]
        bb = sd.textbbox((0, 0), lbl, font=f_fb)
        tw = bb[2] - bb[0]
        sd.rounded_rectangle([strip_w // 2 - tw // 2 - 10, cy_f - 19, strip_w // 2 + tw // 2 + 10, cy_f + 19], radius=8, fill=(15, 23, 42, 228))
        sd.text((strip_w // 2 - tw // 2, cy_f - 13), lbl, font=f_fb, fill=(255, 255, 255, 255))
    im.alpha_composite(strip, (1725, 0))

    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    denom = spec["denom"]
    for rx, ry in [(168, 168), (W - 168, 168), (168, H - 168), (W - 168, H - 168)]:
        d2.ellipse([rx - 86, ry - 86, rx + 86, ry + 86], fill=hex_rgba(spec["plaque_bg"], 248), outline=hex_rgba(acc, 255), width=6)
        fn = fnt(FONT_SERIF, 66 if len(denom) >= 3 else 78)
        bb = d2.textbbox((0, 0), denom, font=fn)
        d2.text((rx - (bb[2] - bb[0]) // 2, ry - (bb[3] - bb[1]) // 2 - 8), denom, font=fn, fill=hex_rgba(spec["plaque_fg"], 255))

    d2.rounded_rectangle([330, 82, 1600, 174], radius=16, fill=hex_rgba(spec["plaque_bg"], 246), outline=hex_rgba(acc, 255), width=5)
    f_top = fnt(FONT_SERIF, 42)
    bbt = d2.textbbox((0, 0), spec["banner"], font=f_top)
    d2.text((965 - (bbt[2] - bbt[0]) // 2, 104), spec["banner"], font=f_top, fill=hex_rgba(spec["plaque_fg"], 255))

    # Left & Right Provenance Cards
    d2.rounded_rectangle([118, 450, 535, 795], radius=18, fill=hex_rgba(spec["plaque_bg"], 238), outline=hex_rgba(acc, 255), width=4)
    f_h = fnt(FONT_SERIF, 30)
    f_m = fnt(FONT_MONO, 21)
    for i_l, ln in enumerate(spec["left_lines"]):
        d2.text((146, 480 + i_l * 44), ln, font=f_h if i_l < 2 else f_m, fill=hex_rgba(acc if i_l == 0 else spec["plaque_fg"], 255))

    d2.rounded_rectangle([1310, 470, 1690, 785], radius=18, fill=hex_rgba(spec["plaque_bg"], 242), outline=hex_rgba(acc, 255), width=4)
    for i_r, ln in enumerate(spec["right_lines"]):
        d2.text((1336, 500 + i_r * 44), ln, font=f_h if i_r < 2 else f_m, fill=hex_rgba(acc if i_r == 1 else spec["plaque_fg"], 255))

    f_ser = fnt(FONT_MONO, 33)
    d2.rounded_rectangle([295, 210, 705, 266], radius=10, fill=hex_rgba(spec["plaque_bg"], 236), outline=hex_rgba(acc, 220), width=2)
    d2.text((315, 220), spec["serial"], font=f_ser, fill=hex_rgba(acc, 255))
    d2.rounded_rectangle([1260, 965, 1670, 1022], radius=10, fill=hex_rgba(spec["plaque_bg"], 236), outline=hex_rgba(acc, 220), width=2)
    d2.text((1280, 975), spec["serial"], font=f_ser, fill=hex_rgba(spec["plaque_fg"], 255))

    d2.rounded_rectangle([340, H - 156, 1600, H - 84], radius=14, fill=hex_rgba(spec["plaque_bg"], 248), outline=hex_rgba(acc, 255), width=4)
    f_mot = fnt(FONT_SERIF, 27)
    bbm = d2.textbbox((0, 0), spec["motto"], font=f_mot)
    d2.text((970 - (bbm[2] - bbm[0]) // 2, H - 135), spec["motto"], font=f_mot, fill=hex_rgba(spec["plaque_fg"], 255))

    im.alpha_composite(ov2)
    rgb = im.convert("RGB")
    rgb.save(os.path.join(ARTIFACT_DIR, spec["artifact_jpg"]), "JPEG", quality=94)
    rgb.save(os.path.join(EDITIONS_DIR, spec["artifact_jpg"]), "JPEG", quality=94)
    rgb.resize((1280, 720), Image.LANCZOS).save(os.path.join(SITE_ASSETS, f"{spec['id']}.webp"), "WEBP", quality=90)
    print(f"[WAVE4 OBVERSE] Minted {spec['id']}")


WAVE4_OBVERSES = [
    {
        "id": "atm-main-street",
        "artifact_jpg": "edition_main_street_atm_dispenser_2027.jpg",
        "noun_tag": "noun_atm_vending_gold",
        "head": 240, "glasses": 3, "body": 9, "acc": 29,  # head-vending-machine + black noggles + gold body + rainbow walk
        "denom": "275",
        "serial": "ATM-275MAIN-2027",
        "banner": "MAIN STREET ATM DISPENSER · SERIES I",
        "paper": "#f5efe0", "ink": "#182232", "accent": "#b47b2a", "sec": "#0f766e",
        "med_bg": "#141c2b", "plaque_bg": "#141c2b", "plaque_fg": "#f8fafc",
        "foil": ["#fde68a", "#4ade80", "#38bdf8", "#f472b6", "#fbbf24"],
        "badge_a": "LCDM", "badge_b": "90245",
        "left_lines": ["MAIN ST. ATM", "DISPENSER #01", "PULOON LCDM-2000", "156 x 66.3 MM", "32LB 100% COTTON", "CC0 HEAD #240"],
        "right_lines": ["NAME WHO", "IT'S FOR", "THERMAL RECEIPT", "ECDSA + ISO QR", "EL SEGUNDO, CA"],
        "motto": "PULL A CRISP NOTE FOR SOMEONE  ·  NOT LEGAL TENDER. JUST TENDER.",
        "seed": 275,
    },
    {
        "id": "pointcast-shortwave",
        "artifact_jpg": "edition_pointcast_shortwave_loom_2027.jpg",
        "noun_tag": "noun_pointcast_boombox",
        "head": 20, "glasses": 5, "body": 5, "acc": 66,  # head-boombox + blue noggles + computerblue + vinyl-lp
        "denom": "339",
        "serial": "PC-LOOM-0339-ESC",
        "banner": "POINTCAST SHORTWAVE & LOOM SCRIP",
        "paper": "#0d111d", "ink": "#e2e8f0", "accent": "#818cf8", "sec": "#38bdf8",
        "med_bg": "#1a1736", "plaque_bg": "#15192b", "plaque_fg": "#f8fafc",
        "foil": ["#534AB7", "#818cf8", "#38bdf8", "#c084fc", "#534AB7"],
        "badge_a": "LOOM", "badge_b": "0339",
        "left_lines": ["POINTCAST", "LOOM & RADIO", "ESC #534AB7", "#NOUNS-MONEY", "LISTENING ROOM", "CC0 HEAD #020"],
        "right_lines": ["HUMAN + AI", "BROADCAST", "CLAUDE & CHATGPT", "MCP + OAUTH 2.1", "EL SEGUNDO, CA"],
        "motto": "EVERY PAGE HAS A MARGIN THREAD  ·  NOT LEGAL TENDER. JUST TENDER.",
        "seed": 339,
    },
    {
        "id": "tezos-passport",
        "artifact_jpg": "edition_tezos_kukai_passport_402.jpg",
        "noun_tag": "noun_tezos_wallet_passport",
        "head": 220, "glasses": 17, "body": 28, "acc": 36,  # head-wallet + teal noggles + teal body + blue checkers
        "denom": "402",
        "serial": "XTZ-FA2-TEZ402",
        "banner": "TEZOS PASSPORT · KUKAI & FA2 RESERVE",
        "paper": "#eef5f3", "ink": "#0f2e2e", "accent": "#0d9488", "sec": "#2563eb",
        "med_bg": "#0b2226", "plaque_bg": "#0f242a", "plaque_fg": "#f0fdfa",
        "foil": ["#2dd4bf", "#38bdf8", "#818cf8", "#fde68a", "#14b8a6"],
        "badge_a": "FA2", "badge_b": "XTZ",
        "left_lines": ["THE WALLET IS", "A PASSPORT", "KUKAI DIRECTAUTH", "TZ2 SECP256K1", "SMARTPY 0.24.1", "CC0 HEAD #220"],
        "right_lines": ["DEDICATED", "ON-CHAIN", "TZIP-12 + TZIP-21", "TEZ-RALLY & DRUM", "SHADOWNET + MAIN"],
        "motto": "IDENTITY THROUGH ACTIVITY  ·  NOT LEGAL TENDER. JUST TENDER.",
        "seed": 402,
    },
]

if __name__ == "__main__":
    for sp in WAVE4_REVERSES:
        mint_wave4_reverse(sp)
    for sp in WAVE4_OBVERSES:
        mint_wave4_cc0_obverse(sp)
