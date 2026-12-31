"""
6TWELVE MAIN HOUSE — complete three-level residential house (house-local coordinates)

Ground floor (+0.54 m): Porch (3 exterior steps), Foyer, Living Room, Kitchen (LEFT),
                        Attached Garage (grade 0.00, sectional overhead shutter, 3 internal steps), Staircase (RIGHT)
First floor (+3.54 m): Hall, Bathroom (LEFT), Main Bedroom + Workstation (RIGHT/centre)
Attic (+6.54 m): Hall, Storage Room, adjacent Cupboards A (evidence) & B (hiding) around the corner.

All 8 switchboards, hinged doors, slatted cupboard doors, lights, fixtures, furnishings,
colliders and story interactables live on this single persistent house.
"""

import math

from panda3d.bullet import BulletBoxShape, BulletRigidBodyNode
from panda3d.core import NodePath, PerspectiveLens, PointLight, Spotlight, Vec3

from episodes.episode_01.house_props import (
    BLACK, BOOK_COLS, BRASS, CERAMIC, CHROME, DARK, FAB_GREY, PAPER, RUBBER, STEEL, STEEL_D, WHITE, WOOD_D, WOOD_L,
    WOOD_M, book_stack, emit, furnish_foyer, furnish_garage, furnish_kitchen, furnish_living,
)
from episodes.episode_01.house_props_b import (
    build_cupboard_a_evidence, exterior_details, furnish_attic, furnish_bathroom, furnish_bedroom,
    furnish_hall1, furnish_hall2,
)
from systems.door_system import HingedDoor, OverheadGarageDoor, SlattedCupboardDoor, make_colored_box
from systems.electrical.house_power import HousePowerSystem, Switchboard
from systems.material_helper import apply_pbr_texture
from tools.procedural_mesh import MeshBuilder, make_boxmb, shade
from tools.asset_pipeline import load_model_or_none, place_on_floor, place_on_surface, place_wall_mounted

# Floor elevations
Z_GRADE = 0.00
Z_GROUND = 0.54
Z_MID_1 = 2.04
Z_F1 = 3.54
Z_MID_2 = 5.04
Z_F2 = 6.54
Z_ROOF = 9.54
WALL_EXT = 0.24
WALL_INT = 0.16
SLAB_T = 0.20

# Palette
C_WALL_EXT = (0.70, 0.66, 0.62, 1.0)
C_WALL_INT = (0.74, 0.71, 0.66, 1.0)
C_WALL_BATH = (0.66, 0.74, 0.77, 1.0)
C_WALL_ATTIC = (0.62, 0.54, 0.46, 1.0)
C_FLOOR_WOOD = (0.36, 0.25, 0.16, 1.0)
C_FLOOR_TILE = (0.70, 0.74, 0.76, 1.0)
C_GARAGE_SLAB = (0.26, 0.26, 0.28, 1.0)
C_PORCH = (0.32, 0.29, 0.26, 1.0)
C_STAIR = (0.31, 0.22, 0.15, 1.0)
C_LANDING = (0.40, 0.30, 0.20, 1.0)
C_RAILING = (0.19, 0.14, 0.10, 1.0)
C_CEILING = (0.72, 0.70, 0.66, 1.0)
C_ROOF = (0.16, 0.16, 0.18, 1.0)
C_TRIM = (0.76, 0.74, 0.68, 1.0)
C_GLASS = (0.18, 0.26, 0.34, 0.34)
C_DOOR_MAIN = (0.24, 0.14, 0.09, 1.0)
C_DOOR_INT = (0.50, 0.42, 0.33, 1.0)
C_DOOR_CUP = (0.30, 0.23, 0.17, 1.0)
C_CARDBOARD = (0.46, 0.35, 0.22, 1.0)


class _Interactable:
    """Invisible Bullet interaction target with optional visual-free behaviour."""

    def __init__(self, parent, physics_world, interaction_sys, name, kind, pos, size, hpr=(0.0, 0.0, 0.0), prompt="", on_interact=None, audio_mgr=None):
        self.name = name
        self.kind = kind
        self.prompt = prompt
        self.on_interact = on_interact
        self.audio_mgr = audio_mgr
        self.physics_world = physics_world
        self.interaction_sys = interaction_sys
        self.body = BulletRigidBodyNode(f"interact_{name}")
        self.body.setMass(0.0)
        self.body.addShape(BulletBoxShape(Vec3(size[0] * 0.5, size[1] * 0.5, size[2] * 0.5)))
        self.np = parent.attachNewNode(self.body)
        self.np.setPos(*pos)
        self.np.setHpr(*hpr)
        self.physics_world.attachRigidBody(self.body)
        self.interaction_sys.register(self.body, self)
        self.last_feedback = ""

    def get_prompt(self):
        return self.prompt

    def interact(self):
        if self.audio_mgr is not None:
            self.audio_mgr.play_sfx("assets/sounds/ui_click.wav", volume=0.35)
        if self.on_interact is not None:
            self.on_interact()
        self.last_feedback = "used"

    def cleanup(self):
        self.interaction_sys.unregister(self.body)
        self.physics_world.removeRigidBody(self.body)
        self.np.removeNode()


