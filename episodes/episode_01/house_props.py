"""Procedural furnishings for the 6TWELVE house, merged into a few vertex-coloured meshes.

All coordinates are house-local (hx, hy, hz) in metres; hz is absolute height.
Every room is populated from the master specification (no placeholder cubes).
"""

import math

from tools.procedural_mesh import MeshBuilder, shade

# Palette ---------------------------------------------------------------
WOOD_D = (0.15, 0.10, 0.068, 1.0)
WOOD_M = (0.34, 0.23, 0.145, 1.0)
WOOD_L = (0.56, 0.43, 0.29, 1.0)
OAK = (0.47, 0.35, 0.23, 1.0)
BLACK = (0.035, 0.035, 0.04, 1.0)
DARK = (0.085, 0.085, 0.095, 1.0)
STEEL = (0.50, 0.52, 0.54, 1.0)
STEEL_D = (0.30, 0.32, 0.34, 1.0)
WHITE = (0.84, 0.84, 0.82, 1.0)
CREAM = (0.74, 0.70, 0.60, 1.0)
CAB = (0.31, 0.36, 0.33, 1.0)
TOP = (0.67, 0.65, 0.61, 1.0)
FAB_BEIGE = (0.52, 0.46, 0.36, 1.0)
FAB_BLUE = (0.19, 0.26, 0.35, 1.0)
FAB_RED = (0.33, 0.13, 0.13, 1.0)
FAB_GREY = (0.33, 0.33, 0.36, 1.0)
FAB_OLIVE = (0.24, 0.27, 0.19, 1.0)
CERAMIC = (0.86, 0.87, 0.86, 1.0)
CHROME = (0.64, 0.66, 0.68, 1.0)
BRASS = (0.62, 0.52, 0.28, 1.0)
RUBBER = (0.03, 0.03, 0.032, 1.0)
CARDBOARD = (0.47, 0.36, 0.23, 1.0)
PAPER = (0.84, 0.82, 0.76, 1.0)

BOOK_COLS = [
    (0.36, 0.12, 0.11, 1.0), (0.13, 0.24, 0.34, 1.0), (0.18, 0.30, 0.20, 1.0),
    (0.52, 0.40, 0.18, 1.0), (0.28, 0.20, 0.32, 1.0), (0.58, 0.54, 0.46, 1.0),
    (0.15, 0.15, 0.18, 1.0), (0.44, 0.24, 0.12, 1.0),
]


def emit(glows, name, sb_id, center, size, on_color, off_color=(0.07, 0.07, 0.07, 1.0), h=0.0, p=0.0, r=0.0):
    glows.append((name, sb_id, center, size, on_color, off_color, h, p, r))


# ---------------------------------------------------------------------- generic helpers
def picture(mb, x, y, z, w, h, normal, frame=WOOD_D, art=(0.42, 0.50, 0.55, 1.0)):
    """Framed picture mounted with its face pointing along +-x / +-y."""
    if normal in ("-x", "+x"):
        s = 1.0 if normal == "+x" else -1.0
        mb.box((x, y, z), (0.035, w, h), frame)
        mb.box((x + s * 0.020, y, z), (0.014, w - 0.06, h - 0.06), (0.80, 0.78, 0.72, 1.0))
        mb.box((x + s * 0.029, y, z), (0.010, w - 0.17, h - 0.17), art)
        # simple landscape band in the artwork
        mb.box((x + s * 0.035, y, z - h * 0.12), (0.006, w - 0.19, h * 0.22), shade(art, 0.72))
        mb.box((x + s * 0.035, y + w * 0.12, z + h * 0.14), (0.006, w * 0.13, w * 0.13), shade(art, 1.32))
    else:
        s = 1.0 if normal == "+y" else -1.0
        mb.box((x, y, z), (w, 0.035, h), frame)
        mb.box((x, y + s * 0.020, z), (w - 0.06, 0.014, h - 0.06), (0.80, 0.78, 0.72, 1.0))
        mb.box((x, y + s * 0.029, z), (w - 0.17, 0.010, h - 0.17), art)
        mb.box((x, y + s * 0.035, z - h * 0.12), (w - 0.19, 0.006, h * 0.22), shade(art, 0.72))
        mb.box((x - w * 0.12, y + s * 0.035, z + h * 0.14), (w * 0.13, 0.006, w * 0.13), shade(art, 1.32))


def plant(mb, x, y, z, scale=1.0, tall=False, leaf=(0.10, 0.23, 0.09, 1.0), pot=(0.34, 0.22, 0.15, 1.0)):
    mb.cylinder((x, y, z), 0.15 * scale, 0.19 * scale, 0.30 * scale, 12, pot)
    mb.cylinder((x, y, z + 0.295 * scale), 0.175 * scale, 0.175 * scale, 0.02 * scale, 12, (0.09, 0.07, 0.055, 1.0))
    if tall:
        for k in range(8):
            a = k * 2.399
            frac = 0.25 + 0.75 * ((k * 53) % 7) / 7.0
            zz = z + 0.32 * scale + (1.05 * scale) * frac
            rr = 0.26 * scale * (0.5 + 0.5 * frac)
            ox, oy = math.cos(a) * rr, math.sin(a) * rr
            mb.limb((x, y, z + 0.30 * scale), (x + ox * 0.65, y + oy * 0.65, zz), 0.020 * scale, 0.011 * scale, (0.16, 0.20, 0.10, 1.0), segments=5)
            mb.sphere((x + ox, y + oy, zz), 0.17 * scale, shade(leaf, 0.82 + 0.09 * (k % 4)), segments=7, rings=4, scale=(1.25, 0.78, 0.55), r=math.degrees(-a) + 40.0, p=18.0)
    else:
        for k in range(9):
            a = k * 2.399
            rr = 0.21 * scale * (0.55 + 0.45 * ((k * 37) % 5) / 5.0)
            zz = z + 0.34 * scale + 0.20 * scale * ((k * 29) % 5) / 5.0
            ox, oy = math.cos(a) * rr, math.sin(a) * rr
            mb.sphere((x + ox, y + oy, zz), 0.14 * scale, shade(leaf, 0.84 + 0.09 * (k % 4)), segments=7, rings=4, scale=(1.25, 0.78, 0.6), r=math.degrees(-a) + 30.0)


