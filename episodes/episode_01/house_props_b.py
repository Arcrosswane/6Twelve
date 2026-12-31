"""Furnishings part 2: 1F hallway, bathroom, bedroom, attic, evidence and exterior trim."""

import math

from episodes.episode_01.house_props import (
    BOOK_COLS, BRASS, CAB, CARDBOARD, CERAMIC, CHROME, CREAM, DARK, FAB_BEIGE, FAB_BLUE,
    FAB_GREY, FAB_OLIVE, FAB_RED, OAK, PAPER, RUBBER, STEEL, STEEL_D, TOP, WHITE, WOOD_D,
    WOOD_L, WOOD_M, BLACK, book_stack, box_prop, chair, curtains_x, curtains_y, emit, picture,
    plant, table_lamp,
)


# ---------------------------------------------------------------------- FIRST-FLOOR HALLWAY
def furnish_hall1(mb, glows, cols, z):
    # runner rug with border
    mb.box((9.05, 3.45, z + 0.009), (1.06, 4.55, 0.018), (0.30, 0.14, 0.13, 1.0))
    mb.box((9.05, 3.45, z + 0.016), (0.86, 4.30, 0.010), (0.46, 0.30, 0.24, 1.0))
    mb.box((9.05, 3.45, z + 0.022), (0.58, 4.00, 0.008), (0.30, 0.16, 0.14, 1.0))
    # side cabinet against bedroom-side wall (hy=6.4), facing -hy
    cx, cy = 8.35, 6.13
    mb.box((cx, cy, z + 0.42), (1.12, 0.36, 0.76), WOOD_M)
    mb.box((cx, cy, z + 0.815), (1.18, 0.42, 0.04), WOOD_D)
    for dx in (-0.27, 0.27):
        mb.box((cx + dx, cy - 0.188, z + 0.43), (0.50, 0.018, 0.62), WOOD_L)
        mb.box((cx + dx, cy - 0.204, z + 0.50), (0.05, 0.02, 0.05), BRASS)
    for lx in (-0.50, 0.50):
        for ly in (-0.13, 0.13):
            mb.box((cx + lx, cy + ly, z + 0.02), (0.045, 0.045, 0.04), WOOD_D)
    # decor on cabinet
    lx, ly, lz = table_lamp(mb, cx - 0.33, cy, z + 0.836, shade_col=(0.80, 0.70, 0.50, 1.0), h=0.48)
    mb.cylinder((cx + 0.10, cy, z + 0.836), 0.055, 0.075, 0.22, 12, (0.34, 0.42, 0.46, 1.0))
    plant(mb, cx + 0.10, cy, z + 1.04, scale=0.42, leaf=(0.14, 0.26, 0.12, 1.0))
    mb.box((cx + 0.36, cy, z + 0.886), (0.16, 0.03, 0.10), WOOD_D, h=0.0, p=-10.0)       # photo frame
    mb.box((cx + 0.36, cy - 0.02, z + 0.888), (0.12, 0.012, 0.07), (0.60, 0.56, 0.48, 1.0), p=-10.0)
    picture(mb, cx, 6.305, z + 1.76, 0.92, 0.68, "-y", frame=WOOD_D, art=(0.44, 0.50, 0.46, 1.0))
    # window bench below W-H2 (hx 11.65..13.15 on front wall)
    bx, by = 12.40, 0.56
    mb.box((bx, by, z + 0.21), (1.68, 0.50, 0.38), WOOD_M)
    mb.box((bx, by, z + 0.43), (1.74, 0.56, 0.10), (0.46, 0.40, 0.34, 1.0))
    for dx in (-0.75, 0.75):
        for dy in (-0.18, 0.18):
            mb.box((bx + dx, by + dy, z + 0.02), (0.05, 0.05, 0.04), WOOD_M)
    for dx, col in ((-0.42, (0.36, 0.30, 0.22, 1.0)), (0.40, (0.20, 0.26, 0.32, 1.0))):
        mb.sphere((bx + dx, by + 0.02, z + 0.62), 0.20, col, segments=10, rings=6, scale=(1.0, 0.5, 0.9), p=-10.0)
    # wicker basket under bench + folded blanket
    mb.box((bx - 0.45, by + 0.02, z + 0.16), (0.42, 0.34, 0.26), (0.48, 0.37, 0.22, 1.0))
    mb.box((bx + 0.42, by, z + 0.50), (0.46, 0.36, 0.06), (0.54, 0.48, 0.40, 1.0))
    curtains_x(mb, 11.65, 13.15, 0.15, z + 0.88, z + 2.30, fab=FAB_BLUE)
    curtains_y(mb, 2.50, 3.90, 15.04, z + 0.88, z + 2.30, fab=FAB_BLUE)
    # wall art on front wall near hall
    picture(mb, 9.85, 0.16, z + 1.78, 0.62, 0.80, "+y", frame=WOOD_D, art=(0.42, 0.46, 0.56, 1.0))
    picture(mb, 10.55, 0.16, z + 1.80, 0.44, 0.54, "+y", frame=OAK, art=(0.52, 0.44, 0.34, 1.0))
    # plants in corners
    plant(mb, 14.62, 0.72, z, scale=1.05, tall=True)
    plant(mb, 3.66, 0.72, z, scale=0.85, tall=True, leaf=(0.12, 0.24, 0.10, 1.0))
    # small framed photos on stair-side wall
    picture(mb, 15.09, 1.25, z + 1.75, 0.52, 0.66, "-x", frame=WOOD_D, art=(0.48, 0.44, 0.38, 1.0))
    cols.append(("col_hall_cabinet", (cx, cy, z + 0.43), (1.16, 0.42, 0.86)))
    cols.append(("col_hall_bench", (bx, by, z + 0.26), (1.72, 0.56, 0.52)))
    emit(glows, "lamp_hall_cabinet", "SB-H2", (lx, ly, lz), (0.24, 0.24, 0.19), (1.0, 0.82, 0.54, 1.0))
    emit(glows, "fixture_hall1", "SB-H2", (8.2, 3.2, z + 2.73), (0.46, 0.46, 0.07), (1.0, 0.94, 0.82, 1.0))


