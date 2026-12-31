"""Central house electrical system & interactive wall switchboards (8 rooms)."""

from typing import Dict, List

from panda3d.bullet import BulletBoxShape, BulletRigidBodyNode
from panda3d.core import NodePath, PointLight, Vec3

from systems.door_system import make_colored_box

C_PLATE = (0.82, 0.80, 0.76, 1.0)
C_TOGGLE_ON = (0.94, 0.90, 0.74, 1.0)
C_TOGGLE_OFF = (0.45, 0.44, 0.42, 1.0)
C_INDICATOR_ON = (0.28, 0.82, 0.42, 1.0)
C_INDICATOR_OFF = (0.78, 0.14, 0.14, 1.0)


class Switchboard:
    """Physical interactive wall switchboard controlling one room's light group + fixtures."""

    def __init__(
        self, parent: NodePath, physics_world, interaction_sys, audio_mgr, power_sys,
        switch_id: str, room_name: str, pos: tuple, hpr: tuple = (0.0, 0.0, 0.0), starts_on: bool = True,
    ):
        self.switch_id = switch_id
        self.room_name = room_name
        self.name = f"{switch_id} ({room_name})"
        self.kind = "switchboard"
        self.is_on = starts_on
        self.audio_mgr = audio_mgr
        self.power_sys = power_sys
        self.physics_world = physics_world
        self.interaction_sys = interaction_sys
        self._lights = []      # (PointLight, base_color)
        self._glows = []       # (NodePath, on_color, off_color)
        self.last_feedback = ""

        self.body = BulletRigidBodyNode(f"switch_{switch_id}")
        self.body.setMass(0.0)
        self.body.addShape(BulletBoxShape(Vec3(0.14, 0.06, 0.18)))
        self.np = parent.attachNewNode(self.body)
        self.np.setPos(*pos)
        self.np.setHpr(*hpr)

        # Plate with beveled frame and two rockers (a realistic double wall plate)
        make_colored_box(self.np, f"{switch_id}_plate", (0.16, 0.03, 0.22), (0.0, 0.0, 0.0), C_PLATE)
        make_colored_box(self.np, f"{switch_id}_plate_in", (0.135, 0.032, 0.195), (0.0, 0.0, 0.0), (0.88, 0.86, 0.82, 1.0))
        self._rocker = make_colored_box(self.np, f"{switch_id}_rocker", (0.05, 0.045, 0.075), (-0.032, -0.02, 0.0), C_TOGGLE_ON if starts_on else C_TOGGLE_OFF)
        self._rocker2 = make_colored_box(self.np, f"{switch_id}_rocker_b", (0.05, 0.045, 0.075), (0.032, -0.02, 0.0), C_TOGGLE_OFF)
        self._indicator = make_colored_box(self.np, f"{switch_id}_ind", (0.025, 0.025, 0.025), (0.0, -0.022, 0.075), C_INDICATOR_ON)
        self._indicator.setLightOff()
        # screw caps + label strip
        for sz in (-0.085, 0.085):
            make_colored_box(self.np, f"{switch_id}_screw_{sz}", (0.016, 0.036, 0.016), (0.0, -0.002, sz), (0.55, 0.54, 0.50, 1.0))

        self.physics_world.attachRigidBody(self.body)
        self.interaction_sys.register(self.body, self)

    def add_light(self, light_node: PointLight, base_color: tuple):
        self._lights.append((light_node, base_color))
        self.apply_power_state()

    def add_glow(self, node: NodePath, on_color: tuple, off_color: tuple = (0.07, 0.07, 0.07, 1.0)):
        """Register an emissive fixture (lamp shade, ceiling dome, tube) controlled by this switch."""
        self._glows.append((node, on_color, off_color))
        self.apply_power_state()

    def apply_power_state(self):
        effective_on = self.power_sys.power_available and self.is_on
        for light_node, base_color in self._lights:
            if effective_on:
                light_node.setColor(base_color)
            else:
                light_node.setColor((0.0, 0.0, 0.0, 1.0))
        for node, on_col, off_col in self._glows:
            if node is not None and not node.isEmpty():
                node.setColor(*((on_col if effective_on else off_col)))
        self._rocker.setColor(*((C_TOGGLE_ON if self.is_on else C_TOGGLE_OFF) if effective_on else (0.30, 0.30, 0.30, 1.0)))
        self._rocker.setP(8.0 if self.is_on else -8.0)
        self._indicator.setColor(*((C_INDICATOR_ON if self.is_on else (0.20, 0.30, 0.22, 1.0)) if self.power_sys.power_available else C_INDICATOR_OFF))

    def get_prompt(self) -> str:
        state = "ON" if self.is_on else "OFF"
        power_tag = "" if self.power_sys.power_available else " [NO POWER]"
        return f"Press E — {self.switch_id} ({self.room_name} Light: {state}){power_tag}"

    def interact(self):
        # Always flips & clicks even during a blackout so the player understands power is out.
        if not self.power_sys.power_available:
            self.audio_mgr.play_sfx("assets/sounds/light_switch.wav", volume=0.75)
            self.apply_power_state()
            self.last_feedback = "no_power"
            return
        self.is_on = not self.is_on
        self.audio_mgr.play_sfx("assets/sounds/light_switch.wav", volume=0.75)
        self.apply_power_state()
        self.last_feedback = "on" if self.is_on else "off"

    def cleanup(self):
        self.interaction_sys.unregister(self.body)
        self.physics_world.removeRigidBody(self.body)
        self.np.removeNode()


class HousePowerSystem:
    """Central electrical supply controlling all 8 room switchboards."""

    def __init__(self):
        self.power_available = True
        self.switchboards: Dict[str, Switchboard] = {}

    def register(self, sb: Switchboard):
        self.switchboards[sb.switch_id] = sb
        sb.apply_power_state()

    def set_power(self, available: bool):
        self.power_available = available
        for sb in self.switchboards.values():
            sb.apply_power_state()

    def toggle_blackout(self) -> bool:
        self.set_power(not self.power_available)
        return self.power_available

    def get_status_label(self) -> str:
        return "NORMAL" if self.power_available else "BLACKOUT"

    def cleanup(self):
        for sb in self.switchboards.values():
            sb.cleanup()
        self.switchboards.clear()
