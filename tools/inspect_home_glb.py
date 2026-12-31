"""Inspect assets/source/home.glb thoroughly (GLB binary JSON + optional Panda3D check).

Extracts exact node hierarchy, mesh/triangle counts, bounding box, materials, textures,
and checks for doors, windows, stairs, floors, garage, attic, and furniture names.
Writes the full report to assets/home_glb_inspection.txt.

Usage:
    python tools/inspect_home_glb.py
    python tools/inspect_home_glb.py --path assets/source/home.glb
"""

import argparse
import json
import os
import struct
import sys
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

KEYWORDS = (
    "floor", "ground", "first", "second", "third", "level", "story", "storey",
    "wall", "ceiling", "roof", "stair", "step", "landing", "rail",
    "door", "window", "frame", "glass", "shutter", "garage", "porch", "drive",
    "kitchen", "living", "foyer", "hall", "bed", "bath", "toilet", "sink",
    "shower", "tub", "attic", "cupboard", "closet", "wardrobe",
    "sofa", "couch", "table", "chair", "desk", "monitor", "tv", "fridge",
    "stove", "oven", "microwave", "cabinet", "shelf", "lamp", "light", "switch",
)


def parse_glb_json(path: str) -> Tuple[Dict[str, Any], int, int]:
    """Read GLB header and JSON chunk using pure Python stdlib."""
    file_size = os.path.getsize(path)
    with open(path, "rb") as fh:
        header = fh.read(12)
        if len(header) < 12:
            raise ValueError("File is smaller than 12-byte GLB header.")
        magic, version, length = struct.unpack("<4sII", header)
        if magic != b"glTF":
            raise ValueError(f"Not a valid GLB file (magic={magic!r}).")

        chunk_header = fh.read(8)
        if len(chunk_header) < 8:
            raise ValueError("Missing first GLB chunk header.")
        chunk_len, chunk_type = struct.unpack("<I4s", chunk_header)
        if chunk_type != b"JSON":
            raise ValueError(f"First GLB chunk is not JSON (type={chunk_type!r}).")
        json_bytes = fh.read(chunk_len)
        data = json.loads(json_bytes.decode("utf-8"))
        return data, version, file_size


def estimate_mesh_stats(gltf_data: Dict[str, Any]) -> Tuple[int, int, int, Optional[Tuple[List[float], List[float]]]]:
    """Compute total primitives, vertices, triangles, and raw local POSITION bbox."""
    accessors = gltf_data.get("accessors", [])
    meshes = gltf_data.get("meshes", [])
    total_prims = 0
    total_verts = 0
    total_tris = 0
    gmin = [float("inf"), float("inf"), float("inf")]
    gmax = [float("-inf"), float("-inf"), float("-inf")]
    found_bounds = False

    for mesh in meshes:
        for prim in mesh.get("primitives", []):
            total_prims += 1
            attrs = prim.get("attributes", {})
            pos_idx = attrs.get("POSITION")
            if pos_idx is not None and 0 <= pos_idx < len(accessors):
                acc = accessors[pos_idx]
                total_verts += int(acc.get("count", 0))
                amn = acc.get("min")
                amx = acc.get("max")
                if amn and amx and len(amn) == 3 and len(amx) == 3:
                    found_bounds = True
                    for i in range(3):
                        gmin[i] = min(gmin[i], float(amn[i]))
                        gmax[i] = max(gmax[i], float(amx[i]))

            idx_idx = prim.get("indices")
            mode = prim.get("mode", 4)  # 4 = TRIANGLES
            if mode == 4:
                if idx_idx is not None and 0 <= idx_idx < len(accessors):
                    total_tris += int(accessors[idx_idx].get("count", 0)) // 3
                elif pos_idx is not None and 0 <= pos_idx < len(accessors):
                    total_tris += int(accessors[pos_idx].get("count", 0)) // 3

    bbox = (gmin, gmax) if found_bounds else None
    return total_prims, total_verts, total_tris, bbox


def build_hierarchy_lines(gltf_data: Dict[str, Any], max_lines: int = 200) -> List[str]:
    nodes = gltf_data.get("nodes", [])
    scenes = gltf_data.get("scenes", [])
    scene_idx = gltf_data.get("scene", 0)
    roots = scenes[scene_idx].get("nodes", []) if 0 <= scene_idx < len(scenes) else []

    out: List[str] = []

    def walk(nid: int, depth: int):
        if len(out) >= max_lines:
            return
        if not (0 <= nid < len(nodes)):
            return
        n = nodes[nid]
        name = n.get("name", f"<unnamed_{nid}>")
        extras = []
        if "mesh" in n:
            m = gltf_data.get("meshes", [{}])[n["mesh"]]
            extras.append(f"mesh='{m.get('name', n['mesh'])}'")
        if "translation" in n:
            t = n["translation"]
            extras.append(f"t=({t[0]:.2f},{t[1]:.2f},{t[2]:.2f})")
        if "scale" in n:
            s = n["scale"]
            if any(abs(v - 1.0) > 0.01 for v in s):
                extras.append(f"s=({s[0]:.2f},{s[1]:.2f},{s[2]:.2f})")
        suffix = f" [{' | '.join(extras)}]" if extras else ""
        out.append("  " * depth + f"- {name}{suffix}")
        for child in n.get("children", []):
            walk(child, depth + 1)

    for r in roots:
        walk(r, 0)
    if len(nodes) > max_lines:
        out.append(f"... ({len(nodes) - max_lines} more nodes truncated)")
    return out