def furnish_hall2(mb, glows, cols, z):
    """Second-floor hallway (attic level)."""
    mb.box((6.9, 3.3, z + 0.009), (1.0, 4.3, 0.018), (0.27, 0.16, 0.14, 1.0))
    mb.box((6.9, 3.3, z + 0.016), (0.80, 4.0, 0.010), (0.40, 0.28, 0.24, 1.0))
    # narrow console against front wall
    cx, cy = 8.3, 0.55
    mb.box((cx, cy, z + 0.40), (1.05, 0.34, 0.72), WOOD_M)
    mb.box((cx, cy, z + 0.78), (1.12, 0.40, 0.04), WOOD_D)
    for lx in (-0.46, 0.46):
        for ly in (-0.12, 0.12):
            mb.box((cx + lx, cy + ly, z + 0.02), (0.045, 0.045, 0.04), WOOD_D)
    book_stack(mb, cx - 0.2, cy, z + 0.803, rot=8.0, n=2, seed=2)
    mb.cylinder((cx + 0.22, cy, z + 0.80), 0.08, 0.10, 0.20, 12, (0.36, 0.30, 0.22, 1.0))
    plant(mb, cx + 0.22, cy, z + 0.98, scale=0.4, leaf=(0.16, 0.22, 0.12, 1.0))
    picture(mb, cx, 0.15, z + 1.72, 0.86, 0.62, "+y", frame=WOOD_D, art=(0.40, 0.44, 0.42, 1.0))
    # stored keepsakes along hall walls away from the walking line
    box_prop(mb, 0.85, 0.80, z, 0.62, 0.52, 0.46, label=True)
    box_prop(mb, 1.42, 0.74, z, 0.50, 0.44, 0.36, col=(0.42, 0.33, 0.22, 1.0))
    box_prop(mb, 0.90, 0.82, z + 0.46, 0.44, 0.40, 0.34, rot=12.0)
    # rolled rug leaning at corner
    mb.cylinder((14.35, 0.85, z + 0.16), 0.12, 0.12, 1.6, 10, (0.36, 0.24, 0.20, 1.0), p=0.0, h=90.0)
    plant(mb, 14.55, 5.2, z, scale=0.9, tall=True, leaf=(0.17, 0.22, 0.12, 1.0))
    cols.append(("col_hall2_boxes", (1.10, 0.80, z + 0.40), (1.4, 0.62, 0.85)))
    emit(glows, "fixture_hall2", "SB-H3", (7.6, 3.2, z + 2.73), (0.42, 0.42, 0.07), (1.0, 0.90, 0.74, 1.0))


# ---------------------------------------------------------------------- BATHROOM
def _towel(mb, x, y, z, w=0.34, h=0.55, col=FAB_BEIGE, axis="y"):
    """Folded towel hanging over a rail: long along y or x."""
    if axis == "y":
        mb.box((x, y, z), (0.06, w, h), col)
        mb.box((x + 0.03, y, z + 0.02), (0.025, w * 0.94, h * 0.96), (min(1.0, col[0] * 1.12), min(1.0, col[1] * 1.12), min(1.0, col[2] * 1.12), 1.0))
        mb.box((x, y, z + h * 0.42), (0.07, w + 0.02, 0.06), (min(1.0, col[0] * 1.2), min(1.0, col[1] * 1.2), min(1.0, col[2] * 1.2), 1.0))
    else:
        mb.box((x, y, z), (w, 0.06, h), col)
        mb.box((x, y - 0.03, z + 0.02), (w * 0.94, 0.025, h * 0.96), (min(1.0, col[0] * 1.12), min(1.0, col[1] * 1.12), min(1.0, col[2] * 1.12), 1.0))


