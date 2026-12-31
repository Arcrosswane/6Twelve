"""Download verified CC0 PBR architectural surface textures from Poly Haven.

Saves 1k Diffuse + OpenGL Normal + Roughness maps into assets/materials/<slug>/
(ideal for AMD Ryzen 7 7730U integrated Radeon graphics).

Usage:
    python tools/fetch_polyhaven_textures.py
"""

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Dict, List

USER_AGENT = "6TWELVE-TextureFetcher/1.0 (+https://polyhaven.com)"

TEXTURE_SLUGS: List[str] = [
    "laminate_floor_02",
    "red_brick",
    "concrete_pavement",
    "roof_slates_02",
    "painted_plaster_wall",
]


def _fetch_json(url: str) -> Dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download(url: str, dest: str) -> bool:
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            with open(dest, "wb") as fh:
                fh.write(resp.read())
        return True
    except (urllib.error.URLError, OSError) as exc:
        print(f"  [ERROR] {url}: {exc}")
        return False


def fetch_texture(slug: str, res: str = "1k") -> bool:
    print(f"[PolyHaven Texture] {slug} ({res})")
    try:
        data = _fetch_json(f"https://api.polyhaven.com/files/{slug}")
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        print(f"  [SKIP] {exc}")
        return False

    out_dir = os.path.join("assets", "materials", slug)
    ok = False
    for map_key, out_name in (("Diffuse", "diffuse"), ("nor_gl", "normal"), ("Rough", "roughness")):
        block = data.get(map_key, {}).get(res, {})
        fmt = block.get("jpg") or block.get("png")
        if not fmt or "url" not in fmt:
            continue
        ext = os.path.splitext(fmt["url"].split("?")[0])[1] or ".jpg"
        dest = os.path.join(out_dir, f"{out_name}{ext}")
        if _download(fmt["url"], dest):
            ok = True
            print(f"  [OK] {dest}")
    return ok


def main():
    res = "1k"
    ok_count = 0
    for slug in TEXTURE_SLUGS:
        if fetch_texture(slug, res):
            ok_count += 1
    print(f"\nDone: {ok_count}/{len(TEXTURE_SLUGS)} PBR texture sets ready in assets/materials/.")
    if ok_count == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
