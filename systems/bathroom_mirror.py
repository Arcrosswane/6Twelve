"""A planar bathroom mirror rendered from the reflected player camera."""

from panda3d.core import BitMask32, CardMaker, TextureStage, TransparencyAttrib, Vec3


WORLD_CAMERA = BitMask32.bit(0)
MIRROR_CAMERA = BitMask32.bit(1)


class BathroomMirror:
    """Reflect the actual scene, including the player's animated avatar."""

    def __init__(
        self, base, house_root, floor_z=None, *, name="bathroom-mirror",
        plane_x=3.085, mirror_y=4.95, center_z=None,
        half_width=0.45, half_height=0.50,
        occluder_patterns=("**/int_f1_bath*", "**/tile_bath_vanity*", "**/bathroom_mirror_frame*"),
    ):
        self.base = base
        self.house_root = house_root
        self.plane_x = float(plane_x)
        self.mirror_y = float(mirror_y)
        self.center_z = float(center_z if center_z is not None else floor_z + 1.68)
        self.name = name
        self.buffer = base.win.makeTextureBuffer(f"{name}-buffer", 512, 512)
        self.buffer.setSort(-100)
        self.buffer.setClearColorActive(True)
        self.buffer.setClearColor(base.getBackgroundColor())
        self.camera = base.makeCamera(self.buffer, scene=base.render, lens=base.camLens, camName=f"{name}-reflection")
        self.camera.node().setCameraMask(MIRROR_CAMERA)
        base.cam.node().setCameraMask(WORLD_CAMERA)

        # These meshes lie between the virtual camera and the mirror plane.
        # Hide them from the reflection camera so the wall cannot block it.
        self.occluders = []
        for pattern in occluder_patterns:
            for node in house_root.findAllMatches(pattern):
                node.hide(MIRROR_CAMERA)
                self.occluders.append(node)

        card = CardMaker(f"{name}-surface")
        card.setFrame(-half_width, half_width, -half_height, half_height)
        self.surface = house_root.attachNewNode(card.generate())
        self.surface.setPos(self.plane_x - 0.006, self.mirror_y, self.center_z)
        self.surface.setH(-90)
        self.surface.projectTexture(TextureStage.getDefault(), self.buffer.getTexture(), self.camera)
        self.surface.setLightOff(1)
        self.surface.setShaderOff(1)
        self.surface.setTwoSided(True)
        self._quality = 2
        self._blue_surface = None
        self._highlight = None
        self._make_nonreflective_surface(half_width, half_height)
        # The reflection camera must never render its own mirror surface.
        self.surface.hide(MIRROR_CAMERA)
        self.update()
        self.task = base.taskMgr.add(self._update_task, f"{name}-update", sort=45)

    def _make_nonreflective_surface(self, half_width, half_height):
        card = CardMaker(f"{self.name}-blue-glass")
        card.setFrame(-half_width, half_width, -half_height, half_height)
        self._blue_surface = self.surface.attachNewNode(card.generate())
        self._blue_surface.setColor(0.34, 0.68, 0.86, 1.0)
        self._blue_surface.setLightOff(1)
        self._blue_surface.setShaderOff(1)
        self._blue_surface.setTwoSided(True)
        sheen = CardMaker(f"{self.name}-soft-sheen")
        sheen.setFrame(-half_width * 0.85, half_width * 0.85, half_height * 0.30, half_height * 0.55)
        self._highlight = self.surface.attachNewNode(sheen.generate())
        self._highlight.setColor(0.88, 0.95, 1.0, 0.32)
        self._highlight.setTransparency(TransparencyAttrib.MAlpha)
        self._highlight.setLightOff(1)
        self._highlight.setShaderOff(1)
        self._highlight.setTwoSided(True)
        self._blue_surface.hide()
        self._highlight.hide()

    def set_graphics_quality(self, quality):
        self._quality = max(0, min(2, int(quality)))
        # Good (1) uses a restrained blue mirror face; Very Good retains live reflection.
        if self._quality == 1:
            self.surface.hide()
            self._blue_surface.show()
            self._highlight.show()
            self.buffer.setActive(False)
        else:
            self.surface.show()
            self._blue_surface.hide()
            self._highlight.hide()

    def update(self):
        pos = self.base.camera.getPos(self.house_root)
        forward = self.house_root.getRelativeVector(self.base.camera, Vec3(0, 1, 0))
        up = self.house_root.getRelativeVector(self.base.camera, Vec3(0, 0, 1))
        pos.x = 2 * self.plane_x - pos.x
        forward.x = -forward.x
        up.x = -up.x
        self.camera.setPos(self.house_root, pos)
        self.camera.lookAt(self.house_root, pos + forward, up)

    def _update_task(self, task):
        pos = self.base.camera.getPos(self.house_root)
        active = (pos - Vec3(self.plane_x, self.mirror_y, self.center_z)).lengthSquared() < 100
        active = active and self._quality != 1
        self.buffer.setActive(active)
        if active:
            self.update()
        return task.cont

    def cleanup(self):
        self.base.taskMgr.remove(self.task)
        self.camera.removeNode()
        self.surface.removeNode()
        for node in self.occluders:
            node.show(MIRROR_CAMERA)
        self.base.graphicsEngine.removeWindow(self.buffer)
