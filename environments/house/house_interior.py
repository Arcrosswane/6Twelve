"""
HOUSE INTERIOR OVERHAUL — Architectural Trim + Living Room Focal Pass + Auto-Loaded Poly Haven GLTFs

Adds:
  - Skirting boards / baseboards along Ground Floor walls
  - Crown molding along ceiling edges
  - Molded door casings around the Front Door & living room archway
  - Detailed Living Room (area rug, curtains, framed wall art, layered sofa cushions & pillows)
  - Real Poly Haven CC0 GLTF models loaded automatically from assets/models/
"""

from panda3d.core import NodePath, PointLight

from systems.door_system import make_colored_box
from tools.asset_pipeline import load_model_or_none

C_TRIM = (0.64, 0.62, 0.58, 1.0)
C_WOOD_DARK = (0.22, 0.15, 0.10, 1.0)
C_WOOD_MED = (0.34, 0.25, 0.17, 1.0)
C_FABRIC = (0.21, 0.22, 0.25, 1.0)
C_CUSHION = (0.28, 0.29, 0.33, 1.0)
C_PILLOW_ACCENT = (0.42, 0.22, 0.19, 1.0)
C_RUG = (0.30, 0.24, 0.21, 1.0)
C_RUG_BORDER = (0.22, 0.18, 0.16, 1.0)
C_CURTAIN = (0.32, 0.30, 0.28, 1.0)
C_ART_1 = (0.22, 0.26, 0.30, 1.0)
C_ART_2 = (0.34, 0.28, 0.22, 1.0)
C_BEDSHEET = (0.52, 0.50, 0.48, 1.0)
C_APPLIANCE = (0.58, 0.59, 0.60, 1.0)
C_CERAMIC = (0.68, 0.68, 0.66, 1.0)
C_CARDBOARD = (0.44, 0.34, 0.22, 1.0)
C_SLEEPBAG = (0.22, 0.28, 0.20, 1.0)
C_MONITOR = (0.14, 0.24, 0.34, 1.0)


