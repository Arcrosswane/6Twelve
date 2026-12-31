"""
PHASE 2 VISUAL FOUNDATION — House Exterior Details

Uses real Poly Haven CC0 GLTF/BAM models automatically when present via tools/fetch_polyhaven_assets.py
(e.g. street_lamp_01). Falls back cleanly to lightweight placeholders if not downloaded yet.
"""

from panda3d.core import NodePath, PointLight

from systems.door_system import make_colored_box
from systems.material_helper import apply_pbr_texture
from tools.asset_pipeline import load_model_or_none

C_ROOF_SHINGLE = (0.14, 0.14, 0.16, 1.0)
C_TRIM_WHITE = (0.62, 0.60, 0.56, 1.0)
C_WINDOW_GLASS = (0.16, 0.22, 0.28, 0.55)
C_FENCE_WOOD = (0.24, 0.19, 0.14, 1.0)
C_LAMP_METAL = (0.12, 0.12, 0.14, 1.0)
C_LAMP_BULB = (0.96, 0.82, 0.56, 1.0)
C_BUSH = (0.10, 0.16, 0.10, 1.0)


class HouseExteriorDetail:
    def __init__(self, parent: NodePath, lighting_sys=None, loader=None):
        self.parent = parent
        self.lighting_sys = lighting_sys
        self.loader = loader
        self.root = parent.attachNewNode("house_exterior_detail")
        self.lights = []

    def _add_window(self, name: str, pos: tuple, width: float = 1.25, height: float = 1.35, on_x_wall: bool = False):
        sx, sy = (0.08, width) if on_x_wall else (width, 0.08)
        make_colored_box(self.root, f"{name}_frame", (sx, sy, height), pos, C_TRIM_WHITE)
        gx, gy = (0.10, width - 0.14) if on_x_wall else (width - 0.14, 0.10)
        glass = make_colored_box(self.root, f"{name}_glass", (gx, gy, height - 0.14), pos, C_WINDOW_GLASS)
        glass.setTransparency(1)

    def _place_street_lamp(self, lx: float, ly: float):
        if self.loader is not None:
            for res in ("1k", "2k", "4k"):
                path = f"assets/models/environment/street_lamp_01/street_lamp_01_{res}.gltf"
                model = load_model_or_none(self.loader, path, scale=1.0)
                if model is not None:
                    model.reparentTo(self.root)
                    model.setPos(lx, ly, 0.0)
                    return

        # Fallback placeholder if street_lamp_01 has not been fetched yet
        make_colored_box(self.root, "street_lamp_pole", (0.14, 0.14, 4.6), (lx, ly, 2.3), C_LAMP_METAL)
        make_colored_box(self.root, "street_lamp_arm", (0.95, 0.12, 0.10), (lx - 0.42, ly, 4.55), C_LAMP_METAL)
        bulb = make_colored_box(self.root, "street_lamp_bulb", (0.28, 0.28, 0.16), (lx - 0.82, ly, 4.42), C_LAMP_BULB)
        bulb.setLightOff()

    def build(self):
        # Pitched roof slabs (lightweight gabled look with optional roof_slates_02 PBR)
        left_roof = make_colored_box(self.root, "roof_slope_w", (7.2, 11.2, 0.22), (-3.15, 0.0, 10.35), C_ROOF_SHINGLE)
        left_roof.setR(-21.0)
        right_roof = make_colored_box(self.root, "roof_slope_e", (7.2, 11.2, 0.22), (3.15, 0.0, 10.35), C_ROOF_SHINGLE)
        right_roof.setR(21.0)
        if self.loader is not None:
            apply_pbr_texture(self.loader, left_roof, "roof_slates_02", uv_scale=(4.0, 6.0), roughness=0.86)
            apply_pbr_texture(self.loader, right_roof, "roof_slates_02", uv_scale=(4.0, 6.0), roughness=0.86)
        make_colored_box(self.root, "roof_ridge", (0.35, 11.25, 0.35), (0.0, 0.0, 11.55), C_ROOF_SHINGLE)

        # Front porch overhang & 2 support columns
        make_colored_box(self.root, "porch_overhang", (4.5, 2.4, 0.18), (0.0, -6.1, 2.90), C_ROOF_SHINGLE)
        make_colored_box(self.root, "porch_col_l", (0.18, 0.18, 2.86), (-1.95, -7.05, 1.43), C_TRIM_WHITE)
        make_colored_box(self.root, "porch_col_r", (0.18, 0.18, 2.86), (1.95, -7.05, 1.43), C_TRIM_WHITE)

        # Exterior windows on all 3 floors
        for floor_idx, z in enumerate((1.55, 4.55, 7.55)):
            self._add_window(f"win_s_w_{floor_idx}", (-3.8, -5.12, z))
            self._add_window(f"win_s_e_{floor_idx}", (3.4, -5.12, z))
            self._add_window(f"win_n_w_{floor_idx}", (-3.8, 5.12, z))
            self._add_window(f"win_n_e_{floor_idx}", (3.4, 5.12, z))
        self._add_window("win_s_c_1", (0.0, -5.12, 4.55), width=1.1, height=1.2)
        self._add_window("win_s_c_2", (0.0, -5.12, 7.55), width=1.0, height=1.0)
        self._add_window("win_w_1", (-6.12, -1.5, 1.55), on_x_wall=True)
        self._add_window("win_w_2", (-6.12, -1.5, 4.55), on_x_wall=True)
        self._add_window("win_e_1", (6.12, -2.5, 4.55), on_x_wall=True)

        # Backyard wooden fence perimeter
        make_colored_box(self.root, "fence_back", (18.0, 0.12, 1.45), (0.0, 14.5, 0.72), C_FENCE_WOOD)
        make_colored_box(self.root, "fence_west", (0.12, 19.5, 1.45), (-9.0, 4.75, 0.72), C_FENCE_WOOD)
        make_colored_box(self.root, "fence_east", (0.12, 19.5, 1.45), (9.0, 4.75, 0.72), C_FENCE_WOOD)

        # Front garden bushes
        for idx, (bx, by, bs) in enumerate((
            (-2.8, -5.8, 0.9),
            (2.8, -5.8, 1.0),
            (4.3, -5.7, 0.85),
            (-5.4, -5.9, 1.05),
        )):
            make_colored_box(self.root, f"garden_bush_{idx}", (bs * 1.4, bs, bs * 0.85), (bx, by, bs * 0.42), C_BUSH)

        # Street lamp at the driveway apron (real Poly Haven GLTF when downloaded)
        lx, ly = -1.2, -14.8
        self._place_street_lamp(lx, ly)

        sl = PointLight("driveway_street_lamp")
        base_col = (0.72, 0.56, 0.36, 1.0)
        sl.setColor(base_col)
        sl.setAttenuation((1.0, 0.10, 0.025))
        sl_np = self.root.attachNewNode(sl)
        sl_np.setPos(lx - 0.82, ly, 4.25)
        self.parent.setLight(sl_np)
        self.lights.append(sl_np)
        if self.lighting_sys is not None:
            self.lighting_sys.register_local_light(sl, base_col, kind="exterior")

    def cleanup(self):
        for np in self.lights:
            self.parent.clearLight(np)
            np.removeNode()
        self.lights.clear()
        self.root.removeNode()