def furnish_bathroom(mb, glows, cols, z):
    # ---- vanity along wall hx=3.2 (hy 4.20..5.70), facing -hx ----
    vy, vz0 = 4.95, z + 0.06
    mb.box((2.92, vy, z + 0.45), (0.52, 1.46, 0.74), (0.29, 0.36, 0.40, 1.0))
    mb.box((2.65, vy, z + 0.03), (0.04, 1.36, 0.08), (0.06, 0.06, 0.07, 1.0)) if False else None
    for dy in (-0.36, 0.36):
        mb.box((2.648, vy + dy, z + 0.46), (0.022, 0.68, 0.64), (0.33, 0.41, 0.45, 1.0))
        mb.box((2.632, vy + dy - 0.24, z + 0.56), (0.025, 0.03, 0.15), CHROME)
    mb.box((2.90, vy, z + 0.845), (0.60, 1.54, 0.05), (0.80, 0.80, 0.77, 1.0))
    # vessel basin + faucet
    mb.cylinder((2.90, vy, z + 0.87), 0.20, 0.235, 0.14, 18, CERAMIC)
    mb.cylinder((2.90, vy, z + 1.005), 0.195, 0.195, 0.012, 18, (0.72, 0.76, 0.78, 1.0))
    mb.cylinder((2.70, vy, z + 0.87), 0.028, 0.024, 0.16, 10, CHROME)
    mb.limb((2.70, vy, z + 1.03), (2.70, vy, z + 1.12), 0.018, 0.016, CHROME, segments=8)
    mb.limb((2.70, vy, z + 1.12), (2.86, vy, z + 1.12), 0.016, 0.014, CHROME, segments=8)
    mb.limb((2.86, vy, z + 1.12), (2.86, vy, z + 1.07), 0.014, 0.013, CHROME, segments=8)
    # mirror + frame + light bar above
    mb.box((3.10, vy, z + 2.31), (0.10, 0.80, 0.08), STEEL_D)
    emit(glows, "vanity_light", "SB-BA", (3.035, vy, z + 2.31), (0.03, 0.66, 0.06), (1.0, 0.95, 0.86, 1.0))
    # toiletries on vanity
    mb.cylinder((2.86, vy - 0.52, z + 0.87), 0.035, 0.038, 0.14, 10, (0.70, 0.74, 0.70, 1.0))
    mb.cylinder((2.86, vy - 0.45, z + 0.87), 0.030, 0.030, 0.10, 9, (0.34, 0.46, 0.56, 1.0))
    mb.cylinder((2.88, vy + 0.50, z + 0.87), 0.042, 0.040, 0.11, 10, (0.82, 0.80, 0.74, 1.0))
    for k in range(3):
        mb.limb((2.88 + (k - 1) * 0.02, vy + 0.50, z + 0.97), (2.86 + (k - 1) * 0.035, vy + 0.50 + (k - 1) * 0.02, z + 1.13), 0.007, 0.006, (0.80, 0.36, 0.34, 1.0) if k == 0 else ((0.24, 0.44, 0.60, 1.0) if k == 1 else (0.32, 0.56, 0.38, 1.0)), segments=5)
    mb.box((2.90, vy + 0.30, z + 0.90), (0.18, 0.12, 0.06), (0.74, 0.72, 0.66, 1.0), h=15.0)
    cols.append(("col_vanity", (2.90, vy, z + 0.46), (0.60, 1.54, 0.92)))
    # ---- toilet along wall hx=3.2 at hy=7.15, facing -hx ----
    ty = 7.15
    mb.box((2.96, ty, z + 0.82), (0.22, 0.44, 0.42), CERAMIC)
    mb.box((2.84, ty, z + 1.045), (0.26, 0.46, 0.045), (0.90, 0.91, 0.90, 1.0))
    mb.cylinder((2.84, ty, z + 1.07), 0.035, 0.035, 0.012, 10, CHROME)
    mb.sphere((2.62, ty, z + 0.36), 0.20, CERAMIC, segments=14, rings=8, scale=(1.35, 0.82, 0.72))
    mb.cylinder((2.60, ty, z + 0.44), 0.19, 0.20, 0.035, 16, (0.92, 0.93, 0.92, 1.0)) if False else None
    mb.sphere((2.60, ty, z + 0.50), 0.19, (0.92, 0.93, 0.92, 1.0), segments=14, rings=5, scale=(1.30, 0.82, 0.11))
    mb.sphere((2.63, ty, z + 0.507), 0.12, (0.25, 0.28, 0.30, 1.0), segments=12, rings=4, scale=(1.30, 0.78, 0.06))
    cols.append(("col_toilet", (2.74, ty, z + 0.42), (0.62, 0.46, 0.84)))
    # toilet-roll holder + roll + small bin
    mb.box((3.14, ty - 0.42, z + 0.78), (0.025, 0.14, 0.09), CHROME)
    mb.cylinder((3.06, ty - 0.42, z + 0.75), 0.052, 0.052, 0.11, 10, (0.90, 0.90, 0.88, 1.0), p=90.0)
    mb.cylinder((2.85, ty - 0.48, z), 0.11, 0.13, 0.30, 12, STEEL_D)
    # ---- bathtub / shower along back wall (hy 11.45..12.5, hx 0.45..2.80) ----
    bx, by, bl, bw_b, bh = 1.62, 11.94, 2.36, 0.78, 0.56
    mb.box((bx, by, z + bh * 0.5), (bl, bw_b, bh), (0.88, 0.89, 0.88, 1.0))
    mb.box((bx, by - 0.01, z + bh + 0.012), (bl - 0.20, bw_b - 0.18, 0.03), (0.46, 0.56, 0.62, 1.0))
    mb.box((bx, by - 0.01, z + bh + 0.035), (bl - 0.14, bw_b - 0.12, 0.03), (0.86, 0.87, 0.86, 1.0)) if False else None
    for cx2 in (bx - bl * 0.5 + 0.09, bx + bl * 0.5 - 0.09):
        mb.box((cx2, by, z + bh + 0.03), (0.18, bw_b, 0.06), CERAMIC)
    for cy2 in (by - bw_b * 0.5 + 0.09, by + bw_b * 0.5 - 0.09):
        mb.box((bx, cy2, z + bh + 0.03), (bl, 0.18, 0.06), CERAMIC)
    # tiled shower surround wall
    mb.box((bx, 12.55, z + 1.32), (bl + 0.08, 0.05, 1.60), (0.74, 0.80, 0.82, 1.0))
    mb.box((bx, 12.52, z + 2.14), (bl + 0.10, 0.06, 0.05), CHROME)
    # shower riser, arm & head, mixer tap
    sx = 0.72
    mb.cylinder((sx, 12.46, z + 0.75), 0.018, 0.018, 1.28, 8, CHROME)
    mb.limb((sx, 12.46, z + 2.03), (sx, 12.02, z + 2.10), 0.016, 0.016, CHROME, segments=8)
    mb.cylinder((sx, 12.00, z + 2.08), 0.115, 0.07, 0.045, 14, CHROME, p=18.0)
    mb.box((sx, 12.46, z + 0.80), (0.18, 0.08, 0.07), CHROME)
    mb.cylinder((sx - 0.12, 12.40, z + 0.56), 0.03, 0.03, 0.08, 8, CHROME, p=90.0) if False else None
    # mixer taps on tub edge
    mb.cylinder((bx - 0.85, 12.20, z + bh), 0.028, 0.026, 0.12, 8, CHROME)
    mb.limb((bx - 0.85, 12.20, z + bh + 0.12), (bx - 0.85, 12.05, z + bh + 0.16), 0.02, 0.018, CHROME, segments=6)
    # glass shower screen (front edge, right half of tub)
    scr = mb  # glass mesh created separately in builder? use solid thin tinted frame with alpha-like pale colour
    mb.box((bx + 0.62, by - bw_b * 0.5 + 0.02, z + bh + 0.70), (1.10, 0.025, 1.36), (0.58, 0.68, 0.72, 1.0))
    mb.box((bx + 0.62, by - bw_b * 0.5 + 0.02, z + bh + 0.70), (1.16, 0.04, 0.04), CHROME) if False else None
    for ex in (bx + 0.08, bx + 1.16):
        mb.box((ex, by - bw_b * 0.5 + 0.02, z + bh + 0.70), (0.035, 0.04, 1.38), CHROME)
    mb.box((bx + 0.62, by - bw_b * 0.5 + 0.02, z + bh + 1.39), (1.12, 0.04, 0.035), CHROME)
    # shampoo bottles on tub rim
    for k, (bxx, col) in enumerate(((bx + 0.95, (0.72, 0.36, 0.28, 1.0)), (bx + 1.04, (0.28, 0.46, 0.60, 1.0)), (bx + 1.12, (0.74, 0.72, 0.58, 1.0)))):
        mb.cylinder((bxx, 12.26, z + bh + 0.04), 0.036, 0.032, 0.16 + 0.02 * (k % 2), 9, col)
        mb.cylinder((bxx, 12.26, z + bh + 0.20 + 0.02 * (k % 2)), 0.018, 0.018, 0.03, 8, WHITE)
    cols.append(("col_bathtub", (bx, by, z + 0.62), (bl, bw_b + 0.06, 1.24)))
    # ---- storage cabinet on wall hx=0 (hy 1.15..2.55) ----
    mb.box((0.30, 1.85, z + 0.95), (0.52, 1.36, 1.90), (0.62, 0.64, 0.62, 1.0))
    for dy in (-0.34, 0.34):
        mb.box((0.575, 1.85 + dy, z + 0.96), (0.022, 0.64, 1.76), (0.68, 0.70, 0.68, 1.0))
        mb.box((0.592, 1.85 + dy - 0.24, z + 1.05), (0.025, 0.03, 0.14), CHROME)
    mb.box((0.30, 1.85, z + 1.93), (0.50, 1.20, 0.24), (0.42, 0.34, 0.26, 1.0))       # storage boxes on top
    _towel(mb, 0.575, 1.85, z + 1.43, w=0.26, h=0.42, col=(0.78, 0.78, 0.74, 1.0))
    cols.append(("col_bath_cabinet", (0.30, 1.85, z + 0.95), (0.56, 1.38, 1.90)))
    # ---- washing machine (wall hx=0, hy 8.65) ----
    wx, wy = 0.48, 8.65
    mb.box((wx, wy, z + 0.43), (0.60, 0.62, 0.86), (0.82, 0.83, 0.82, 1.0))
    mb.box((wx + 0.305, wy, z + 0.44), (0.02, 0.56, 0.76), (0.76, 0.77, 0.77, 1.0))
    mb.cylinder((wx + 0.32, wy, z + 0.40), 0.20, 0.20, 0.025, 18, CHROME, p=0.0, h=0.0, r=-90.0)
    mb.cylinder((wx + 0.325, wy, z + 0.40), 0.155, 0.155, 0.03, 18, (0.08, 0.10, 0.12, 1.0), r=-90.0)
    mb.box((wx + 0.32, wy, z + 0.77), (0.02, 0.52, 0.10), (0.66, 0.68, 0.68, 1.0))
    mb.cylinder((wx + 0.335, wy + 0.16, z + 0.77), 0.028, 0.028, 0.025, 10, STEEL_D, r=-90.0)
    cols.append(("col_washer", (wx, wy, z + 0.43), (0.62, 0.64, 0.86)))
    # ---- towel rack on wall hx=0 above washer area (hy 9.4..10.4) ----
    mb.limb((0.10, 9.35, z + 1.62), (0.10, 10.45, z + 1.62), 0.018, 0.018, CHROME, segments=8)
    for ty2 in (9.52, 10.28):
        mb.cylinder((0.06, ty2, z + 1.62), 0.02, 0.02, 0.09, 6, CHROME, r=-90.0)
    _towel(mb, 0.16, 9.72, z + 1.32, w=0.36, h=0.56, col=(0.78, 0.78, 0.74, 1.0))
    _towel(mb, 0.14, 10.14, z + 1.34, w=0.34, h=0.52, col=(0.30, 0.42, 0.52, 1.0))
    # ---- accessories: bath mat, hamper, small stool, extra mirror, plant ----
    mb.box((2.25, 9.20, z + 0.010), (1.20, 0.68, 0.02), (0.36, 0.42, 0.46, 1.0))
    mb.box((2.25, 9.20, z + 0.021), (1.04, 0.54, 0.010), (0.52, 0.58, 0.60, 1.0))
    hx_, hy_ = 2.72, 9.85
    mb.cylinder((hx_, hy_, z), 0.20, 0.24, 0.50, 14, (0.48, 0.38, 0.25, 1.0), caps=False)
    mb.cylinder((hx_, hy_, z), 0.19, 0.19, 0.02, 14, (0.48, 0.38, 0.25, 1.0))
    mb.sphere((hx_, hy_, z + 0.46), 0.19, (0.52, 0.54, 0.58, 1.0), segments=9, rings=5, scale=(1.0, 1.0, 0.55))
    mb.sphere((hx_ + 0.05, hy_ - 0.06, z + 0.53), 0.12, (0.66, 0.64, 0.58, 1.0), segments=8, rings=5, scale=(1.0, 0.9, 0.6))
    plant(mb, 0.50, 11.85, z, scale=0.85, tall=True, leaf=(0.14, 0.28, 0.16, 1.0))
    plant(mb, 0.55, 3.95, z, scale=0.55, tall=False, leaf=(0.16, 0.26, 0.14, 1.0))
    # ceiling fixture
    emit(glows, "fixture_bath", "SB-BA", (1.60, 5.2, z + 2.73), (0.46, 0.46, 0.07), (0.94, 0.97, 1.0, 1.0))
    emit(glows, "fixture_bath_back", "SB-BA", (1.60, 10.6, z + 2.73), (0.36, 0.36, 0.06), (0.94, 0.97, 1.0, 1.0))