def try_panda3d_check(abs_path: str) -> List[str]:
    lines = ["", "## Panda3D Runtime Load Check"]
    try:
        from direct.showbase.ShowBase import ShowBase
        from panda3d.core import Filename, loadPrcFileData
        loadPrcFileData("", "window-type none\naudio-library-name null")
        base = ShowBase()
        fn = Filename.fromOsSpecific(abs_path)
        np = base.loader.loadModel(fn)
        if np is None or np.isEmpty():
            try:
                import gltf
                node = gltf.load_model(fn)
                from panda3d.core import NodePath
                np = NodePath(node) if node is not None else None
            except Exception as inner:
                lines.append(f"- gltf.load_model fallback failed: {type(inner).__name__}: {inner}")
                np = None
        if np is None or np.isEmpty():
            lines.append("- RESULT: FAILED (returned None/empty)")
        else:
            bounds = np.getTightBounds()
            if bounds:
                mn, mx = bounds
                lines.append("- RESULT: OK (loaded cleanly into Panda3D)")
                lines.append(f"- Panda3D TightBounds Min: ({mn.x:.3f}, {mn.y:.3f}, {mn.z:.3f})")
                lines.append(f"- Panda3D TightBounds Max: ({mx.x:.3f}, {mx.y:.3f}, {mx.z:.3f})")
                lines.append(
                    f"- Panda3D Size (W x D x H, Z-up): "
                    f"{mx.x - mn.x:.3f} x {mx.y - mn.y:.3f} x {mx.z - mn.z:.3f} m"
                )
            else:
                lines.append("- RESULT: OK (empty tight bounds)")
            lines.append(f"- Top-level children: {np.getNumChildren()}")
            lines.append(f"- Textures found: {len(np.findAllTextures())}")
            lines.append(f"- Materials found: {len(np.findAllMaterials())}")
            np.removeNode()
        base.destroy()
    except SystemExit:
        lines.append("- Note: Panda3D attempted early exit during cleanup (caught safely).")
    except Exception as exc:
        lines.append(f"- Panda3D check skipped/failed: {type(exc).__name__}: {exc}")
    return lines


def find_unmaterialed_primitives(gltf_data: Dict[str, Any]) -> List[str]:
    """Identify every mesh primitive that has no material assigned."""
    accessors = gltf_data.get("accessors", [])
    issues = []
    for m_idx, mesh in enumerate(gltf_data.get("meshes", [])):
        m_name = mesh.get("name", f"<mesh_{m_idx}>")
        for p_idx, prim in enumerate(mesh.get("primitives", [])):
            if "material" not in prim or prim["material"] is None:
                pos_idx = prim.get("attributes", {}).get("POSITION")
                verts = accessors[pos_idx].get("count", 0) if (pos_idx is not None and 0 <= pos_idx < len(accessors)) else 0
                issues.append(f"mesh='{m_name}' (#{m_idx}), prim={p_idx}, verts={verts:,}")
    return issues


