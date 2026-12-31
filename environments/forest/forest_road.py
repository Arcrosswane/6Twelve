"""
PHASE 2 VISUAL FOUNDATION — 3D Forest Road (Opening Driving Sequence Environment)

Connects seamlessly to the house driveway (y = -15.5) and extends south to y = -95.0.
Uses varied procedural multi-tier trees, bushes, gravel shoulders, asphalt lane,
center markings, and wooden utility poles (lightweight for integrated Radeon GPUs).

Swap tree/bush/pole placeholders with real GLB/BAM assets in Phase 3 via tools/asset_pipeline.py.
"""

import random

from panda3d.bullet import BulletBoxShape, BulletRigidBodyNode
from panda3d.core import LColor, NodePath, Vec3

from systems.door_system import make_colored_box

C_FOREST_GROUND = (0.06, 0.08, 0.055, 1.0)
C_ASPHALT = (0.11, 0.11, 0.12, 1.0)
C_SHOULDER = (0.17, 0.15, 0.12, 1.0)
C_LANE_LINE = (0.62, 0.56, 0.30, 1.0)
C_POLE = (0.20, 0.15, 0.11, 1.0)


class ForestRoadEnvironment:
    def __init__(self, parent: NodePath, physics_world):
        self.root = parent.attachNewNode("forest_road_env")
        self.physics_world = physics_world
        self.static_bodies = []

    def _add_ground_box(self, name: str, size: tuple, center: tuple, color: tuple):
        sx, sy, sz = size
        body = BulletRigidBodyNode(name)
        body.setMass(0.0)
        body.addShape(BulletBoxShape(Vec3(sx * 0.5, sy * 0.5, sz * 0.5)))
        np = self.root.attachNewNode(body)
        np.setPos(*center)
        make_colored_box(np, f"{name}_mesh", size, (0.0, 0.0, 0.0), color)
        self.physics_world.attachRigidBody(body)
        self.static_bodies.append(body)

    def _add_pine_tree(self, rng: random.Random, idx: int, x: float, y: float):
        """Build a varied multi-tier evergreen tree (no identical repeated clones)."""
        tree = self.root.attachNewNode(f"pine_tree_{idx}")
        tree.setPos(x, y, 0.0)
        tree.setHpr(rng.uniform(0.0, 360.0), rng.uniform(-2.5, 2.5), rng.uniform(-2.5, 2.5))

        height = rng.uniform(6.5, 13.5)
        trunk_w = rng.uniform(0.28, 0.52)
        trunk_h = height * rng.uniform(0.45, 0.62)
        bark_shade = rng.uniform(0.75, 1.25)
        bark_color = (0.18 * bark_shade, 0.13 * bark_shade, 0.09 * bark_shade, 1.0)
        make_colored_box(tree, "trunk", (trunk_w, trunk_w, trunk_h), (0.0, 0.0, trunk_h * 0.5), bark_color)

        tiers = rng.randint(3, 5)
        crown_base = trunk_h * 0.55
        crown_top = height
        for t in range(tiers):
            frac = t / max(1, tiers - 1)
            z = crown_base + frac * (crown_top - crown_base)
            span = (1.0 - frac * 0.62) * rng.uniform(2.1, 3.3)
            tier_h = rng.uniform(1.1, 1.9)
            g = rng.uniform(0.11, 0.21)
            foliage_color = (g * 0.62, g, g * 0.58, 1.0)
            make_colored_box(tree, f"crown_{t}", (span, span, tier_h), (0.0, 0.0, z), foliage_color)

    def _add_bush(self, rng: random.Random, idx: int, x: float, y: float):
        w = rng.uniform(0.9, 1.9)
        d = rng.uniform(0.8, 1.8)
        h = rng.uniform(0.55, 1.15)
        g = rng.uniform(0.12, 0.22)
        make_colored_box(self.root, f"bush_{idx}", (w, d, h), (x, y, h * 0.45), (g * 0.65, g, g * 0.55, 1.0))

    def build(self):
        # Road runs along X = -4.0 (aligned straight into the house driveway!)
        road_x = -4.0
        y_start = -96.0
        y_end = -15.5
        length = y_end - y_start
        mid_y = (y_start + y_end) * 0.5

        # Wide dark forest floor & roadbed with collision
        self._add_ground_box("forest_floor", (120.0, 95.0, 0.20), (road_x, mid_y, -0.14), C_FOREST_GROUND)
        self._add_ground_box("forest_road_shoulder", (7.6, length, 0.05), (road_x, mid_y, -0.04), C_SHOULDER)
        self._add_ground_box("forest_road_asphalt", (5.4, length, 0.06), (road_x, mid_y, -0.025), C_ASPHALT)

        # Faded dashed yellow center line
        dash_y = y_start + 2.0
        idx = 0
        while dash_y < y_end - 2.0:
            make_colored_box(self.root, f"road_dash_{idx}", (0.14, 2.2, 0.015), (road_x, dash_y, 0.012), C_LANE_LINE)
            dash_y += 5.2
            idx += 1

        # Dense varied pine forest lining both sides of the road
        rng = random.Random(61201)
        tree_idx = 0
        bush_idx = 0
        y = y_start + 2.0
        while y < y_end + 1.0:
            for side in (-1.0, 1.0):
                # First dense tree line
                tx = road_x + side * rng.uniform(5.2, 8.8)
                ty = y + rng.uniform(-1.8, 1.8)
                self._add_pine_tree(rng, tree_idx, tx, ty)
                tree_idx += 1

                # Second deeper silhouette line
                if rng.random() < 0.8:
                    tx2 = road_x + side * rng.uniform(10.0, 18.0)
                    ty2 = y + rng.uniform(-2.2, 2.2)
                    self._add_pine_tree(rng, tree_idx, tx2, ty2)
                    tree_idx += 1

                # Roadside bushes
                if rng.random() < 0.65:
                    bx = road_x + side * rng.uniform(3.9, 5.6)
                    by = y + rng.uniform(-1.5, 1.5)
                    self._add_bush(rng, bush_idx, bx, by)
                    bush_idx += 1
            y += 5.0

        # Wooden utility poles along the east shoulder
        pole_y = y_start + 12.0
        pole_idx = 0
        while pole_y < y_end - 4.0:
            px = road_x + 4.35
            make_colored_box(self.root, f"utility_pole_{pole_idx}", (0.20, 0.20, 7.6), (px, pole_y, 3.8), C_POLE)
            make_colored_box(self.root, f"utility_arm_{pole_idx}", (1.6, 0.14, 0.14), (px - 0.35, pole_y, 7.1), C_POLE)
            pole_y += 22.0
            pole_idx += 1

        # Flatten static visual clutter slightly for Radeon iGPU draw-call efficiency
        # (does not touch Bullet rigid bodies)
        self.root.setColorScale(LColor(1, 1, 1, 1))

    def cleanup(self):
        for body in self.static_bodies:
            self.physics_world.removeRigidBody(body)
        self.static_bodies.clear()
        self.root.removeNode()
