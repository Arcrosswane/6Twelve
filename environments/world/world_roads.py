"""
PERSISTENT WORLD ENVIRONMENT (WORLD_LAYOUT.md) — visual pass 2

One unified world reused across all 5 scenes:
  - Curved Forest Road (~260 m, NO streetlights) extending south from junction (Y = -48)
  - Road Junction at (X = 0, Y = -48)
  - Residential Road running North-South along X = 0 (Y = -48 .. +90)
  - LEFT side (West, -X): 3 distinct houses (Neighbor South, OUR MIDDLE HOUSE, Neighbor North)
  - RIGHT side (East, +X): dense forest & bushes
  - Concrete driveway connecting X = -3.20 (road edge) directly to our garage

Nearby trees and bushes use supplied textured GLB models; beyond 120 m they switch
to the original lightweight procedural silhouettes. Grass and road markings remain
merged procedural meshes.
"""

import math
import random

from panda3d.bullet import BulletBoxShape, BulletRigidBodyNode
from panda3d.core import LODNode, NodePath, PointLight, Vec3

from config import settings
from systems.door_system import make_colored_box
from tools.procedural_mesh import MeshBuilder, make_boxmb, shade
from tools.asset_pipeline import load_model_or_none

C_FOREST_GROUND = (0.055, 0.075, 0.045, 1.0)
C_LAWN = (0.105, 0.15, 0.075, 1.0)
C_ASPHALT = (0.085, 0.088, 0.10, 1.0)
C_SHOULDER = (0.135, 0.12, 0.095, 1.0)
C_DRIVEWAY = (0.24, 0.24, 0.245, 1.0)
C_LINE = (0.62, 0.56, 0.30, 1.0)
C_TRUNK = (0.16, 0.11, 0.075, 1.0)
TREE_DETAIL_DISTANCE = 120.0
BUSH_SIZE_MULTIPLIER = 1.28
# Road shoulder is 5.4 m wide from the centreline. Keep trunks just beyond it;
# broad crowns can reach toward the road to create a forest corridor.
ROAD_TREE_TRUNK_CLEARANCE = 6.25


def forest_road_center_x(y: float) -> float:
    """Gentle S-curve for the separate forest road south of junction (Y = -48)."""
    if y >= -48.0:
        return 0.0
    t = (-48.0 - y) / 552.0  # 0 at junction, 1 at Y=-600
    return 18.0 * math.sin(t * math.pi * 1.15) + 12.0 * (t ** 1.6)


