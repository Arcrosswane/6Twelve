"""Fetch verified CC0 3D models from Poly Haven listed in ASSET_CATALOG.md.

Uses only the Python standard library (zero extra dependencies).
Downloads .gltf + .bin + textures at 1k resolution by default (ideal for AMD Ryzen 7 7730U iGPU).

Usage:
    python tools/fetch_polyhaven_assets.py
    python tools/fetch_polyhaven_assets.py --res 2k
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Dict, List, Tuple

USER_AGENT = "6TWELVE-AssetFetcher/1.0 (+https://polyhaven.com)"

# (polyhaven_slug, target_subdir) — all listed in ASSET_CATALOG.md (CC0 1.0 Public Domain)
CATALOG_ASSETS: List[Tuple[str, str]] = [
    ("street_lamp_01", "assets/models/environment"),
    ("metal_office_desk", "assets/models/furniture"),
    ("desk_lamp_arm_01", "assets/models/furniture"),
    ("industrial_coffee_table", "assets/models/furniture"),
    ("modern_arm_chair_01", "assets/models/furniture"),
    ("steel_frame_shelves_03", "assets/models/furniture"),
    ("cardboard_box_01", "assets/models/props"),
    ("lantern_01", "assets/models/props"),
    ("wall_clock", "assets/models/props"),
    ("metal_trash_can", "assets/models/props"),
    ("plastic_bottle_gallon", "assets/models/kitchen"),
    ("multi_cleaner_5_litre", "assets/models/kitchen"),
    ("plastic_crate_02", "assets/models/props"),
    ("wooden_bowl_01", "assets/models/kitchen"),
    ("wooden_bowl_02", "assets/models/kitchen"),
    ("carved_wooden_plate", "assets/models/kitchen"),
    # Stage C–F hero furniture & vegetation (all verified Poly Haven CC0)
    ("sofa_02", "assets/models/furniture"),
    ("painted_wooden_cabinet", "assets/models/furniture"),
    ("painted_wooden_nightstand", "assets/models/furniture"),
    ("ClassicNightstand_01", "assets/models/furniture"),
    ("GothicBed_01", "assets/models/furniture"),
    ("round_wooden_table_01", "assets/models/furniture"),
    ("fern_02", "assets/models/environment"),
    ("shrub_04", "assets/models/environment"),
]


def _fetch_json(url: str) -> Dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest_path: str) -> bool:
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
        return True
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            with open(dest_path, "wb") as out:
                out.write(resp.read())
        return True
    except (urllib.error.URLError, OSError) as exc:
        print(f"  [ERROR] Failed {url}: {exc}")
        return False


def download_asset(slug: str, subdir: str, res: str) -> bool:
    api_url = f"https://api.polyhaven.com/files/{slug}"
    print(f"[PolyHaven] {slug} ({res}) -> {subdir}/{slug}/")
    try:
        data = _fetch_json(api_url)
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        print(f"  [SKIP] API lookup failed for '{slug}': {exc}")
        return False

    gltf_block = data.get("gltf", {})
    res_block = gltf_block.get(res) or gltf_block.get("1k") or gltf_block.get("2k")
    if not res_block or "gltf" not in res_block:
        print(f"  [SKIP] No glTF package available for '{slug}' at {res}")
        return False

    entry = res_block["gltf"]
    main_url = entry.get("url")
    if not main_url:
        print(f"  [SKIP] Missing main URL for '{slug}'")
        return False

    out_dir = os.path.join(subdir, slug)
    main_filename = os.path.basename(main_url.split("?")[0])
    main_dest = os.path.join(out_dir, main_filename)

    ok = _download_file(main_url, main_dest)
    includes = entry.get("include", {})
    for rel_path, meta in includes.items():
        inc_url = meta.get("url")
        if not inc_url:
            continue
        inc_dest = os.path.join(out_dir, *rel_path.split("/"))
        if not _download_file(inc_url, inc_dest):
            ok = False

    if ok:
        print(f"  [OK] Ready: {main_dest}")
    return ok


def main():
    parser = argparse.ArgumentParser(description="Download verified CC0 Poly Haven GLTF models for 6TWELVE.")
    parser.add_argument("--res", default="1k", choices=("1k", "2k", "4k"), help="Texture resolution (default: 1k)")
    args = parser.parse_args()

    succeeded = 0
    failed = 0
    for slug, subdir in CATALOG_ASSETS:
        if download_asset(slug, subdir, args.res):
            succeeded += 1
        else:
            failed += 1

    print(f"\nDone: {succeeded} downloaded/verified, {failed} skipped/failed.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