# ---------------------------------------------------------------------- MAIN BEDROOM
def _shelf_books(mb, x, y, z0, n_shelves, shelf_h, width, depth, along_y=True, seed=0):
    for i in range(n_shelves):
        sz = z0 + i * shelf_h
        cursor = (y if along_y else x) - width * 0.5 + 0.08
        k = 0
        while cursor < (y if along_y else x) + width * 0.5 - 0.10:
            wb = 0.04 + 0.02 * ((k * 7 + i * 3 + seed) % 4)
            hb = min(shelf_h - 0.08, 0.22 + 0.04 * ((k * 5 + i + seed) % 4))
            col = BOOK_COLS[(k * 3 + i * 2 + seed) % len(BOOK_COLS)]
            if (k + i + seed) % 8 == 6:
                cursor += 0.07
                k += 1
                continue
            if along_y:
                mb.box((x, cursor + wb * 0.5, sz + hb * 0.5), (depth, wb * 0.92, hb), col)
            else:
                mb.box((cursor + wb * 0.5, y, sz + hb * 0.5), (wb * 0.92, depth, hb), col)
            cursor += wb + 0.007
            k += 1


def furnish_bedroom(mb, glows, cols, z):
    # Simple replacement rug, clear of the bed and desk.
    mb.box((7.25, 8.35, z + 0.009), (2.15, 1.45, 0.018), (0.20, 0.24, 0.32, 1.0))
    mb.box((7.25, 8.35, z + 0.016), (1.92, 1.22, 0.010), (0.42, 0.44, 0.48, 1.0))
    mb.box((7.25, 8.35, z + 0.022), (1.62, 0.94, 0.008), (0.24, 0.28, 0.36, 1.0))
    # The furnished-bed GLB is the only bed surface; avoid duplicate mattress geometry.
    bx, by = 4.10, 10.95
    cols.append(("col_bed", (bx, by, z + 1.20), (2.57, 1.76, 2.40)))
    # nightstands (two, flanking bed against back wall)
    for nx, items in ((5.52, "right"),):
        ny = 11.90
        mb.box((nx, ny, z + 0.28), (0.50, 0.46, 0.52), WOOD_M)
        mb.box((nx, ny, z + 0.555), (0.54, 0.50, 0.035), WOOD_D)
        mb.box((nx, ny - 0.235, z + 0.38), (0.42, 0.02, 0.20), WOOD_L)
        mb.box((nx, ny - 0.25, z + 0.38), (0.10, 0.022, 0.025), BRASS)
        mb.box((nx, ny - 0.235, z + 0.14), (0.42, 0.02, 0.20), WOOD_L)
        mb.box((nx, ny - 0.25, z + 0.14), (0.10, 0.022, 0.025), BRASS)
        if items == "left":
            mb.box((nx - 0.12, ny - 0.06, z + 0.625), (0.16, 0.09, 0.085), (0.07, 0.07, 0.08, 1.0), h=-12.0)   # alarm clock
            mb.box((nx - 0.12, ny - 0.108, z + 0.63), (0.10, 0.008, 0.035), (0.36, 0.10, 0.08, 1.0), h=-12.0)
            mb.box((nx + 0.12, ny - 0.05, z + 0.582), (0.075, 0.155, 0.012), (0.05, 0.05, 0.06, 1.0), h=14.0)      # phone
            book_stack(mb, nx + 0.08, ny + 0.05, z + 0.575, rot=76.0, n=2, seed=6)
        else:
            lx, ly, lz = table_lamp(mb, nx + 0.08, ny + 0.02, z + 0.575, shade_col=(0.82, 0.72, 0.54, 1.0), h=0.46)
            emit(glows, "bedside_lamp", "SB-BR", (lx, ly, lz), (0.22, 0.22, 0.17), (1.0, 0.82, 0.56, 1.0))
            mb.box((nx - 0.14, ny - 0.03, z + 0.64), (0.13, 0.03, 0.17), WOOD_D, p=-8.0, h=14.0)
            mb.box((nx - 0.14, ny - 0.045, z + 0.642), (0.09, 0.012, 0.12), (0.58, 0.55, 0.48, 1.0), p=-8.0, h=14.0)
            mb.box((nx - 0.16, ny + 0.12, z + 0.605), (0.22, 0.12, 0.06), (0.56, 0.60, 0.62, 1.0), h=8.0)       # tissue box
        cols.append((f"col_nightstand_{items}", (nx, ny, z + 0.29), (0.52, 0.48, 0.58)))
    # wardrobe against wall hx=10.6, hy 8.5..10.7 facing -hx
    wx, wy, wl, wd, wh = 10.20, 9.60, 2.16, 0.60, 2.16
    mb.box((wx, wy, z + wh * 0.5), (wd, wl, wh), WOOD_M)
    mb.box((wx, wy, z + wh + 0.02), (wd + 0.06, wl + 0.06, 0.05), WOOD_D)
    for i in range(3):
        dy = wy - wl * 0.5 + (i + 0.5) * wl / 3.0
        mb.box((wx - wd * 0.5 - 0.012, dy, z + 1.02), (0.03, wl / 3.0 - 0.05, 1.95), shade(WOOD_L if i != 1 else WOOD_M, 1.0))
        mb.box((wx - wd * 0.5 - 0.032, dy + (0.24 if i != 1 else 0.10), z + 1.0), (0.026, 0.032, 0.22), BRASS)
    # boxes & basket on top of wardrobe
    box_prop(mb, wx, wy - 0.55, z + wh + 0.05, 0.48, 0.62, 0.34, label=False)
    mb.box((wx, wy + 0.50, z + wh + 0.20), (0.46, 0.56, 0.28), (0.42, 0.34, 0.24, 1.0))
    mb.box((wx, wy + 0.50, z + wh + 0.345), (0.48, 0.24, 0.02), (0.48, 0.38, 0.26, 1.0))
    cols.append(("col_wardrobe", (wx, wy, z + wh * 0.5), (wd + 0.04, wl, wh)))
    # bookshelf against wall hx=3.2 at hy 7.85..8.95, facing +hx
    sx, sy, sl, sd, sh = 3.42, 8.40, 1.08, 0.30, 1.86
    mb.box((sx, sy, z + sh * 0.5), (sd, sl, sh), WOOD_M)
    mb.box((sx + 0.02, sy, z + sh * 0.5), (sd - 0.08, sl - 0.10, sh - 0.12), WOOD_D)
    for i in range(5):
        sz = z + 0.12 + i * 0.40
        mb.box((sx + 0.025, sy, sz - 0.02), (sd - 0.04, sl - 0.08, 0.035), WOOD_L)
        if i < 4:
            _shelf_books(mb, sx + 0.075, sy, sz, 1, 0.36, sl - 0.10, 0.21, along_y=True, seed=4 + i)
    plant(mb, sx + 0.06, sy + 0.26, z + sh + 0.01, scale=0.42) if False else None
    mb.cylinder((sx + 0.06, sy + 0.28, z + sh - 0.02), 0.08, 0.10, 0.15, 10, (0.32, 0.28, 0.24, 1.0))
    plant(mb, sx + 0.06, sy + 0.28, z + sh + 0.11, scale=0.42)
    cols.append(("col_bookshelf_br", (sx, sy, z + sh * 0.5), (sd + 0.05, sl + 0.04, sh)))
    # curtains on bedroom window W_BR1 (hx 6.15..7.65, hy=12.6)
    curtains_x(mb, 6.15, 7.65, 12.46, z + 0.90, z + 2.34, fab=FAB_BLUE)
    # laundry basket with clothes
    lx, ly = 8.95, 11.95
    mb.cylinder((lx, ly, z), 0.21, 0.25, 0.50, 14, (0.46, 0.36, 0.24, 1.0), caps=False)
    mb.cylinder((lx, ly, z), 0.20, 0.20, 0.025, 14, (0.40, 0.30, 0.20, 1.0))
    for k, (ox, oy, col) in enumerate(((0.0, 0.0, (0.50, 0.52, 0.56, 1.0)), (0.08, -0.06, (0.30, 0.38, 0.48, 1.0)), (-0.07, 0.06, (0.58, 0.54, 0.48, 1.0)))):
        mb.sphere((lx + ox, ly + oy, z + 0.48 + 0.02 * k), 0.13, col, segments=9, rings=5, scale=(1.1, 1.0, 0.5))
    cols.append(("col_laundry", (lx, ly, z + 0.27), (0.50, 0.50, 0.56)))
    # slippers beside bed
    for k, ox in enumerate((-0.08, 0.08)):
        mb.box((5.25 + ox, 9.92 - 0.03 * k, z + 0.025), (0.095, 0.24, 0.045), (0.32, 0.26, 0.24, 1.0), h=8.0)
        mb.sphere((5.25 + ox, 9.84 - 0.03 * k, z + 0.055), 0.05, (0.34, 0.28, 0.26, 1.0), segments=7, rings=4, scale=(1.0, 1.1, 0.62))
    # pictures on back wall flanking the window and on wall behind bed
    picture(mb, 4.55, 12.49, z + 1.86, 0.58, 0.72, "-y", frame=WOOD_D, art=(0.46, 0.44, 0.40, 1.0))
    picture(mb, 5.30, 12.49, z + 1.94, 0.36, 0.46, "-y", frame=OAK, art=(0.36, 0.46, 0.52, 1.0))
    picture(mb, 8.95, 12.49, z + 1.80, 0.62, 0.76, "-y", frame=OAK, art=(0.50, 0.42, 0.34, 1.0))
    picture(mb, 3.29, 9.95, z + 1.80, 0.72, 0.54, "+x", frame=WOOD_D, art=(0.38, 0.44, 0.48, 1.0))
    picture(mb, 3.29, 9.10, z + 1.74, 0.48, 0.62, "+x", frame=OAK, art=(0.52, 0.46, 0.36, 1.0))
    # small personal items: mug on nightstand already; a robe on door-hook, a plant near window
    plant(mb, 9.10, 12.15, z, scale=0.65, tall=True, leaf=(0.12, 0.26, 0.12, 1.0))
    emit(glows, "fixture_bedroom", "SB-BR", (6.9, 9.2, z + 2.73), (0.46, 0.46, 0.07), (1.0, 0.92, 0.78, 1.0))