def curtains_x(mb, x0, x1, y, z_bot, z_top, fab=FAB_BEIGE, rod=BRASS):
    """Curtain rod + two pleated panels for a window in a wall running along hx."""
    mb.limb((x0 - 0.32, y, z_top + 0.10), (x1 + 0.32, y, z_top + 0.10), 0.018, 0.018, rod, segments=8)
    for cx in (x0 - 0.16, x1 + 0.16):
        for k in range(4):
            ox = cx + (k - 1.5) * 0.072
            mb.cylinder((ox, y, z_bot), 0.040, 0.046, z_top - z_bot, 7, shade(fab, 0.86 + 0.08 * (k % 2)), caps=False)


def curtains_y(mb, y0, y1, x, z_bot, z_top, fab=FAB_BEIGE, rod=BRASS):
    mb.limb((x, y0 - 0.32, z_top + 0.10), (x, y1 + 0.32, z_top + 0.10), 0.018, 0.018, rod, segments=8)
    for cy in (y0 - 0.16, y1 + 0.16):
        for k in range(4):
            oy = cy + (k - 1.5) * 0.072
            mb.cylinder((x, oy, z_bot), 0.040, 0.046, z_top - z_bot, 7, shade(fab, 0.86 + 0.08 * (k % 2)), caps=False)


def chair(mb, x, y, z, h, col=WOOD_M, seat_col=None):
    rad = math.radians(h)
    fx, fy = -math.sin(rad), math.cos(rad)
    rx, ry = math.cos(rad), math.sin(rad)
    sc = seat_col or col
    mb.box((x, y, z + 0.45), (0.42, 0.42, 0.05), sc, h=h)
    mb.box((x - fx * 0.20, y - fy * 0.20, z + 0.72), (0.42, 0.045, 0.46), col, h=h)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx = x + rx * 0.18 * sx + fx * 0.17 * sy
            ly = y + ry * 0.18 * sx + fy * 0.17 * sy
            mb.box((lx, ly, z + 0.225), (0.042, 0.042, 0.45), col, h=h)


def table_lamp(mb, x, y, z, shade_col=FAB_BEIGE, base_col=WOOD_D, h=0.48):
    mb.cylinder((x, y, z), 0.085, 0.065, 0.035, 12, base_col)
    mb.cylinder((x, y, z + 0.035), 0.035, 0.022, 0.17, 10, base_col)
    mb.cylinder((x, y, z + h * 0.48), 0.135, 0.085, 0.20, 14, shade_col, caps=False)
    return (x, y, z + h * 0.60)


def book_stack(mb, x, y, z, rot=0.0, n=3, seed=0):
    for i in range(n):
        c = BOOK_COLS[(seed + i * 3) % len(BOOK_COLS)]
        w = 0.22 - 0.015 * (i % 2)
        d = 0.28 - 0.02 * ((i + 1) % 2)
        mb.box((x + (0.012 if i % 2 else -0.008), y + (0.01 if i % 3 else -0.01), z + 0.018 + i * 0.036), (w, d, 0.034), c, h=rot + (i % 2) * 7.0)
        mb.box((x + (0.012 if i % 2 else -0.008), y + (0.01 if i % 3 else -0.01), z + 0.018 + i * 0.036), (w * 0.92, d * 0.96, 0.026), PAPER, h=rot + (i % 2) * 7.0)


def box_prop(mb, x, y, z, w, d, h, col=CARDBOARD, rot=0.0, tape=True, label=False):
    mb.box((x, y, z + h * 0.5), (w, d, h), col, h=rot)
    if tape:
        mb.box((x, y, z + h + 0.004), (w + 0.012, 0.055, 0.006), (0.62, 0.52, 0.36, 1.0), h=rot)
    if label:
        rad = math.radians(rot)
        fx, fy = math.sin(rad) * d * 0.5, math.cos(rad) * d * 0.5
        mb.box((x, y - fy - 0.004, z + h * 0.55), (w * 0.36, 0.006, h * 0.30), (0.78, 0.76, 0.70, 1.0), h=rot)
        mb.box((x, y + fy + 0.004, z + h * 0.55), (w * 0.36, 0.006, h * 0.30), (0.78, 0.76, 0.70, 1.0), h=rot)


