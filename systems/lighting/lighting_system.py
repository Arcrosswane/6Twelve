"""Unified Daylight / Evening / Night lighting system (same world, zero duplicated maps)."""

from panda3d.core import AmbientLight, DirectionalLight, Fog

from config import settings


LIGHTING_PRESETS = {
    "night": {
        "label": "Night (Midnight)",
        "bg": (0.0035, 0.004, 0.0075, 1.0),
        "fog_color": (0.0035, 0.004, 0.0075),
        "fog_density": 0.045,
        # Very faint ambient fill keeps silhouettes readable while preserving
        # the dark night look in every night scene.
        "ambient": (0.015, 0.016, 0.022, 1.0),
        "key_color": (0.025, 0.034, 0.055, 1.0),
        "key_hpr": (38.0, -48.0, 0.0),
        "exterior_light_scale": 1.0,
        "interior_light_scale": 1.0,
    },
    "evening": {
        "label": "Evening (Dusk)",
        "bg": (0.14, 0.11, 0.16, 1.0),
        "fog_color": (0.16, 0.13, 0.18),
        "fog_density": 0.020,
        "ambient": (0.16, 0.14, 0.19, 1.0),
        "key_color": (0.72, 0.48, 0.34, 1.0),
        "key_hpr": (65.0, -18.0, 0.0),
        "exterior_light_scale": 0.7,
        "interior_light_scale": 0.8,
    },
    "day": {
        "label": "Daylight (Overcast)",
        "bg": (0.48, 0.56, 0.66, 1.0),
        "fog_color": (0.50, 0.57, 0.64),
        "fog_density": 0.008,
        "ambient": (0.42, 0.45, 0.50, 1.0),
        "key_color": (0.96, 0.94, 0.88, 1.0),
        "key_hpr": (42.0, -52.0, 0.0),
        "exterior_light_scale": 0.0,
        "interior_light_scale": 0.15,
    },
}

PRESET_ORDER = ("night", "evening", "day")


class LightingSystem:
    """Manages time-of-day lighting presets without duplicating scene geometry."""

    def __init__(self, base):
        self.base = base
        self.current_preset = "night"
        self.fog_boost = 0.0
        self.graphics_quality = 1

        self.ambient = AmbientLight("global_ambient")
        self.ambient_np = self.base.render.attachNewNode(self.ambient)
        self.base.render.setLight(self.ambient_np)

        self.key_light = DirectionalLight("global_sun_moon")
        # Main environmental light casts scene-wide shadows at a modest map
        # size suited to the integrated GPU target.
        self.key_light.setShadowCaster(True, 1024, 1024)
        self.key_np = self.base.render.attachNewNode(self.key_light)
        self.base.render.setLight(self.key_np)

        self.fog = Fog("world_fog")
        self.base.render.setFog(self.fog)
        self._fog_profile_key = None

        # Registered local lights: list of (PointLight, base_color, kind)
        self._local_lights = []
        self.apply_preset("night")

    def register_local_light(self, light_node, base_color: tuple, kind: str = "interior"):
        self._local_lights.append((light_node, base_color, kind))
        self._apply_local_light(light_node, base_color, kind)

    def clear_local_lights(self):
        self._local_lights.clear()

    def _apply_local_light(self, light_node, base_color: tuple, kind: str):
        preset = LIGHTING_PRESETS[self.current_preset]
        scale = preset["exterior_light_scale"] if kind == "exterior" else preset["interior_light_scale"]
        light_node.setColor((
            base_color[0] * scale,
            base_color[1] * scale,
            base_color[2] * scale,
            1.0,
        ))

    def apply_preset(self, name: str):
        if name not in LIGHTING_PRESETS:
            return
        self.current_preset = name
        preset = LIGHTING_PRESETS[name]

        self.base.setBackgroundColor(*preset["bg"])
        self.ambient.setColor(preset["ambient"])
        self.key_light.setColor(preset["key_color"])
        self.key_np.setHpr(*preset["key_hpr"])
        self.fog.setColor(*preset["fog_color"])
        self.fog.setExpDensity(preset["fog_density"] + self.fog_boost)
        self._fog_profile_key = None

        for light_node, base_color, kind in self._local_lights:
            self._apply_local_light(light_node, base_color, kind)
        self._apply_graphics_quality()

    def set_graphics_quality(self, quality: int):
        self.graphics_quality = max(0, min(2, int(quality)))
        self._apply_graphics_quality()

    def _apply_graphics_quality(self):
        if self.graphics_quality == 0:
            # Ambient fill reduces harsh directional contrast on the simplified
            # block scene. Keep switches and local lights working as usual.
            self.key_light.setShadowCaster(False)
            color = self.ambient.getColor()
            self.ambient.setColor((max(0.16, color.x), max(0.16, color.y), max(0.17, color.z), 1.0))
        else:
            # Good targets integrated GPUs: keep the cinematic directional
            # shadow pass, but use a 512² map. Very Good retains 2048².
            size = 512 if self.graphics_quality == 1 else 2048
            self.key_light.setShadowCaster(True, size, size)
            self.ambient.setColor(LIGHTING_PRESETS[self.current_preset]["ambient"])

    def set_fog_boost(self, boost: float):
        self.fog_boost = max(0.0, boost)
        preset = LIGHTING_PRESETS[self.current_preset]
        if self._fog_profile_key is None:
            self.fog.setExpDensity(preset["fog_density"] + self.fog_boost)
        else:
            # Preserve the existing fog-boost control with linear fog by
            # bringing the opaque point closer as the boost increases.
            scene_kind, quality, _ = self._fog_profile_key
            profile = settings.ATMOSPHERIC_FOG_PROFILES.get(scene_kind)
            if profile:
                start, end = profile[quality]
                scale = max(0.45, 1.0 / (1.0 + self.fog_boost * 8.0))
                self.fog.setLinearRange(start, start + (end - start) * scale)

    def set_environment_fog(self, scene: int, mode: str, quality: int):
        """Apply cached, player-centred distance fog for the current scene."""
        quality = max(1, min(2, int(quality)))
        if mode in ("seated", "hiding") or int(scene) in (3, 4, 6):
            scene_kind = "interior"
        elif int(scene) == 1:
            scene_kind = "forest"
        else:
            scene_kind = "residential"
        key = (scene_kind, quality, self.current_preset)
        if key == self._fog_profile_key:
            return
        self._fog_profile_key = key
        profile = settings.ATMOSPHERIC_FOG_PROFILES.get(scene_kind) if settings.ATMOSPHERIC_FOG_ENABLED else None
        if profile is None:
            self.base.render.clearFog()
            return
        start, end = profile[quality]
        boost_scale = max(0.45, 1.0 / (1.0 + self.fog_boost * 8.0))
        self.fog.setColor(*LIGHTING_PRESETS[self.current_preset]["fog_color"])
        self.fog.setLinearRange(start, start + (end - start) * boost_scale)
        self.base.render.setFog(self.fog)

    def cycle_preset(self) -> str:
        idx = PRESET_ORDER.index(self.current_preset)
        next_name = PRESET_ORDER[(idx + 1) % len(PRESET_ORDER)]
        self.apply_preset(next_name)
        return next_name

    def get_label(self) -> str:
        return LIGHTING_PRESETS[self.current_preset]["label"]
