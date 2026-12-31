"""Diagnostic Asset Audit Tool — checks environment, GLTF JSON, .bin buffers, textures,
and loads every model using the EXACT game pipeline (`tools/asset_pipeline.py`).

Usage:
    python tools/audit_assets.py
"""

import glob
import json
import os
import sys
import traceback

# Ensure project root is importable when invoked as `python tools/audit_assets.py`
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from direct.showbase.ShowBase import ShowBase
from panda3d.core import Filename, LoaderFileTypeRegistry, PandaSystem, loadPrcFileData

from tools.asset_pipeline import load_model_or_none


def _inspect_gltf_structure(abs_path: str):
    """Validate .gltf JSON, referenced .bin buffers, and image/texture paths."""
    base_dir = os.path.dirname(abs_path)
    issues = []
    if not abs_path.lower().endswith(".gltf"):
        return issues

    try:
        with open(abs_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as exc:
        return [f"INVALID_JSON: {exc}"]

    for buf in data.get("buffers", []):
        uri = buf.get("uri", "")
        if not uri or uri.startswith("data:"):
            continue
        buf_path = os.path.join(base_dir, *uri.split("/"))
        if not os.path.exists(buf_path):
            issues.append(f"MISSING_BIN: {uri}")
        else:
            expected = buf.get("byteLength", 0)
            actual = os.path.getsize(buf_path)
            if expected and actual < expected:
                issues.append(f"TRUNCATED_BIN: {uri} ({actual}/{expected} bytes)")

    for img in data.get("images", []):
        uri = img.get("uri", "")
        if not uri or uri.startswith("data:"):
            continue
        img_path = os.path.join(base_dir, *uri.split("/"))
        if not os.path.exists(img_path):
            issues.append(f"MISSING_TEXTURE: {uri}")
    return issues


def main():
    loadPrcFileData("", "window-type none\naudio-library-name null")
    base = ShowBase()

    reg = LoaderFileTypeRegistry.getGlobalPtr()
    gltf_type = reg.getTypeFromExtension("gltf")
    glb_type = reg.getTypeFromExtension("glb")
    try:
        import gltf as gltf_mod
        gltf_pkg = f"INSTALLED ({getattr(gltf_mod, '__file__', 'unknown')})"
    except Exception as exc:
        gltf_pkg = f"NOT_IMPORTABLE ({exc})"

    models = sorted(
        glob.glob("assets/models/**/*.gltf", recursive=True)
        + glob.glob("assets/models/**/*.glb", recursive=True)
    )

    lines = [
        f"6TWELVE Phase 3.1 Diagnostic Asset Audit ({len(models)} models found)",
        "=" * 78,
        f"CWD:             {os.getcwd()}",
        f"Python:          {sys.executable}",
        f"Panda3D:         {PandaSystem.getVersionString()}",
        f"panda3d-gltf:    {gltf_pkg}",
        f"Registry .gltf:  {gltf_type.getName() if gltf_type else 'NONE'}",
        f"Registry .glb:   {glb_type.getName() if glb_type else 'NONE'}",
        "=" * 78,
    ]

    ok_count = 0
    fail_count = 0
    for path in models:
        rel = path.replace("\\", "/")
        abs_path = os.path.abspath(path)
        struct_issues = _inspect_gltf_structure(abs_path)

        try:
            np = load_model_or_none(base.loader, rel)
            if np is None or np.isEmpty():
                # Surface exact raw exception via direct loader call
                raw_err = "Returned None/empty"
                try:
                    import gltf as gltf_mod
                    gltf_mod.load_model(Filename.fromOsSpecific(abs_path))
                except Exception as inner:
                    raw_err = f"{type(inner).__name__}: {inner}"
                fail_count += 1
                tag = ", ".join(struct_issues) if struct_issues else "STRUCTURE_OK"
                lines.append(f"[FAIL] {rel} | {tag} | {raw_err}")
                continue

            bounds = np.getTightBounds()
            ok_count += 1
            if bounds is not None:
                mn, mx = bounds
                w, d, h = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
                warn = f" | WARN: {', '.join(struct_issues)}" if struct_issues else ""
                lines.append(
                    f"[OK]   {rel}\n"
                    f"       Size (W×D×H): {w:.3f} × {d:.3f} × {h:.3f} m | "
                    f"MinZ: {mn.z:.3f} | MaxZ: {mx.z:.3f}{warn}"
                )
            else:
                lines.append(f"[OK-EMPTY-BOUNDS] {rel}")
            np.removeNode()
        except Exception as exc:
            fail_count += 1
            lines.append(
                f"[FAIL] {rel} | {type(exc).__name__}: {exc}\n"
                f"       {traceback.format_exc().strip().splitlines()[-1]}"
            )

    lines.append("=" * 78)
    lines.append(f"SUMMARY: {len(models)} discovered | {ok_count} OK | {fail_count} FAILED")
    report = "\n".join(lines)
    print(report)
    os.makedirs("assets", exist_ok=True)
    with open("assets/audit_report.txt", "w", encoding="utf-8") as fh:
        fh.write(report + "\n")
    print("\nSaved to assets/audit_report.txt")
    base.userExit()
    sys.exit(0)


if __name__ == "__main__":
    main()