# ---------------------------------------------------------------------- FOYER
def furnish_foyer(mb, glows):
    z = 0.54
    # entrance mat
    mb.box((6.9, 2.10, z + 0.012), (1.20, 0.70, 0.024), (0.13, 0.12, 0.11, 1.0))
    mb.box((6.9, 2.10, z + 0.022), (1.02, 0.54, 0.010), (0.20, 0.17, 0.13, 1.0))
    # console table against garage wall (hx=10.6)
    tx, ty, tl = 10.30, 3.62, 1.25
    mb.box((tx, ty, z + 0.78), (0.37, tl, 0.045), WOOD_D)
    mb.box((tx, ty, z + 0.40), (0.31, tl - 0.12, 0.035), WOOD_D)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            mb.box((tx + sx * 0.15, ty + sy * (tl * 0.5 - 0.06), z + 0.39), (0.045, 0.045, 0.78), WOOD_D)
    # decor on console
    mb.sphere((tx, ty - 0.34, z + 0.86), 0.105, (0.36, 0.42, 0.44, 1.0), segments=12, rings=6, scale=(1.15, 1.15, 0.55))
    mb.cylinder((tx, ty - 0.34, z + 0.80), 0.05, 0.07, 0.05, 10, (0.30, 0.36, 0.38, 1.0))
    book_stack(mb, tx - 0.02, ty + 0.16, z + 0.803, rot=82.0, n=2, seed=3)
    mb.box((tx + 0.04, ty - 0.05, z + 0.815), (0.035, 0.11, 0.025), (0.07, 0.07, 0.08, 1.0), h=25.0)       # keys/fob
    mb.box((tx + 0.03, ty - 0.01, z + 0.82), (0.018, 0.055, 0.035), BRASS, h=-15.0)
    plant(mb, tx, ty + 0.44, z + 0.803, scale=0.42, tall=False)
    # table lamp on console
    lx, ly, lz = table_lamp(mb, tx + 0.04, ty - 0.52, z + 0.803, shade_col=(0.78, 0.68, 0.48, 1.0), h=0.44)
    # shoe rack (hx=10.6 wall, south of console)
    sx0, sy0 = 10.34, 2.12
    mb.box((sx0 + 0.03, sy0, z + 0.26), (0.06, 0.95, 1.00), WOOD_M) if False else None
    mb.box((sx0, sy0, z + 0.52), (0.36, 0.98, 0.04), WOOD_M)
    for lvl, zz in enumerate((0.05, 0.26, 0.47)):
        mb.box((sx0, sy0, z + zz), (0.34, 0.94, 0.035), WOOD_M)
    for oy in (-0.46, 0.46):
        for ox in (-0.16, 0.16):
            mb.box((sx0 + ox, sy0 + oy, z + 0.26), (0.04, 0.04, 0.55), WOOD_M)
    shoe_cols = [(0.12, 0.09, 0.07, 1.0), (0.16, 0.15, 0.14, 1.0), (0.42, 0.40, 0.36, 1.0), (0.20, 0.26, 0.32, 1.0)]
    for lvl, zz in enumerate((0.075, 0.285, 0.495)):
        for pair, py in enumerate((-0.26, 0.10, 0.30)):
            if (lvl + pair) % 3 == 2:
                continue
            col = shoe_cols[(lvl * 2 + pair) % len(shoe_cols)]
            base_z = z + zz
            mb.box((sx0 - 0.02, sy0 + py, base_z + 0.035), (0.26, 0.095, 0.07), col)
            mb.sphere((sx0 - 0.14, sy0 + py, base_z + 0.052), 0.048, col, segments=7, rings=4, scale=(1.2, 1.0, 0.72))
    # umbrella stand beside door
    mb.cylinder((8.02, 1.80, z), 0.13, 0.14, 0.50, 12, STEEL_D, caps=False)
    mb.cylinder((8.02, 1.80, z), 0.10, 0.10, 0.02, 12, STEEL_D)
    mb.limb((8.0, 1.80, z + 0.05), (8.06, 1.88, z + 0.86), 0.022, 0.018, (0.12, 0.14, 0.22, 1.0), segments=6)
    mb.cylinder((8.06, 1.88, z + 0.86), 0.016, 0.016, 0.11, 6, WOOD_D)
    # wall art on stair wall
    emit(glows, "lamp_foyer_console", "SB-F", (lx, ly, lz), (0.21, 0.21, 0.17), (1.0, 0.82, 0.52, 1.0))
    # ceiling flush fixture
    emit(glows, "fixture_foyer", "SB-F", (6.9, 3.0, 3.36), (0.42, 0.42, 0.06), (1.0, 0.93, 0.78, 1.0))


