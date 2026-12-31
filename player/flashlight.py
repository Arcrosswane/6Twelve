"""Toggleable first-person flashlight with a soft, compact beam."""

from panda3d.core import PerspectiveLens, Spotlight

from config import settings
from tools.asset_pipeline import load_model_or_none


class Flashlight:
    def __init__(self, base):
        self.base = base
        self.enabled = False
        self.graphics_quality = 1
        self.intensity_scale = 1.0  # Adjustable via [ / ] keys (0.3 .. 2.0)

        self.light = Spotlight("player_flashlight")
        self.light.setAttenuation((1.0, 0.012, 0.0012))
        self.light.setExponent(settings.FLASHLIGHT_EXPONENT)
        lens = PerspectiveLens()
        lens.setFov(settings.FLASHLIGHT_FOV)
        lens.setNearFar(settings.FLASHLIGHT_NEAR, settings.FLASHLIGHT_FAR)
        self.light.setLens(lens)
        # A compact shadow map lets the torch beam cast clear nearby shadows
        # while keeping its per-frame render cost modest on integrated GPUs.

        self.np = self.base.camera.attachNewNode(self.light)
        # The beam follows the camera's center ray at every distance.
        self.np.setPos(0.0, 0.0, 0.0)
        self.np.setHpr(0.0, 0.0, 0.0)

        # Blender-authored torch sits in the lower-right of the view and aims
        # into the center of the flashlight glow.
        self.model = load_model_or_none(self.base.loader, "assets/models/props/torch.glb")
        self.torch_mount = self.base.camera.attachNewNode("torch_mount")
        self.torch_mount.setPos(0.62, 1.23, -0.48)
        self.torch_mount.lookAt(0.0, 3.0, 0.0)
        if self.model is not None:
            self.model.reparentTo(self.torch_mount)
            self.model.setPos(0.0, 0.0, 0.0)
            # Panda loads the barrel along local Y, with the lens at the -Y
            # end. Turn the model around so that lens follows the mount aim.
            self.model.setHpr(180.0, 0.0, 0.0)
            # The supplied GLB is authored at a very small imported scale;
            # enlarge it enough to read clearly in the first-person view.
            self.model.setScale(0.065)
            self.model.setDepthTest(False)
            self.model.setDepthWrite(False)
            self.model.setBin("fixed", 100)
            self.model.setTwoSided(True)
            self.model.setLightOff()
        else:
            raise RuntimeError("Could not load the supplied assets/models/props/torch.glb")
        self.torch_mount.hide()
        self._apply_color()
        self.set_enabled(settings.FLASHLIGHT_START_ON)

    def _apply_color(self):
        r, g, b, a = settings.FLASHLIGHT_COLOR
        s = self.intensity_scale
        self.light.setColor((r * s, g * s, b * s, a))

    def adjust_intensity(self, delta: float):
        self.intensity_scale = max(0.3, min(2.0, self.intensity_scale + delta))
        self._apply_color()

    def toggle(self):
        self.set_enabled(not self.enabled)

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        if enabled:
            if self.graphics_quality == 0:
                self.light.setShadowCaster(False)
            else:
                size = 512 if self.graphics_quality == 1 else 1024
                self.light.setShadowCaster(True, size, size)
            self.base.render.setLight(self.np)
            self.torch_mount.show()
        else:
            self.light.setShadowCaster(False)
            self.base.render.clearLight(self.np)
            self.torch_mount.hide()

    def set_graphics_quality(self, quality: int):
        self.graphics_quality = max(0, min(2, int(quality)))
        if self.enabled:
            if self.graphics_quality == 0:
                self.light.setShadowCaster(False)
            else:
                size = 512 if self.graphics_quality == 1 else 1024
                self.light.setShadowCaster(True, size, size)