class HouseInteriorBlocking:
    def __init__(self, parent: NodePath, loader=None, lighting_sys=None):
        self.parent = parent
        self.root = parent.attachNewNode("house_interior_detail")
        self.loader = loader
        self.lighting_sys = lighting_sys
        self.lights = []

    def _try_model(self, subdir: str, slug: str, pos: tuple, hpr=(0.0, 0.0, 0.0), scale: float = 1.0) -> bool:
        if self.loader is None:
            return False
        for res in ("1k", "2k", "4k"):
            path = f"assets/models/{subdir}/{slug}/{slug}_{res}.gltf"
            np = load_model_or_none(self.loader, path, scale=scale, hpr=hpr)
            if np is not None:
                np.reparentTo(self.root)
                np.setPos(*pos)
                return True
        return False

    def _add_door_casing(self, name: str, center_x: float, center_y: float, z0: float, width: float, height: float, on_x_wall: bool = False):
        """Molded architrave trim around a doorway cutout."""
        t_w = 0.09
        depth = 0.27
        if not on_x_wall:
            make_colored_box(self.root, f"{name}_l", (t_w, depth, height), (center_x - width * 0.5 - t_w * 0.5, center_y, z0 + height * 0.5), C_TRIM)
            make_colored_box(self.root, f"{name}_r", (t_w, depth, height), (center_x + width * 0.5 + t_w * 0.5, center_y, z0 + height * 0.5), C_TRIM)
            make_colored_box(self.root, f"{name}_top", (width + t_w * 2.0, depth, t_w), (center_x, center_y, z0 + height + t_w * 0.5), C_TRIM)
        else:
            make_colored_box(self.root, f"{name}_l", (depth, t_w, height), (center_x, center_y - width * 0.5 - t_w * 0.5, z0 + height * 0.5), C_TRIM)
            make_colored_box(self.root, f"{name}_r", (depth, t_w, height), (center_x, center_y + width * 0.5 + t_w * 0.5, z0 + height * 0.5), C_TRIM)
            make_colored_box(self.root, f"{name}_top", (depth, width + t_w * 2.0, t_w), (center_x, center_y, z0 + height + t_w * 0.5), C_TRIM)

    def _add_baseboard(self, name: str, size: tuple, pos: tuple):
        make_colored_box(self.root, name, size, pos, C_TRIM)

    def _add_framed_art(self, name: str, pos: tuple, w: float, h: float, art_color: tuple, on_x_wall: bool = False):
        if on_x_wall:
            make_colored_box(self.root, f"{name}_frame", (0.04, w + 0.08, h + 0.08), pos, C_WOOD_DARK)
            make_colored_box(self.root, f"{name}_canvas", (0.05, w, h), pos, art_color)
        else:
            make_colored_box(self.root, f"{name}_frame", (w + 0.08, 0.04, h + 0.08), pos, C_WOOD_DARK)
            make_colored_box(self.root, f"{name}_canvas", (w, 0.05, h), pos, art_color)

    def build(self):
        # -------------------- ARCHITECTURAL TRIM (GROUND FLOOR) --------------------
        # Molded door casings
        self._add_door_casing("casing_front_door", 0.0, -5.0, 0.0, 1.0, 2.15, on_x_wall=False)
        self._add_door_casing("casing_back_door", -2.0, 5.0, 0.0, 1.0, 2.15, on_x_wall=False)
        self._add_door_casing("casing_living_arch", -1.6, -2.5, 0.0, 1.4, 2.20, on_x_wall=True)
        self._add_door_casing("casing_pantry", -3.32, 1.5, 0.0, 0.95, 2.15, on_x_wall=False)
        # Upper floors casings
        self._add_door_casing("casing_bath_f2", 0.27, 1.6, 3.0, 0.95, 2.15, on_x_wall=False)
        self._add_door_casing("casing_attic_f3", -2.2, 1.47, 6.0, 0.95, 2.15, on_x_wall=True)

        # Living Room & Foyer baseboards (skirting boards) & crown molding
        bh, bt = 0.12, 0.04
        # West living wall (x=-5.88)
        self._add_baseboard("bb_lr_w", (bt, 6.4, bh), (-5.88, -1.7, bh * 0.5))
        self._add_baseboard("cm_lr_w", (0.06, 6.4, 0.08), (-5.86, -1.7, 2.86))
        # South living wall (y=-4.88)
        self._add_baseboard("bb_lr_s", (4.2, bt, bh), (-3.8, -4.88, bh * 0.5))
        self._add_baseboard("cm_lr_s", (4.2, 0.06, 0.08), (-3.8, -4.86, 2.86))
        # Hallway baseboards
        self._add_baseboard("bb_hall_e", (bt, 6.4, bh), (2.63, -1.7, bh * 0.5))

        # -------------------- LIVING ROOM OVERHAUL (ROOM 1 SHOWCASE) --------------------
        # Woven area rug with subtle border
        make_colored_box(self.root, "lr_rug_border", (2.65, 3.15, 0.014), (-3.95, -1.8, 0.007), C_RUG_BORDER)
        make_colored_box(self.root, "lr_rug_center", (2.35, 2.85, 0.018), (-3.95, -1.8, 0.009), C_RUG)

        # Detailed multi-part sofa with armrests, seat cushions & throw pillows
        make_colored_box(self.root, "sofa_base", (0.86, 2.24, 0.30), (-5.26, -1.8, 0.15), C_FABRIC)
        make_colored_box(self.root, "sofa_back", (0.20, 2.24, 0.84), (-5.60, -1.8, 0.42), C_FABRIC)
        make_colored_box(self.root, "sofa_arm_s", (0.86, 0.18, 0.60), (-5.26, -2.84, 0.30), C_FABRIC)
        make_colored_box(self.root, "sofa_arm_n", (0.86, 0.18, 0.60), (-5.26, -0.76, 0.30), C_FABRIC)
        for i, cy in enumerate((-2.35, -1.80, -1.25)):
            make_colored_box(self.root, f"sofa_seat_{i}", (0.70, 0.58, 0.13), (-5.18, cy, 0.36), C_CUSHION)
            make_colored_box(self.root, f"sofa_back_c_{i}", (0.14, 0.56, 0.40), (-5.44, cy, 0.60), C_CUSHION)
        make_colored_box(self.root, "sofa_pillow_1", (0.16, 0.34, 0.32), (-5.32, -2.55, 0.56), C_PILLOW_ACCENT).setH(18.0)
        make_colored_box(self.root, "sofa_pillow_2", (0.16, 0.34, 0.32), (-5.32, -1.05, 0.56), C_PILLOW_ACCENT).setH(-20.0)

        # Real Poly Haven coffee table & armchair (fallback if not downloaded)
        if not self._try_model("furniture", "industrial_coffee_table", (-4.0, -1.8, 0.0), (90.0, 0.0, 0.0)):
            make_colored_box(self.root, "coffee_table", (0.65, 1.25, 0.42), (-4.0, -1.8, 0.21), C_WOOD_DARK)
        self._try_model("furniture", "modern_arm_chair_01", (-4.05, -3.55, 0.0), (155.0, 0.0, 0.0))

        # TV stand & screen
        make_colored_box(self.root, "tv_stand", (0.42, 1.56, 0.50), (-2.08, -1.8, 0.25), C_WOOD_DARK)
        make_colored_box(self.root, "tv_stand_trim", (0.44, 1.60, 0.04), (-2.08, -1.8, 0.51), C_WOOD_MED)
        make_colored_box(self.root, "tv_screen", (0.05, 1.32, 0.76), (-2.06, -1.8, 0.94), (0.05, 0.05, 0.07, 1.0))

        # Curtains flanking the south living room window
        make_colored_box(self.root, "curtain_rod", (1.85, 0.04, 0.04), (-3.8, -4.82, 2.38), C_WOOD_DARK)
        make_colored_box(self.root, "curtain_l", (0.32, 0.08, 2.15), (-4.55, -4.80, 1.30), C_CURTAIN)
        make_colored_box(self.root, "curtain_r", (0.32, 0.08, 2.15), (-3.05, -4.80, 1.30), C_CURTAIN)

        # Framed wall art
        self._add_framed_art("art_sofa_1", (-5.86, -2.25, 1.62), 0.62, 0.78, C_ART_1, on_x_wall=True)
        self._add_framed_art("art_sofa_2", (-5.86, -1.35, 1.62), 0.62, 0.78, C_ART_2, on_x_wall=True)
        self._add_framed_art("art_hall_1", (2.61, -0.6, 1.60), 0.56, 0.72, C_ART_1, on_x_wall=True)

        # Warm subtle practical floor-lamp glow in the living room corner
        lr_light = PointLight("living_room_warm_glow")
        base_col = (0.42, 0.30, 0.18, 1.0)
        lr_light.setColor(base_col)
        lr_light.setAttenuation((1.0, 0.32, 0.11))
        lr_np = self.root.attachNewNode(lr_light)
        lr_np.setPos(-4.95, -4.25, 1.45)
        self.parent.setLight(lr_np)
        self.lights.append(lr_np)
        if self.lighting_sys is not None:
            self.lighting_sys.register_local_light(lr_light, base_col, kind="interior")

        # Hallway wall clock & trash can (real Poly Haven GLTF)
        self._try_model("props", "wall_clock", (2.62, -2.5, 1.85), (-90.0, 0.0, 0.0))

        # Kitchen & pantry (north-west)
        make_colored_box(self.root, "fridge", (0.72, 0.76, 1.85), (-5.45, 4.35, 0.925), C_APPLIANCE)
        make_colored_box(self.root, "kitchen_counter", (2.6, 0.65, 0.90), (-3.8, 4.55, 0.45), C_WOOD_MED)
        self._try_model("kitchen", "wooden_bowl_01", (-3.5, 4.5, 0.90))
        self._try_model("kitchen", "carved_wooden_plate", (-4.1, 4.5, 0.90))
        if not self._try_model("furniture", "steel_frame_shelves_03", (-5.55, 2.75, 0.0), (90.0, 0.0, 0.0)):
            make_colored_box(self.root, "pantry_shelf_1", (0.42, 1.6, 1.95), (-5.62, 2.75, 0.975), C_WOOD_DARK)
        self._try_model("kitchen", "plastic_bottle_gallon", (-5.48, 2.55, 0.0))
        self._try_model("kitchen", "multi_cleaner_5_litre", (-5.48, 3.05, 0.0))

        # Sam's computer workspace
        if not self._try_model("furniture", "metal_office_desk", (1.0, 4.45, 0.0), (180.0, 0.0, 0.0)):
            make_colored_box(self.root, "pc_desk", (1.35, 0.68, 0.75), (1.0, 4.45, 0.375), C_WOOD_DARK)
        self._try_model("furniture", "desk_lamp_arm_01", (0.55, 4.50, 0.75), (-145.0, 0.0, 0.0))
        monitor = make_colored_box(self.root, "pc_monitor", (0.58, 0.05, 0.36), (1.0, 4.55, 0.98), C_MONITOR)
        monitor.setLightOff()
        make_colored_box(self.root, "pc_tower", (0.22, 0.46, 0.48), (1.50, 4.45, 0.24), (0.08, 0.08, 0.10, 1.0))

        # -------------------- 2ND FLOOR (Z = 3.0) --------------------
        make_colored_box(self.root, "bed_frame", (1.75, 2.1, 0.52), (-4.7, -1.2, 3.26), C_WOOD_DARK)
        make_colored_box(self.root, "bed_blanket", (1.70, 1.75, 0.14), (-4.7, -1.35, 3.55), C_BEDSHEET)
        make_colored_box(self.root, "nightstand", (0.48, 0.48, 0.55), (-5.5, 0.25, 3.275), C_WOOD_MED)
        make_colored_box(self.root, "wardrobe", (0.62, 1.6, 2.05), (-5.55, 3.4, 4.025), C_WOOD_DARK)
        make_colored_box(self.root, "bath_vanity", (0.52, 0.95, 0.82), (2.25, 3.8, 3.41), C_CERAMIC)
        make_colored_box(self.root, "toilet", (0.44, 0.64, 0.44), (1.1, 4.5, 3.22), C_CERAMIC)
        make_colored_box(self.root, "bathtub", (0.78, 1.65, 0.56), (-0.85, 3.9, 3.28), C_CERAMIC)

        # -------------------- 3RD FLOOR / ATTIC (Z = 6.0) --------------------
        make_colored_box(self.root, "guest_bed", (1.35, 1.95, 0.48), (0.8, -3.2, 6.24), C_BEDSHEET)
        make_colored_box(self.root, "intruder_sleeping_bag", (0.82, 1.90, 0.14), (-4.6, 0.2, 6.07), C_SLEEPBAG)
        self._try_model("props", "lantern_01", (-3.8, 0.6, 6.0))
        self._try_model("props", "plastic_crate_02", (-4.2, 2.6, 6.0))
        if not self._try_model("props", "cardboard_box_01", (-5.3, 2.2, 6.0)):
            make_colored_box(self.root, "attic_box_1", (0.56, 0.48, 0.44), (-5.3, 2.2, 6.22), C_CARDBOARD)
        if not self._try_model("props", "cardboard_box_01", (-5.2, 2.25, 6.45), (25.0, 0.0, 0.0), scale=0.82):
            make_colored_box(self.root, "attic_box_2", (0.48, 0.46, 0.38), (-5.25, 2.22, 6.63), C_CARDBOARD)
        if not self._try_model("props", "cardboard_box_01", (-4.4, 3.4, 6.0), (-15.0, 0.0, 0.0), scale=1.1):
            make_colored_box(self.root, "attic_box_3", (0.62, 0.54, 0.46), (-4.4, 3.4, 6.23), C_CARDBOARD)
        if not self._try_model("furniture", "steel_frame_shelves_03", (-5.50, -2.0, 6.0), (90.0, 0.0, 0.0)):
            make_colored_box(self.root, "attic_shelf", (0.45, 1.5, 1.8), (-5.55, -2.0, 6.90), C_WOOD_DARK)

    def cleanup(self):
        for np in self.lights:
            self.parent.clearLight(np)
            np.removeNode()
        self.lights.clear()
        self.root.removeNode()