# ---------------------------------------------------------------------- LIVING ROOM
def furnish_living(mb, glows, cols):
    z = 0.54
    # (living-room rug is supplied by the Blender-authored cozy_house_details.glb)
    # TV cabinet facing the sofa (+hy), freestanding divider
    tx, ty = 6.9, 5.95
    mb.box((tx, ty, z + 0.25), (1.78, 0.44, 0.46), WOOD_M)
    mb.box((tx, ty, z + 0.50), (1.86, 0.50, 0.04), WOOD_D)
    for dx in (-0.60, 0.0, 0.60):
        mb.box((tx + dx, ty - 0.228, z + 0.26), (0.56, 0.018, 0.36), WOOD_L)
        mb.box((tx + dx, ty - 0.242, z + 0.36), (0.16, 0.022, 0.022), BRASS)
    for lx in (-0.80, 0.80):
        for ly in (-0.17, 0.17):
            mb.box((tx + lx, ty + ly, z + 0.018), (0.05, 0.05, 0.036), BLACK)
    # TV: stand, bezel, screen facing +hy
    mb.box((tx, ty, z + 0.535), (0.48, 0.26, 0.03), BLACK)
    mb.box((tx, ty + 0.02, z + 0.62), (0.10, 0.06, 0.18), BLACK)
    mb.box((tx, ty + 0.05, z + 0.96), (1.32, 0.055, 0.78), (0.025, 0.025, 0.03, 1.0))
    mb.box((tx, ty + 0.082, z + 0.965), (1.24, 0.012, 0.695), (0.035, 0.045, 0.06, 1.0))
    mb.box((tx, ty - 0.02, z + 0.58), (0.92, 0.10, 0.075), (0.07, 0.07, 0.075, 1.0))      # soundbar
    # Sofa model carries its own cushions; omit the embedded accent pillows.
    # coffee table items (table GLB at 6.9, 7.75, height ~0.45)
    mb.cylinder((6.55, 7.72, z + 0.45), 0.045, 0.040, 0.10, 12, CERAMIC)
    mb.cylinder((6.55, 7.72, z + 0.45), 0.036, 0.036, 0.015, 12, (0.18, 0.10, 0.06, 1.0))
    mb.box((6.98, 7.80, z + 0.462), (0.26, 0.19, 0.022), (0.08, 0.08, 0.09, 1.0), h=18.0)   # remote
    book_stack(mb, 6.95, 7.62, z + 0.452, rot=-22.0, n=2, seed=1)
    mb.sphere((7.30, 7.82, z + 0.49), 0.075, (0.30, 0.42, 0.46, 1.0), segments=10, rings=6, scale=(1.2, 1.2, 0.55))
    # armchair side table
    ax, ay = 4.30, 8.35
    mb.cylinder((ax, ay, z + 0.52), 0.23, 0.23, 0.035, 14, WOOD_M)
    mb.cylinder((ax, ay, z + 0.02), 0.05, 0.05, 0.50, 8, WOOD_D)
    mb.cylinder((ax, ay, z), 0.20, 0.20, 0.03, 14, WOOD_D)
    book_stack(mb, ax - 0.04, ay + 0.03, z + 0.538, rot=14.0, n=2, seed=5)
    # Removed the placeholder side-table block and its attached lamp assembly.
    # bookshelf against kitchen wall (hx=3.2) at hy~9.0
    bx, by, bw, bd, bh = 3.42, 8.95, 1.12, 0.30, 1.86
    mb.box((bx, by, z + bh * 0.5), (bd, bw, bh), WOOD_M)
    mb.box((bx + 0.02, by, z + bh * 0.5), (bd - 0.08, bw - 0.10, bh - 0.12), WOOD_D)
    shelf_ys = [z + 0.12 + i * 0.40 for i in range(5)]
    for idx, sy_z in enumerate(shelf_ys):
        mb.box((bx + 0.03, by, sy_z - 0.02), (bd - 0.04, bw - 0.08, 0.035), WOOD_L)
        if idx >= 4:
            continue
        # row of books on each shelf
        cursor = by - bw * 0.5 + 0.10
        k = 0
        while cursor < by + bw * 0.5 - 0.14:
            w_book = 0.045 + 0.022 * ((k * 7 + idx * 3) % 4)
            hb = 0.26 + 0.05 * ((k * 5 + idx) % 3)
            col = BOOK_COLS[(k * 3 + idx * 2) % len(BOOK_COLS)]
            if (k + idx * 2) % 9 == 7:
                cursor += 0.06
                k += 1
                continue
            mb.box((bx + 0.075, cursor + w_book * 0.5, sy_z + hb * 0.5), (0.21, w_book * 0.94, hb), col)
            mb.box((bx + 0.075, cursor + w_book * 0.5, sy_z + hb - 0.018), (0.215, w_book * 0.9, 0.03), shade(col, 1.25))
            cursor += w_book + 0.006
            k += 1
    mb.cylinder((bx + 0.08, by + 0.32, z + bh - 0.02), 0.085, 0.105, 0.16, 10, (0.36, 0.26, 0.20, 1.0))
    plant(mb, bx + 0.08, by + 0.32, z + bh + 0.12, scale=0.42)
    cols.append(("col_bookshelf_lr", (bx, by, z + bh * 0.5), (bd + 0.06, bw + 0.06, bh)))
    # family photographs / wall art on stair wall (hx=10.6) and back wall (hy=12.6)
    picture(mb, 10.49, 9.15, z + 1.74, 0.70, 0.86, "-x", art=(0.40, 0.46, 0.50, 1.0))
    picture(mb, 10.49, 10.05, z + 1.86, 0.54, 0.66, "-x", frame=OAK, art=(0.55, 0.46, 0.36, 1.0))
    picture(mb, 10.49, 9.62, z + 1.18, 0.44, 0.34, "-x", frame=OAK, art=(0.34, 0.40, 0.34, 1.0))
    picture(mb, 9.55, 12.49, z + 1.82, 0.76, 0.62, "-y", art=(0.50, 0.42, 0.34, 1.0))
    picture(mb, 8.78, 12.49, z + 1.90, 0.44, 0.54, "-y", frame=OAK, art=(0.34, 0.44, 0.52, 1.0))
    picture(mb, 8.78, 12.49, z + 1.36, 0.44, 0.40, "-y", frame=OAK, art=(0.44, 0.40, 0.30, 1.0))
    # curtains on the two front windows (W-LR1 at hx 4.6, W-LR2 at hx 9.2)
    curtains_x(mb, 3.90, 5.30, 1.55, z + 0.86, z + 2.30, fab=FAB_BEIGE)
    curtains_x(mb, 8.50, 9.90, 1.55, z + 0.86, z + 2.30, fab=FAB_BEIGE)
    # floor lamp near armchair corner
    fx, fy = 3.72, 10.95
    mb.cylinder((fx, fy, z), 0.20, 0.20, 0.03, 14, BLACK)
    mb.cylinder((fx, fy, z + 0.03), 0.022, 0.022, 1.48, 8, BRASS)
    mb.cylinder((fx, fy, z + 1.42), 0.21, 0.14, 0.28, 16, (0.80, 0.72, 0.54, 1.0), caps=False)
    # plants
    plant(mb, 10.05, 12.10, z, scale=1.15, tall=True)
    plant(mb, 3.78, 11.85, z, scale=1.0, tall=True, leaf=(0.12, 0.25, 0.11, 1.0))
    plant(mb, 3.66, 6.05, z, scale=0.75, tall=False)
    # TV cabinet collider + rectangle around seating (sofa/table handled individually)
    cols.append(("col_tv_unit", (tx, ty, z + 0.36), (1.88, 0.52, 0.72)))
    cols.append(("col_coffee_table", (6.9, 7.75, z + 0.34), (1.55, 0.92, 0.68)))
    cols.append(("col_sofa", (6.9, 9.45, z + 0.42), (2.15, 0.85, 0.84)))
    cols.append(("col_armchair", (4.95, 7.85, z + 0.42), (0.80, 0.80, 0.84)))
    emit(glows, "lamp_living_floor", "SB-LR", (fx, fy, z + 1.56), (0.40, 0.40, 0.23), (1.0, 0.84, 0.58, 1.0))
    emit(glows, "fixture_living", "SB-LR", (6.9, 8.0, z + 2.72), (0.46, 0.46, 0.07), (1.0, 0.92, 0.76, 1.0))


