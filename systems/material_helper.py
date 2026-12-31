"""Apply Poly Haven CC0 PBR surface textures (diffuse + normal) to architectural NodePaths."""

import os

from panda3d.core import Material, NodePath, SamplerState, TextureStage


def _find_map(slug: str, prefix: str):
    base_dir = os.path.join("assets", "materials", slug)
    for ext in (".jpg", ".png"):
        path = os.path.join(base_dir, f"{prefix}{ext}")
        if os.path.exists(path):
            return path
    return None


def apply_pbr_texture(loader, np: NodePath, slug: str, uv_scale: tuple = (2.0, 2.0), roughness: float = 0.78, tinted: bool = False) -> bool:
    """Attach diffuse + OpenGL normal map if downloaded into assets/materials/<slug>/.

    When tinted=True the mesh's vertex colour is kept and multiplied by the
    (neutral) texture so one plaster/tile map can serve differently painted rooms.
    """
    diff_path = _find_map(slug, "diffuse")
    if diff_path is None:
        return False

    diff_tex = loader.loadTexture(diff_path)
    diff_tex.setWrapU(SamplerState.WM_repeat)
    diff_tex.setWrapV(SamplerState.WM_repeat)
    ts_diff = TextureStage(f"{slug}_diff")
    ts_diff.setMode(TextureStage.MModulate)
    np.setTexture(ts_diff, diff_tex)
    np.setTexScale(ts_diff, uv_scale[0], uv_scale[1])
    if not tinted:
        np.setColor(1.0, 1.0, 1.0, 1.0)

    nor_path = _find_map(slug, "normal")
    if nor_path is not None:
        nor_tex = loader.loadTexture(nor_path)
        nor_tex.setWrapU(SamplerState.WM_repeat)
        nor_tex.setWrapV(SamplerState.WM_repeat)
        ts_nor = TextureStage(f"{slug}_nor")
        ts_nor.setMode(TextureStage.MNormal)
        np.setTexture(ts_nor, nor_tex)
        np.setTexScale(ts_nor, uv_scale[0], uv_scale[1])

    mat = Material(f"mat_{slug}")
    mat.setRoughness(roughness)
    mat.setMetallic(0.0)
    np.setMaterial(mat, 1)
    return True
