"""Generates original, tileable 512px surface textures for the house shell.

Fills the slugs already referenced by house_builder.py (red_brick,
painted_plaster_wall, concrete_pavement, roof_slates_02) so walls, roofs and
floors stop rendering as flat vertex colours.
"""

import os

import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "materials")
N = 512
RNG = np.random.default_rng(612)


def tile_noise(n=N, scale=8, seed=0):
    """Smooth tileable value noise by FFT filtering white noise."""
    rng = np.random.default_rng(seed)
    white = rng.normal(0.0, 1.0, (n, n))
    spec = np.fft.fft2(white)
    fx = np.fft.fftfreq(n)[:, None]
    fy = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    spec *= np.exp(-(f * scale) ** 2 * 0.02)
    spec[0, 0] = 0.0
    out = np.real(np.fft.ifft2(spec))
    out -= out.min()
    out /= out.max() or 1.0
    return out


def save(slug, arr):
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    arr = np.clip(arr, 0.0, 1.0)
    img = Image.fromarray((arr * 255).astype(np.uint8), "RGB")
    path = os.path.join(d, "diffuse.jpg")
    img.save(path, quality=90)
    print("  wrote", path)


def brick():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    rows, cols = 12, 5
    row = (y / N * rows).astype(int)
    fy = (y / N * rows) % 1.0
    fx = ((x / N * cols) + (row % 2) * 0.5) % 1.0
    col_idx = ((x / N * cols) + (row % 2) * 0.5).astype(int) % cols
    mortar = (fx < 0.035) | (fx > 0.965) | (fy < 0.09) | (fy > 0.91)
    rng = np.random.default_rng(5)
    brick_tone = rng.uniform(0.78, 1.12, (rows, cols))[row, col_idx]
    grain = tile_noise(N, 14, 1) * 0.22 + tile_noise(N, 4, 2) * 0.12
    base = np.zeros((N, N, 3), np.float32)
    r = 0.48 * brick_tone + grain * 0.35
    g = 0.22 * brick_tone + grain * 0.20
    b = 0.16 * brick_tone + grain * 0.14
    # subtle darker patches
    patch = tile_noise(N, 2.5, 9)
    r *= 0.82 + 0.3 * patch
    g *= 0.82 + 0.3 * patch
    b *= 0.82 + 0.3 * patch
    base[..., 0], base[..., 1], base[..., 2] = r, g, b
    m = 0.36 + tile_noise(N, 16, 4) * 0.16
    for c in range(3):
        base[..., c] = np.where(mortar, m, base[..., c])
    save("red_brick", base)


def plaster():
    n1 = tile_noise(N, 12, 3)
    n2 = tile_noise(N, 3, 4)
    n3 = tile_noise(N, 1.4, 5)
    v = 0.955 + (n1 - 0.5) * 0.06 + (n2 - 0.5) * 0.05 + (n3 - 0.5) * 0.04
    base = np.stack([v * 0.99, v * 0.97, v * 0.93], axis=-1)
    save("painted_plaster_wall", base)


def concrete():
    a = tile_noise(N, 10, 6)
    b = tile_noise(N, 2.0, 7)
    c = tile_noise(N, 0.8, 8)
    v = 0.50 + (a - 0.5) * 0.22 + (b - 0.5) * 0.18 + (c - 0.5) * 0.10
    rng = np.random.default_rng(12)
    specks = rng.random((N, N)) > 0.992
    v = np.where(specks, v * 0.7, v)
    # faint expansion joints
    x = np.arange(N)
    joint = ((x % 256) < 3)
    v[:, joint] *= 0.72
    v[joint, :] *= 0.72
    base = np.stack([v * 1.0, v * 0.99, v * 0.96], axis=-1)
    save("concrete_pavement", base)


def roof():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    rows, cols = 10, 8
    row = (y / N * rows).astype(int)
    fy = (y / N * rows) % 1.0
    fx = ((x / N * cols) + (row % 2) * 0.5) % 1.0
    seam = (fx < 0.035) | (fy < 0.07)
    rng = np.random.default_rng(21)
    tone = rng.uniform(0.75, 1.1, (rows, cols))[row, (((x / N * cols) + (row % 2) * 0.5).astype(int)) % cols]
    v = 0.17 * tone + tile_noise(N, 10, 13) * 0.06
    v = np.where(seam, v * 0.55, v)
    base = np.stack([v * 0.95, v * 0.98, v * 1.08], axis=-1)
    save("roof_slates_02", base)


def tiles():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    rows, cols = 8, 4
    fy = (y / N * rows) % 1.0
    fx = (x / N * cols) % 1.0
    grout = (fx < 0.04) | (fy < 0.04)
    rng = np.random.default_rng(31)
    row = (y / N * rows).astype(int)
    tone = rng.uniform(0.9, 1.06, (rows, cols))[row, (x / N * cols).astype(int) % cols]
    v = 0.78 * tone + tile_noise(N, 8, 14) * 0.06
    base = np.stack([v * 0.88, v * 0.94, v * 0.96], axis=-1)
    g = 0.34 + tile_noise(N, 10, 15) * 0.08
    for c in range(3):
        base[..., c] = np.where(grout, g, base[..., c])
    save("bathroom_tile", base)


def wood():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    warp = tile_noise(N, 6, 22) * 6.0
    grain = np.sin((x / N * 26.0 + warp + np.sin(y / N * 6.283 * 2) * 0.5) * 2 * np.pi) * 0.5 + 0.5
    fine = tile_noise(N, 3, 23)
    v = 0.34 + grain * 0.14 + (fine - 0.5) * 0.10
    base = np.stack([v * 1.15, v * 0.78, v * 0.50], axis=-1)
    save("dark_wood", base)


def main():
    print("[textures] generating procedural surface textures ...")
    brick()
    plaster()
    concrete()
    roof()
    tiles()
    wood()
    print("[textures] done")


if __name__ == "__main__":
    main()