# ---------------------------------------------------------------------- KITCHEN
def furnish_kitchen(mb, glows, cols):
    z = 0.54
    # Refrigerator is built separately so its door can move.
    # round dining table GLB at (1.85, 3.0); add 3 chairs around it and items on top
    tz = z + 0.76
    chair(mb, 0.95, 3.0, z, -90.0, col=WOOD_M)
    chair(mb, 2.78, 2.72, z, 73.0, col=WOOD_M)
    chair(mb, 1.75, 2.12, z, -6.0, col=WOOD_M)
    mb.cylinder((1.85, 3.0, tz + 0.16), 0.055, 0.040, 0.10, 10, (0.78, 0.36, 0.22, 1.0), caps=False)   # flower vase
    for k in range(5):
        a = k * 1.2566
        mb.sphere((1.85 + 0.045 * math.cos(a), 3.0 + 0.045 * math.sin(a), tz + 0.29), 0.033, (0.72, 0.30, 0.26, 1.0) if k % 2 else (0.78, 0.70, 0.34, 1.0), segments=6, rings=4)
    for k, (ox, oy) in enumerate(((-0.42, 0.10), (0.38, -0.12), (0.12, 0.38))):
        mb.cylinder((1.85 + ox, 3.0 + oy, tz + 0.012), 0.105, 0.125, 0.024, 24, CERAMIC)
    mb.cylinder((1.62, 2.78, tz + 0.02), 0.04, 0.045, 0.09, 10, (0.74, 0.74, 0.72, 1.0))
    cols.append(("col_dining_table", (1.85, 3.0, z + 0.40), (1.20, 1.20, 0.80)))
    # pantry shelves GLB at (0.52, 5.20) stays; add jars on its shelves near wall
    # Counter run A: along hx=0 wall, hy 6.05..11.75
    c_hy0, c_hy1 = 6.05, 11.75
    clen = c_hy1 - c_hy0
    cmid = (c_hy0 + c_hy1) * 0.5
    ctop = z + 0.88
    mb.box((0.28, cmid, z + 0.43), (0.56, clen, 0.82), CAB)
    mb.box((0.24, cmid, z + 0.045), (0.48, clen - 0.04, 0.09), (0.06, 0.055, 0.05, 1.0))    # toe kick
    mb.box((0.32, cmid, ctop + 0.022), (0.68, clen + 0.06, 0.045), TOP)
    # cabinet doors & handles on +hx face
    n_doors = 7
    dw = clen / n_doors
    for i in range(n_doors):
        cy = c_hy0 + (i + 0.5) * dw
        hz = z + 0.43
        if i in (1, 2):
            # drawer stack under cooktop (cooktop centered near hy 7.35)
            for j, dz in enumerate((0.70, 0.44, 0.18)):
                mb.box((0.575, cy, z + dz), (0.028, dw - 0.04, 0.21), shade(CAB, 1.06))
                mb.box((0.598, cy, z + dz + 0.05), (0.022, 0.16, 0.022), CHROME)
        else:
            mb.box((0.575, cy, hz), (0.028, dw - 0.035, 0.72), shade(CAB, 1.05 if i % 2 else 0.97))
            mb.box((0.596, cy + (dw * 0.5 - 0.07) * (1 if i % 2 else -1), z + 0.66), (0.022, 0.028, 0.15), CHROME)
    # Counter run B: under back window along hy=12.6
    b_x0, b_x1 = 0.60, 3.10
    bmid = (b_x0 + b_x1) * 0.5
    mb.box((bmid, 12.17, z + 0.43), (b_x1 - b_x0, 0.56, 0.82), CAB)
    mb.box((bmid, 12.17, z + 0.045), (b_x1 - b_x0 - 0.04, 0.48, 0.09), (0.06, 0.055, 0.05, 1.0))
    mb.box((bmid, 12.14, ctop + 0.022), (b_x1 - b_x0 + 0.06, 0.68, 0.045), TOP)
    for i in range(3):
        cx = b_x0 + (i + 0.5) * (b_x1 - b_x0) / 3.0
        mb.box((cx, 11.88, z + 0.43), (0.78, 0.028, 0.72), shade(CAB, 1.04 if i % 2 else 0.96))
        mb.box((cx + (0.30 if i % 2 else -0.30), 11.86, z + 0.66), (0.028, 0.022, 0.15), CHROME)
    # sink inset + faucet under window W_K1 (hx 1.6)
    mb.box((1.60, 12.12, ctop + 0.048), (0.62, 0.44, 0.014), (0.30, 0.32, 0.34, 1.0))
    mb.box((1.60, 12.12, ctop + 0.050), (0.54, 0.36, 0.014), (0.16, 0.18, 0.20, 1.0))
    mb.cylinder((1.60, 12.38, ctop + 0.045), 0.030, 0.024, 0.17, 10, CHROME)
    mb.limb((1.60, 12.38, ctop + 0.215), (1.60, 12.20, ctop + 0.30), 0.020, 0.018, CHROME, segments=8)
    mb.limb((1.60, 12.20, ctop + 0.30), (1.60, 12.12, ctop + 0.25), 0.018, 0.016, CHROME, segments=8)
    mb.cylinder((1.44, 12.38, ctop + 0.045), 0.022, 0.022, 0.07, 8, CHROME)
    mb.cylinder((1.76, 12.38, ctop + 0.045), 0.022, 0.022, 0.07, 8, CHROME)
    # dish rack + plates + soap by sink
    for k in range(4):
        mb.box((2.38, 12.14, ctop + 0.10), (0.025, 0.24, 0.22), CERAMIC, r=12.0, h=0.0)
        mb.box((2.38 + 0.035 * k, 12.14, ctop + 0.10), (0.025, 0.24, 0.22), shade(CERAMIC, 0.94), r=12.0)
    mb.box((2.38, 12.12, ctop + 0.05), (0.26, 0.34, 0.025), STEEL_D)
    mb.cylinder((2.10, 12.34, ctop + 0.045), 0.035, 0.045, 0.16, 10, (0.34, 0.52, 0.42, 1.0))
    # upper cabinets
    mb.box((0.18, 9.30, z + 1.88), (0.34, 3.30, 0.72), CAB)
    for i in range(4):
        cy = 9.30 - 1.65 + (i + 0.5) * 3.30 / 4.0
        mb.box((0.36, cy, z + 1.88), (0.026, 3.30 / 4.0 - 0.035, 0.66), shade(CAB, 1.06 if i % 2 else 0.97))
        mb.box((0.378, cy + (0.30 if i % 2 else -0.30), z + 1.60), (0.022, 0.026, 0.12), CHROME)
    for cx, hw in ((0.62, 0.56), (2.62, 0.56)):
        mb.box((cx, 12.38, z + 1.93), (hw, 0.34, 0.66), CAB)
        mb.box((cx, 12.20, z + 1.93), (hw - 0.04, 0.026, 0.60), shade(CAB, 1.04))
        mb.box((cx - 0.18, 12.18, z + 1.68), (0.026, 0.022, 0.11), CHROME)
    # range hood + backsplash tiles above cooktop (hy≈7.35)
    mb.box((0.26, 7.35, z + 1.72), (0.46, 0.86, 0.16), STEEL)
    mb.box((0.20, 7.35, z + 1.95), (0.30, 0.50, 0.34), STEEL_D)
    mb.box((0.315, 7.35, z + 1.50), (0.02, 0.86, 0.52), (0.56, 0.58, 0.60, 1.0))     # stainless splashback
    # Range and cooktop, shifted toward the kitchen wall (lower hx).
    sx = 0.30
    mb.box((sx + 0.12, 7.35, z + 0.40), (0.075, 0.74, 0.62), (0.05, 0.05, 0.055, 1.0))
    mb.box((sx + 0.162, 7.35, z + 0.44), (0.014, 0.56, 0.36), (0.11, 0.13, 0.15, 1.0))
    mb.box((sx + 0.17, 7.35, z + 0.695), (0.035, 0.70, 0.035), CHROME)
    mb.box((sx + 0.105, 7.35, ctop + 0.065), (0.58, 0.74, 0.028), (0.04, 0.04, 0.045, 1.0))
    for bx, by in ((0.42, 7.18), (0.42, 7.52), (0.73, 7.18), (0.73, 7.52)):
        bx -= 0.075
        mb.cylinder((bx, by, ctop + 0.08), 0.075, 0.075, 0.008, 16, (0.11, 0.11, 0.12, 1.0))
        mb.cylinder((bx, by, ctop + 0.086), 0.052, 0.048, 0.008, 16, STEEL_D)
        mb.cylinder((bx, by, ctop + 0.092), 0.018, 0.018, 0.006, 12, BLACK)
    # microwave on counter (hy≈9.05), facing +hx
    mb.box((0.345, 9.05, ctop + 0.18), (0.44, 0.60, 0.33), (0.10, 0.10, 0.11, 1.0))
    mb.box((0.572, 9.05, ctop + 0.18), (0.022, 0.46, 0.25), (0.05, 0.055, 0.065, 1.0))
    mb.box((0.586, 9.08, ctop + 0.18), (0.012, 0.33, 0.19), (0.10, 0.13, 0.16, 1.0))
    mb.box((0.578, 8.82, ctop + 0.20), (0.03, 0.028, 0.25), CHROME)
    mb.box((0.572, 9.30, ctop + 0.14), (0.02, 0.16, 0.20), (0.07, 0.07, 0.08, 1.0))        # control panel
    mb.box((0.584, 9.30, ctop + 0.215), (0.01, 0.12, 0.045), (0.16, 0.55, 0.36, 1.0))       # clock
    # toaster, knife block, cutting board, bottles, containers, mugs
    mb.box((0.34, 10.05, ctop + 0.14), (0.26, 0.34, 0.24), (0.62, 0.63, 0.64, 1.0))
    mb.box((0.34, 9.97, ctop + 0.263), (0.19, 0.04, 0.012), BLACK)
    mb.box((0.34, 10.13, ctop + 0.263), (0.19, 0.04, 0.012), BLACK)
    mb.box((0.56, 10.05, ctop + 0.17), (0.04, 0.05, 0.10), (0.10, 0.10, 0.10, 1.0))
    mb.box((0.36, 10.78, ctop + 0.16), (0.20, 0.20, 0.30), WOOD_M, r=14.0)                  # knife block
    for k in range(4):
        mb.limb((0.36 - 0.07 + k * 0.047, 10.78, ctop + 0.27), (0.36 - 0.09 + k * 0.047, 10.78, ctop + 0.40 + 0.02 * (k % 2)), 0.014, 0.011, (0.10, 0.10, 0.11, 1.0), segments=5)
    mb.box((0.36, 11.45, ctop + 0.18), (0.035, 0.34, 0.36), WOOD_L, r=12.0)                 # cutting board
    for k, (by, col, hh) in enumerate(((8.40, (0.62, 0.56, 0.38, 1.0), 0.26), (8.52, (0.45, 0.52, 0.30, 1.0), 0.22), (11.15, (0.66, 0.64, 0.60, 1.0), 0.24), (11.28, (0.55, 0.38, 0.24, 1.0), 0.20))):
        mb.cylinder((0.36, by, ctop + 0.045), 0.060, 0.055, hh, 10, col)
        mb.cylinder((0.36, by, ctop + 0.045 + hh), 0.052, 0.052, 0.025, 10, DARK)
    for k, by in enumerate((6.55, 6.70)):
        mb.cylinder((0.36, by, ctop + 0.045), 0.10, 0.10, 0.17, 12, (0.72, 0.70, 0.64, 1.0))
        mb.cylinder((0.36, by, ctop + 0.21), 0.105, 0.105, 0.025, 12, (0.44, 0.30, 0.20, 1.0))
    mb.cylinder((1.05, 12.20, ctop + 0.045), 0.042, 0.048, 0.095, 10, (0.72, 0.36, 0.28, 1.0))
    mb.cylinder((1.20, 12.22, ctop + 0.045), 0.042, 0.048, 0.095, 10, (0.30, 0.42, 0.50, 1.0))
    # dish towel draped over oven handle
    mb.box((0.676, 7.42, z + 0.61), (0.022, 0.20, 0.26), (0.62, 0.56, 0.44, 1.0))
    # pendant lamps over dining table
    for px in (1.52, 2.18):
        mb.limb((px, 3.0, z + 2.80), (px, 3.0, z + 2.28), 0.010, 0.010, BLACK, segments=5)
        mb.cylinder((px, 3.0, z + 2.10), 0.16, 0.055, 0.20, 14, (0.72, 0.56, 0.32, 1.0), caps=False)
        emit(glows, f"pendant_kitchen_{px}", "SB-K", (px, 3.0, z + 2.13), (0.11, 0.11, 0.07), (1.0, 0.84, 0.56, 1.0))
    # kitchen runner mat
    mb.box((1.72, 11.15, z + 0.010), (1.45, 0.62, 0.02), (0.30, 0.25, 0.20, 1.0))
    cols.append(("col_kitchen_counter_a", (0.31, cmid, z + 0.46), (0.68, clen, 0.92)))
    cols.append(("col_kitchen_counter_b", (bmid, 12.20, z + 0.46), (b_x1 - b_x0 + 0.06, 0.68, 0.92)))
    cols.append(("col_pantry_shelves", (0.50, 5.20, z + 1.0), (0.60, 1.05, 2.0)))
    emit(glows, "fixture_kitchen", "SB-K", (1.60, 7.2, z + 2.72), (0.46, 0.46, 0.07), (1.0, 0.94, 0.82, 1.0))