# ---------------------------------------------------------------------- ATTIC + EVIDENCE
def build_cupboard_a_evidence(mb, z):
    """Lived-in evidence inside Cupboard A (hx 8.25..9.75, hy 6.4..7.25)."""
    # A simple sleeping bag laid flat on the cupboard floor.
    mb.box((9.0, 6.84, z + 0.055), (1.22, 0.66, 0.10), (0.20, 0.25, 0.16, 1.0))
    mb.box((9.0, 6.84, z + 0.111), (1.08, 0.54, 0.025), (0.27, 0.32, 0.21, 1.0))
    # folded / piled clothing
    for k, col in enumerate(((0.14, 0.18, 0.26, 1.0), (0.24, 0.24, 0.26, 1.0), (0.34, 0.16, 0.15, 1.0), (0.22, 0.28, 0.20, 1.0))):
        mb.box((9.44 - 0.02 * (k % 2), 6.58, z + 0.07 + k * 0.065), (0.30 - 0.015 * (k % 2), 0.24, 0.062), col, h=(-1) ** k * 5.0)
    # draped shirt hanging on a hook
    mb.sphere((9.50, 6.47, z + 1.44), 0.15, (0.20, 0.24, 0.30, 1.0), segments=9, rings=5, scale=(0.95, 0.34, 1.75))
    mb.box((9.50, 6.47, z + 1.24), (0.10, 0.04, 0.06), STEEL)
    mb.sphere((8.62, 6.47, z + 1.38), 0.14, (0.32, 0.20, 0.16, 1.0), segments=9, rings=5, scale=(1.0, 0.34, 1.65))
    # backpack leaning on the left
    bp = (0.16, 0.22, 0.34, 1.0)
    # The malformed round blue backpack prop is omitted.
    # food wrappers / snack packets
    wrappers = [
        ((8.74, 7.03, z + 0.030, 0.19, 0.13, 0.03, 22.0, (0.72, 0.42, 0.12, 1.0))),
        ((9.12, 7.06, z + 0.028, 0.17, 0.12, 0.03, -14.0, (0.68, 0.18, 0.16, 1.0))),
        ((9.34, 7.02, z + 0.030, 0.20, 0.14, 0.03, 9.0, (0.24, 0.44, 0.56, 1.0))),
        ((8.92, 6.62, z + 0.155, 0.16, 0.11, 0.025, 34.0, (0.78, 0.66, 0.22, 1.0))),
        ((9.22, 6.94, z + 0.032, 0.13, 0.10, 0.028, -28.0, (0.82, 0.80, 0.76, 1.0))),
    ]
    for wx, wy, wz, ww, wd, wh, hrot, col in wrappers:
        mb.box((wx, wy, wz), (ww, wd, wh), col, h=hrot, p=6.0)
        mb.box((wx, wy, wz + 0.006), (ww * 0.5, wd * 0.6, wh * 0.7), shade(col, 1.35), h=hrot)
    # empty plastic bottles: some standing, one on its side
    bottle_col = (0.48, 0.60, 0.67, 1.0)
    for bx, by, lying in ((9.66, 6.70, False), (8.34, 7.00, False), (9.28, 6.80, False)):
        mb.cylinder((bx, by, z + 0.10 if not lying else z + 0.045), 0.046, 0.046, 0.24, 10, bottle_col, p=90.0 if lying else 0.0, h=30.0 if lying else 0.0)
        mb.cylinder((bx, by, z + 0.34), 0.024, 0.022, 0.045, 9, (0.16, 0.28, 0.42, 1.0))
        mb.cylinder((bx, by, z + 0.18), 0.048, 0.048, 0.055, 10, (0.86, 0.86, 0.82, 1.0))
    # glass bottle + cans
    mb.cylinder((8.60, 7.06, z + 0.02), 0.036, 0.036, 0.21, 10, (0.24, 0.34, 0.22, 1.0))
    mb.cylinder((8.60, 7.06, z + 0.23), 0.014, 0.014, 0.08, 8, (0.24, 0.34, 0.22, 1.0))
    for cx, cy in ((9.02, 7.08), (9.48, 7.04)):
        mb.cylinder((cx, cy, z + 0.02), 0.034, 0.034, 0.115, 10, (0.62, 0.64, 0.66, 1.0))
        mb.cylinder((cx, cy, z + 0.135), 0.030, 0.030, 0.006, 10, (0.30, 0.32, 0.34, 1.0))
    # phone charger brick in the wall socket + trailing cable to a phone on the sleeping bag
    mb.box((8.86, 6.445, z + 0.36), (0.09, 0.06, 0.11), (0.88, 0.88, 0.86, 1.0))
    mb.box((8.86, 6.43, z + 0.60), (0.11, 0.03, 0.12), WHITE)                             # wall socket
    cable = [(8.86, 6.43, z + 0.36), (8.86, 6.36, z + 0.14), (8.92, 6.42, z + 0.17), (9.00, 6.55, z + 0.175), (8.99, 6.72, z + 0.16)]
    for a, b in zip(cable[:-1], cable[1:]):
        mb.limb(a, b, 0.010, 0.010, (0.86, 0.86, 0.84, 1.0), segments=5)
    mb.box((8.99, 6.75, z + 0.165), (0.08, 0.16, 0.014), (0.04, 0.045, 0.06, 1.0), h=12.0)  # phone
    mb.box((8.99, 6.75, z + 0.174), (0.066, 0.135, 0.006), (0.10, 0.16, 0.24, 1.0), h=12.0)
    # paperback book, battery pack, paper bag
    mb.box((9.10, 6.70, z + 0.17), (0.20, 0.26, 0.035), (0.36, 0.24, 0.16, 1.0), h=-18.0)
    mb.box((9.10, 6.70, z + 0.19), (0.185, 0.245, 0.028), PAPER, h=-18.0)
    mb.box((8.80, 6.88, z + 0.165), (0.14, 0.085, 0.06), (0.08, 0.08, 0.09, 1.0), h=24.0)
    mb.box((9.55, 6.98, z + 0.14), (0.20, 0.16, 0.26), (0.56, 0.44, 0.28, 1.0), h=-8.0, p=-10.0)
    # an unplugged power bank + earbuds case
    mb.cylinder((8.72, 6.60, z + 0.15), 0.022, 0.022, 0.09, 8, (0.20, 0.22, 0.26, 1.0), p=90.0)
    mb.sphere((9.08, 6.98, z + 0.045), 0.045, (0.84, 0.84, 0.82, 1.0), segments=9, rings=5, scale=(1.2, 0.9, 0.55))
    # crumpled paper tissues / dust clumps
    for tx, ty in ((8.50, 6.96), (9.42, 6.92), (8.98, 7.02)):
        mb.sphere((tx, ty, z + 0.045), 0.05, (0.72, 0.70, 0.64, 1.0), segments=7, rings=4, scale=(1.2, 0.9, 0.55))


