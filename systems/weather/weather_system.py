"""Lightweight camera-anchored rain & fog system tuned for integrated Radeon GPUs."""

import random
from typing import Optional

from panda3d.core import LineSegs, NodePath


class WeatherSystem:
    """Cheap line-streak rain particles surrounding the active camera."""

    def __init__(self, base, lighting_sys, drop_count: int = 160):
        self.base = base
        self.lighting_sys = lighting_sys
        self.rain_enabled = False
        self.foggy = False
        self.drop_count = drop_count
        self.root = self.base.render.attachNewNode("weather_rain_root")
        self.root.setLightOff()
        self.root.setTransparency(1)
        self.root.hide()

        self._streaks_np: Optional[NodePath] = None
        self._build_rain_mesh()

    def _build_rain_mesh(self):
        rng = random.Random(612)
        segs = LineSegs("rain_streaks")
        segs.setThickness(1.0)
        segs.setColor(0.58, 0.65, 0.78, 0.38)

        for _ in range(self.drop_count):
            x = rng.uniform(-10.0, 10.0)
            y = rng.uniform(-10.0, 10.0)
            z = rng.uniform(-2.0, 10.0)
            length = rng.uniform(0.55, 1.05)
            segs.moveTo(x, y, z)
            segs.drawTo(x - 0.08, y, z - length)

        self._streaks_np = self.root.attachNewNode(segs.create())

    def toggle_rain(self) -> bool:
        self.set_rain(not self.rain_enabled)
        return self.rain_enabled

    def set_rain(self, enabled: bool):
        self.rain_enabled = enabled
        if enabled:
            self.root.show()
        else:
            self.root.hide()
        self._sync_fog()

    def toggle_fog(self) -> bool:
        self.foggy = not self.foggy
        self._sync_fog()
        return self.foggy

    def _sync_fog(self):
        boost = 0.0
        if self.rain_enabled:
            boost += 0.012
        if self.foggy:
            boost += 0.025
        self.lighting_sys.set_fog_boost(boost)

    def update(self, dt: float):
        if not self.rain_enabled or self._streaks_np is None:
            return
        cam_pos = self.base.camera.getPos(self.base.render)
        self.root.setPos(cam_pos.x, cam_pos.y, cam_pos.z)

        # Recycle falling streak block seamlessly
        z = self._streaks_np.getZ() - 18.0 * dt
        if z < -6.0:
            z += 8.0
        self._streaks_np.setZ(z)