class BlueprintHouseBuilder:
    def __init__(self, parent: NodePath, physics_world, interaction_sys, audio_mgr, power_sys: HousePowerSystem, loader=None):
        self.parent = parent
        self.physics_world = physics_world
        self.interaction_sys = interaction_sys
        self.audio_mgr = audio_mgr
        self.power_sys = power_sys
        self.loader = loader

        # Anchor at world (-8.0, -7.0, 0.0), H=+90:
        #   Front (hy=0) faces East (+X) toward the Residential Road (X=0).
        #   hx increases North (+Y): Kitchen/Bathroom on the left (south), Garage/Stairs on the right (north).
        self.root = parent.attachNewNode("our_house_root")
        self.root.setPos(-8.0, -7.0, 0.0)
        self.root.setH(90.0)

        self.static_bodies = []
        self.collider_bodies = []
        self.doors = []
        self.lights = []
        self._active_house_lights = []
        self._light_select_timer = 1.0
        self._door_spills = []
        self.interactables = []
        self.garage_buttons = []
        self.sensor_led = None
        self._blink_timer = 0.0
        self.garage_door = None
        self.main_door = None
        self.stairs_door = None
        self.attic_door = None
        self.garage_entry_door = None
        self.cupboard_a_door = None
        self.cupboard_b_door = None
        self.workstation = None
        self.fridge_pivot = None
        self.fridge_open = False
        self.fridge_angle = 0.0
        self.grocery_state = "available"
        self.grocery_node = None
        self.monitor_screen = None
        self.monitor_ui = None
        self.monitor_light_np = None
        self.cpu_led = None
        self.seat_anchor = None
        self.hide_anchor = None
        self.cozy = None
        self.room_nodes = {}
        self._glow_nodes = []
        self._tiny_living_pack = None
        self._quality_models = []
        self.graphics_quality = 1

    # ------------------------------------------------------------------ helpers
    def local_to_world(self, hx: float, hy: float, hz: float) -> tuple:
        p = self.parent.getRelativePoint(self.root, Vec3(hx, hy, hz))
        return (p.x, p.y, p.z)

    def world_to_local(self, p: Vec3) -> Vec3:
        return self.root.getRelativePoint(self.parent, p)

    def _on_floor(self, subdir, slug, x, y, z, yaw=0.0, scale=1.0, target_height=None):
        if self.loader is None:
            return None
        model = place_on_floor(self.loader, self.root, subdir, slug, x, y, z, yaw=yaw, scale=scale, target_height=target_height)
        return self._register_quality_model(model, slug)

    def _place_tiny_living_piece(self, node_name, x, y, floor_z, yaw=0.0, target_height=None):
        """Clone one furnished-room piece from the supplied Tiny Living GLB."""
        if self.loader is None:
            return None
        if self._tiny_living_pack is None:
            self._tiny_living_pack = load_model_or_none(
                self.loader, "assets/models/furniture/tiny_living_pack.glb"
            )
            if self._tiny_living_pack is None:
                return None

        source = self._tiny_living_pack.find(f"**/{node_name}")
        if source.isEmpty():
            return None

        model = source.copyTo(self.root)
        model.setH(yaw)
        bounds = model.getTightBounds(self.root)
        if bounds is None:
            model.removeNode()
            return None
        minimum, maximum = bounds
        current_height = maximum.z - minimum.z
        if target_height is not None and current_height > 0.001:
            model.setScale(target_height / current_height)
            bounds = model.getTightBounds(self.root)
            if bounds is None:
                model.removeNode()
                return None
            minimum, maximum = bounds
        center_x = (minimum.x + maximum.x) * 0.5
        center_y = (minimum.y + maximum.y) * 0.5
        old_pos = model.getPos(self.root)
        model.setPos(
            self.root,
            old_pos.x + x - center_x,
            old_pos.y + y - center_y,
            old_pos.z + floor_z - minimum.z,
        )
        return self._register_quality_model(model, node_name)

    def _on_surface(self, subdir, slug, x, y, z, yaw=0.0, scale=1.0, target_height=None):
        if self.loader is None:
            return None
        model = place_on_surface(self.loader, self.root, subdir, slug, x, y, z, yaw=yaw, scale=scale, target_height=target_height)
        return self._register_quality_model(model, slug)

    def _on_wall(self, subdir, slug, x, y, z, yaw=0.0, scale=1.0):
        if self.loader is None:
            return None
        model = place_wall_mounted(self.loader, self.root, subdir, slug, x, y, z, yaw=yaw, scale=scale)
        return self._register_quality_model(model, slug)

    def _register_quality_model(self, model, identifier, essential_override=None):
        if model is None or model.isEmpty():
            return model
        bounds = model.getTightBounds(self.root)
        if bounds is None:
            return model
        lo, hi = bounds
        size = (max(0.04, hi.x - lo.x), max(0.04, hi.y - lo.y), max(0.04, hi.z - lo.z))
        center = ((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, (lo.z + hi.z) * 0.5)
        essential_tokens = (
            "loveseat", "armchair", "tiny_desk", "tinydesk", "murphybed",
            "metal_office_desk", "steel_frame_shelves_03",
            "gothicbed_01", "sofa_02", "modern_arm_chair_01",
        )
        key = str(identifier).lower()
        essential = any(token in key for token in essential_tokens) if essential_override is None else bool(essential_override)
        if any(token in key for token in ("tinyliving_lovelyarmchair", "tinyliving_loveseat", "tinyliving_tinydesk", "tinyliving_murphybed")):
            essential = True
        color = (0.42, 0.34, 0.27, 1.0) if any(t in key for t in ("bed", "sofa", "armchair", "loveseat")) else (0.34, 0.30, 0.25, 1.0)
        proxy = make_colored_box(self.root, f"medium_block_{len(self._quality_models)}_{key}", size, center, color)
        self._quality_models.append((model, proxy, essential))
        proxy.hide()
        return model

    def set_graphics_quality(self, quality: int):
        self.graphics_quality = max(0, min(2, int(quality)))
        for model, proxy, essential in self._quality_models:
            use_model = self.graphics_quality >= 1
            if use_model:
                model.show()
                proxy.hide()
            else:
                model.hide()
                proxy.show()
        if self.cozy is not None:
            if self.graphics_quality == 0:
                self.cozy.hide()
            else:
                self.cozy.show()

    def _auto_uv(self, tex_slug, size):
        sx, sy, sz = size
        long_side = max(sx, sy)
        if tex_slug == "red_brick":
            return (max(1, round(long_side / 2.6)), max(1, round(sz / 1.5)))
        if tex_slug == "painted_plaster_wall":
            return (max(1, round(long_side / 2.6)), max(1, round(sz / 2.6)))
        if tex_slug == "bathroom_tile":
            return (max(1, round(long_side / 1.8)), max(1, round(sz / 1.8)))
        if tex_slug == "roof_slates_02":
            return (max(1, round(long_side / 3.0)), max(1, round(max(sz, sy) / 3.0)))
        if tex_slug == "concrete_pavement":
            return (max(1, round(long_side / 2.4)), max(1, round(max(sz, min(sx, sy)) / 2.4)))
        return (1, 1)

    def _add_static_box(self, name, size, center, color, tex_slug="", uv_scale=None, roughness=0.80, tinted=None):
        sx, sy, sz = size
        body = BulletRigidBodyNode(name)
        body.setMass(0.0)
        body.addShape(BulletBoxShape(Vec3(sx * 0.5, sy * 0.5, sz * 0.5)))
        np = self.root.attachNewNode(body)
        np.setPos(*center)
        mesh = make_colored_box(np, f"{name}_mesh", size, (0.0, 0.0, 0.0), color)
        if tex_slug and self.loader is not None:
            if uv_scale is None:
                uv_scale = self._auto_uv(tex_slug, size)
            if tinted is None:
                tinted = tex_slug in ("painted_plaster_wall", "bathroom_tile")
            apply_pbr_texture(self.loader, mesh, tex_slug, uv_scale=uv_scale, roughness=roughness, tinted=tinted)
        self.physics_world.attachRigidBody(body)
        self.static_bodies.append(body)
        return np

    def _add_collider(self, name, center, size, hpr=(0.0, 0.0, 0.0)):
        body = BulletRigidBodyNode(f"col_{name}")
        body.setMass(0.0)
        body.addShape(BulletBoxShape(Vec3(size[0] * 0.5, size[1] * 0.5, size[2] * 0.5)))
        np = self.root.attachNewNode(body)
        np.setPos(*center)
        np.setHpr(*hpr)
        self.physics_world.attachRigidBody(body)
        self.collider_bodies.append(body)
        return np

    def _deco_textured(self, name, size, center, color, tex_slug, uv_scale=(2.0, 2.0), roughness=0.75, tinted=True, hpr=(0.0, 0.0, 0.0)):
        np = make_colored_box(self.root, name, size, center, color)
        np.setHpr(*hpr)
        if self.loader is not None:
            apply_pbr_texture(self.loader, np, tex_slug, uv_scale=uv_scale, roughness=roughness, tinted=tinted)
        return np

    def _add_wall_x(self, name, x0, x1, y, z0, h, t, color=C_WALL_EXT, openings=(), tex_slug=""):
        if not openings:
            self._add_static_box(name, (x1 - x0, t, h), ((x0 + x1) * 0.5, y, z0 + h * 0.5), color, tex_slug=tex_slug)
            return
        cur = x0
        for i, (cx, w, sill, oh) in enumerate(sorted(openings, key=lambda o: o[0])):
            ol, or_ = cx - w * 0.5, cx + w * 0.5
            if ol > cur + 0.02:
                self._add_static_box(f"{name}_s{i}", (ol - cur, t, h), ((cur + ol) * 0.5, y, z0 + h * 0.5), color, tex_slug=tex_slug)
            if sill > 0.04:
                self._add_static_box(f"{name}_b{i}", (w, t, sill), (cx, y, z0 + sill * 0.5), color, tex_slug=tex_slug)
            top_h = h - (sill + oh)
            if top_h > 0.04:
                self._add_static_box(f"{name}_t{i}", (w, t, top_h), (cx, y, z0 + sill + oh + top_h * 0.5), color, tex_slug=tex_slug)
            cur = or_
        if x1 > cur + 0.02:
            self._add_static_box(f"{name}_end", (x1 - cur, t, h), ((cur + x1) * 0.5, y, z0 + h * 0.5), color, tex_slug=tex_slug)

    def _add_wall_y(self, name, y0, y1, x, z0, h, t, color=C_WALL_EXT, openings=(), tex_slug=""):
        if not openings:
            self._add_static_box(name, (t, y1 - y0, h), (x, (y0 + y1) * 0.5, z0 + h * 0.5), color, tex_slug=tex_slug)
            return
        cur = y0
        for i, (cy, w, sill, oh) in enumerate(sorted(openings, key=lambda o: o[0])):
            ob, ot = cy - w * 0.5, cy + w * 0.5
            if ob > cur + 0.02:
                self._add_static_box(f"{name}_s{i}", (t, ob - cur, h), (x, (cur + ob) * 0.5, z0 + h * 0.5), color, tex_slug=tex_slug)
            if sill > 0.04:
                self._add_static_box(f"{name}_b{i}", (t, w, sill), (x, cy, z0 + sill * 0.5), color, tex_slug=tex_slug)
            top_h = h - (sill + oh)
            if top_h > 0.04:
                self._add_static_box(f"{name}_t{i}", (t, w, top_h), (x, cy, z0 + sill + oh + top_h * 0.5), color, tex_slug=tex_slug)
            cur = ot
        if y1 > cur + 0.02:
            self._add_static_box(f"{name}_end", (t, y1 - cur, h), (x, (cur + y1) * 0.5, z0 + h * 0.5), color, tex_slug=tex_slug)

    def _add_window(self, name, pos, w, h, along_x=True):
        """Glass pane + interior sill + painted frame + mullions (both sides visible)."""
        px, py, pz = pos
        if along_x:
            glass = make_colored_box(self.root, f"{name}_glass", (w, 0.035, h), pos, C_GLASS)
            glass.setTransparency(1)
            glass.setDepthWrite(False)
            make_colored_box(self.root, f"{name}_sill", (w + 0.18, 0.34, 0.07), (px, py, pz - h * 0.5 - 0.03), C_TRIM)
            for dz in (-h * 0.5 - 0.02, h * 0.5 + 0.02):
                make_colored_box(self.root, f"{name}_fr_h_{dz:.2f}", (w + 0.20, 0.30, 0.09), (px, py, pz + dz), C_TRIM)
            for dx in (-w * 0.5 - 0.02, w * 0.5 + 0.02):
                make_colored_box(self.root, f"{name}_fr_v_{dx:.2f}", (0.09, 0.30, h), (px + dx, py, pz), C_TRIM)
            make_colored_box(self.root, f"{name}_mull_v", (0.045, 0.10, h), (px, py, pz), C_TRIM)
            make_colored_box(self.root, f"{name}_mull_h", (w, 0.10, 0.045), (px, py, pz + h * 0.08), C_TRIM)
        else:
            glass = make_colored_box(self.root, f"{name}_glass", (0.035, w, h), pos, C_GLASS)
            glass.setTransparency(1)
            glass.setDepthWrite(False)
            make_colored_box(self.root, f"{name}_sill", (0.34, w + 0.18, 0.07), (px, py, pz - h * 0.5 - 0.03), C_TRIM)
            for dz in (-h * 0.5 - 0.02, h * 0.5 + 0.02):
                make_colored_box(self.root, f"{name}_fr_h_{dz:.2f}", (0.30, w + 0.20, 0.09), (px, py, pz + dz), C_TRIM)
            for dy in (-w * 0.5 - 0.02, w * 0.5 + 0.02):
                make_colored_box(self.root, f"{name}_fr_v_{dy:.2f}", (0.30, 0.09, h), (px, py + dy, pz), C_TRIM)
            make_colored_box(self.root, f"{name}_mull_v", (0.10, 0.045, h), (px, py, pz), C_TRIM)
            make_colored_box(self.root, f"{name}_mull_h", (0.10, w, 0.045), (px, py, pz + h * 0.08), C_TRIM)

    def _add_window_beam(self, name, pos, hpr, color=(0.045, 0.058, 0.095, 1.0)):
        spot = Spotlight(name)
        spot.setColor(color)
        spot.setAttenuation((1.0, 0.18, 0.06))
        spot.setExponent(22.0)
        lens = PerspectiveLens()
        lens.setFov(36.0)
        lens.setNearFar(0.2, 12.0)
        spot.setLens(lens)
        np = self.root.attachNewNode(spot)
        np.setPos(*pos)
        np.setPythonTag("outside_light", True)
        np.setPythonTag("room_id", {
            "beam_W_H2": "SB-H2", "beam_W_H2_S": "SB-H2",
            "beam_W_LR1": "SB-LR", "beam_W_LR2": "SB-LR",
            "beam_W_K1": "SB-K", "beam_W_BR1": "SB-BR",
        }.get(name, ""))
        np.setHpr(*hpr)
        self.lights.append(np)

    def _add_real_stair_flight(self, name, cx, y_start, z0, z1, width, run_len, dir_y=1.0, num_steps=8):
        dz = (z1 - z0) / num_steps
        dy = run_len / num_steps
        for i in range(num_steps):
            top = z0 + (i + 1) * dz
            sy = y_start + dir_y * (i + 0.5) * dy
            h = dz + 0.04
            np = self._deco_textured(f"{name}_s{i}", (width, dy + 0.02, h), (cx, sy, top - h * 0.5), C_STAIR, "painted_plaster_wall")
            # nosing strip for visual definition on each tread
            make_colored_box(self.root, f"{name}_nose_{i}", (width, 0.035, 0.028), (cx, sy - dir_y * (dy * 0.5 - 0.018), top + 0.004), (0.22, 0.15, 0.10, 1.0))

        # Smooth collision follows the treads so the capsule can climb reliably.
        # Extend the foot of each ascending flight slightly onto the landing.
        y0 = y_start - 0.32 if dir_y > 0 else y_start - run_len
        y1 = y_start + run_len if dir_y > 0 else y_start
        lo, hi = (z0, z1) if dir_y > 0 else (z1, z0)
        angle = math.atan2(hi - lo, y1 - y0)
        thickness = 0.12
        center = (cx, (y0 + y1) * 0.5 + math.sin(angle) * thickness * 0.5,
                  (lo + hi) * 0.5 - math.cos(angle) * thickness * 0.5)
        self._add_collider(name + "_ramp", center,
                           (width, math.hypot(y1 - y0, hi - lo), thickness),
                           (0.0, math.degrees(angle), 0.0))

    def _add_room_light(self, sb: Switchboard, name, pos, color, attenuation=(1.0, 0.10, 0.030)):
        pl = PointLight(name)
        pl.setColor(color)
        pl.setAttenuation(attenuation)
        np = self.root.attachNewNode(pl)
        np.setPos(*pos)
        np.setPythonTag("room_id", sb.switch_id)
        self.lights.append(np)
        sb.add_light(pl, color)

    def _make_switchboard(self, sb_id, room_name, pos, hpr=(0.0, 0.0, 0.0), starts_on=True) -> Switchboard:
        sb = Switchboard(self.root, self.physics_world, self.interaction_sys, self.audio_mgr, self.power_sys, sb_id, room_name, pos, hpr, starts_on)
        self.power_sys.register(sb)
        return sb

    # ------------------------------------------------------------------ BUILD
    def build(self):
        # ================= ARCHITECTURE =================
        # 3 exterior entrance steps (0.00 -> +0.54)
        for i in range(3):
            step_h = (i + 1) * 0.18
            step_y = -0.80 + i * 0.32
            self._add_static_box(f"ext_step_{i+1}", (2.20, 0.34, step_h), (6.90, step_y, step_h * 0.5), C_PORCH, tex_slug="concrete_pavement", uv_scale=(1.2, 0.6))
            make_colored_box(self.root, f"ext_step_nose_{i+1}", (2.24, 0.04, 0.03), (6.90, step_y - 0.17, step_h - 0.015), (0.55, 0.52, 0.46, 1.0))

        # Floor slabs
        self._add_static_box("slab_porch", (10.6, 1.4, Z_GROUND), (5.3, 0.7, Z_GROUND * 0.5), C_PORCH, tex_slug="concrete_pavement", uv_scale=(4.0, 1.0))
        self._add_static_box("slab_g_main", (10.6, 11.2, Z_GROUND), (5.3, 7.0, Z_GROUND * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(4.5, 4.5), roughness=0.60)
        # NOTE: old slab ended at hy 12.6; main interior spans hy 1.4..12.6 so extend from 1.4.
        # (slab_g_main above starts at hy=1.4, ends 12.6, correct.)
        self._add_static_box("slab_garage", (4.60, 6.40, 0.14), (12.90, 3.20, -0.07), C_GARAGE_SLAB, tex_slug="concrete_pavement", uv_scale=(2.5, 3.5))
        self._add_static_box("slab_g_stairbase", (4.60, 6.20, Z_GROUND), (12.90, 9.50, Z_GROUND * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(2.5, 3.0))
        for i in range(3):
            sh = (i + 1) * 0.18
            sx = 11.42 - i * 0.30
            self._add_static_box(f"gar_step_{i+1}", (0.32, 1.15, sh), (sx, 5.20, sh * 0.5), C_PORCH, tex_slug="concrete_pavement", uv_scale=(0.7, 0.5))

        # First floor slabs
        self._add_static_box("slab_f1_bath", (3.20, 12.60, SLAB_T), (1.60, 6.30, Z_F1 - SLAB_T * 0.5), C_FLOOR_TILE, tex_slug="bathroom_tile", uv_scale=(1.8, 7.0), roughness=0.5)
        self._add_static_box("slab_f1_hall", (12.00, 6.40, SLAB_T), (9.20, 3.20, Z_F1 - SLAB_T * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(4.5, 2.8), roughness=0.6)
        self._add_static_box("slab_f1_bed", (7.40, 6.20, SLAB_T), (6.90, 9.50, Z_F1 - SLAB_T * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(3.5, 2.8), roughness=0.6)
        self._add_static_box("slab_f1_stair_bridge", (4.60, 1.45, SLAB_T), (12.90, 7.10, Z_F1 - SLAB_T * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(2.4, 0.8), roughness=0.6)
        # Second floor slabs
        self._add_static_box("slab_f2_hall", (15.20, 6.40, SLAB_T), (7.60, 3.20, Z_F2 - SLAB_T * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(5.5, 2.8), roughness=0.65)
        self._add_static_box("slab_f2_attic", (10.60, 6.20, SLAB_T), (5.30, 9.50, Z_F2 - SLAB_T * 0.5), (0.34, 0.27, 0.20, 1.0), tex_slug="laminate_floor_02", uv_scale=(4.0, 2.6), roughness=0.85)
        self._add_static_box("slab_f2_stair_bridge", (4.60, 1.45, SLAB_T), (12.90, 7.10, Z_F2 - SLAB_T * 0.5), C_FLOOR_WOOD, tex_slug="laminate_floor_02", uv_scale=(2.4, 0.8), roughness=0.65)

        # Ceiling, roof & gables
        self._add_static_box("ceiling_f2", (15.6, 13.0, 0.16), (7.6, 6.3, Z_ROOF + 0.08), C_CEILING, tex_slug="painted_plaster_wall")
        roof_l = make_colored_box(self.root, "roof_front", (16.4, 7.8, 0.22), (7.6, 2.95, Z_ROOF + 1.30), C_ROOF)
        roof_l.setP(21.0)
        roof_r = make_colored_box(self.root, "roof_back", (16.4, 7.8, 0.22), (7.6, 9.65, Z_ROOF + 1.30), C_ROOF)
        roof_r.setP(-21.0)
        if self.loader is not None:
            apply_pbr_texture(self.loader, roof_l, "roof_slates_02", uv_scale=(6.0, 3.0), roughness=0.86)
            apply_pbr_texture(self.loader, roof_r, "roof_slates_02", uv_scale=(6.0, 3.0), roughness=0.86)
        # gable end walls + roof ridge cap
        gable_mb = MeshBuilder()
        for gy, sy in ((-0.02, -1.0), (12.62, 1.0)):
            gable_mb.face([(0.0, gy, Z_ROOF + 0.16), (15.2, gy, Z_ROOF + 0.16), (7.6, gy, Z_ROOF + 2.72)], C_WALL_EXT, double=True)
        gable_mb.box((7.6, 6.3, Z_ROOF + 2.75), (16.5, 0.28, 0.16), (0.12, 0.12, 0.135, 1.0))
        gable_mb.build("roof_gables_ridge", self.root, two_sided=True)

        # Exterior walls
        self._add_wall_x("ext_f_g_gar", 10.6, 15.2, 0.0, Z_GRADE, 3.54, WALL_EXT, openings=[(12.9, 3.0, 0.0, 2.35)], tex_slug="red_brick")
        self._add_wall_x("ext_f_f1", 0.0, 15.2, 0.0, Z_F1, 3.0, WALL_EXT, openings=[(12.4, 1.5, 0.86, 1.40)], tex_slug="red_brick")
        self._add_window("W_H2", (12.4, 0.0, Z_F1 + 1.56), 1.5, 1.40, along_x=True)
        self._add_window_beam("beam_W_H2", (12.4, 0.08, Z_F1 + 1.85), (0.0, -24.0, 0.0))
        self._add_wall_x("ext_f_f2", 0.0, 15.2, 0.0, Z_F2, 3.0, WALL_EXT, tex_slug="red_brick")

        self._add_wall_x("ext_porch_wall", 0.0, 10.6, 1.40, Z_GROUND, 3.0, WALL_EXT,
                         openings=[(4.60, 1.40, 0.86, 1.35), (6.90, 1.00, 0.0, 2.15), (9.20, 1.40, 0.86, 1.35)], tex_slug="red_brick")
        self._add_window("W_LR1", (4.60, 1.40, Z_GROUND + 1.53), 1.40, 1.35, along_x=True)
        self._add_window("W_LR2", (9.20, 1.40, Z_GROUND + 1.53), 1.40, 1.35, along_x=True)
        self._add_window_beam("beam_W_LR1", (4.60, 1.50, Z_GROUND + 1.85), (0.0, -26.0, 0.0))
        self._add_window_beam("beam_W_LR2", (9.20, 1.50, Z_GROUND + 1.85), (0.0, -26.0, 0.0))
        for cname, cx in (("porch_col_l", 0.35), ("porch_col_m", 5.55), ("porch_col_r", 8.25)):
            make_colored_box(self.root, cname, (0.20, 0.20, 2.94), (cx, 0.25, Z_GROUND + 1.47), C_TRIM)
            make_colored_box(self.root, cname + "_base", (0.28, 0.28, 0.22), (cx, 0.25, Z_GROUND + 0.11), (0.62, 0.60, 0.56, 1.0))
        # door surround trim
        for dx in (-0.56, 0.56):
            make_colored_box(self.root, f"maindoor_trim_{dx}", (0.10, 0.30, 2.24), (6.9 + dx, 1.40, Z_GROUND + 1.12), C_TRIM)
        make_colored_box(self.root, "maindoor_trim_top", (1.24, 0.30, 0.10), (6.9, 1.40, Z_GROUND + 2.22), C_TRIM)

        self._add_wall_x("ext_b_g", 0.0, 15.2, 12.6, Z_GROUND, 3.0, WALL_EXT, openings=[(1.60, 1.20, 1.06, 1.10)], tex_slug="red_brick")
        self._add_window("W_K1", (1.60, 12.6, Z_GROUND + 1.61), 1.20, 1.10, along_x=True)
        self._add_window_beam("beam_W_K1", (1.60, 12.48, Z_GROUND + 1.90), (180.0, -28.0, 0.0))
        self._add_wall_x("ext_b_f1", 0.0, 15.2, 12.6, Z_F1, 3.0, WALL_EXT, openings=[(6.90, 1.50, 0.90, 1.35)], tex_slug="red_brick")
        self._add_window("W_BR1", (6.90, 12.6, Z_F1 + 1.57), 1.50, 1.35, along_x=True)
        self._add_window_beam("beam_W_BR1", (6.90, 12.48, Z_F1 + 1.90), (180.0, -28.0, 0.0))
        self._add_wall_x("ext_b_f2", 0.0, 15.2, 12.6, Z_F2, 3.0, WALL_EXT, tex_slug="red_brick")

        self._add_wall_y("ext_l_g", 1.4, 12.6, 0.0, Z_GROUND, 3.0, WALL_EXT, tex_slug="red_brick")
        self._add_wall_y("ext_l_f1", 0.0, 12.6, 0.0, Z_F1, 3.0, WALL_EXT, openings=[(5.50, 0.90, 1.20, 0.80)], tex_slug="red_brick")
        self._add_window("W_BA1", (0.0, 5.50, Z_F1 + 1.60), 0.90, 0.80, along_x=False)
        self._add_wall_y("ext_l_f2", 0.0, 12.6, 0.0, Z_F2, 3.0, WALL_EXT, tex_slug="red_brick")
        self._add_wall_y("ext_r_g", 0.0, 12.6, 15.2, Z_GRADE, 3.54, WALL_EXT, tex_slug="red_brick")
        self._add_wall_y("ext_r_f1", 0.0, 12.6, 15.2, Z_F1, 3.0, WALL_EXT, openings=[(3.20, 1.40, 0.86, 1.35)], tex_slug="red_brick")
        self._add_window("W_H2_S", (15.2, 3.20, Z_F1 + 1.53), 1.40, 1.35, along_x=False)
        self._add_window_beam("beam_W_H2_S", (15.05, 3.20, Z_F1 + 1.85), (90.0, -24.0, 0.0))
        self._add_wall_y("ext_r_f2", 0.0, 12.6, 15.2, Z_F2, 3.0, WALL_EXT, tex_slug="red_brick")

        # Interior partitions (plaster, tinted per room)
        self._add_wall_y("int_g_kitch", 1.4, 12.6, 3.20, Z_GROUND, 2.80, WALL_INT, C_WALL_INT, openings=[(4.50, 1.25, 0.0, 2.15)], tex_slug="painted_plaster_wall")
        self._add_wall_y("int_g_gar", 0.0, 6.4, 10.60, Z_GRADE, 3.34, WALL_INT, C_WALL_INT, openings=[(5.20, 0.95, 0.54, 2.10)], tex_slug="painted_plaster_wall")
        self._add_wall_x("int_g_gar_back", 10.6, 15.2, 6.40, Z_GRADE, 3.34, WALL_INT, C_WALL_INT, tex_slug="painted_plaster_wall")
        self._add_wall_y("int_g_stair_w", 6.4, 12.6, 10.60, Z_GROUND, 2.80, WALL_INT, C_WALL_INT, openings=[(7.10, 1.00, 0.0, 2.12)], tex_slug="painted_plaster_wall")
        self._add_wall_y("int_f1_bath", 0.0, 12.6, 3.20, Z_F1, 2.80, WALL_INT, C_WALL_BATH, openings=[(3.10, 0.95, 0.0, 2.12)], tex_slug="painted_plaster_wall")
        self._add_wall_x("int_f1_bed_f", 3.2, 10.6, 6.40, Z_F1, 2.80, WALL_INT, C_WALL_INT, openings=[(6.90, 0.95, 0.0, 2.12)], tex_slug="painted_plaster_wall")
        self._add_wall_y("int_f1_bed_r", 6.4, 12.6, 10.60, Z_F1, 2.80, WALL_INT, C_WALL_INT, tex_slug="painted_plaster_wall")
        self._add_wall_x("int_f2_att_f", 0.0, 10.6, 6.40, Z_F2, 3.00, WALL_INT, C_WALL_ATTIC, openings=[(2.40, 0.95, 0.0, 2.12)], tex_slug="painted_plaster_wall")
        self._add_wall_y("int_f2_att_r", 6.4, 12.6, 10.60, Z_F2, 3.00, WALL_INT, C_WALL_ATTIC, tex_slug="painted_plaster_wall")
        # bathroom tile wainscot panels (visual only)
        self._deco_textured("tile_bath_back", (2.46, 0.04, 1.58), (1.62, 12.50, Z_F1 + 1.33), (0.80, 0.86, 0.88, 1.0), "bathroom_tile", uv_scale=(2.2, 1.2))
        self._deco_textured("tile_bath_vanity", (0.04, 1.56, 1.30), (3.11, 4.95, Z_F1 + 1.50), (0.80, 0.86, 0.88, 1.0), "bathroom_tile", uv_scale=(1.4, 1.1))
        self._deco_textured("tile_bath_toilet", (0.04, 0.96, 1.10), (3.11, 7.15, Z_F1 + 1.35), (0.80, 0.86, 0.88, 1.0), "bathroom_tile", uv_scale=(0.9, 1.0))

        # Plaster ceiling panels under the upper-floor slabs (so ceilings don't show wood flooring)
        self._deco_textured("ceil_ground_main", (10.6, 11.2, 0.03), (5.3, 7.0, Z_F1 - SLAB_T - 0.016), (0.74, 0.72, 0.68, 1.0), "painted_plaster_wall", uv_scale=(4.0, 4.2))
        self._deco_textured("ceil_ground_garage", (4.6, 6.4, 0.03), (12.9, 3.2, 3.34 - 0.016), (0.70, 0.70, 0.68, 1.0), "painted_plaster_wall", uv_scale=(1.8, 2.4))
        self._deco_textured("ceil_f1_front", (15.2, 6.4, 0.03), (7.6, 3.2, Z_F2 - SLAB_T - 0.016), (0.74, 0.72, 0.68, 1.0), "painted_plaster_wall", uv_scale=(5.6, 2.4))
        self._deco_textured("ceil_f1_bedbath", (10.6, 6.2, 0.03), (5.3, 9.5, Z_F2 - SLAB_T - 0.016), (0.74, 0.72, 0.68, 1.0), "painted_plaster_wall", uv_scale=(4.0, 2.3))

        # Interior plaster linings on the inside faces of exterior walls (brick stays outside)
        self._line_interior_walls()

        # Door/cased-opening trim strips on key doorways (visual)
        for nm, xc, yc, zc, hor in (("kitchen", 3.20, 4.50, Z_GROUND, False), ("bedroom", 6.90, 6.40, Z_F1, True), ("bath", 3.20, 3.10, Z_F1, False), ("attic", 2.40, 6.40, Z_F2, True)):
            if hor:
                for dx in (-0.53, 0.53):
                    make_colored_box(self.root, f"dt_{nm}_{dx}", (0.09, 0.24, 2.22), (xc + dx, yc, zc + 1.11), C_TRIM)
            else:
                for dy in (-0.53, 0.53):
                    make_colored_box(self.root, f"dt_{nm}_{dy}", (0.24, 0.09, 2.22), (xc, yc + dy, zc + 1.11), C_TRIM)

        # ================= STAIRCASES =================
        self._add_real_stair_flight("stairs_1A", 14.00, 7.80, Z_GROUND, Z_MID_1, 1.95, 2.40, dir_y=1.0, num_steps=8)
        self._add_static_box("mid_landing_1", (4.50, 2.45, SLAB_T), (12.90, 11.35, Z_MID_1 - SLAB_T * 0.5), C_LANDING, tex_slug="laminate_floor_02", uv_scale=(2.2, 1.2))
        self._add_real_stair_flight("stairs_1B", 11.80, 10.20, Z_MID_1, Z_F1, 1.95, 2.40, dir_y=-1.0, num_steps=8)
        self._add_real_stair_flight("stairs_2A", 14.00, 7.80, Z_F1, Z_MID_2, 1.95, 2.40, dir_y=1.0, num_steps=8)
        self._add_static_box("mid_landing_2", (4.50, 2.45, SLAB_T), (12.90, 11.35, Z_MID_2 - SLAB_T * 0.5), C_LANDING, tex_slug="laminate_floor_02", uv_scale=(2.2, 1.2))
        self._add_real_stair_flight("stairs_2B", 11.80, 10.20, Z_MID_2, Z_F2, 1.95, 2.40, dir_y=-1.0, num_steps=8)
        self._build_stair_railings_and_barriers()

        # ================= ATTIC CUPBOARDS =================
        self._add_static_box("cupA_side_l", (0.10, 0.85, 2.15), (8.25, 6.825, Z_F2 + 1.075), C_WALL_ATTIC, tex_slug="painted_plaster_wall")
        self._add_static_box("cupA_side_r", (0.10, 0.85, 2.15), (9.75, 6.825, Z_F2 + 1.075), C_WALL_ATTIC, tex_slug="painted_plaster_wall")
        self._add_static_box("cupA_top", (1.60, 0.85, 0.10), (9.00, 6.825, Z_F2 + 2.15 + 0.05), C_WALL_ATTIC, tex_slug="painted_plaster_wall")
        self._add_static_box("cupB_side_s", (0.85, 0.10, 2.15), (10.175, 7.25, Z_F2 + 1.075), C_WALL_ATTIC, tex_slug="painted_plaster_wall")
        self._add_static_box("cupB_side_n", (0.85, 0.10, 2.15), (10.175, 8.75, Z_F2 + 1.075), C_WALL_ATTIC, tex_slug="painted_plaster_wall")
        self._add_static_box("cupB_top", (0.85, 1.60, 0.10), (10.175, 8.00, Z_F2 + 2.15 + 0.05), C_WALL_ATTIC, tex_slug="painted_plaster_wall")

        # ================= DOORS =================
        self.garage_door = OverheadGarageDoor(
            self.root, self.physics_world, self.interaction_sys, self.audio_mgr,
            name="Garage Shutter", center_pos=(12.90, 0.0, Z_GRADE), width=3.00, height=2.35, thickness=0.07, panel_count=4,
        )
        self.doors.append(self.garage_door)

        door_specs = [
            ("Main Front Door", (6.40, 1.40, Z_GROUND), 1.00, 2.12, 0.0, 92.0, True, C_DOOR_MAIN),
            ("Kitchen Door", (3.20, 3.88, Z_GROUND), 1.20, 2.12, 90.0, -90.0, False, C_DOOR_INT),
            ("Garage Entry Door", (10.60, 4.72, Z_GROUND), 0.92, 2.08, 90.0, -90.0, False, C_DOOR_INT),
            ("Stairs Door", (10.60, 6.62, Z_GROUND), 0.96, 2.10, 90.0, 92.0, False, C_DOOR_INT),
            ("Bedroom Door", (6.42, 6.40, Z_F1), 0.95, 2.10, 0.0, 92.0, False, C_DOOR_INT),
            ("Bathroom Door", (3.20, 2.62, Z_F1), 0.95, 2.10, 90.0, 92.0, False, C_DOOR_INT),
            ("Attic Door", (1.92, 6.40, Z_F2), 0.95, 2.10, 0.0, 92.0, False, C_DOOR_INT),
        ]
        use_pack_door = self.graphics_quality == 0
        door_pack = (load_model_or_none(self.loader, "assets/models/furniture/tiny_living_pack.glb")
                     if self.loader is not None and use_pack_door else None)
        packed_front_door = door_pack.find("**/TinyLiving_JustALittlePeek_18") if door_pack is not None else None
        if packed_front_door is not None and packed_front_door.isEmpty():
            packed_front_door = None
        for name, hpos, w, h, cyaw, oang, locked, col in door_specs:
            visual = packed_front_door if name == "Main Front Door" else None
            thickness = 0.10 if visual is not None else 0.06
            d = HingedDoor(self.root, self.physics_world, self.interaction_sys, self.audio_mgr,
                           name, hpos, w, h, thickness, cyaw, oang, locked, col,
                           visual_model=visual)
            self.doors.append(d)
            if name == "Main Front Door":
                self.main_door = d
                d.lockable = True
                d.is_locked = True
                d._bolt_anim = 1.0
                d._bolt_target = 1.0
            elif name == "Stairs Door":
                self.stairs_door = d
            elif name == "Attic Door":
                self.attic_door = d
            elif name == "Garage Entry Door":
                self.garage_entry_door = d
        if door_pack is not None:
            door_pack.removeNode()
        # single slatted doors: A opens outward (+hy) hinged at outer-left; B opens outward (-hx) hinged at outer-north
        self.cupboard_a_door = SlattedCupboardDoor(
            self.root, self.physics_world, self.interaction_sys, self.audio_mgr,
            name="Cupboard A (Evidence)", hinge_pos=(8.27, 7.25, Z_F2), width=1.46, height=2.08, thickness=0.05,
            closed_yaw=0.0, open_angle=72.0, color=C_DOOR_CUP, plank_count=17, gap_ratio=0.24,
        )
        self.cupboard_b_door = SlattedCupboardDoor(
            self.root, self.physics_world, self.interaction_sys, self.audio_mgr,
            name="Cupboard B (Hiding)", hinge_pos=(9.75, 8.73, Z_F2), width=1.46, height=2.08, thickness=0.05,
            closed_yaw=-90.0, open_angle=-92.0, color=C_DOOR_CUP, plank_count=17, gap_ratio=0.32,
        )
        self.doors.extend([self.cupboard_a_door, self.cupboard_b_door])

        # ================= SWITCHBOARDS + ROOM LIGHTS =================
        self.switchboards = {}
        sb_f = self._make_switchboard("SB-F", "Foyer/Porch", (7.65, 1.56, Z_GROUND + 1.24))
        self._add_room_light(sb_f, "light_porch", (6.90, 0.70, Z_GROUND + 2.55), (0.95, 0.78, 0.52, 1.0), attenuation=(1.0, 0.16, 0.05))
        self._add_room_light(sb_f, "light_foyer", (6.90, 3.00, Z_GROUND + 2.50), (0.95, 0.88, 0.74, 1.0))
        self._add_room_light(sb_f, "light_garage", (12.90, 3.20, 2.55), (0.82, 0.86, 0.95, 1.0), attenuation=(1.0, 0.08, 0.025))
        sb_lr = self._make_switchboard("SB-LR", "Living Room", (5.95, 1.56, Z_GROUND + 1.24))
        self._add_room_light(sb_lr, "light_living", (6.90, 7.80, Z_GROUND + 2.55), (1.00, 0.86, 0.66, 1.0))
        sb_k = self._make_switchboard("SB-K", "Kitchen", (3.04, 5.30, Z_GROUND + 1.24), hpr=(-90.0, 0.0, 0.0))
        self._add_room_light(sb_k, "light_kitchen", (1.75, 7.60, Z_GROUND + 2.55), (1.00, 0.93, 0.80, 1.0))
        self._add_room_light(sb_k, "light_kitchen_dining", (1.85, 3.10, Z_GROUND + 2.15), (0.92, 0.80, 0.60, 1.0), attenuation=(1.0, 0.18, 0.08))
        sb_h2 = self._make_switchboard("SB-H2", "1F Hall", (10.40, 6.24, Z_F1 + 1.24), hpr=(180.0, 0.0, 0.0))
        self._add_room_light(sb_h2, "light_f1_hall", (8.20, 3.20, Z_F1 + 2.50), (0.98, 0.90, 0.78, 1.0))
        sb_ba = self._make_switchboard("SB-BA", "Bathroom", (3.04, 3.90, Z_F1 + 1.24), hpr=(-90.0, 0.0, 0.0))
        self._add_room_light(sb_ba, "light_bath", (1.60, 5.20, Z_F1 + 2.50), (0.90, 0.96, 1.00, 1.0))
        self._add_room_light(sb_ba, "light_bath_back", (1.60, 10.6, Z_F1 + 2.50), (0.80, 0.88, 0.94, 1.0), attenuation=(1.0, 0.12, 0.05))
        sb_br = self._make_switchboard("SB-BR", "Bedroom", (7.65, 6.56, Z_F1 + 1.24), hpr=(180.0, 0.0, 0.0))
        self._add_room_light(sb_br, "light_bedroom", (6.90, 9.20, Z_F1 + 2.50), (1.00, 0.86, 0.66, 1.0))
        sb_h3 = self._make_switchboard("SB-H3", "2F Hall", (10.40, 6.24, Z_F2 + 1.24), hpr=(180.0, 0.0, 0.0))
        self._add_room_light(sb_h3, "light_f2_hall", (7.60, 3.20, Z_F2 + 2.50), (0.92, 0.86, 0.76, 1.0))
        sb_at = self._make_switchboard("SB-AT", "Attic", (3.15, 6.56, Z_F2 + 1.24), hpr=(180.0, 0.0, 0.0))
        self._add_room_light(sb_at, "light_attic", (5.50, 8.80, Z_F2 + 2.42), (0.95, 0.78, 0.52, 1.0), attenuation=(1.0, 0.12, 0.035))
        self.switchboards = {"SB-F": sb_f, "SB-LR": sb_lr, "SB-K": sb_k, "SB-H2": sb_h2, "SB-BA": sb_ba, "SB-BR": sb_br, "SB-H3": sb_h3, "SB-AT": sb_at}
        self._build_door_spills()

        # ================= FURNISHINGS =================
        glows = []
        cols = []
        mb = MeshBuilder()
        furnish_foyer(mb, glows)
        self._register_quality_model(mb.build("furnish_foyer", self.root), "furnish_foyer", True)
        make_colored_box(self.root, "foyer_mirror_frame", (0.045, 1.02, 1.18),
                         (10.49, 3.62, Z_GROUND + 1.68), WOOD_D)
        mb = MeshBuilder()
        furnish_living(mb, glows, cols)
        self._register_quality_model(mb.build("furnish_living", self.root), "furnish_living", True)
        mb = MeshBuilder()
        furnish_kitchen(mb, glows, cols)
        self._register_quality_model(mb.build("furnish_kitchen", self.root), "furnish_kitchen", True)
        mb = MeshBuilder()
        furnish_garage(mb, glows, cols)
        self._register_quality_model(mb.build("furnish_garage", self.root), "furnish_garage", True)
        mb = MeshBuilder()
        furnish_hall1(mb, glows, cols, Z_F1)
        self._register_quality_model(mb.build("furnish_hall1", self.root), "furnish_hall1", True)
        mb = MeshBuilder()
        furnish_bathroom(mb, glows, cols, Z_F1)
        self._register_quality_model(mb.build("furnish_bathroom", self.root), "furnish_bathroom", True)
        make_colored_box(self.root, "bathroom_mirror_frame", (0.045, 1.02, 1.12), (3.13, 4.95, Z_F1 + 1.68), WOOD_D)
        mb = MeshBuilder()
        furnish_bedroom(mb, glows, cols, Z_F1)
        self._build_workstation(mb, cols)
        self._register_quality_model(mb.build("furnish_bedroom", self.root), "furnish_bedroom", True)
        mb = MeshBuilder()
        furnish_hall2(mb, glows, cols, Z_F2)
        self._register_quality_model(mb.build("furnish_hall2", self.root), "furnish_hall2", True)
        mb = MeshBuilder()
        furnish_attic(mb, glows, cols, Z_F2)
        build_cupboard_a_evidence(mb, Z_F2)
        self._register_quality_model(mb.build("furnish_attic", self.root), "furnish_attic", True)
        mb = MeshBuilder()
        exterior_details(mb, glows)
        mb.build("house_exterior_details", self.root)

        # selected calibrated Poly Haven GLB furniture
        self._place_glb_furniture()

        # emissive fixtures controlled by switchboards
        for name, sb_id, center, size, on_col, off_col, h, p, r in glows:
            node = make_colored_box(self.root, f"glow_{name}", size, center, on_col)
            node.setLightOff()
            if h or p or r:
                node.setHpr(h, p, r)
            sb = self.switchboards.get(sb_id)
            if sb is not None:
                sb.add_glow(node, on_col, off_col)
                if name.startswith(("lamp_", "bedside_lamp")):
                    # Shade emission alone does not light nearby surfaces.
                    x, y, z = center
                    self._add_room_light(sb, f"spill_{name}", (x, y, z - 0.10),
                                         (2.8, 2.05, 1.30, 1.0),
                                         attenuation=(1.0, 0.45, 0.55))
            self._glow_nodes.append(node)

        # colliders from furnishings
        for name, center, size in cols:
            self._add_collider(name, center, size)

        # ================= STORY INTERACTABLES =================
        self._build_fridge_and_groceries()
        self._build_story_interactables()

        # Hallway motion sensor on the hall/bedroom wall (red LED, self-lit)
        make_colored_box(self.root, "motion_sensor", (0.13, 0.07, 0.19), (9.75, 6.30, Z_F1 + 2.28), C_TRIM)
        self.sensor_led = make_colored_box(self.root, "motion_sensor_led", (0.035, 0.035, 0.035), (9.75, 6.245, Z_F1 + 2.25), (0.98, 0.08, 0.08, 1.0))
        self.sensor_led.setLightOff()

        # Blender-authored rugs + living/kitchen curtains kept; stale objects from old layout hidden
        self._load_cozy_details()
        self.set_graphics_quality(self.graphics_quality)

    # ------------------------------------------------------------------ stair railings
    def _build_stair_railings_and_barriers(self):
        mb = MeshBuilder()
        rail_col = C_RAILING

        def rail_run(hx, hy0, z0, hy1, z1, top_offset=0.95):
            # posts + handrail + two intermediate rails along a sloped run
            dz = z1 - z0
            dy = hy1 - hy0
            length = math.hypot(dy, dz)
            pitch = -math.degrees(math.atan2(dz, dy))   # panda pitch: positive lifts +Y
            n_posts = 5
            for i in range(n_posts + 1):
                f = i / n_posts
                py, pz = hy0 + dy * f, z0 + dz * f
                mb.box((hx, py, pz + top_offset * 0.5), (0.055, 0.055, top_offset), rail_col)
                if i == 0 or i == n_posts:
                    mb.box((hx, py, pz + top_offset + 0.03), (0.08, 0.08, 0.06), rail_col)
            for hoff, thick in ((top_offset, 0.06), (top_offset * 0.66, 0.035), (top_offset * 0.33, 0.035)):
                mb.box((hx, (hy0 + hy1) * 0.5, (z0 + z1) * 0.5 + hoff), (0.05, length, thick), rail_col, p=pitch)
            # balusters
            for i in range(12):
                f = (i + 0.5) / 12.0
                py, pz = hy0 + dy * f, z0 + dz * f
                mb.box((hx, py, pz + top_offset * 0.5), (0.022, 0.022, top_offset), shade(rail_col, 1.15))

        # 1A rises toward +hy along hx=14.0 (open edge on -hx side at 13.04)
        rail_run(13.06, 7.84, Z_GROUND, 10.16, Z_MID_1)
        # 1B descends toward +hy (z higher at hy 7.8); open edge on +hx side at 12.76
        rail_run(12.76, 7.84, Z_F1, 10.16, Z_MID_1)
        # landing guard only fills the narrow gap between the two flight openings (flight 1B/2B
        # must remain open so the player can walk off the landing onto the return flight)
        for rz in (Z_MID_1, Z_MID_2):
            mb.box((12.91, 10.17, rz + 0.48), (0.055, 0.055, 0.96), rail_col)
            mb.box((12.88, 10.17, rz + 0.97), (0.30, 0.07, 0.06), rail_col)
            mb.box((12.88, 10.17, rz + 0.62), (0.30, 0.035, 0.035), rail_col)
            mb.box((12.88, 10.17, rz + 0.50), (0.022, 0.022, 0.90), shade(rail_col, 1.12))

        # Flight 2A / 2B (identical geometry 3 m higher)
        rail_run(13.06, 7.84, Z_F1, 10.16, Z_MID_2)
        rail_run(12.76, 7.84, Z_F2, 10.16, Z_MID_2)
        # newel posts at the foot of flight 1A and 2A approach corners
        for zz in (Z_GROUND, Z_F1):
            mb.box((13.06, 7.66, zz + 0.52), (0.11, 0.11, 1.04), rail_col)
            mb.box((13.06, 7.66, zz + 1.07), (0.15, 0.15, 0.07), rail_col)
        mb.build("stair_railings", self.root)

        # sloped side barriers + landing gap guard colliders (prevent stepping over rails into the stairwell)
        barrier_t = 0.07
        for (z_lo, z_hi, hx) in ((Z_GROUND, Z_MID_1, 13.02), (Z_F1, Z_MID_2, 13.02), (Z_F1, Z_MID_1, 12.80), (Z_F2, Z_MID_2, 12.80)):
            # z_lo is the height at hy=7.82 and z_hi the height at hy=10.18 for every flight
            slope_deg = math.degrees(math.atan2(z_hi - z_lo, 10.18 - 7.82))
            length = math.hypot(10.18 - 7.82, z_hi - z_lo)
            self._add_collider(f"stair_side_{hx}_{z_lo}", (hx, 9.0, (z_lo + z_hi) * 0.5 + 0.55), (barrier_t, length, 1.05), hpr=(0.0, slope_deg, 0.0))
        for zz in (Z_MID_1, Z_MID_2):
            self._add_collider(f"landing_guard_{zz}", (12.90, 10.17, zz + 0.52), (0.26, barrier_t, 1.04))

    # ------------------------------------------------------------------ interior wall linings
    def _panel_y(self, name, y, x0, x1, z0, z1, color):
        w, h = x1 - x0, z1 - z0
        if w <= 0.01 or h <= 0.01:
            return
        self._deco_textured(name, (w, 0.026, h), ((x0 + x1) * 0.5, y, (z0 + z1) * 0.5), color, "painted_plaster_wall",
                            uv_scale=(max(1, round(w / 2.6)), max(1, round(h / 2.6))))

    def _panel_x(self, name, x, y0, y1, z0, z1, color):
        w, h = y1 - y0, z1 - z0
        if w <= 0.01 or h <= 0.01:
            return
        self._deco_textured(name, (0.026, w, h), (x, (y0 + y1) * 0.5, (z0 + z1) * 0.5), color, "painted_plaster_wall",
                            uv_scale=(max(1, round(w / 2.6)), max(1, round(h / 2.6))))

    def _line_interior_walls(self):
        INT, BATH, ATT = C_WALL_INT, C_WALL_BATH, C_WALL_ATTIC
        # ---- Ground: Kitchen (hx 0..3.2, hy 1.4..12.6) ----
        gtop = Z_GROUND + 2.80
        self._panel_x("lin_k_left", 0.133, 1.4, 12.6, Z_GROUND, gtop, INT)
        self._panel_y("lin_k_back_l", 12.467, 0.0, 1.0, Z_GROUND, gtop, INT)
        self._panel_y("lin_k_back_r", 12.467, 2.2, 3.2, Z_GROUND, gtop, INT)
        self._panel_y("lin_k_back_b", 12.467, 1.0, 2.2, Z_GROUND, Z_GROUND + 1.06, INT)
        self._panel_y("lin_k_back_t", 12.467, 1.0, 2.2, Z_GROUND + 2.16, gtop, INT)
        # ---- Ground: Living (hx 3.2..10.6, hy 1.4..12.6) ----
        self._panel_y("lin_l_back", 12.467, 3.2, 10.6, Z_GROUND, gtop, INT)
        py = 1.533
        for nm, x0, x1 in (("a", 3.2, 3.9), ("b", 5.3, 6.4), ("c", 7.4, 8.5), ("d", 9.9, 10.6)):
            self._panel_y(f"lin_l_front_{nm}", py, x0, x1, Z_GROUND, gtop, INT)
        for nm, x0, x1 in (("lr1", 3.9, 5.3), ("lr2", 8.5, 9.9)):
            self._panel_y(f"lin_l_front_{nm}_b", py, x0, x1, Z_GROUND, Z_GROUND + 0.86, INT)
            self._panel_y(f"lin_l_front_{nm}_t", py, x0, x1, Z_GROUND + 2.21, gtop, INT)
        self._panel_y("lin_l_front_door_t", py, 6.4, 7.4, Z_GROUND + 2.15, gtop, INT)

        # ---- 1F Bathroom (hx 0..3.2, hy 0..12.6) ----
        ftop = Z_F1 + 2.80
        self._panel_x("lin_ba_left_s", 0.133, 0.0, 5.05, Z_F1, ftop, BATH)
        self._panel_x("lin_ba_left_n", 0.133, 5.95, 12.6, Z_F1, ftop, BATH)
        self._panel_x("lin_ba_left_b", 0.133, 5.05, 5.95, Z_F1, Z_F1 + 1.20, BATH)
        self._panel_x("lin_ba_left_t", 0.133, 5.05, 5.95, Z_F1 + 2.00, ftop, BATH)
        self._panel_y("lin_ba_front", 0.133, 0.12, 3.2, Z_F1, ftop, BATH)
        self._panel_y("lin_ba_back", 12.467, 0.12, 3.2, Z_F1, ftop, BATH)
        # ---- 1F Hall (hx 3.2..15.2, hy 0..6.4) ----
        py = 0.133
        self._panel_y("lin_h_front_a", py, 3.2, 11.65, Z_F1, ftop, INT)
        self._panel_y("lin_h_front_b", py, 13.15, 15.08, Z_F1, ftop, INT)
        self._panel_y("lin_h_front_w_b", py, 11.65, 13.15, Z_F1, Z_F1 + 0.86, INT)
        self._panel_y("lin_h_front_w_t", py, 11.65, 13.15, Z_F1 + 2.26, ftop, INT)
        px = 15.067
        self._panel_x("lin_h_right_s", px, 0.12, 2.50, Z_F1, ftop, INT)
        self._panel_x("lin_h_right_n", px, 3.90, 6.40, Z_F1, ftop, INT)
        self._panel_x("lin_h_right_w_b", px, 2.50, 3.90, Z_F1, Z_F1 + 0.86, INT)
        self._panel_x("lin_h_right_w_t", px, 2.50, 3.90, Z_F1 + 2.21, ftop, INT)
        # ---- 1F Bedroom (hx 3.2..10.6, hy 6.4..12.6) ----
        py = 12.467
        self._panel_y("lin_br_back_l", py, 3.2, 6.15, Z_F1, ftop, INT)
        self._panel_y("lin_br_back_r", py, 7.65, 10.6, Z_F1, ftop, INT)
        self._panel_y("lin_br_back_b", py, 6.15, 7.65, Z_F1, Z_F1 + 0.90, INT)
        self._panel_y("lin_br_back_t", py, 6.15, 7.65, Z_F1 + 2.25, ftop, INT)

        # ---- 2F Hall + Attic (hx 0..15.2, hy 0..12.6) ----
        ttop = Z_F2 + 3.00
        self._panel_y("lin_2_front", 0.133, 0.12, 15.08, Z_F2, ttop, INT)
        self._panel_x("lin_2_left_hall", 0.133, 0.12, 6.40, Z_F2, ttop, INT)
        self._panel_x("lin_2_left_attic", 0.133, 6.40, 12.48, Z_F2, ttop, ATT)
        self._panel_x("lin_2_right", 15.067, 0.12, 12.48, Z_F2, ttop, INT)
        self._panel_y("lin_2_back_attic", 12.467, 0.12, 10.60, Z_F2, ttop, ATT)

    # ------------------------------------------------------------------ workstation
    def _build_workstation(self, mb, cols):
        z = Z_F1
        top = z + 0.76
        # desk GLB is placed in _place_glb_furniture; this adds computer, peripherals & chair
        cols.append(("col_desk", (6.90, 11.40, z + 0.40), (1.62, 0.80, 0.80)))
        # --- single large monitor ---
        mx, my = 6.72, 11.52
        mb.cylinder((mx, my + 0.04, top), 0.13, 0.11, 0.018, 16, BLACK)
        mb.box((mx, my + 0.08, top + 0.12), (0.07, 0.05, 0.24), (0.06, 0.06, 0.07, 1.0))
        mb.box((mx, my + 0.075, top + 0.385), (0.88, 0.055, 0.52), (0.025, 0.025, 0.03, 1.0))
        mb.box((mx, my + 0.045, top + 0.385), (0.86, 0.02, 0.50), (0.07, 0.07, 0.08, 1.0))
        mb.box((mx, my + 0.035, top + 0.385), (0.81, 0.02, 0.45), (0.02, 0.022, 0.03, 1.0))
        # webcam
        mb.box((mx, my + 0.04, top + 0.665), (0.14, 0.045, 0.04), (0.06, 0.06, 0.07, 1.0))
        mb.cylinder((mx, my + 0.062, top + 0.665), 0.012, 0.012, 0.012, 8, (0.10, 0.12, 0.16, 1.0), r=-90.0) if False else None
        # screen plane (emissive, switched by StoryDirector)
        self.monitor_screen = make_colored_box(self.root, "work_monitor_screen", (0.79, 0.012, 0.43), (mx, my + 0.021, top + 0.385), (0.025, 0.03, 0.04, 1.0))
        self.monitor_screen.setLightOff()
        # desktop UI shown when the PC is awake
        ui = self.root.attachNewNode("work_monitor_ui")
        ui.hide()
        for nm, size, cen, col in (
            ("bar", (0.75, 0.006, 0.028), (mx, my + 0.012, top + 0.572), (0.26, 0.40, 0.56, 1.0)),
            ("dock", (0.75, 0.006, 0.045), (mx, my + 0.011, top + 0.222), (0.12, 0.20, 0.30, 1.0)),
            ("win1", (0.39, 0.006, 0.255), (mx - 0.17, my + 0.010, top + 0.415), (0.17, 0.27, 0.40, 1.0)),
            ("win1bar", (0.39, 0.006, 0.028), (mx - 0.17, my + 0.007, top + 0.530), (0.30, 0.46, 0.64, 1.0)),
            ("win2", (0.30, 0.006, 0.15), (mx + 0.22, my + 0.010, top + 0.36), (0.13, 0.22, 0.34, 1.0)),
            ("win2b", (0.30, 0.006, 0.05), (mx + 0.22, my + 0.007, top + 0.45), (0.24, 0.38, 0.52, 1.0)),
            ("line1", (0.30, 0.006, 0.013), (mx - 0.17, my + 0.006, top + 0.47), (0.42, 0.58, 0.72, 1.0)),
            ("line2", (0.24, 0.006, 0.013), (mx - 0.20, my + 0.006, top + 0.43), (0.36, 0.50, 0.66, 1.0)),
            ("line3", (0.28, 0.006, 0.013), (mx - 0.17, my + 0.006, top + 0.38), (0.36, 0.50, 0.66, 1.0)),
            ("line4", (0.18, 0.006, 0.013), (mx - 0.22, my + 0.006, top + 0.33), (0.30, 0.44, 0.60, 1.0)),
            ("icon1", (0.032, 0.006, 0.032), (mx - 0.28, my + 0.006, top + 0.222), (0.34, 0.50, 0.66, 1.0)),
            ("icon2", (0.032, 0.006, 0.032), (mx - 0.21, my + 0.006, top + 0.222), (0.50, 0.40, 0.24, 1.0)),
            ("icon3", (0.032, 0.006, 0.032), (mx - 0.14, my + 0.006, top + 0.222), (0.30, 0.54, 0.40, 1.0)),
        ):
            part = make_colored_box(ui, f"ui_{nm}", size, cen, col)
            part.setLightOff()
        self.monitor_ui = ui
        # monitor light spill (off until computer wakes)
        ml = PointLight("monitor_glow")
        ml.setColor((0.20, 0.30, 0.46, 1.0))
        ml.setAttenuation((1.0, 0.85, 0.55))
        self.monitor_light_np = self.root.attachNewNode(ml)
        self.monitor_light_np.setPos(mx, 11.15, top + 0.38)
        # --- CPU tower on top of desk ---
        cx = 7.48
        mb.box((cx, 11.36, top + 0.235), (0.22, 0.46, 0.47), (0.045, 0.048, 0.055, 1.0))
        mb.box((cx, 11.125, top + 0.235), (0.20, 0.022, 0.44), (0.075, 0.078, 0.09, 1.0))
        mb.box((cx, 11.116, top + 0.39), (0.15, 0.012, 0.035), (0.03, 0.03, 0.035, 1.0))
        for k in range(5):
            mb.box((cx, 11.112, top + 0.075 + k * 0.03), (0.15, 0.010, 0.012), (0.13, 0.14, 0.16, 1.0))
        mb.cylinder((cx, 11.112, top + 0.31), 0.022, 0.022, 0.012, 10, (0.14, 0.14, 0.16, 1.0), r=-90.0) if False else None
        mb.box((cx + 0.06, 11.11, top + 0.20), (0.025, 0.012, 0.05), (0.15, 0.15, 0.17, 1.0))
        mb.box((cx - 0.06, 11.11, top + 0.20), (0.025, 0.012, 0.05), (0.15, 0.15, 0.17, 1.0))
        for k in range(6):
            mb.box((cx, 11.36 + (k - 2.5) * 0.055, top + 0.472), (0.16, 0.025, 0.006), (0.10, 0.10, 0.115, 1.0))
        self.cpu_led = make_colored_box(self.root, "work_cpu_led", (0.018, 0.010, 0.018), (cx - 0.11, 11.382, top + 0.46), (0.25, 0.55, 1.0, 1.0))
        self.cpu_led.setLightOff()
        # --- keyboard with individual keys ---
        kbx, kby = 6.56, 11.07
        mb.box((kbx, kby, top + 0.014), (0.45, 0.155, 0.026), (0.055, 0.057, 0.065, 1.0), p=3.0)
        for row in range(4):
            for k in range(13):
                if row == 3 and 3 <= k <= 8:
                    if k == 3:
                        mb.box((kbx - 0.195 + 3.5 * 0.031, kby + 0.047 - row * 0.032, top + 0.031 + 0.001), (0.18, 0.024, 0.008), (0.72, 0.72, 0.69, 1.0))
                    continue
                mb.box((kbx - 0.192 + k * 0.032, kby + 0.047 - row * 0.032, top + 0.031 + 0.001), (0.026, 0.024, 0.008), (0.73, 0.73, 0.70, 1.0))
        # --- mouse + mousepad ---
        mb.box((7.00, 11.06, top + 0.005), (0.30, 0.26, 0.010), (0.10, 0.14, 0.20, 1.0))
        mb.sphere((7.00, 11.07, top + 0.042), 0.052, (0.055, 0.057, 0.065, 1.0), segments=12, rings=7, scale=(0.78, 1.18, 0.62))
        mb.box((7.00, 11.10, top + 0.076), (0.006, 0.05, 0.008), (0.15, 0.15, 0.17, 1.0))
        # --- headphones on stand ---
        hx0, hy0 = 5.98, 11.43
        mb.cylinder((hx0, hy0, top), 0.085, 0.070, 0.02, 14, (0.07, 0.07, 0.08, 1.0))
        mb.cylinder((hx0, hy0, top + 0.02), 0.014, 0.014, 0.33, 8, (0.11, 0.11, 0.12, 1.0))
        mb.box((hx0, hy0, top + 0.36), (0.16, 0.035, 0.025), (0.07, 0.07, 0.08, 1.0))
        # headphones hanging on the stand: headband arc + ear cups
        for i in range(10):
            a0, a1 = math.pi * i / 10, math.pi * (i + 1) / 10
            p0 = (hx0 + 0.11 * math.cos(a0), hy0 - 0.025, top + 0.25 + 0.105 * math.sin(a0))
            p1 = (hx0 + 0.11 * math.cos(a1), hy0 - 0.025, top + 0.25 + 0.105 * math.sin(a1))
            mb.limb(p0, p1, 0.014, 0.014, (0.08, 0.08, 0.09, 1.0), segments=6)
        for sx in (-1.0, 1.0):
            mb.cylinder((hx0 + sx * 0.112, hy0 - 0.025, top + 0.20), 0.060, 0.056, 0.045, 12, (0.07, 0.07, 0.08, 1.0), r=sx * -90.0)
            mb.cylinder((hx0 + sx * 0.108, hy0 - 0.025, top + 0.20), 0.048, 0.046, 0.055, 12, (0.15, 0.15, 0.17, 1.0), r=sx * -90.0)
        # --- desk clutter: lamp GLB placed separately; books, papers, mug, pen cup, speaker ---
        book_stack(mb, 7.74, 11.66, top, rot=8.0, n=3, seed=2)
        mb.box((7.03, 11.27, top + 0.006), (0.21, 0.29, 0.004), PAPER, h=14.0)
        mb.box((7.06, 11.30, top + 0.010), (0.21, 0.29, 0.004), (0.80, 0.78, 0.72, 1.0), h=-7.0)
        for k in range(5):
            mb.box((7.055, 11.31 + k * 0.035, top + 0.013), (0.14 - 0.01 * (k % 2), 0.010, 0.003), (0.25, 0.28, 0.34, 1.0), h=-7.0)
        mb.box((6.31, 11.27, top + 0.006), (0.18, 0.25, 0.004), PAPER, h=-18.0)
        mb.cylinder((7.21, 10.99, top), 0.040, 0.043, 0.095, 12, (0.82, 0.80, 0.74, 1.0))
        mb.cylinder((7.21, 10.99, top + 0.085), 0.036, 0.036, 0.012, 12, (0.14, 0.085, 0.05, 1.0))
        mb.limb((7.245, 10.99, top + 0.06), (7.29, 10.99, top + 0.06), 0.012, 0.012, (0.82, 0.80, 0.74, 1.0), segments=5)
        mb.limb((7.29, 10.99, top + 0.06), (7.29, 10.99, top + 0.025), 0.012, 0.012, (0.82, 0.80, 0.74, 1.0), segments=5)
        mb.cylinder((5.92, 11.18, top), 0.045, 0.042, 0.12, 12, (0.10, 0.11, 0.14, 1.0))
        for k, col in enumerate(((0.75, 0.25, 0.2, 1.0), (0.2, 0.4, 0.75, 1.0), (0.85, 0.75, 0.2, 1.0), (0.25, 0.6, 0.35, 1.0))):
            mb.limb((5.92 + (k - 1.5) * 0.013, 11.18, top + 0.05), (5.92 + (k - 1.5) * 0.03, 11.16, top + 0.20), 0.006, 0.004, col, segments=4)
        mb.box((7.72, 11.15, top + 0.09), (0.10, 0.10, 0.18), (0.07, 0.07, 0.08, 1.0))
        mb.cylinder((7.67, 11.15, top + 0.08), 0.036, 0.036, 0.010, 10, (0.14, 0.14, 0.16, 1.0), r=-90.0) if False else None
        mb.box((7.69, 11.148, top + 0.11), (0.012, 0.08, 0.08), (0.14, 0.14, 0.16, 1.0))
        # sticky notes
        mb.box((6.86, 11.27, top + 0.005), (0.075, 0.075, 0.004), (0.86, 0.78, 0.30, 1.0), h=9.0)
        # --- office chair ---
        chx, chy = 6.90, 10.62
        for k in range(5):
            a = math.radians(k * 72.0 + 18.0)
            ex, ey = chx + 0.31 * math.cos(a), chy + 0.31 * math.sin(a)
            mb.limb((chx, chy, z + 0.085), (ex, ey, z + 0.05), 0.032, 0.026, (0.06, 0.06, 0.07, 1.0), segments=6)
            mb.sphere((ex, ey, z + 0.032), 0.034, RUBBER, segments=8, rings=5)
        mb.cylinder((chx, chy, z + 0.07), 0.035, 0.035, 0.07, 10, (0.10, 0.10, 0.11, 1.0))
        mb.cylinder((chx, chy, z + 0.14), 0.027, 0.027, 0.27, 10, (0.22, 0.22, 0.24, 1.0))
        mb.box((chx, chy, z + 0.415), (0.20, 0.22, 0.05), (0.06, 0.06, 0.07, 1.0))
        mb.box((chx, chy, z + 0.465), (0.50, 0.50, 0.075), (0.10, 0.10, 0.115, 1.0))
        mb.sphere((chx, chy - 0.02, z + 0.505), 0.25, (0.115, 0.115, 0.13, 1.0), segments=10, rings=5, scale=(0.98, 0.95, 0.20))
        mb.box((chx, chy - 0.255, z + 0.80), (0.46, 0.075, 0.60), (0.09, 0.09, 0.105, 1.0), p=7.0)
        mb.box((chx, chy - 0.292, z + 0.78), (0.36, 0.035, 0.44), (0.12, 0.12, 0.135, 1.0), p=7.0)
        mb.box((chx, chy - 0.33, z + 1.16), (0.28, 0.07, 0.18), (0.09, 0.09, 0.105, 1.0), p=6.0)
        mb.cylinder((chx, chy - 0.24, z + 0.80), 0.028, 0.028, 0.09, 8, (0.10, 0.10, 0.11, 1.0), p=90.0) if False else None
        for sx in (-1.0, 1.0):
            mb.limb((chx + sx * 0.24, chy, z + 0.43), (chx + sx * 0.29, chy, z + 0.64), 0.022, 0.022, (0.07, 0.07, 0.08, 1.0), segments=6)
            mb.limb((chx + sx * 0.29, chy, z + 0.64), (chx + sx * 0.29, chy + 0.18, z + 0.65), 0.022, 0.022, (0.07, 0.07, 0.08, 1.0), segments=6)
            mb.box((chx + sx * 0.29, chy + 0.02, z + 0.675), (0.06, 0.28, 0.035), (0.08, 0.08, 0.09, 1.0))
        # seat camera anchor for sitting at the workstation (looks at the monitor)
        self.seat_anchor = self.root.attachNewNode("workstation_seat_anchor")
        self.seat_anchor.setPos(6.90, 10.70, z + 1.185)
        self.seat_anchor.setHpr(6.0, -7.0, 0.0)

        # interaction body (chair + desk front). Also blocks walking through the chair.
        self.workstation = _Interactable(
            self.root, self.physics_world, self.interaction_sys, name="Workstation", kind="workstation",
            pos=(6.90, 10.58, z + 0.56), size=(0.66, 0.50, 1.10), prompt="Press E to sit at the workstation", audio_mgr=self.audio_mgr,
        )
        self.interactables.append(self.workstation)

    def set_monitor(self, on: bool):
        if self.monitor_screen is not None:
            self.monitor_screen.setColor(*((0.20, 0.30, 0.44, 1.0) if on else (0.025, 0.03, 0.04, 1.0)))
        if self.monitor_ui is not None:
            if on:
                self.monitor_ui.show()
            else:
                self.monitor_ui.hide()
        if self.monitor_light_np is not None:
            if on:
                self.root.setLight(self.monitor_light_np)
            else:
                self.root.clearLight(self.monitor_light_np)
        if self.cpu_led is not None:
            self.cpu_led.setColor(*((0.25, 0.55, 1.0, 1.0) if on else (0.02, 0.02, 0.03, 1.0)))

    def set_glows_visible(self, visible: bool):
        """Hide fixture meshes completely during the scripted total blackout."""
        for node in self._glow_nodes:
            if node is not None and not node.isEmpty():
                if visible:
                    node.show()
                else:
                    node.hide()

    # ------------------------------------------------------------------ GLB furniture
    def _place_glb_furniture(self):
        # Living room
        if self._place_tiny_living_piece(
            "TinyLiving_LovelyLoveseat_12", 6.90, 9.45, Z_GROUND, target_height=0.88
        ) is None:
            self._on_floor("furniture", "sofa_02", 6.90, 9.45, Z_GROUND, yaw=0.0, target_height=0.88)
        if self._place_tiny_living_piece(
            "TinyLiving_SirCumferenceCoffeeTable_11", 6.90, 7.75, Z_GROUND, target_height=0.50
        ) is None:
            self._on_floor("furniture", "industrial_coffee_table", 6.90, 7.75, Z_GROUND, yaw=0.0, target_height=0.68)
        if self._place_tiny_living_piece(
            "TinyLiving_LovelyArmchair_33", 4.95, 7.85, Z_GROUND, yaw=135.0, target_height=0.84
        ) is None:
            self._on_floor("furniture", "modern_arm_chair_01", 4.95, 7.85, Z_GROUND, yaw=135.0, target_height=0.84)
        self._place_tiny_living_piece(
            "TinyLiving_NotATableEnd_43", 8.55, 9.40, Z_GROUND, target_height=0.58
        )
        if self._tiny_living_pack is not None:
            self._tiny_living_pack.removeNode()
            self._tiny_living_pack = None
        self._on_wall("props", "wall_clock", 10.50, 11.30, Z_GROUND + 2.10, yaw=-90.0)
        # Kitchen
        self._on_floor("furniture", "round_wooden_table_01", 1.85, 3.00, Z_GROUND, target_height=0.76)
        self._on_floor("furniture", "steel_frame_shelves_03", 0.50, 5.18, Z_GROUND, yaw=90.0, target_height=1.95)
        ctop = Z_GROUND + 0.9245
        self._on_surface("kitchen", "wooden_bowl_01", 0.36, 8.16, ctop, target_height=0.11)
        self._on_surface("kitchen", "wooden_bowl_02", 0.40, 9.48, ctop, target_height=0.10)
        self._on_surface("kitchen", "carved_wooden_plate", 0.50, 10.62, ctop, target_height=0.06, yaw=22.0)
        self._on_surface("kitchen", "plastic_bottle_gallon", 2.90, 12.26, ctop, target_height=0.28)
        self._on_surface("kitchen", "multi_cleaner_5_litre", 0.34, 5.02, Z_GROUND + 0.60, target_height=0.30) if False else None
        # Bedroom
        if self._place_tiny_living_piece(
            "TinyLiving_MurphyBed_2", 4.10, 10.95, Z_F1, yaw=90.0
        ) is None:
            self._on_floor("furniture", "GothicBed_01", 4.10, 10.95, Z_F1, yaw=90.0, target_height=1.15)
        self._on_floor("furniture", "metal_office_desk", 6.90, 11.40, Z_F1, yaw=180.0, target_height=0.76)
        # Attic
        self._on_floor("furniture", "steel_frame_shelves_03", 0.55, 10.20, Z_F2, yaw=90.0, target_height=1.95)
        self._on_floor("props", "cardboard_box_01", 1.22, 10.75, Z_F2, yaw=8.0, target_height=0.50)
        self._on_surface("props", "cardboard_box_01", 2.62, 9.86, Z_F2, yaw=-18.0, target_height=0.42)
        self._on_floor("props", "plastic_crate_02", 8.62, 10.65, Z_F2, yaw=12.0, target_height=0.40)
        self._on_floor("props", "lantern_01", 9.05, 12.02, Z_F2 + 1.37, target_height=0.26)

    def _load_cozy_details(self):
        cozy = load_model_or_none(self.loader, "assets/models/environment/cozy_house_details.glb") if self.loader is not None else None
        if cozy is None:
            return
        cozy.reparentTo(self.root)
        cozy.setName("blender_cozy_house_details")
        self.cozy = cozy
        hide_tokens = (
            "Bedroom window curtains", "Dining nook fern", "Side table lamp", "stacked paperback",
            "Living room landscape", "Bedroom landscape", "Living room rubber plant", "Bedroom leafy plant",
            "Bedroom bedside rug",
        )
        hidden = []

        def walk(node):
            name = node.getName()
            if any(tok in name for tok in hide_tokens):
                node.hide()
                hidden.append(name)
                return
            for ch in node.getChildren():
                walk(ch)

        for ch in cozy.getChildren():
            walk(ch)
        if hidden:
            print(f"[House] Hid {len(hidden)} stale cozy_detail nodes from the old layout.")

    def _build_fridge_and_groceries(self):
        # Hollow refrigerator shell, with shelves visible when the door opens.
        z, x, y = Z_GROUND, 0.40, 1.98
        mb = MeshBuilder()
        enamel = (0.60, 0.63, 0.65, 1.0)
        inside = (0.76, 0.79, 0.78, 1.0)
        mb.box((0.075, y, z + 0.925), (0.07, 0.80, 1.85), enamel)
        for yy in (y - 0.375, y + 0.375):
            mb.box((x, yy, z + 0.925), (0.72, 0.05, 1.85), enamel)
        for zz in (0.045, 1.19, 1.815):
            mb.box((x, y, z + zz), (0.72, 0.75, 0.07), inside)
        for zz in (0.42, 0.79):
            mb.box((x, y, z + zz), (0.61, 0.69, 0.025), inside)
        mb.box((0.765, y, z + 1.52), (0.055, 0.75, 0.59), enamel)
        mb.box((0.802, y - 0.29, z + 1.48), (0.035, 0.035, 0.39), (0.16, 0.16, 0.18, 1))
        # A few ordinary items on the shelves stay visible when the door opens.
        mb.cylinder((0.27, y + 0.20, z + 0.445), 0.045, 0.045, 0.16, 12, (0.78, 0.73, 0.59, 1))
        mb.box((0.31, y - 0.16, z + 0.83), (0.18, 0.14, 0.20), (0.60, 0.70, 0.72, 1))
        mb.build("fridge_shell", self.root)
        self.fridge_groceries = self.root.attachNewNode("fridge_stored_groceries")
        food = MeshBuilder()
        food.box((0.35, y - 0.14, z + 0.16), (0.19, 0.23, 0.23), (0.78, 0.69, 0.48, 1))
        food.cylinder((0.34, y + 0.14, z + 0.08), 0.058, 0.058, 0.25, 12, (0.64, 0.73, 0.67, 1))
        food.build("stored_food", self.fridge_groceries)
        self.fridge_groceries.hide()

        self.fridge_pivot = self.root.attachNewNode("fridge_door_hinge")
        self.fridge_pivot.setPos(0.775, y + 0.375, z)
        door = MeshBuilder()
        door.box((0.0, -0.375, 0.615), (0.055, 0.75, 1.15), enamel)
        door.box((0.045, -0.67, 0.72), (0.04, 0.035, 0.58), (0.16, 0.16, 0.18, 1))
        door.box((0.032, -0.28, 0.83), (0.008, 0.15, 0.19), (0.82, 0.78, 0.65, 1))
        for zz in (0.25, 0.68):
            door.box((-0.09, -0.375, zz), (0.13, 0.66, 0.045), inside)
        door.build("fridge_door", self.fridge_pivot)

        fridge = _Interactable(self.root, self.physics_world, self.interaction_sys,
            "Refrigerator", "fridge", (x, y, z + 0.925), (0.78, 0.80, 1.85),
            prompt="Press E to open or close the fridge", on_interact=self._use_fridge,
            audio_mgr=self.audio_mgr)
        self.fridge_target = fridge
        self.interactables.append(fridge)

        # Grocery bag rests beside the garage entry.
        self.grocery_node = self.root.attachNewNode("grocery_bag")
        self.grocery_node.setPos(10.95, 5.45, 0.0)
        bag = MeshBuilder()
        paper = (0.48, 0.30, 0.15, 1.0)
        bag.box((0, 0, 0.18), (0.30, 0.24, 0.36), paper)
        for yy in (-0.085, 0.085):
            bag.limb((-0.085, yy, 0.35), (-0.085, yy, 0.46), 0.012, 0.012, paper, segments=6)
            bag.limb((-0.085, yy, 0.46), (0.085, yy, 0.46), 0.012, 0.012, paper, segments=6)
            bag.limb((0.085, yy, 0.46), (0.085, yy, 0.35), 0.012, 0.012, paper, segments=6)
        bag.build("paper_groceries", self.grocery_node)
        pickup = _Interactable(self.root, self.physics_world, self.interaction_sys,
            "Groceries", "groceries", (10.95, 5.45, 0.23), (0.30, 0.24, 0.46),
            prompt="Press E to pick up groceries", on_interact=self._pick_up_groceries,
            audio_mgr=self.audio_mgr)
        self.grocery_target = pickup
        self.interactables.append(pickup)

    def _pick_up_groceries(self):
        if self.grocery_state != "available":
            return
        self.grocery_state = "carrying"
        self.grocery_node.hide()
        pickup = self.grocery_target
        pickup.np.setPos(0, 0, -1000)

    def _use_fridge(self):
        if self.fridge_open and self.grocery_state == "carrying":
            self.grocery_state = "stored"
            self.fridge_groceries.show()
            self.audio_mgr.play_3d("assets/sounds/object_rummage_1.wav", self.fridge_pivot, volume=0.45)
        else:
            self.fridge_open = not self.fridge_open
            sound = "door_open.wav" if self.fridge_open else "door_close.wav"
            self.audio_mgr.play_3d("assets/sounds/" + sound, self.fridge_pivot, volume=0.35)
        self.fridge_target.prompt = (
            "Press E to put groceries away" if self.fridge_open and self.grocery_state == "carrying"
            else "Press E to close the fridge" if self.fridge_open else "Press E to open the fridge"
        )

    def set_groceries_in_trunk(self):
        self.grocery_state = "in_trunk"
        self.grocery_node.hide()
        self.grocery_target.np.setPos(0, 0, -1000)
        self.fridge_groceries.hide()

    def take_groceries_from_trunk(self):
        if self.grocery_state != "in_trunk":
            return False
        self.grocery_state = "carrying"
        self.grocery_node.hide()
        self.grocery_target.np.setPos(0, 0, -1000)
        return True

    def set_groceries_stored(self):
        self.grocery_state = "stored"
        self.fridge_groceries.show()
        self.grocery_node.hide()
        self.grocery_target.np.setPos(0, 0, -1000)

    def set_fridge_open(self, open_):
        self.fridge_open = open_
        self.fridge_target.prompt = "Press E to close the fridge" if open_ else "Press E to open the fridge"

    def reset_kitchen(self):
        self.fridge_open = False
        self.fridge_angle = 0.0
        if self.fridge_pivot is not None:
            self.fridge_pivot.setH(0)
        self.grocery_target.np.setPos(10.95, 5.45, 0.23)
        self.grocery_node.show()
        self.grocery_state = "available"
        self.fridge_groceries.hide()
        self.fridge_target.prompt = "Press E to open the fridge"

    # ------------------------------------------------------------------ story interactables
    def _build_story_interactables(self):
        # Garage opener buttons (inside garage + outside beside the shutter)
        def toggle_garage():
            if self.garage_door is not None:
                self.garage_door.interact()

        inside = _Interactable(self.root, self.physics_world, self.interaction_sys, "Garage Opener (Inside)", "garage_button",
                               pos=(10.68, 4.35, 1.45), size=(0.10, 0.16, 0.20), hpr=(-90.0, 0.0, 0.0),
                               prompt="Press E — Garage door opener", on_interact=toggle_garage, audio_mgr=self.audio_mgr)
        outside = _Interactable(self.root, self.physics_world, self.interaction_sys, "Garage Opener (Outside)", "garage_button",
                                pos=(14.78, -0.10, 1.32), size=(0.16, 0.10, 0.20), hpr=(180.0, 0.0, 0.0),
                                prompt="Press E — Garage door opener", on_interact=toggle_garage, audio_mgr=self.audio_mgr)
        self.garage_buttons = [inside, outside]
        self.interactables.extend([inside, outside])
        # visuals: wall plate + large button + LED
        mb = MeshBuilder()
        mb.box((10.68, 4.35, 1.45), (0.05, 0.17, 0.21), (0.82, 0.80, 0.74, 1.0))
        mb.box((10.71, 4.35, 1.45), (0.03, 0.09, 0.09), (0.20, 0.34, 0.28, 1.0))
        mb.box((14.78, -0.15, 1.32), (0.17, 0.05, 0.21), (0.82, 0.80, 0.74, 1.0))
        mb.box((14.78, -0.18, 1.32), (0.09, 0.03, 0.09), (0.20, 0.34, 0.28, 1.0))
        mb.build("garage_opener_buttons", self.root)
        # hanging red pull-cord handle inside garage (visual)
        mb2 = MeshBuilder()
        mb2.limb((11.8, 2.6, 2.95), (11.8, 2.6, 2.25), 0.008, 0.008, (0.14, 0.14, 0.15, 1.0), segments=4)
        mb2.box((11.8, 2.6, 2.20), (0.04, 0.04, 0.14), (0.55, 0.10, 0.08, 1.0))
        mb2.build("garage_pull_cord", self.root)

        # hiding camera anchor (eye lines up with a slat gap in Cupboard B's door)
        self.hide_anchor = self.root.attachNewNode("cupboard_b_hide_anchor")
        self.hide_anchor.setPos(10.16, 8.00, Z_F2 + 1.2085)
        self.hide_anchor.setHpr(90.0, 0.0, 0.0)   # local +90 = facing local -hx (through the slatted door into the attic)
        # stand point outside Cupboard B
        self.cupboard_b_stand = (9.18, 8.02, Z_F2 + 0.90)

    # ------------------------------------------------------------------ story helpers
    def set_cupboard_a_ajar(self, ajar: bool = True, angle: float = 24.0):
        d = self.cupboard_a_door
        if d is None:
            return
        d.is_open = False
        d.current_angle = angle if ajar else 0.0
        d.target_angle = d.current_angle
        d.pivot.setH(d.closed_yaw + d.current_angle)

    def open_cupboard_a(self):
        d = self.cupboard_a_door
        if d is None:
            return
        d.is_open = True
        d.target_angle = d.open_angle

    def set_cupboard_b(self, open_: bool):
        d = self.cupboard_b_door
        if d is None:
            return
        d.is_open = open_
        d.target_angle = d.open_angle if open_ else 0.0

    def stairs_door_open(self):
        d = self.stairs_door
        if d is None:
            return
        if not d.is_open and not d.is_locked:
            d.is_open = True
            d.target_angle = d.open_angle

    def reset_doors_for_new_game(self):
        for d in self.doors:
            if hasattr(d, "force_closed"):
                d.force_closed(locked=False)
                d.lockable = False
        if self.garage_door is not None:
            self.garage_door.is_open = False
            self.garage_door.target = 0.0
            self.garage_door.progress = 0.0
            self.garage_door._apply_panel_positions()
        if self.cupboard_a_door is not None:
            self.cupboard_a_door.is_open = False
            self.cupboard_a_door.current_angle = 0.0
            self.cupboard_a_door.target_angle = 0.0
            self.cupboard_a_door.pivot.setH(self.cupboard_a_door.closed_yaw)
        if self.cupboard_b_door is not None:
            self.cupboard_b_door.is_open = False
            self.cupboard_b_door.current_angle = 0.0
            self.cupboard_b_door.target_angle = 0.0
            self.cupboard_b_door.pivot.setH(self.cupboard_b_door.closed_yaw)
        if self.main_door is not None:
            self.main_door.lockable = True
            self.main_door.is_locked = False
            self.main_door._bolt_target = 0.0
            self.main_door._bolt_anim = 0.0
            self.main_door.latch_node.setX(self.main_door.width * 0.5 + 0.005)
            self.main_door.bolt_node.setR(0.0)

    def _build_door_spills(self):
        # Door center, direction into the second room, floor height.
        connections = {
            "Kitchen Door": ("SB-F", "SB-K", (3.20, 4.48), (-1, 0), Z_GROUND),
            "Bedroom Door": ("SB-H2", "SB-BR", (6.90, 6.40), (0, 1), Z_F1),
            "Bathroom Door": ("SB-H2", "SB-BA", (3.20, 3.10), (-1, 0), Z_F1),
            "Attic Door": ("SB-H3", "SB-AT", (2.40, 6.40), (0, 1), Z_F2),
        }
        for door in self.doors:
            if door.name not in connections:
                continue
            a, b, (x, y), (dx, dy), floor = connections[door.name]
            for source, dest, nx, ny in ((a, b, dx, dy), (b, a, -dx, -dy)):
                light = Spotlight(f"door_spill_{door.name}_{dest}")
                light.setColor((0, 0, 0, 1))
                light.setAttenuation((1.0, 0.45, 0.35))
                light.setExponent(2)
                lens = PerspectiveLens()
                lens.setFov(85)
                lens.setNearFar(0.1, 5)
                light.setLens(lens)
                node = self.root.attachNewNode(light)
                node.setPos(x - nx * .15, y - ny * .15, floor + 2.05)
                node.lookAt(self.root, x + nx * 1.8, y + ny * 1.8, floor + .25)
                node.setPythonTag("room_id", dest)
                node.setPythonTag("source_room", source)
                self.lights.append(node)
                self._door_spills.append((door, source, light, node))

    @staticmethod
    def _room_at(pos):
        x, y, z = pos
        if not (-0.2 <= x <= 15.4 and -1.0 <= y <= 12.8 and 0 <= z <= Z_F2 + 3):
            return None
        if z >= Z_F2 - 0.15:
            return "SB-AT" if y >= 6.4 and x < 10.6 else "SB-H3"
        if z >= Z_F1 - 0.15:
            if x < 3.2:
                return "SB-BA"
            if y >= 6.4 and x < 10.6:
                return "SB-BR"
            return "SB-H2"
        if x < 3.2:
            return "SB-K"
        if x >= 10.6:
            return "SB-F"
        if y < 4.4:
            return "SB-F"
        return "SB-LR"

    def update_local_lighting(self, camera, dt):
        """Keep nearby lights within the PBR shader's eight-light budget."""
        self._light_select_timer += dt
        if self._light_select_timer < 0.15:
            return
        self._light_select_timer = 0.0
        eye = camera.getPos(self.root)
        room = self._room_at(eye)
        visible_rooms = {room}
        for door, source, _, node in self._door_spills:
            if room != node.getPythonTag("room_id") or abs(door.current_angle) < 12:
                continue
            if (door.pivot.getPos(self.root) - eye).lengthSquared() < 16:
                visible_rooms.add(source)
        candidates = []
        for light in self.lights:
            outside = light.hasPythonTag("outside_light")
            if not outside and not self.power_sys.power_available:
                continue
            if room is not None and light.getPythonTag("room_id") not in visible_rooms and (
                not light.hasPythonTag("source_room") or light.getPythonTag("source_room") != room
            ):
                continue
            if room == "SB-F" and not outside:
                garage = light.getName() == "light_garage"
                if garage != (eye.x >= 10.6):
                    continue
            color = light.node().getColor()
            if max(color.x, color.y, color.z) > 0.001:
                distance = (light.getPos(self.root) - eye).lengthSquared()
                candidates.append((distance, light))
        selected = [light for _, light in sorted(candidates, key=lambda item: item[0])[:5]]
        if selected == self._active_house_lights:
            return
        for light in self._active_house_lights:
            if light not in selected:
                self.root.clearLight(light)
        for light in selected:
            if light not in self._active_house_lights:
                self.root.setLight(light)
        self._active_house_lights = selected

    def update(self, dt: float):
        if self.fridge_pivot is not None:
            target = 100.0 if self.fridge_open else 0.0
            step = 180.0 * dt
            self.fridge_angle += max(-step, min(step, target - self.fridge_angle))
            self.fridge_pivot.setH(self.fridge_angle)
        for d in self.doors:
            d.update(dt)
        for door, source, light, _ in self._door_spills:
            switch = self.switchboards[source]
            opening = min(1.0, abs(door.current_angle) / 75.0)
            strength = opening if self.power_sys.power_available and switch.is_on else 0.0
            light.setColor((1.5 * strength, 1.28 * strength, .95 * strength, 1))
        if self.sensor_led is not None:
            self._blink_timer += dt
            on = (self._blink_timer % 2.2) < 0.22
            self.sensor_led.setColor(*((0.98, 0.08, 0.08, 1.0) if on else (0.20, 0.03, 0.03, 1.0)))

    def cleanup(self):
        for it in self.interactables:
            it.cleanup()
        self.interactables.clear()
        for d in self.doors:
            d.cleanup()
        self.doors.clear()
        self.power_sys.cleanup()
        for lnp in self.lights:
            self.root.clearLight(lnp)
            lnp.removeNode()
        self.lights.clear()
        if self.monitor_light_np is not None:
            self.root.clearLight(self.monitor_light_np)
            self.monitor_light_np.removeNode()
        for body in self.collider_bodies:
            self.physics_world.removeRigidBody(body)
        self.collider_bodies.clear()
        for body in self.static_bodies:
            self.physics_world.removeRigidBody(body)
        self.static_bodies.clear()
        self.root.removeNode()