def furnish_attic(mb, glows, cols, z):
    # faded rug on the open floor
    mb.box((5.0, 9.05, z + 0.009), (2.5, 1.15, 0.018), (0.26, 0.16, 0.13, 1.0))
    mb.box((5.0, 9.05, z + 0.016), (2.22, 0.88, 0.010), (0.34, 0.25, 0.20, 1.0))
    # old dresser against back wall (hy=12.6) at hx 1.9..3.1
    dx, dy = 2.25, 12.20
    mb.box((dx, dy, z + 0.68), (1.52, 0.58, 1.30), (0.30, 0.23, 0.17, 1.0))
    mb.box((dx, dy, z + 1.345), (1.58, 0.64, 0.05), WOOD_D)
    for row in range(3):
        for colx in (-0.36, 0.36):
            mb.box((dx + colx, dy - 0.30, z + 0.24 + row * 0.38), (0.66, 0.025, 0.30), (0.36, 0.28, 0.20, 1.0))
            mb.box((dx + colx, dy - 0.32, z + 0.24 + row * 0.38), (0.12, 0.03, 0.03), BRASS)
    # dusty decor on dresser: old radio, globe, stacked books, doily boxes
    mb.box((dx - 0.42, dy, z + 1.49), (0.40, 0.22, 0.24), (0.24, 0.18, 0.12, 1.0))
    mb.box((dx - 0.42, dy - 0.118, z + 1.49), (0.30, 0.015, 0.14), (0.48, 0.38, 0.24, 1.0))
    mb.cylinder((dx - 0.56, dy - 0.13, z + 1.48), 0.030, 0.030, 0.02, 8, BRASS, r=-90.0)
    mb.cylinder((dx - 0.47, dy - 0.13, z + 1.48), 0.030, 0.030, 0.02, 8, BRASS, r=-90.0)
    mb.cylinder((dx + 0.34, dy, z + 1.37), 0.07, 0.09, 0.03, 12, WOOD_D)
    mb.sphere((dx + 0.34, dy, z + 1.58), 0.18, (0.42, 0.44, 0.40, 1.0), segments=12, rings=7)
    mb.limb((dx + 0.34, dy, z + 1.72), (dx + 0.34, dy - 0.06, z + 1.84), 0.018, 0.018, BRASS, segments=5)
    book_stack(mb, dx + 0.02, dy - 0.02, z + 1.37, rot=5.0, n=3, seed=7)
    mb.box((dx + 0.02, dy + 0.02, z + 1.545), (0.28, 0.22, 0.14), (0.50, 0.46, 0.40, 1.0))
    cols.append(("col_attic_dresser", (dx, dy, z + 0.68), (1.58, 0.64, 1.36)))
    # covered armchair
    ax, ay = 4.22, 11.82
    mb.box((ax, ay, z + 0.34), (0.90, 0.86, 0.42), (0.62, 0.60, 0.55, 1.0))
    mb.box((ax, ay + 0.36, z + 0.78), (0.90, 0.22, 0.78), (0.60, 0.58, 0.53, 1.0), p=-8.0)
    for sx in (-0.46, 0.46):
        mb.box((ax + sx, ay, z + 0.56), (0.20, 0.82, 0.44), (0.60, 0.58, 0.53, 1.0))
    mb.sphere((ax, ay + 0.10, z + 0.60), 0.48, (0.66, 0.64, 0.58, 1.0), segments=11, rings=7, scale=(1.05, 1.05, 0.72))
    mb.sphere((ax, ay + 0.42, z + 0.88), 0.40, (0.66, 0.64, 0.58, 1.0), segments=10, rings=6, scale=(1.10, 0.55, 1.15))
    mb.box((ax - 0.12, ay - 0.46, z + 0.24), (0.55, 0.04, 0.55), (0.62, 0.60, 0.55, 1.0), p=8.0)
    cols.append(("col_attic_armchair", (ax, ay, z + 0.56), (1.05, 0.94, 1.15)))
    # old steamer trunk
    tx, ty = 3.42, 10.72
    mb.box((tx, ty, z + 0.225), (1.02, 0.52, 0.45), (0.25, 0.19, 0.14, 1.0))
    mb.box((tx, ty, z + 0.464), (1.04, 0.54, 0.035), (0.20, 0.15, 0.11, 1.0))
    for ox in (-0.36, 0.36):
        mb.box((tx + ox, ty, z + 0.24), (0.055, 0.545, 0.49), (0.38, 0.34, 0.22, 1.0))
    mb.box((tx, ty - 0.272, z + 0.40), (0.12, 0.03, 0.11), BRASS)
    cols.append(("col_trunk", (tx, ty, z + 0.25), (1.06, 0.56, 0.50)))
    # stacked boxes & old suitcase against the back wall (hx 5.2..6.7)
    box_prop(mb, 5.62, 12.16, z, 0.74, 0.62, 0.56, label=True)
    box_prop(mb, 5.66, 12.18, z + 0.56, 0.58, 0.50, 0.42, rot=7.0, col=(0.44, 0.34, 0.22, 1.0))
    box_prop(mb, 6.42, 12.20, z, 0.62, 0.54, 0.46, rot=-6.0, col=(0.42, 0.33, 0.22, 1.0), label=True)
    box_prop(mb, 6.36, 12.22, z + 0.46, 0.46, 0.40, 0.30, rot=15.0)
    mb.box((5.95, 11.62, z + 0.13), (0.72, 0.46, 0.26), (0.20, 0.22, 0.26, 1.0), h=8.0)       # old suitcase
    mb.box((5.95, 11.62, z + 0.265), (0.74, 0.48, 0.025), (0.14, 0.16, 0.19, 1.0), h=8.0)
    mb.box((5.95, 11.62, z + 0.285), (0.012, 0.46, 0.03), (0.10, 0.10, 0.11, 1.0), h=8.0)
    mb.box((5.95, 11.62, z + 0.30), (0.20, 0.035, 0.05), (0.10, 0.10, 0.11, 1.0), h=8.0)
    cols.append(("col_attic_boxes", (5.95, 12.0, z + 0.55), (1.40, 0.90, 1.10)))
    # clothes rail with old coats at hx 7.0..8.5, hy=12.15
    r_x0, r_x1, r_y = 6.95, 8.55, 12.16
    for rx in (r_x0, r_x1):
        mb.cylinder((rx, r_y, z), 0.022, 0.022, 1.76, 8, STEEL_D)
        mb.box((rx, r_y, z + 0.015), (0.42, 0.42, 0.03), STEEL_D)
    mb.limb((r_x0, r_y, z + 1.74), (r_x1, r_y, z + 1.74), 0.018, 0.018, CHROME, segments=7)
    for k, (gx, col) in enumerate(((7.12, (0.22, 0.20, 0.18, 1.0)), (7.40, (0.30, 0.20, 0.16, 1.0)), (7.70, (0.16, 0.22, 0.24, 1.0)), (7.98, (0.34, 0.30, 0.22, 1.0)), (8.26, (0.20, 0.18, 0.24, 1.0)))):
        mb.limb((gx, r_y, z + 1.72), (gx, r_y, z + 1.56), 0.008, 0.008, STEEL, segments=4)
        mb.sphere((gx, r_y, z + 1.26), 0.19, col, segments=10, rings=6, scale=(0.42, 0.78, 1.72))
        mb.box((gx - 0.12, r_y + 0.01, z + 1.30), (0.10, 0.15, 0.62), col, p=4.0)
        mb.box((gx + 0.12, r_y + 0.01, z + 1.30), (0.10, 0.15, 0.62), col, p=4.0)
    cols.append(("col_clothes_rail", ((r_x0 + r_x1) * 0.5, r_y, z + 0.9), (r_x1 - r_x0 + 0.1, 0.50, 1.8)))
    # leaning mirror + rolled rug + old lamp + boxes near the back-right corner (hy>=10, clear of cupboards)
    mb.box((9.10, 12.41, z + 0.82), (0.78, 0.05, 1.55), WOOD_D, p=7.0)
    mb.box((9.10, 12.37, z + 0.82), (0.64, 0.025, 1.40), (0.34, 0.40, 0.42, 1.0), p=7.0)
    box_prop(mb, 9.52, 11.25, z, 0.68, 0.56, 0.52, rot=-9.0, label=True)
    box_prop(mb, 9.46, 11.28, z + 0.52, 0.52, 0.44, 0.36, rot=12.0, col=(0.42, 0.33, 0.22, 1.0))
    box_prop(mb, 9.66, 10.18, z, 0.50, 0.44, 0.40, col=(0.16, 0.24, 0.34, 1.0), tape=False)
    cols.append(("col_attic_boxes_r", (9.52, 10.95, z + 0.52), (0.80, 1.25, 1.05)))
    # rolled rug leaning in corner + broken floor lamp + crate
    mb.cylinder((0.62, 9.02, z + 0.12), 0.115, 0.115, 1.55, 10, (0.40, 0.28, 0.22, 1.0), p=8.0, h=90.0)
    mb.cylinder((9.60, 9.30, z), 0.18, 0.21, 0.015, 12, (0.34, 0.28, 0.20, 1.0))             # old table top? keep low
    # bare bulb fixture (ceiling)
    mb.cylinder((5.5, 8.8, z + 2.72), 0.07, 0.07, 0.06, 10, DARK)
    mb.limb((5.5, 8.8, z + 2.72), (5.5, 8.8, z + 2.52), 0.008, 0.008, BLACK, segments=4)
    emit(glows, "fixture_attic", "SB-AT", (5.5, 8.8, z + 2.47), (0.085, 0.085, 0.11), (1.0, 0.80, 0.52, 1.0))
    # hook with old coat on cupboard B's back wall (high up, out of the player's capsule)
    mb.sphere((10.50, 8.50, z + 1.62), 0.15, (0.22, 0.20, 0.18, 1.0), segments=9, rings=5, scale=(0.36, 0.9, 1.55))
    mb.box((10.54, 8.50, z + 1.82), (0.05, 0.05, 0.05), BRASS)