class PersistentWorldEnvironment:
    def __init__(self, parent: NodePath, physics_world, loader=None):
        self.root = parent.attachNewNode("persistent_world_env")
        self.physics_world = physics_world
        self.loader = loader
        self.static_bodies = []
        self.exterior_lights = []
        self.neighbor_glow = []
        self._foliage = MeshBuilder()
        self._tufts = MeshBuilder()
        self._road_detail = MeshBuilder()
        self._vegetation_lods = self.root.attachNewNode("forest_vegetation_lod_nodes")
        self._very_good_extra_bushes = self._vegetation_lods.attachNewNode("very_good_extra_bushes")
        self._very_good_extra_bushes.hide()
        self._tree_source = (
            load_model_or_none(loader, "assets/models/environment/realistic_tree_model.glb")
            if loader is not None else None
        )
        source_bounds = self._tree_source.getTightBounds() if self._tree_source is not None else None
        self._tree_source_height = source_bounds[1].z - source_bounds[0].z if source_bounds else 0.0
        self._bush_source = (
            load_model_or_none(loader, "assets/models/environment/bush.glb")
            if loader is not None else None
        )
        bush_bounds = self._bush_source.getTightBounds() if self._bush_source is not None else None
        self._bush_source_height = bush_bounds[1].z - bush_bounds[0].z if bush_bounds else 0.0
        self._tree_idx = 0
        self._bush_idx = 0
        self.graphics_quality = 1

    # ------------------------------------------------------------------ collision boxes
    def _add_ground_box(self, name: str, size: tuple, center: tuple, color: tuple, hpr=(0.0, 0.0, 0.0)):
        sx, sy, sz = size
        body = BulletRigidBodyNode(name)
        body.setMass(0.0)
        body.addShape(BulletBoxShape(Vec3(sx * 0.5, sy * 0.5, sz * 0.5)))
        np = self.root.attachNewNode(body)
        np.setPos(*center)
        np.setHpr(*hpr)
        make_colored_box(np, f"{name}_mesh", size, (0.0, 0.0, 0.0), color)
        self.physics_world.attachRigidBody(body)
        self.static_bodies.append(body)
        return np

    def _add_collider(self, name: str, size: tuple, center: tuple, hpr=(0.0, 0.0, 0.0)):
        body = BulletRigidBodyNode(name)
        body.setMass(0.0)
        body.addShape(BulletBoxShape(Vec3(size[0] * 0.5, size[1] * 0.5, size[2] * 0.5)))
        np = self.root.attachNewNode(body)
        np.setPos(*center)
        np.setHpr(*hpr)
        self.physics_world.attachRigidBody(body)
        self.static_bodies.append(body)
        return np

    # ------------------------------------------------------------------ vegetation
    def _add_pine(self, rng: random.Random, x: float, y: float, z: float = 0.0, scale: float = 1.0, snowless: bool = True):
        # Keep every tree trunk outside the drivable roadway. The decorative
        # tree cap near the road entrance is scattered independently of the
        # roadside rows, so some of its trees could otherwise land in a lane.
        if -600.0 <= y <= 72.0:
            road_x = forest_road_center_x(y) if y < -48.0 else 0.0
            # The supplied tree crowns are wider than the old conifer placeholders.
            # Keep their foliage beyond the road shoulder as well as their trunks.
            clearance = ROAD_TREE_TRUNK_CLEARANCE
            if abs(x - road_x) < clearance:
                side = -1.0 if x < road_x else 1.0
                if abs(x - road_x) < 0.05:
                    side = rng.choice((-1.0, 1.0))
                x = road_x + side * clearance
        self._tree_idx += 1
        if self._tree_source is not None and self._tree_source_height > 0.01:
            target_height = rng.uniform(6.4, 15.6) * scale
            lod_node = LODNode(f"forest_tree_lod_{self._tree_idx}")
            lod = self._vegetation_lods.attachNewNode(lod_node)
            lod.setPos(x, y, z)
            lod.setHpr(rng.uniform(0.0, 360.0), rng.uniform(-2.4, 2.4), rng.uniform(-2.4, 2.4))

            detailed = lod.attachNewNode(f"realistic_tree_{self._tree_idx}")
            simple = lod.attachNewNode(f"block_tree_{self._tree_idx}")
            cubes = lod.attachNewNode(f"medium_cube_tree_{self._tree_idx}")
            lod_node.addSwitch(TREE_DETAIL_DISTANCE, 0.0)
            lod_node.addSwitch(260.0, TREE_DETAIL_DISTANCE)
            lod_node.addSwitch(10000000.0, 260.0)

            model = self._tree_source.copyTo(detailed)
            model.setScale(target_height / self._tree_source_height)
            detailed.flattenStrong()

            # Keep the old block-built evergreen silhouette as the distant LOD.
            far = MeshBuilder()
            trunk_h = target_height * rng.uniform(0.34, 0.42)
            trunk_w = target_height * rng.uniform(0.018, 0.027)
            top_shift = math.tan(math.radians(rng.uniform(-4.0, 4.0))) * trunk_h
            bark = shade(C_TRUNK, rng.uniform(0.8, 1.25))
            far.cylinder((0.0, 0.0, 0.0), trunk_w, trunk_w * 0.45, trunk_h, 6, bark, caps=False, smooth=True)
            tier_count = rng.randint(4, 5)
            base_z = trunk_h * 0.72
            span_h = target_height - base_z
            base_col = (rng.uniform(0.032, 0.052), rng.uniform(0.085, 0.135), rng.uniform(0.045, 0.068), 1.0)
            for tier in range(tier_count):
                fraction = tier / float(tier_count - 1)
                radius = (1.0 - fraction * 0.80) * target_height * rng.uniform(0.15, 0.20)
                tier_height = (span_h / tier_count) * rng.uniform(2.0, 2.4)
                tier_z = base_z + fraction * (span_h * 0.86)
                color_factor = 0.82 + 0.36 * fraction + rng.uniform(-0.06, 0.08)
                color = shade(base_col, color_factor)
                offset_x = top_shift * (tier_z / max(trunk_h, 0.01))
                far.cone(
                    (offset_x, 0.0, tier_z), radius, tier_height, 7, color,
                    tip_color=shade(base_col, color_factor * 1.18), cap=True,
                    smooth=False, r=rng.uniform(0.0, 16.0),
                )
            far.build(f"block_tree_mesh_{self._tree_idx}", simple, two_sided=False)
            block = MeshBuilder()
            block.box((0.0, 0.0, trunk_h * 0.5), (trunk_w * 1.7, trunk_w * 1.7, trunk_h), bark)
            for tier in range(4):
                width = target_height * (0.42 - tier * 0.085)
                height = target_height * 0.24
                zc = trunk_h + height * (0.48 + tier * 0.68)
                block.box((0.0, 0.0, zc), (width, width, height), shade(base_col, 0.82 + 0.13 * tier))
            block.build(f"medium_cube_tree_mesh_{self._tree_idx}", cubes, two_sided=False)
            return

        mb = self._foliage
        h = rng.uniform(6.4, 15.6) * scale
        trunk_h = h * rng.uniform(0.30, 0.42)
        tw = h * rng.uniform(0.018, 0.027)
        lean_h = rng.uniform(-6.0, 6.0)
        lean_p = rng.uniform(-4.0, 4.0)
        top_shift = math.tan(math.radians(lean_h)) * trunk_h
        # trunk: slightly tapered, matte bark colour
        bark = shade(C_TRUNK, rng.uniform(0.8, 1.25))
        mb.cylinder((x, y, z), tw, tw * 0.45, trunk_h, 6, bark, h=lean_h, p=lean_p, caps=False, smooth=True)
        # stacked drooping conifer tiers
        tiers = rng.randint(5, 7)
        base_z = trunk_h * 0.72
        span_h = h - base_z
        base_col = (rng.uniform(0.032, 0.052), rng.uniform(0.085, 0.135), rng.uniform(0.045, 0.068), 1.0)
        for t in range(tiers):
            frac = t / float(tiers - 1)
            r = (1.0 - frac * 0.80) * h * rng.uniform(0.15, 0.20)
            th = (span_h / tiers) * rng.uniform(2.2, 2.7)
            tz = base_z + frac * (span_h * 0.86)
            # alternate tier colours brighter toward tips for readable silhouettes
            f = 0.82 + 0.36 * frac + rng.uniform(-0.06, 0.08)
            col = shade(base_col, f)
            ox = top_shift * (tz / max(trunk_h, 0.01))
            mb.cone((x + ox, y, z + tz), r, th, 9, col, tip_color=shade(base_col, f * 1.18), cap=True, smooth=False, r=rng.uniform(0.0, 16.0))

    def _add_bush(self, rng: random.Random, x: float, y: float, z: float = 0.0, scale: float = 1.0, quality_parent=None):
        self._bush_idx += 1
        bush_scale = scale * BUSH_SIZE_MULTIPLIER
        if self._bush_source is not None and self._bush_source_height > 0.01:
            target_height = rng.uniform(0.55, 1.15) * bush_scale
            lod_node = LODNode(f"forest_bush_lod_{self._bush_idx}")
            lod = (quality_parent or self._vegetation_lods).attachNewNode(lod_node)
            lod.setPos(x, y, z)
            lod.setH(rng.uniform(0.0, 360.0))

            detailed = lod.attachNewNode(f"realistic_bush_{self._bush_idx}")
            simple = lod.attachNewNode(f"block_bush_{self._bush_idx}")
            cubes = lod.attachNewNode(f"medium_cube_bush_{self._bush_idx}")
            lod_node.addSwitch(TREE_DETAIL_DISTANCE, 0.0)
            lod_node.addSwitch(260.0, TREE_DETAIL_DISTANCE)
            lod_node.addSwitch(10000000.0, 260.0)

            model = self._bush_source.copyTo(detailed)
            model.setScale(target_height / self._bush_source_height)
            bounds = model.getTightBounds(detailed)
            if bounds is not None:
                minimum, maximum = bounds
                old_pos = model.getPos(detailed)
                model.setPos(
                    detailed,
                    old_pos.x - (minimum.x + maximum.x) * 0.5,
                    old_pos.y - (minimum.y + maximum.y) * 0.5,
                    old_pos.z - minimum.z,
                )
            detailed.flattenStrong()

            # Distant bush LOD keeps the old low-poly clustered-sphere look.
            far = MeshBuilder()
            g = rng.uniform(0.085, 0.15)
            base = (g * 0.62, g, g * 0.50, 1.0)
            for _ in range(rng.randint(2, 4)):
                radius = rng.uniform(0.45, 0.85) * bush_scale
                ox = rng.uniform(-0.7, 0.7) * bush_scale
                oy = rng.uniform(-0.6, 0.6) * bush_scale
                far.sphere(
                    (ox, oy, radius * 0.55), radius,
                    shade(base, rng.uniform(0.82, 1.15)),
                    segments=7, rings=4, scale=(1.15, 1.0, 0.75), smooth=False,
                )
            far.build(f"block_bush_mesh_{self._bush_idx}", simple, two_sided=False)
            block = MeshBuilder()
            for _ in range(3):
                width = rng.uniform(0.48, 0.86) * bush_scale
                height = rng.uniform(0.42, 0.72) * bush_scale
                center = (rng.uniform(-0.3, 0.3) * bush_scale, rng.uniform(-0.22, 0.22) * bush_scale, height * 0.5)
                block.box(center, (width, width * rng.uniform(0.72, 1.0), height), shade(base, rng.uniform(0.85, 1.16)))
            block.build(f"medium_cube_bush_mesh_{self._bush_idx}", cubes, two_sided=False)
            return

        mb = self._foliage if quality_parent is None else MeshBuilder()
        g = rng.uniform(0.085, 0.15)
        base = (g * 0.62, g, g * 0.50, 1.0)
        for k in range(rng.randint(2, 4)):
            r = rng.uniform(0.45, 0.85) * bush_scale
            ox = rng.uniform(-0.7, 0.7) * bush_scale if k else 0.0
            oy = rng.uniform(-0.6, 0.6) * bush_scale if k else 0.0
            mb.sphere((x + ox, y + oy, z + r * 0.55), r, shade(base, rng.uniform(0.82, 1.15)), segments=7, rings=4, scale=(1.15, 1.0, 0.75), smooth=False)
        if quality_parent is not None:
            mb.build(f"very_good_extra_bush_mesh_{self._bush_idx}", quality_parent, two_sided=False)

    def _add_grass_tuft(self, rng: random.Random, x: float, y: float, z: float = 0.0):
        g = rng.uniform(0.09, 0.17)
        for _ in range(rng.randint(3, 5)):
            ox, oy = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
            h = rng.uniform(0.22, 0.5)
            r = rng.uniform(0.035, 0.07)
            self._tufts.cone((x + ox, y + oy, z), r, h, 4, (g * 0.72, g * 1.05, g * 0.42, 1.0), p=rng.uniform(-14, 14), r=rng.uniform(0, 360), smooth=False, tip_color=(g * 0.95, g * 1.2, g * 0.5, 1.0))

    # ------------------------------------------------------------------ neighbour houses
    def _build_neighbor_house(self, name: str, pos: tuple, body_color: tuple, roof_color: tuple, size: tuple, style: str = "gable", trim=(0.78, 0.76, 0.70, 1.0)):
        """Detailed exterior-only neighbouring house, distinct per lot (not a clone of ours)."""
        sx, sy, sz = size
        mb = MeshBuilder()
        # foundation slightly wider
        mb.box((0.0, 0.0, 0.18), (sx + 0.25, sy + 0.25, 0.36), (0.30, 0.29, 0.28, 1.0))
        mb.box((0.0, 0.0, 0.36 + sz * 0.5), (sx, sy, sz), body_color)
        # corner trims
        for cxx in (-sx * 0.5, sx * 0.5):
            for cyy in (-sy * 0.5, sy * 0.5):
                mb.box((cxx, cyy, 0.36 + sz * 0.5), (0.14, 0.14, sz), trim)
        # gable / hip roof as two sloped thick slabs
        ridge_h = 1.75 if style == "gable" else 1.35
        half = sx * 0.5 + 0.45
        slope_len = math.hypot(half, ridge_h)
        angle = math.degrees(math.atan2(ridge_h, half))
        roof_z = 0.36 + sz + ridge_h * 0.5
        for side in (-1.0, 1.0):
            mb.box((side * half * 0.5, 0.0, roof_z), (slope_len, sy + 0.7, 0.16), roof_color, r=side * angle)
        # gable end triangles
        for ey in (-sy * 0.5 - 0.01, sy * 0.5 + 0.01):
            mb.face([(-sx * 0.5, ey, 0.36 + sz), (sx * 0.5, ey, 0.36 + sz), (0.0, ey, 0.36 + sz + ridge_h - 0.05)], body_color, double=True)
        # fascia
        mb.box((0.0, 0.0, 0.36 + sz + 0.04), (sx + 0.2, sy + 0.2, 0.12), trim)
        # chimney
        mb.box((-sx * 0.22, sy * 0.22, 0.36 + sz + ridge_h * 0.75), (0.55, 0.55, 1.5), (0.32, 0.20, 0.17, 1.0))

        # facade facing East (+X): front door, porch, framed windows
        fx = sx * 0.5
        mb.box((fx + 0.04, 0.0, 1.55), (0.10, 1.02, 2.15), (0.20, 0.13, 0.09, 1.0))
        mb.box((fx + 0.09, 0.0, 1.55), (0.05, 0.82, 1.25), (0.33, 0.23, 0.17, 1.0))
        mb.box((fx + 0.125, 0.28, 1.48), (0.05, 0.07, 0.18), (0.75, 0.62, 0.28, 1.0))
        # porch slab, posts and small awning
        mb.box((fx + 0.85, 0.0, 0.16), (1.7, 2.5, 0.32), (0.36, 0.34, 0.31, 1.0))
        mb.box((fx + 1.45, 0.0, 0.08), (0.5, 1.8, 0.16), (0.33, 0.31, 0.29, 1.0))
        for py in (-1.15, 1.15):
            mb.box((fx + 1.6, py, 1.45), (0.14, 0.14, 2.3), trim)
        mb.box((fx + 0.95, 0.0, 2.72), (2.05, 2.8, 0.14), roof_color, r=-6.0)
        # windows: lower + upper rows with frames, sills and warm curtains/glow
        rows = [(1.72, 1.30)] + ([(4.55, 1.20)] if sz > 4.6 else [])
        for wz, wh in rows:
            for wy in (-sy * 0.30, sy * 0.30):
                if wz < 2.0 and abs(wy) < 1.2:
                    continue
                mb.box((fx + 0.03, wy, wz), (0.08, 1.24, wh + 0.16), trim)
                mb.box((fx + 0.075, wy, wz), (0.04, 1.06, wh - 0.06), (0.09, 0.13, 0.18, 1.0))
                # mullions
                mb.box((fx + 0.10, wy, wz), (0.03, 0.045, wh - 0.08), trim)
                mb.box((fx + 0.10, wy, wz), (0.03, 1.04, 0.045), trim)
                mb.box((fx + 0.09, wy, wz - wh * 0.5 - 0.10), (0.18, 1.40, 0.08), trim)
                # side-wall windows too
            for wx in (-sx * 0.24, sx * 0.24):
                mb.box((wx, -sy * 0.5 - 0.04, wz), (1.20, 0.08, wh + 0.14), trim)
                mb.box((wx, -sy * 0.5 - 0.08, wz), (1.02, 0.04, wh - 0.04), (0.09, 0.13, 0.18, 1.0))
                mb.box((wx, sy * 0.5 + 0.04, wz), (1.20, 0.08, wh + 0.14), trim)
                mb.box((wx, sy * 0.5 + 0.08, wz), (1.02, 0.04, wh - 0.04), (0.09, 0.13, 0.18, 1.0))

        if style == "dormer":
            mb.box((sx * 0.10, 0.0, 0.36 + sz + 1.05), (1.8, 1.9, 1.55), body_color)
            mb.box((sx * 0.10 + 0.05, 0.0, 0.36 + sz + 1.10), (0.06, 1.1, 0.9), (0.09, 0.13, 0.18, 1.0))
            mb.box((sx * 0.10, 0.0, 0.36 + sz + 1.86), (2.1, 2.2, 0.14), roof_color, r=-24.0)
            for yy in (-0.95, 0.95):
                mb.face([(sx * 0.10 - 0.9, yy, 0.36 + sz + 1.8), (sx * 0.10 + 0.9, yy, 0.36 + sz + 1.8), (sx * 0.10, yy, 0.36 + sz + 2.4)], body_color, double=True)

        node = mb.build(name, self.root)
        node.setPos(*pos)

        # step + driveway to road
        make_boxmb(self.root, f"{name}_drive", (pos[0] + sx * 0.5 + 5.2, sy * 0.36, 0.022), (6.5, 3.6, 0.04), C_DRIVEWAY)
        self._add_collider(f"{name}_col", (sx + 0.4, sy + 0.4, sz + 2.2), (pos[0], pos[1], (sz + 2.2) * 0.5))

        # porch lamp + two softly glowing upper windows (optical warmth for dusk)
        for k, wy in enumerate((-sy * 0.30, sy * 0.30)):
            glow = make_boxmb(
                self.root, f"{name}_glow_{k}", (pos[0] + sx * 0.5 + 0.105, pos[1] + wy, 0.36 + 4.55 if sz > 4.6 else 1.72),
                (0.02, 0.96, 1.02 if sz > 4.6 else 1.12), (0.78, 0.58, 0.32, 1.0), light_off=True,
            )
            self.neighbor_glow.append(glow)
        lamp = PointLight(f"{name}_porch_light")
        lamp.setColor((0.75, 0.56, 0.34, 1.0))
        lamp.setAttenuation((1.0, 0.22, 0.06))
        lnp = self.root.attachNewNode(lamp)
        lnp.setPos(pos[0] + sx * 0.5 + 0.9, pos[1], 2.45)
        self.root.setLight(lnp)
        self.exterior_lights.append(lnp)

    def set_neighbor_lights(self, on: bool):
        for lnp in self.exterior_lights:
            if on:
                self.root.setLight(lnp)
            else:
                self.root.clearLight(lnp)
        for g in self.neighbor_glow:
            g.setColor(*((0.78, 0.58, 0.32, 1.0) if on else (0.05, 0.06, 0.08, 1.0)))

    # ------------------------------------------------------------------ build
    def set_graphics_quality(self, quality: int):
        """Set the supplied vegetation detail range; keep lightweight block LODs farther away."""
        self.graphics_quality = max(0, min(2, int(quality)))
        if self.graphics_quality == 2:
            self._very_good_extra_bushes.show()
        else:
            self._very_good_extra_bushes.hide()
        if self.graphics_quality == 0:
            detail_distance, block_distance, cull_distance = 0.05, 0.10, 0.0
        else:
            detail_distance, block_distance, cull_distance = settings.VEGETATION_LOD_DISTANCES[self.graphics_quality]
        for lod in self._vegetation_lods.findAllMatches("**/+LODNode"):
            node = lod.node()
            node.clearSwitches()
            node.addSwitch(detail_distance, 0.0)
            node.addSwitch(block_distance, detail_distance)
            # The last child is a low-poly silhouette. Its out distance is a
            # true cull boundary, so trees and bushes beyond it submit no mesh.
            node.addSwitch(cull_distance if settings.VEGETATION_CULLING_ENABLED else 10000000.0, block_distance)

    def build(self):
        rng = random.Random(61202)

        # -------------------- WIDE BASE TERRAIN --------------------
        self._add_ground_box("world_ground_base", (190.0, 730.0, 0.24), (5.0, -260.0, -0.16), C_FOREST_GROUND)
        # layered lawn strips around the residential lots
        make_boxmb(self.root, "residential_lawn", (-21.0, 0.0, -0.035), (36.0, 104.0, 0.05), C_LAWN)
        make_boxmb(self.root, "lawn_front_edge", (-3.9, 0.0, -0.030), (1.2, 104.0, 0.06), (0.12, 0.16, 0.08, 1.0))
        make_boxmb(self.root, "forest_floor_edge", (6.0, -12.0, -0.030), (5.0, 86.0, 0.07), (0.075, 0.085, 0.055, 1.0))

        # -------------------- RESIDENTIAL ROAD (X = 0, Y = -48 .. +90) --------------------
        res_len = 138.0
        res_mid_y = (-48.0 + 90.0) * 0.5
        self._add_ground_box("res_shoulder", (10.8, res_len, 0.05), (0.0, res_mid_y, -0.04), C_SHOULDER)
        self._add_ground_box("res_asphalt", (8.4, res_len, 0.06), (0.0, res_mid_y, -0.02), C_ASPHALT)
        y = -44.0
        while y < 86.0:
            self._road_detail.box((0.0, y, 0.014), (0.14, 2.2, 0.015), C_LINE)
            y += 5.4
        # thin edge lines
        for ex in (-3.95, 3.95):
            self._road_detail.box((ex, res_mid_y, 0.013), (0.08, res_len - 2.0, 0.012), (0.42, 0.42, 0.40, 1.0))

        # -------------------- OUR DRIVEWAY & FRONT WALKWAY --------------------
        # Residential asphalt spans X in [-4.20, +4.20]; driveway meets its west edge.
        make_boxmb(self.root, "our_driveway", (-6.10, 5.90, -0.005), (3.80, 4.40, 0.05), C_DRIVEWAY)
        make_boxmb(self.root, "our_driveway_apron", (-4.38, 5.90, -0.008), (0.36, 4.90, 0.045), (0.19, 0.18, 0.16, 1.0))
        make_boxmb(self.root, "our_walkway", (-5.60, -0.10, -0.004), (4.80, 1.80, 0.05), C_DRIVEWAY)
        # walkway stepping-stone seams + small garden beds beside the porch
        for k in range(6):
            self._road_detail.box((-3.9 - k * 0.78, -0.10, 0.024), (0.04, 1.78, 0.012), (0.14, 0.14, 0.15, 1.0))
        for gy in (-2.2, 1.5):
            make_boxmb(self.root, f"garden_bed_{gy}", (-5.4, gy, 0.02), (5.0, 1.4, 0.10), (0.10, 0.075, 0.055, 1.0))
            for _ in range(7):
                self._add_bush(rng, -5.4 + rng.uniform(-2.2, 2.2), gy + rng.uniform(-0.45, 0.45), 0.05, scale=0.5)
        # refuse bins at the road edge near the driveway (residential detail)
        for i, by in enumerate((9.4, 10.2)):
            make_boxmb(self.root, f"bin_{i}", (-4.0, by, 0.52), (0.58, 0.62, 1.02), (0.08, 0.20, 0.13, 1.0) if i == 0 else (0.10, 0.12, 0.20, 1.0))
            make_boxmb(self.root, f"bin_lid_{i}", (-4.0, by, 1.07), (0.64, 0.68, 0.08), (0.05, 0.06, 0.07, 1.0))
        make_boxmb(self.root, "mailbox_post", (-4.2, -2.6, 0.55), (0.10, 0.10, 1.10), (0.20, 0.17, 0.13, 1.0))
        make_boxmb(self.root, "mailbox_box", (-4.2, -2.6, 1.16), (0.28, 0.50, 0.24), (0.12, 0.14, 0.17, 1.0))

        # -------------------- CURVED FOREST ROAD (Y = -600 .. -48, NO streetlights) --------------------
        seg_len = 14.0
        y_curr = -48.0
        seg_i = 0
        while y_curr > -600.0:
            y_next = y_curr - seg_len
            x0 = forest_road_center_x(y_curr)
            x1 = forest_road_center_x(y_next)
            mx = (x0 + x1) * 0.5
            my = (y_curr + y_next) * 0.5
            actual_len = math.hypot(x1 - x0, y_curr - y_next) + 1.4
            heading = math.degrees(math.atan2(x0 - x1, y_curr - y_next))
            # H rotates around Panda's Z-up vertical axis. Roll was tilting these
            # road slabs out of plane and creating visible gaps/triangular overlaps.
            road_hpr = (-heading, 0.0, 0.0)
            self._add_ground_box(f"forest_shoulder_{seg_i}", (10.8, actual_len, 0.05), (mx, my, -0.04), C_SHOULDER, hpr=road_hpr)
            self._add_ground_box(f"forest_asphalt_{seg_i}", (8.2, actual_len, 0.06), (mx, my, -0.02), C_ASPHALT, hpr=road_hpr)
            if seg_i % 2 == 0:
                self._road_detail.box((mx, my, 0.016), (0.14, 2.3, 0.015), C_LINE, h=-heading)
            # edge lines along the forest road
            for ex in (-3.86, 3.86):
                self._road_detail.box((mx + ex * math.cos(math.radians(-heading)), my + ex * math.sin(math.radians(-heading)), 0.015), (0.07, actual_len - 0.3, 0.012), (0.36, 0.36, 0.35, 1.0), h=-heading)

            # Dense trees on BOTH sides of the curved forest road
            for side in (-1.0, 1.0):
                tree_y = my + rng.uniform(-4.0, 4.0)
                self._add_pine(rng, forest_road_center_x(tree_y) + side * rng.uniform(7.0, 10.0), tree_y, scale=rng.uniform(0.95, 1.2))
                tree_y = my + rng.uniform(-4.5, 4.5)
                self._add_pine(rng, forest_road_center_x(tree_y) + side * rng.uniform(11.0, 17.0), tree_y, scale=rng.uniform(0.9, 1.3))
                if rng.random() < 0.85:
                    tree_y = my + rng.uniform(-4.0, 4.0)
                    self._add_pine(rng, forest_road_center_x(tree_y) + side * rng.uniform(17.0, 24.0), tree_y, scale=rng.uniform(0.85, 1.25))
                # Fill the wider forest beyond the roadside tree rows. All of
                # these trees retain the existing supplied-model/block LODs.
                outer_y = my + rng.uniform(-5.0, 5.0)
                self._add_pine(rng, forest_road_center_x(outer_y) + side * rng.uniform(27.0, 40.0),
                               outer_y, scale=rng.uniform(0.8, 1.25))
                if seg_i % 2 == 0:
                    deep_y = my + rng.uniform(-5.0, 5.0)
                    self._add_pine(rng, forest_road_center_x(deep_y) + side * rng.uniform(42.0, 59.0),
                                   deep_y, scale=rng.uniform(0.85, 1.3))
                if seg_i % 4 == 0:
                    back_y = my + rng.uniform(-5.0, 5.0)
                    self._add_pine(rng, forest_road_center_x(back_y) + side * rng.uniform(62.0, 84.0),
                                   back_y, scale=rng.uniform(0.85, 1.3))
                if rng.random() < 0.85:
                    bush_y = my + rng.uniform(-4.0, 4.0)
                    self._add_bush(rng, forest_road_center_x(bush_y) + side * rng.uniform(4.8, 6.2), bush_y, scale=rng.uniform(0.8, 1.2))
                for _ in range(2):
                    grass_y = my + rng.uniform(-5.0, 5.0)
                    self._add_grass_tuft(rng, forest_road_center_x(grass_y) + side * rng.uniform(3.9, 5.2), grass_y)
            y_curr = y_next
            seg_i += 1

        # -------------------- 2 DISTINCT NEIGHBORING HOUSES (LEFT SIDE) --------------------
        # Lot 1 — South Neighbor: pale clapboard, low gable, 2-story.
        self._build_neighbor_house(
            "neighbor_south", pos=(-17.0, -27.0, 0.0),
            body_color=(0.52, 0.50, 0.43, 1.0), roof_color=(0.17, 0.155, 0.145, 1.0),
            size=(9.4, 10.6, 5.5), style="gable", trim=(0.82, 0.80, 0.74, 1.0),
        )
        # Lot 3 — North Neighbor: muted sage siding with dormer and covered porch.
        self._build_neighbor_house(
            "neighbor_north", pos=(-17.4, 28.2, 0.0),
            body_color=(0.31, 0.37, 0.34, 1.0), roof_color=(0.13, 0.14, 0.165, 1.0),
            size=(10.6, 9.6, 5.8), style="dormer", trim=(0.80, 0.80, 0.76, 1.0),
        )

        # -------------------- TREES BETWEEN HOUSES (VISIBLE FROM 1F HALL WINDOW) --------------------
        for py_band in ((-18.5, -10.0), (10.4, 20.8)):
            for _ in range(12):
                self._add_pine(rng, rng.uniform(-24.0, -6.4), rng.uniform(*py_band), scale=rng.uniform(0.85, 1.2))
                if rng.random() < 0.8:
                    self._add_bush(rng, rng.uniform(-17.0, -5.2), rng.uniform(*py_band), scale=rng.uniform(0.8, 1.15))

        # Add a tree belt behind the neighboring lots to widen the western
        # forest edge without putting trunks through their house footprints.
        for y_band in range(-36, 61, 8):
            for _ in range(2):
                self._add_pine(rng, rng.uniform(-58.0, -31.0), y_band + rng.uniform(-3.0, 3.0),
                               scale=rng.uniform(0.85, 1.3))

        # -------------------- DENSE RIGHT-SIDE FOREST (EAST +X) --------------------
        fy = -46.0
        while fy < 88.0:
            self._add_pine(rng, rng.uniform(5.4, 8.8), fy + rng.uniform(-2.0, 2.0), scale=rng.uniform(0.95, 1.25))
            self._add_pine(rng, rng.uniform(9.6, 17.0), fy + rng.uniform(-2.5, 2.5), scale=rng.uniform(0.9, 1.3))
            if rng.random() < 0.7:
                self._add_pine(rng, rng.uniform(18.0, 34.0), fy + rng.uniform(-3.0, 3.0), scale=rng.uniform(0.9, 1.3))
            if rng.random() < 0.85:
                self._add_bush(rng, rng.uniform(4.4, 6.0), fy + rng.uniform(-2.4, 2.4), scale=rng.uniform(0.8, 1.25))
            if int((fy + 46.0) / 4.6) % 2 == 0:
                # Extend the residential forest beyond its near roadside band.
                self._add_pine(rng, rng.uniform(38.0, 86.0), fy + rng.uniform(-2.8, 2.8),
                               scale=rng.uniform(0.85, 1.3))
            for _ in range(2):
                self._add_grass_tuft(rng, rng.uniform(4.0, 5.2), fy + rng.uniform(-2.5, 2.5))
            fy += 4.6

        # scattered undergrowth deeper in the forest
        for _ in range(70):
            self._add_bush(rng, rng.uniform(6.5, 26.0), rng.uniform(-44.0, 86.0), scale=rng.uniform(0.9, 1.5))

        # Very Good adds extra undergrowth while sharing the same supplied-model
        # near LOD and lightweight far LOD used by the regular bushes.
        extra_rng = random.Random(61203)
        for _ in range(48):
            self._add_bush(
                extra_rng, extra_rng.uniform(6.8, 25.0), extra_rng.uniform(-44.0, 86.0),
                scale=extra_rng.uniform(0.75, 1.25), quality_parent=self._very_good_extra_bushes,
            )
        for _ in range(32):
            y = extra_rng.uniform(-590.0, -55.0)
            road_x = forest_road_center_x(y)
            side = extra_rng.choice((-1.0, 1.0))
            self._add_bush(
                extra_rng, road_x + side * extra_rng.uniform(5.4, 9.5), y,
                scale=extra_rng.uniform(0.75, 1.15), quality_parent=self._very_good_extra_bushes,
            )

        # Tree cap behind back yards so horizons look deep & isolated
        for _ in range(46):
            self._add_pine(rng, rng.uniform(-46.0, -27.0), rng.uniform(-44.0, 58.0), scale=rng.uniform(0.9, 1.3))
        for _ in range(18):
            self._add_pine(rng, rng.uniform(-24.0, 2.0), rng.uniform(40.0, 70.0), scale=rng.uniform(0.9, 1.2))
        # southern tree cap beyond the forest road start (offscreen backdrop)
        for _ in range(24):
            self._add_pine(rng, rng.uniform(-26.0, 34.0), rng.uniform(-66.0, -42.0), scale=rng.uniform(0.9, 1.25))

        if self._tree_source is not None:
            self._tree_source.removeNode()
            self._tree_source = None
        if self._bush_source is not None:
            self._bush_source.removeNode()
            self._bush_source = None

        # Build merged meshes (few draw calls for the undergrowth and road)
        self._foliage.build("world_foliage_merged", self.root, two_sided=False)
        self._tufts.build("world_grass_merged", self.root, two_sided=False)
        self._road_detail.build("world_road_markings_merged", self.root, two_sided=False, light_off=False)

    def cleanup(self):
        for lnp in self.exterior_lights:
            self.root.clearLight(lnp)
        self.exterior_lights.clear()
        for body in self.static_bodies:
            self.physics_world.removeRigidBody(body)
        self.static_bodies.clear()
        self.root.removeNode()