def main():
    parser = argparse.ArgumentParser(description="Inspect a GLB house model for 6TWELVE Phase 4.")
    parser.add_argument("--path", default="assets/source/home.glb", help="Path to GLB file")
    parser.add_argument("--no-panda", action="store_true", help="Skip Panda3D load check")
    args = parser.parse_args()

    abs_path = os.path.abspath(args.path)
    if not os.path.exists(abs_path):
        print(f"[ERROR] File not found: {abs_path}")
        sys.exit(1)

    data, version, file_size = parse_glb_json(abs_path)
    nodes = data.get("nodes", [])
    meshes = data.get("meshes", [])
    materials = data.get("materials", [])
    textures = data.get("textures", [])
    images = data.get("images", [])
    total_prims, total_verts, total_tris, bbox = estimate_mesh_stats(data)

    # Keyword detection across nodes, meshes & materials
    all_names = [n.get("name", "") for n in nodes] + [m.get("name", "") for m in meshes] + [m.get("name", "") for m in materials]
    hits = Counter()
    for name in all_names:
        low = name.lower()
        for kw in KEYWORDS:
            if kw in low:
                hits[kw] += 1

    lines = [
        "6TWELVE Phase 4 — GLB Inspection Report",
        "=" * 78,
        f"File:        {abs_path}",
        f"File Size:   {file_size / (1024 * 1024):.2f} MB ({file_size:,} bytes)",
        f"GLB Version: {version}",
        f"Generator:   {data.get('asset', {}).get('generator', 'Unknown')}",
        f"Nodes:       {len(nodes)}",
        f"Meshes:      {len(meshes)} ({total_prims} primitives)",
        f"Vertices:    {total_verts:,}",
        f"Triangles:   {total_tris:,}",
        f"Materials:   {len(materials)}",
        f"Textures:    {len(textures)} (Images: {len(images)})",
        f"Animations:  {len(data.get('animations', []))}",
    ]

    if bbox:
        mn, mx = bbox
        lines.append("")
        lines.append("## Raw GLTF Local Accessor Bounding Box (Y-up — NOT world-transformed!)")
        lines.append(f"- Min (X, Y, Z): ({mn[0]:.3f}, {mn[1]:.3f}, {mn[2]:.3f})")
        lines.append(f"- Max (X, Y, Z): ({mx[0]:.3f}, {mx[1]:.3f}, {mx[2]:.3f})")
        lines.append(f"- Span (X x Y x Z): {mx[0]-mn[0]:.3f} x {mx[1]-mn[1]:.3f} x {mx[2]-mn[2]:.3f}")

    # Performance note for Ryzen 7 7730U / integrated Radeon
    lines.append("")
    lines.append("## Performance Assessment (Ryzen 7 7730U / Radeon iGPU)")
    if total_tris > 500_000:
        lines.append(f"- WARNING: High triangle count ({total_tris:,}). Consider decimating in Blender.")
    elif total_tris > 200_000:
        lines.append(f"- CAUTION: Moderate-heavy triangle count ({total_tris:,}). Monitor FPS locally.")
    else:
        lines.append(f"- OK: Triangle count ({total_tris:,}) is well within iGPU budget.")

    lines.append("")
    lines.append("## Semantic Keyword Hits (names of nodes / meshes / materials)")
    if hits:
        for kw, cnt in sorted(hits.items()):
            lines.append(f"- {kw}: {cnt}")
    else:
        lines.append("- None matched standard architectural/furniture keywords (likely merged or generic names).")

    lines.append("")
    lines.append("## Primitives Without Material")
    no_mat = find_unmaterialed_primitives(data)
    if no_mat:
        for entry in no_mat:
            lines.append(f"- MISSING_MATERIAL: {entry}")
        lines.append("- Note: Usually caused by an untextured/default helper mesh or export omission; renders with empty RenderState in Panda3D.")
    else:
        lines.append("- None (every primitive has a material assigned).")

    lines.append("")
    lines.append("## Materials (up to 60)")
    for mat in materials[:60]:
        pbr = mat.get("pbrMetallicRoughness", {})
        has_base = "baseColorTexture" in pbr
        has_mr = "metallicRoughnessTexture" in pbr
        has_norm = "normalTexture" in mat
        alpha = mat.get("alphaMode", "OPAQUE")
        ds = mat.get("doubleSided", False)
        lines.append(
            f"- {mat.get('name', '<unnamed>')} | alpha={alpha} | doubleSided={ds} "
            f"| baseTex={has_base} | mrTex={has_mr} | normalTex={has_norm}"
        )
    if len(materials) > 60:
        lines.append(f"... ({len(materials) - 60} more materials truncated)")

    lines.append("")
    lines.append("## Images")
    for img in images[:40]:
        src = img.get("uri", f"embedded bufferView={img.get('bufferView')}")
        lines.append(f"- {img.get('name', '<unnamed>')} | {img.get('mimeType', '?')} | {src}")
    if len(images) > 40:
        lines.append(f"... ({len(images) - 40} more images truncated)")

    lines.append("")
    lines.append("## Node Hierarchy (up to 200 lines)")
    lines.extend(build_hierarchy_lines(data, max_lines=200))

    os.makedirs("assets", exist_ok=True)
    out_path = os.path.abspath("assets/home_glb_inspection.txt")

    # Save JSON inspection immediately before running Panda3D (so nothing can be lost)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    if not args.no_panda:
        lines.extend(try_panda3d_check(abs_path))

    report = "\n".join(lines)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(report + "\n")

    # Print full report + concise summary + absolute output path
    print(report)
    print("\n" + "=" * 78)
    print(f"STATUS: SUCCESS — Inspection completed for {os.path.basename(abs_path)}")
    print(
        f"SUMMARY: {len(nodes)} nodes | {len(meshes)} meshes ({total_prims} prims) | "
        f"{total_tris:,} tris | {len(materials)} mats | {len(images)} images | "
        f"{len(no_mat)} prim(s) without material"
    )
    print(f"REPORT:  {out_path}")
    print("=" * 78)
    sys.exit(0)


if __name__ == "__main__":
    main()