# ---------------------------------------------------------------------- GARAGE
def furnish_garage(mb, glows, cols):
    z = 0.0
    # storage shelf along right wall (hx=15.2), hy 1.9..4.1 (clear of parked car at hx 12.0..13.8)
    # Shelf depth is along hx; its long run follows the right wall along hy.
    sx0, sy0, sw, sd, sh = 14.86, 2.95, 2.0, 0.46, 1.92
    for px in (sx0 - sd * 0.5, sx0 + sd * 0.5):
        for py in (sy0 - sw * 0.5, sy0 + sw * 0.5):
            mb.box((px, py, z + sh * 0.5), (0.045, 0.045, sh), STEEL_D)
    for lvl in range(5):
        lz = z + 0.14 + lvl * 0.44
        mb.box((sx0, sy0, lz), (sd, sw, 0.035), (0.42, 0.44, 0.46, 1.0))
        if lvl == 4:
            continue
        # boxes, cans, toolbox, bottles on shelves
        mb.box((sx0, sy0 - 0.58, lz + 0.17), (0.36, 0.50, 0.30), CARDBOARD, h=0.0)
        mb.box((sx0, sy0 - 0.58, lz + 0.33), (0.37, 0.08, 0.012), (0.62, 0.52, 0.36, 1.0))
        if lvl % 2 == 0:
            for k in range(3):
                mb.cylinder((sx0 - 0.05 + k * 0.09, sy0 + 0.10 + 0.02 * k, lz + 0.02), 0.055, 0.055, 0.15, 10, (0.55, 0.22, 0.16, 1.0) if k == 0 else (0.25, 0.34, 0.42, 1.0))
                mb.cylinder((sx0 - 0.05 + k * 0.09, sy0 + 0.10 + 0.02 * k, lz + 0.17), 0.045, 0.045, 0.02, 10, STEEL)
        else:
            mb.box((sx0, sy0 + 0.32, lz + 0.13), (0.30, 0.48, 0.22), (0.62, 0.12, 0.09, 1.0))
            mb.box((sx0, sy0 + 0.32, lz + 0.26), (0.08, 0.30, 0.035), (0.10, 0.10, 0.11, 1.0))
            mb.box((sx0, sy0 + 0.58, lz + 0.14), (0.30, 0.20, 0.24), (0.14, 0.24, 0.34, 1.0))
            mb.box((sx0, sy0 + 0.58, lz + 0.27), (0.31, 0.21, 0.03), (0.20, 0.32, 0.44, 1.0))
    # second shelf along house wall hx=10.6, hy 1.2..2.6
    hx0, hy0 = 10.90, 1.95
    for py in (hy0 - 0.62, hy0 + 0.62):
        for px in (hx0 - 0.19, hx0 + 0.19):
            mb.box((px, py, z + 0.86), (0.04, 0.04, 1.72), STEEL_D)
    for lvl in range(4):
        lz = z + 0.16 + lvl * 0.50
        mb.box((hx0, hy0, lz), (0.42, 1.40, 0.035), (0.42, 0.44, 0.46, 1.0))
        if lvl < 3:
            mb.box((hx0, hy0 - 0.30 + 0.1 * lvl, lz + 0.15), (0.34, 0.48, 0.28), shade(CARDBOARD, 0.9 + 0.06 * lvl))
            mb.box((hx0, hy0 + 0.32, lz + 0.12), (0.30, 0.30, 0.22), (0.20, 0.22, 0.24, 1.0) if lvl % 2 else (0.30, 0.22, 0.14, 1.0))
            mb.box((hx0, hy0 + 0.32, lz + 0.24), (0.25, 0.26, 0.025), (0.55, 0.30, 0.12, 1.0))
    # pegboard with tools on right wall (hy 4.6..5.9)
    mb.box((15.13, 5.20, z + 1.62), (0.04, 1.25, 0.86), (0.42, 0.34, 0.20, 1.0))
    tool_cols = [STEEL, (0.62, 0.14, 0.10, 1.0), (0.12, 0.12, 0.13, 1.0), (0.72, 0.56, 0.16, 1.0)]
    for k in range(6):
        ty = 4.72 + k * 0.19
        mb.box((15.07, ty, z + 1.80 - 0.06 * (k % 2)), (0.035, 0.045, 0.32 + 0.06 * (k % 3)), tool_cols[k % 4])
    mb.box((15.07, 5.62, z + 1.55), (0.045, 0.42, 0.055), WOOD_L)     # hammer handle
    mb.box((15.07, 5.62, z + 1.80), (0.06, 0.20, 0.11), STEEL_D)      # hammer head
    # leaning ladder
    for oy, oz in ((0.0, 0.0), (0.0, 0.0)):
        pass
    mb.limb((15.02, 5.98, z), (15.08, 5.72, z + 2.05), 0.025, 0.025, (0.64, 0.48, 0.22, 1.0), segments=6)
    mb.limb((15.02, 6.30, z), (15.08, 6.04, z + 2.05), 0.025, 0.025, (0.64, 0.48, 0.22, 1.0), segments=6)
    for k in range(6):
        f = (k + 0.6) / 6.5
        mb.limb((15.045, 5.96 + (5.73 - 5.96) * f, z + 2.05 * f), (15.045, 6.28 + (6.05 - 6.28) * f, z + 2.05 * f), 0.018, 0.018, (0.56, 0.42, 0.20, 1.0), segments=5)
    # coiled garden hose on wall hook
    for k in range(3):
        mb.cylinder((15.09, 4.18, z + 0.95), 0.20 - k * 0.015, 0.20 - k * 0.015, 0.035, 14, (0.12, 0.30, 0.16, 1.0), p=0.0, h=0.0, r=0.0) if False else None
    # hanging hose loops (torus-like via limbs around circle in hy-z plane)
    for k in range(3):
        rr = 0.20 - k * 0.025
        for j in range(10):
            a0, a1 = 2 * math.pi * j / 10, 2 * math.pi * (j + 1) / 10
            mb.limb((15.06, 4.20 + rr * math.cos(a0), z + 1.10 + rr * math.sin(a0)), (15.06, 4.20 + rr * math.cos(a1), z + 1.10 + rr * math.sin(a1)), 0.020, 0.020, (0.13, 0.32, 0.17, 1.0), segments=5)
    # wall-mounted garage door opener motor rail hint behind tracks
    mb.box((12.9, 2.2, 2.74), (0.16, 2.2, 0.10), STEEL_D)
    cols.append(("col_garage_shelf_r", (14.86, 2.95, 0.96), (0.5, 2.04, 1.92)))
    cols.append(("col_garage_shelf_l", (10.90, 1.95, 0.86), (0.44, 1.42, 1.72)))
    # two ceiling tube lights for garage (tied to SB-F so they die in blackout)
    for gy in (2.3, 4.6):
        emit(glows, f"garage_tube_{gy}", "SB-F", (12.9, gy, 2.83), (0.12, 1.15, 0.05), (0.92, 0.95, 1.0, 1.0), (0.10, 0.10, 0.11, 1.0))
        mb.box((12.9, gy, 2.87), (0.22, 1.34, 0.06), STEEL_D)
