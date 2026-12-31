"""Episode 1 — Phase 2 Complete Walkable Greybox (Blueprint House + Persistent World)."""

from environments.car.sedan import SedanVehicle
from environments.world.world_roads import PersistentWorldEnvironment, forest_road_center_x
from episodes.episode_01.house_builder import BlueprintHouseBuilder
from systems.electrical.house_power import HousePowerSystem
from panda3d.core import Vec3


class Episode01:
    def __init__(self, interaction_sys, audio_mgr, lighting_sys=None, loader=None):
        self.interaction_sys = interaction_sys
        self.audio_mgr = audio_mgr
        self.lighting_sys = lighting_sys
        self.loader = loader

        self.power_sys = HousePowerSystem()
        self.house = None
        self.world = None
        self.car = None
        self.using_blender_house = False
        self.scene_root = None

        # Spawn on front walkway facing the 3 entrance steps & Main Front Door (West, +90° yaw)
        self.spawn_pos = (-4.2, -0.1, 1.05)
        # House front faces world -X from the walkway; yaw 90 faces away from it.
        self.spawn_yaw = -90.0
        self.test_spots = []

    def build(self, scene_root, physics_world):
        self.scene_root = scene_root
        self.world = PersistentWorldEnvironment(scene_root, physics_world, loader=self.loader)
        self.world.build()

        # Keep the interactive house active until the Blender shell has connected
        # doors and switchboards. The shell currently contains static architecture
        # only, so using it here would silently remove the story interactions.
        self.house = BlueprintHouseBuilder(
            scene_root, physics_world, self.interaction_sys, self.audio_mgr, self.power_sys, loader=self.loader
        )
        self.house.build()

        # Sam's sedan parked on the curved Forest Road, heading aligned with the road curve
        import math
        car_y = -92.0
        car_x = forest_road_center_x(car_y)
        ahead_x = forest_road_center_x(car_y + 4.0)
        car_heading = math.degrees(math.atan2(-(ahead_x - car_x), 4.0))
        self.car = SedanVehicle(scene_root, pos=(car_x, car_y, 0.0), heading=car_heading, loader=self.loader)
        self.car.set_graphics_quality(getattr(self, "graphics_quality", 1))
        self.car.garage_door = self.house.garage_door

        # Manual-testing teleport checkpoints inside the playable house
        self.test_spots = [
            ("Front Walkway (3 Steps)", (-4.2, -0.1, 1.05), 90.0),
            ("Garage", self._local_to_world(12.6, 4.6, 1.05), 180.0),
            ("Living Room", self._local_to_world(8.2, 7.6, 1.60), 150.0),
            ("Kitchen", self._local_to_world(2.4, 5.6, 1.60), 0.0),
            ("First-Floor Hall", self._local_to_world(8.6, 4.6, 4.60), 0.0),
            ("Bathroom", self._local_to_world(2.2, 3.2, 4.60), 90.0),
            ("First-Floor Bedroom", self._local_to_world(7.6, 8.3, 4.60), 0.0),
            ("Attic Storage", self._local_to_world(6.0, 8.6, 7.60), 90.0),
        ]

    def _local_to_world(self, hx: float, hy: float, hz: float) -> tuple:
        if hasattr(self.house, "local_to_world"):
            return self.house.local_to_world(hx, hy, hz)
        point = self.scene_root.getRelativePoint(self.house.root, Vec3(hx, hy, hz))
        return (point.x, point.y, point.z)

    def update(self, dt: float):
        if self.house is not None and hasattr(self.house, "update"):
            self.house.update(dt)

    def set_graphics_quality(self, quality: int):
        self.graphics_quality = max(0, min(2, int(quality)))
        if self.world is not None:
            self.world.set_graphics_quality(self.graphics_quality)
        if self.house is not None and hasattr(self.house, "set_graphics_quality"):
            self.house.set_graphics_quality(self.graphics_quality)
        if self.car is not None:
            self.car.set_graphics_quality(self.graphics_quality)

    def cleanup(self, physics_world):
        if self.car is not None:
            self.car.cleanup()
            self.car = None
        if self.house is not None:
            self.house.cleanup()
            self.house = None
        if self.world is not None:
            self.world.cleanup()
            self.world = None
