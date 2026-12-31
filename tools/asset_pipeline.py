"""Reusable Panda3D asset loading & bounding-box-calibrated placement pipeline.

Fixes Windows path handling via Filename.fromOsSpecific(os.path.abspath(...)) and
supports direct `gltf.load_model()` fallback if Panda3D's plugin entry point is not
registered for .gltf/.glb files.
"""

import os
from typing import Optional, Tuple

from panda3d.core import Filename, NodePath, Point3


MODEL_DIRS = (
    "assets/characters/maya/animations",
    "assets/characters/thief/animations",
    "assets/characters/sam/animations",
    "assets/models/environment",
    "assets/models/house",
    "assets/models/furniture",
    "assets/models/kitchen",
    "assets/models/bathroom",
    "assets/models/props",
    "assets/models/security",
    "assets/models/vehicles",
    "assets/models/characters",
    "assets/materials",
    "assets/sounds",
)


def ensure_asset_dirs(root: str = "."):
    for rel in MODEL_DIRS:
        os.makedirs(os.path.join(root, rel), exist_ok=True)


def prefer_bam_path(path: str) -> str:
    stem, ext = os.path.splitext(path)
    if ext.lower() in (".glb", ".gltf"):
        bam_path = f"{stem}.bam"
        if os.path.exists(bam_path):
            return bam_path
    return path


def resolve_polyhaven_gltf(subdir: str, slug: str) -> Optional[str]:
    """Find the best available local resolution (prefer 1k -> 2k -> 4k for Radeon iGPU)."""
    for res in ("1k", "2k", "4k"):
        candidate = f"assets/models/{subdir}/{slug}/{slug}_{res}.gltf"
        if os.path.exists(prefer_bam_path(candidate)):
            return candidate
    return None


def _to_panda_filename(path: str) -> Filename:
    return Filename.fromOsSpecific(os.path.abspath(path))


def load_model_or_none(loader, path: str, scale: float = 1.0, hpr=(0.0, 0.0, 0.0)) -> Optional[NodePath]:
    """Load .bam/.gltf/.glb reliably on Windows using the same path rules everywhere."""
    resolved = prefer_bam_path(path)
    if not os.path.exists(resolved):
        return None

    fn = _to_panda_filename(resolved)
    np = None
    ext = os.path.splitext(resolved)[1].lower()

    # 1) Standard Panda3D loader (uses registered panda3d-gltf plugin when active)
    try:
        np = loader.loadModel(fn)
    except Exception as exc:
        print(f"[AssetPipeline] loader.loadModel failed for '{resolved}': {exc}")

    # 2) Direct panda3d-gltf fallback (bypasses plugin entry-point issues & surfaces real tracebacks)
    if (np is None or np.isEmpty()) and ext in (".gltf", ".glb"):
        try:
            import gltf
            panda_node = gltf.load_model(fn)
            if panda_node is not None:
                np = NodePath(panda_node)
        except Exception as exc:
            print(f"[AssetPipeline] gltf.load_model failed for '{resolved}': {exc}")

    if np is None or np.isEmpty():
        return None
    np.setScale(scale)
    np.setHpr(*hpr)
    return np


def measure_bounds(np: NodePath, relative_to: Optional[NodePath] = None) -> Optional[Tuple[Point3, Point3]]:
    bounds = np.getTightBounds(relative_to) if relative_to is not None else np.getTightBounds()
    if bounds is None:
        return None
    return bounds[0], bounds[1]


def place_on_floor(
    loader,
    parent: NodePath,
    subdir: str,
    slug: str,
    x: float,
    y: float,
    floor_z: float,
    yaw: float = 0.0,
    scale: float = 1.0,
    target_height: Optional[float] = None,
) -> Optional[NodePath]:
    """Load a model and snap its lowest bounding-box point FLUSH to floor_z."""
    path = resolve_polyhaven_gltf(subdir, slug)
    if path is None:
        return None
    np = load_model_or_none(loader, path, scale=scale, hpr=(yaw, 0.0, 0.0))
    if np is None:
        return None
    np.reparentTo(parent)
    if target_height is not None:
        b = measure_bounds(np, parent)
        if b is not None:
            cur_h = b[1].z - b[0].z
            if cur_h > 0.001:
                np.setScale(np.getScale() * (target_height / cur_h))
    np.setPos(x, y, 0.0)
    b = measure_bounds(np, parent)
    if b is not None:
        min_pt, max_pt = b
        cx = (min_pt.x + max_pt.x) * 0.5
        cy = (min_pt.y + max_pt.y) * 0.5
        np.setPos(x + (x - cx), y + (y - cy), floor_z - min_pt.z)
    else:
        np.setPos(x, y, floor_z)
    return np


def place_on_surface(
    loader,
    parent: NodePath,
    subdir: str,
    slug: str,
    x: float,
    y: float,
    surface_z: float,
    yaw: float = 0.0,
    scale: float = 1.0,
    target_height: Optional[float] = None,
) -> Optional[NodePath]:
    return place_on_floor(loader, parent, subdir, slug, x, y, surface_z, yaw=yaw, scale=scale, target_height=target_height)


def place_wall_mounted(
    loader,
    parent: NodePath,
    subdir: str,
    slug: str,
    x: float,
    y: float,
    z: float,
    yaw: float = 0.0,
    scale: float = 1.0,
) -> Optional[NodePath]:
    path = resolve_polyhaven_gltf(subdir, slug)
    if path is None:
        return None
    np = load_model_or_none(loader, path, scale=scale, hpr=(yaw, 0.0, 0.0))
    if np is None:
        return None
    np.reparentTo(parent)
    np.setPos(x, y, z)
    b = measure_bounds(np, parent)
    if b is not None:
        min_pt, max_pt = b
        cz = (min_pt.z + max_pt.z) * 0.5
        np.setZ(z + (z - cz))
    return np