# ---------------------------------------------------------------------- EXTERIOR DETAILS
def exterior_details(mb, glows):
    # porch roof overhang supported by the three columns
    mb.box((5.3, 0.62, 3.53), (10.90, 1.86, 0.15), (0.12, 0.12, 0.135, 1.0))
    mb.box((5.3, 0.62, 3.62), (11.00, 1.96, 0.035), (0.20, 0.20, 0.21, 1.0))
    mb.box((5.3, -0.32, 3.45), (10.95, 0.06, 0.16), (0.72, 0.70, 0.66, 1.0))            # front fascia
    for cy in (0.25,):
        for cx in (0.35, 5.55, 8.25):
            mb.box((cx, cy, 3.41), (0.24, 0.24, 0.06), (0.72, 0.70, 0.66, 1.0))
    # porch ceiling lamp + two wall lanterns flanking main door
    emit(glows, "porch_lamp", "SB-F", (6.9, 0.72, 3.37), (0.26, 0.26, 0.10), (1.0, 0.80, 0.50, 1.0))
    for lxp in (5.78, 8.02):
        mb.box((lxp, 1.28, 2.28), (0.16, 0.07, 0.26), (0.07, 0.07, 0.075, 1.0))
        mb.box((lxp, 1.26, 2.29), (0.11, 0.05, 0.18), (0.08, 0.08, 0.08, 1.0))
        emit(glows, f"door_lantern_{lxp}", "SB-F", (lxp, 1.235, 2.29), (0.085, 0.03, 0.14), (1.0, 0.82, 0.54, 1.0))
    # gutters + downpipes
    mb.box((7.6, -0.88, 9.40), (16.2, 0.13, 0.11), STEEL_D)
    mb.box((7.6, 13.48, 9.40), (16.2, 0.13, 0.11), STEEL_D)
    for px in (0.35, 14.85):
        for py, pz_top, pz_bot in ((-0.84, 9.36, 0.22), (13.44, 9.36, 0.22)):
            mb.box((px, py, (pz_top + pz_bot) * 0.5), (0.085, 0.085, pz_top - pz_bot), STEEL_D)
            for bz in (2.0, 5.0, 8.0):
                mb.box((px, py, bz), (0.12, 0.12, 0.04), (0.22, 0.23, 0.24, 1.0))
    # chimney
    mb.box((11.2, 8.6, 11.0), (0.74, 0.74, 2.5), (0.30, 0.19, 0.15, 1.0))
    mb.box((11.2, 8.6, 12.28), (0.86, 0.86, 0.10), (0.22, 0.22, 0.24, 1.0))
    mb.box((11.2, 8.6, 12.42), (0.52, 0.52, 0.18), (0.24, 0.19, 0.17, 1.0))
    # exterior house-number plaque beside the porch
    mb.box((8.56, 1.27, 2.42), (0.30, 0.04, 0.16), (0.10, 0.10, 0.12, 1.0))
    for k in range(4):
        mb.box((8.44 + k * 0.08, 1.245, 2.42), (0.035, 0.012, 0.09), BRASS)
    # foundation skirt along the visible front/side bases
    mb.box((2.9, -0.04, 0.24), (5.8, 0.08, 0.48), (0.24, 0.23, 0.22, 1.0))
    mb.box((15.22, 6.3, 0.28), (0.08, 12.6, 0.56), (0.24, 0.23, 0.22, 1.0))
    mb.box((0.0, 7.0, 0.30), (0.08, 11.2, 0.60), (0.24, 0.23, 0.22, 1.0))


def shade(*args, **kwargs):
    from tools.procedural_mesh import shade as _shade
    return _shade(*args, **kwargs)

