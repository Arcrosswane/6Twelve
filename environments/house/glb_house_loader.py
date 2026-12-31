"""Load a Blender-exported house GLB and optionally build static Bullet collision."""

from typing import Optional

from panda3d.bullet import BulletRigidBodyNode, BulletTriangleMesh, BulletTriangleMeshShape
from panda3d.core import GeomNode, NodePath, TransformState

from tools.asset_pipeline import load_model_or_none, measure_bounds


class GLBHouseLoader:
    """Loads, calibrates, and optionally collides a house GLB."""

    def __init__(
        self,
        parent: NodePath,
        loader,
        physics_world=None,
        glb_path: str = "assets/source/home.glb",
        pos: tuple = (0.0, 0.0, 0.0),
        hpr: tuple = (0.0, 0.0, 0.0),
        scale: float = 1.0,
        target_height: Optional[float] = None,
        ground_z: float = 0.0,
        enable_collision: bool = False,
        max_collision_tris: int = 120_000,
        root_pos: tuple = (0.0, 0.0, 0.0),
        root_hpr: tuple = (0.0, 0.0, 0.0),
    ):
        self.parent = parent
        self.loader = loader
        self.physics_world = physics_world
        self.glb_path = glb_path
        self.pos = pos
        self.hpr = hpr
        self.scale = scale
        self.target_height = target_height
        self.ground_z = ground_z
        self.enable_collision = enable_collision
        self.max_collision_tris = max_collision_tris
        self.root_pos = root_pos
        self.root_hpr = root_hpr

        self.root: Optional[NodePath] = None
        self.collision_bodies = []

    def load(self) -> bool:
        """Load the selected GLB cleanly. Returns True on success, False if it is missing or invalid."""
        np = load_model_or_none(self.loader, self.glb_path, scale=self.scale, hpr=self.hpr)
        if np is None or np.isEmpty():
            print(f"[GLBHouseLoader] Could not load '{self.glb_path}'. Keeping fallback house.")
            return False

        self.root = self.parent.attachNewNode("glb_house_root")
        self.root.setPos(*self.root_pos)
        self.root.setHpr(*self.root_hpr)
        np.reparentTo(self.root)
        np.setTwoSided(False)

        # Optional target height calibration
        if self.target_height is not None:
            b = measure_bounds(np, self.root)
            if b is not None:
                cur_h = b[1].z - b[0].z
                if cur_h > 0.01:
                    np.setScale(np.getScale() * (self.target_height / cur_h))

        # Snap lowest point flush to ground_z at desired (x, y)
        np.setPos(self.pos[0], self.pos[1], 0.0)
        b = measure_bounds(np, self.root)
        if b is not None:
            mn, mx = b
            np.setZ(self.ground_z - mn.z)
            print(
                f"[GLBHouseLoader] Loaded '{self.glb_path}' | "
                f"Size: {mx.x - mn.x:.2f} x {mx.y - mn.y:.2f} x {mx.z - mn.z:.2f} m"
            )
        else:
            np.setZ(self.ground_z)

        if self.enable_collision and self.physics_world is not None:
            self._build_static_collision(np)

        return True

    def _build_static_collision(self, model_np: NodePath):
        """Build a lightweight static BulletTriangleMesh from visible GeomNodes."""
        tri_mesh = BulletTriangleMesh()
        tri_count = 0

        for geom_np in model_np.findAllMatches("**/+GeomNode"):
            geom_node: GeomNode = geom_np.node()
            ts: TransformState = geom_np.getTransform(self.root)
            for i in range(geom_node.getNumGeoms()):
                geom = geom_node.getGeom(i)
                if geom is None:
                    continue
                for j in range(geom.getNumPrimitives()):
                    prim = geom.getPrimitive(j)
                    tri_count += prim.getNumPrimitives()
                if tri_count > self.max_collision_tris:
                    print(
                        f"[GLBHouseLoader] Aborting auto-collision: exceeds "
                        f"max_collision_tris ({self.max_collision_tris:,}). "
                        "Use simplified collision meshes for Radeon iGPU performance."
                    )
                    return
                tri_mesh.addGeom(geom, True, ts)

        if tri_count == 0:
            print("[GLBHouseLoader] No triangles found for static collision.")
            return

        shape = BulletTriangleMeshShape(tri_mesh, dynamic=False)
        body = BulletRigidBodyNode("glb_house_static_col")
        body.setMass(0.0)
        body.addShape(shape)
        self.root.attachNewNode(body)
        self.physics_world.attachRigidBody(body)
        self.collision_bodies.append(body)
        print(f"[GLBHouseLoader] Static collision built ({tri_count:,} triangles).")

    def cleanup(self):
        if self.physics_world is not None:
            for body in self.collision_bodies:
                self.physics_world.removeRigidBody(body)
        self.collision_bodies.clear()
        if self.root is not None:
            self.root.removeNode()
            self.root = None
