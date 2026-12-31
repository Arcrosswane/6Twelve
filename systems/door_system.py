"""Doors, cupboards and the sectional overhead garage shutter (with moving Bullet collision)."""

from panda3d.bullet import BulletBoxShape, BulletRigidBodyNode
from panda3d.core import CardMaker, LColor, NodePath, Vec3

from tools.procedural_mesh import MeshBuilder


def make_colored_box(parent: NodePath, name: str, size: tuple, center: tuple, color: tuple) -> NodePath:
    """Create a lightweight 6-sided box mesh without external model dependencies."""
    sx, sy, sz = size
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    root = parent.attachNewNode(name)
    root.setPos(*center)

    cm = CardMaker(f"{name}_face")
    cm.setFrame(-0.5, 0.5, -0.5, 0.5)

    faces = [
        ((0, -hy, 0), (0, 0, 0), (sx, 1, sz)),
        ((0, hy, 0), (180, 0, 0), (sx, 1, sz)),
        ((-hx, 0, 0), (-90, 0, 0), (sy, 1, sz)),
        ((hx, 0, 0), (90, 0, 0), (sy, 1, sz)),
        ((0, 0, hz), (0, -90, 0), (sx, 1, sy)),
        ((0, 0, -hz), (0, 90, 0), (sx, 1, sy)),
    ]
    for pos, hpr, sc in faces:
        card = root.attachNewNode(cm.generate())
        card.setPos(*pos)
        card.setHpr(*hpr)
        card.setScale(*sc)
    root.setColor(LColor(*color))
    return root


class HingedDoor:
    """Door rotating smoothly around its vertical hinge edge with a Bullet body.

    State: is_locked / lockable / is_open. When lockable, E toggles the deadbolt
    (visibly sliding the latch, turning the thumb-turn and flicking the lever).
    When locked and not lockable the door only rattles. The lever always animates.
    """

    def __init__(
        self, parent, physics_world, interaction_sys, audio_mgr, name: str,
        hinge_pos: tuple, width: float = 0.92, height: float = 2.08, thickness: float = 0.06,
        closed_yaw: float = 0.0, open_angle: float = 90.0, is_locked: bool = False,
        color: tuple = (0.36, 0.24, 0.16, 1.0),
        visual_model: NodePath = None,
    ):
        self.name = name
        self.is_open = False
        self.is_locked = is_locked
        self.lockable = False
        self.closed_yaw = closed_yaw
        self.open_angle = open_angle
        self.current_angle = 0.0
        self.target_angle = 0.0
        self.swing_speed = 165.0
        self.audio_mgr = audio_mgr
        self.physics_world = physics_world
        self.interaction_sys = interaction_sys
        self.kind = "door"
        self.width = width
        self.height = height
        self._handle_pulse = 0.0
        self._bolt_anim = 1.0 if is_locked else 0.0
        self._bolt_target = self._bolt_anim
        self.last_feedback = ""
        self._shake_timer = 0.0

        self.pivot = parent.attachNewNode(f"door_hinge_{name}")
        self.pivot.setPos(*hinge_pos)
        self.pivot.setH(self.closed_yaw)

        self.body_node = BulletRigidBodyNode(f"door_body_{name}")
        self.body_node.setMass(0.0)
        self.body_node.setKinematic(True)
        self.body_node.addShape(BulletBoxShape(Vec3(width * 0.5, thickness * 0.5, height * 0.5)))
        self.body_np = self.pivot.attachNewNode(self.body_node)
        self.body_np.setPos(width * 0.5, 0.0, height * 0.5)

        if visual_model is not None and not visual_model.isEmpty():
            # Keep the supplied GLB's geometry/materials, but fit its bounds to
            # this door's hinge-local slab so animation and collision still work.
            leaf = visual_model.copyTo(self.body_np)
            leaf.setH(0.0)
            bounds = leaf.getTightBounds(self.body_np)
            if bounds is not None:
                minimum, maximum = bounds
                dims = maximum - minimum
                if min(dims.x, dims.y, dims.z) > 0.001:
                    leaf.setScale(width / dims.x, thickness / dims.y, height / dims.z)
                    minimum, maximum = leaf.getTightBounds(self.body_np)
                    center = (minimum + maximum) * 0.5
                    pos = leaf.getPos(self.body_np)
                    leaf.setPos(self.body_np, pos.x + width * 0.5 - center.x,
                                pos.y - center.y, pos.z - minimum.z)
            leaf.setTwoSided(True)
        else:
            # Fallback door leaf: core slab + raised panels + kick plate.
            mb = MeshBuilder()
            mb.box((0.0, 0.0, 0.0), (width, thickness, height), color)
            trim = (max(0.0, color[0] * 0.82), max(0.0, color[1] * 0.82), max(0.0, color[2] * 0.82), 1.0)
            light = (min(1.0, color[0] * 1.16), min(1.0, color[1] * 1.16), min(1.0, color[2] * 1.16), 1.0)
            for sy in (-1.0, 1.0):
                fy = sy * (thickness * 0.5 + 0.006)
                mb.box((-width * 0.06, fy, height * 0.24), (width * 0.62, 0.014, height * 0.30), trim)
                mb.box((-width * 0.06, fy + sy * 0.005, height * 0.24), (width * 0.50, 0.012, height * 0.23), light)
                mb.box((-width * 0.06, fy, -height * 0.22), (width * 0.62, 0.014, height * 0.30), trim)
                mb.box((-width * 0.06, fy + sy * 0.005, -height * 0.22), (width * 0.50, 0.012, height * 0.23), light)
                mb.box((0.0, fy, -height * 0.445), (width * 0.94, 0.012, 0.09), (0.42, 0.40, 0.36, 1.0))
            leaf = mb.build(f"door_mesh_{name}", self.body_np)
            leaf.setTwoSided(True)

        # Lever handle (node rotates for visual feedback) + rose plate, both sides
        self.handle_node = self.body_np.attachNewNode(f"door_handle_node_{name}")
        self.handle_node.setPos(width * 0.36, 0.0, -0.05)
        if visual_model is None or visual_model.isEmpty():
            hmb = MeshBuilder()
            for sy in (-1.0, 1.0):
                hmb.cylinder((0.0, sy * thickness * 0.5, 0.0), 0.030, 0.030, 0.018, 10, (0.62, 0.55, 0.34, 1.0), p=-90.0 * sy)
                hmb.box((0.055, sy * (thickness * 0.5 + 0.055), 0.0), (0.14, 0.022, 0.026), (0.72, 0.64, 0.40, 1.0))
            hmb.build(f"door_lever_{name}", self.handle_node)

        # Deadbolt thumb-turn + sliding latch at the door edge
        self.bolt_node = self.body_np.attachNewNode(f"door_bolt_node_{name}")
        self.bolt_node.setPos(width * 0.36, 0.0, 0.09)
        if visual_model is None or visual_model.isEmpty():
            bmb = MeshBuilder()
            for sy in (-1.0, 1.0):
                bmb.cylinder((0.0, sy * thickness * 0.5, 0.0), 0.026, 0.026, 0.02, 9, (0.58, 0.56, 0.50, 1.0), p=-90.0 * sy)
                bmb.box((0.0, sy * (thickness * 0.5 + 0.022), 0.0), (0.052, 0.010, 0.012), (0.20, 0.19, 0.17, 1.0))
                bmb.box((0.0, sy * (thickness * 0.5 + 0.022), 0.0), (0.012, 0.010, 0.052), (0.20, 0.19, 0.17, 1.0))
            bmb.build(f"door_bolt_turn_{name}", self.bolt_node)
            self.latch_node = make_colored_box(self.body_np, f"door_latch_{name}", (0.035, 0.025, 0.075), (width * 0.5 + 0.005 - self._bolt_anim * 0.03, 0.0, 0.09), (0.66, 0.64, 0.58, 1.0))
        else:
            self.latch_node = self.body_np.attachNewNode(f"door_latch_node_{name}")

        self.physics_world.attachRigidBody(self.body_node)
        self.interaction_sys.register(self.body_node, self)
        self.partner = None

    # ------------------------------------------------------------------
    def set_partner(self, other):
        self.partner = other

    def set_open_state(self, is_open: bool):
        if is_open and self.is_locked:
            return
        self.is_open = is_open
        self.target_angle = self.open_angle if is_open else 0.0

    def force_closed(self, locked=None):
        self.is_open = False
        self.target_angle = 0.0
        if locked is not None:
            self.is_locked = locked
            self._bolt_target = 1.0 if locked else 0.0

    def set_locked(self, locked: bool, lockable=None):
        self.is_locked = locked
        self._bolt_target = 1.0 if locked else 0.0
        if lockable is not None:
            self.lockable = lockable

    def interact(self, action="open"):
        self._handle_pulse = 1.0
        self.audio_mgr.play_sfx("assets/sounds/door_handle.wav", volume=0.45)
        if action == "toggle_lock" and self.lockable:
            if self.is_open:
                self.last_feedback = "close_to_lock"
                return
            self.is_locked = not self.is_locked
            self._bolt_target = 1.0 if self.is_locked else 0.0
            sfx = "assets/sounds/door_lock.wav" if self.is_locked else "assets/sounds/door_unlock.wav"
            self.audio_mgr.play_sfx(sfx, volume=0.8)
            self.last_feedback = "locked" if self.is_locked else "unlocked"
            return
        if self.is_locked:
            self.audio_mgr.play_sfx("assets/sounds/door_locked.wav", volume=0.75)
            self.last_feedback = "still_locked"
            self._shake_timer = 0.38
            return
        new_state = not self.is_open
        self.set_open_state(new_state)
        if self.partner is not None:
            self.partner.set_open_state(new_state)
        sfx = "assets/sounds/door_open.wav" if new_state else "assets/sounds/door_close.wav"
        self.audio_mgr.play_sfx(sfx, volume=0.72)
        self.last_feedback = "opened" if new_state else "closed"

    def get_prompt(self) -> str:
        if self.lockable:
            lock_action = "unlock" if self.is_locked else "lock"
            return f"Press E to {'close' if self.is_open else 'open'} {self.name}  |  L to {lock_action}"
        if self.is_locked:
            return f"{self.name} — Locked (press E to check)"
        action = "close" if self.is_open else "open"
        return f"Press E to {action} {self.name}"

    def update(self, dt: float):
        if self._shake_timer > 0.0:
            self._shake_timer = max(0.0, self._shake_timer - dt)
            shake = math_sin(self._shake_timer * 72.0) * 2.2 * min(1.0, self._shake_timer / 0.12)
        else:
            shake = 0.0
        if abs(self.current_angle - self.target_angle) >= 0.1:
            step = self.swing_speed * dt
            if self.current_angle < self.target_angle:
                self.current_angle = min(self.target_angle, self.current_angle + step)
            else:
                self.current_angle = max(self.target_angle, self.current_angle - step)
        self.pivot.setH(self.closed_yaw + self.current_angle + shake)
        # lever flick
        if self._handle_pulse > 0.0:
            self._handle_pulse = max(0.0, self._handle_pulse - dt * 3.6)
            pulse = math_sin(self._handle_pulse * math_pi())
            self.handle_node.setR(-32.0 * pulse)
        # deadbolt visual
        if abs(self._bolt_anim - self._bolt_target) > 0.005:
            step = dt * 3.0
            self._bolt_anim = min(self._bolt_target, self._bolt_anim + step) if self._bolt_anim < self._bolt_target else max(self._bolt_target, self._bolt_anim - step)
            self.bolt_node.setR(-75.0 * self._bolt_anim)
            self.latch_node.setX(self.width * 0.5 + 0.005 - self._bolt_anim * 0.03)

    def cleanup(self):
        self.interaction_sys.unregister(self.body_node)
        self.physics_world.removeRigidBody(self.body_node)
        self.pivot.removeNode()


def math_sin(x):
    import math
    return math.sin(x)


def math_pi():
    import math
    return math.pi


class SlattedCupboardDoor(HingedDoor):
    """Hinged slatted wooden cupboard door with real see-through gaps between planks."""

    def __init__(
        self, parent, physics_world, interaction_sys, audio_mgr, name: str,
        hinge_pos: tuple, width: float = 0.85, height: float = 2.08, thickness: float = 0.05,
        closed_yaw: float = 0.0, open_angle: float = 88.0, is_locked: bool = False,
        color: tuple = (0.30, 0.22, 0.16, 1.0), plank_count: int = 15, gap_ratio: float = 0.30,
    ):
        self.name = name
        self.is_open = False
        self.is_locked = is_locked
        self.lockable = False
        self.closed_yaw = closed_yaw
        self.open_angle = open_angle
        self.current_angle = 0.0
        self.target_angle = 0.0
        self.swing_speed = 170.0
        self.audio_mgr = audio_mgr
        self.physics_world = physics_world
        self.interaction_sys = interaction_sys
        self.kind = "cupboard"
        self.width = width
        self.height = height
        self.last_feedback = ""

        self.pivot = parent.attachNewNode(f"door_hinge_{name}")
        self.pivot.setPos(*hinge_pos)
        self.pivot.setH(self.closed_yaw)

        self.body_node = BulletRigidBodyNode(f"door_body_{name}")
        self.body_node.setMass(0.0)
        self.body_node.setKinematic(True)
        # Collision is a thin slab; low enough not to block the ray through gaps visually.
        self.body_node.addShape(BulletBoxShape(Vec3(width * 0.5, thickness * 0.5, height * 0.5)))
        self.body_np = self.pivot.attachNewNode(self.body_node)
        self.body_np.setPos(width * 0.5, 0.0, height * 0.5)

        mb = MeshBuilder()
        stile_w = 0.07
        inner_w = max(0.1, width - 2.0 * stile_w)
        for sx in (-1.0, 1.0):
            mb.box((sx * (width * 0.5 - stile_w * 0.5), 0.0, 0.0), (stile_w, thickness, height), color)
        rail_h = 0.085
        mb.box((0.0, 0.0, height * 0.5 - rail_h * 0.5), (inner_w, thickness, rail_h), color)
        mb.box((0.0, 0.0, -height * 0.5 + rail_h * 0.5), (inner_w, thickness, rail_h), color)
        mb.box((0.0, 0.0, 0.0), (inner_w, thickness * 0.8, 0.06), (color[0] * 0.9, color[1] * 0.9, color[2] * 0.9, 1.0))
        clear_h = height - 2.0 * rail_h
        slot_step = clear_h / plank_count
        plank_h = slot_step * (1.0 - gap_ratio)
        plank_col = (min(1.0, color[0] * 1.12), min(1.0, color[1] * 1.08), min(1.0, color[2] * 1.0), 1.0)
        for i in range(plank_count):
            pz = (-clear_h * 0.5) + (i + 0.5) * slot_step
            mb.box((0.0, 0.0, pz), (inner_w, thickness * 0.72, plank_h), plank_col)
        # small round wooden knob both sides
        for sy in (-1.0, 1.0):
            mb.cylinder((width * 0.36, sy * thickness * 0.5, -0.05), 0.028, 0.024, 0.04, 8, (0.60, 0.46, 0.24, 1.0), p=-90.0 * sy)
        leaf = mb.build(f"cupboard_door_mesh_{name}", self.body_np)
        leaf.setTwoSided(False)

        self.physics_world.attachRigidBody(self.body_node)
        self.interaction_sys.register(self.body_node, self)
        self.partner = None

    def interact(self):
        if self.is_locked:
            self.audio_mgr.play_sfx("assets/sounds/door_locked.wav", volume=0.7)
            return
        new_state = not self.is_open
        self.set_open_state(new_state)
        if self.partner is not None:
            self.partner.set_open_state(new_state)
        self.audio_mgr.play_sfx("assets/sounds/cupboard_door.wav", volume=0.75)
        self.last_feedback = "opened" if new_state else "closed"

    def update(self, dt: float):
        if abs(self.current_angle - self.target_angle) < 0.1:
            return
        step = self.swing_speed * dt
        if self.current_angle < self.target_angle:
            self.current_angle = min(self.target_angle, self.current_angle + step)
        else:
            self.current_angle = max(self.target_angle, self.current_angle - step)
        self.pivot.setH(self.closed_yaw + self.current_angle)


class OverheadGarageDoor:
    """Sectional overhead garage shutter: panels rise vertically then ride ceiling tracks."""

    def __init__(
        self, parent, physics_world, interaction_sys, audio_mgr, name: str,
        center_pos: tuple, width: float = 3.00, height: float = 2.35, thickness: float = 0.07,
        panel_count: int = 4, color: tuple = (0.50, 0.51, 0.53, 1.0),
    ):
        self.name = name
        self.kind = "garage_door"
        self.width = width
        self.height = height
        self.thickness = thickness
        self.panel_count = panel_count
        self.panel_h = height / panel_count
        self.is_open = False
        self.progress = 0.0
        self.target = 0.0
        self.speed = 0.72
        self.audio_mgr = audio_mgr
        self.physics_world = physics_world
        self.interaction_sys = interaction_sys
        self._sound_played = False

        self.root = parent.attachNewNode(f"overhead_door_{name}")
        self.root.setPos(*center_pos)

        # tracks: vertical guide rails + curved corner brackets + ceiling rails (inside garage)
        track_col = (0.19, 0.20, 0.22, 1.0)
        mb = MeshBuilder()
        for sx in (-width * 0.5 - 0.05, width * 0.5 + 0.05):
            mb.box((sx, 0.10, height * 0.5), (0.06, 0.07, height), track_col)
            mb.box((sx, 0.24, height + 0.10), (0.06, 0.42, 0.07), track_col, p=44.0)
            mb.box((sx, 0.26 + (height - 0.35) * 0.5, height + 0.24), (0.06, height - 0.35, 0.07), track_col)
            # spring shaft + drums at lintel
            mb.box((sx * 0.35, 0.26, height + 0.34), (0.16, 0.16, 0.22), (0.30, 0.30, 0.32, 1.0))
        mb.limb((-width * 0.42, 0.27, height + 0.36), (width * 0.42, 0.27, height + 0.36), 0.03, 0.03, (0.42, 0.42, 0.44, 1.0), segments=8)
        mb.build("garage_tracks", self.root)

        self.panels = []
        self.bodies = []
        panel_cols = [color, (color[0] * 0.94, color[1] * 0.94, color[2] * 0.95, 1.0)]
        for i in range(panel_count):
            rb = BulletRigidBodyNode(f"garage_panel_body_{i}")
            rb.setMass(0.0)
            rb.setKinematic(True)
            rb.addShape(BulletBoxShape(Vec3(width * 0.5, thickness * 0.5, self.panel_h * 0.48)))
            p_np = self.root.attachNewNode(rb)
            pmb = MeshBuilder()
            col = panel_cols[i % 2]
            pmb.box((0.0, 0.0, 0.0), (width, thickness, self.panel_h - 0.025), col)
            # raised panel sections (4 across) + seam rib + bottom rubber seal
            sec_w = width / 4.0
            for k in range(4):
                cx = -width * 0.5 + (k + 0.5) * sec_w
                for sy in (-1.0, 1.0):
                    pmb.box((cx, sy * (thickness * 0.5 + 0.004), 0.0), (sec_w - 0.10, 0.010, self.panel_h - 0.16), (min(1.0, col[0] * 1.05), min(1.0, col[1] * 1.05), min(1.0, col[2] * 1.05), 1.0))
            pmb.box((0.0, 0.0, -self.panel_h * 0.485), (width + 0.01, thickness + 0.025, 0.025), (0.16, 0.17, 0.18, 1.0))
            for sx in (-1.0, 1.0):
                pmb.box((sx * (width * 0.5 - 0.02), 0.0, 0.0), (0.035, thickness + 0.02, self.panel_h * 0.92), (0.25, 0.26, 0.28, 1.0))
            pmb.build(f"garage_panel_mesh_{i}", p_np)
            self.physics_world.attachRigidBody(rb)
            self.interaction_sys.register(rb, self)
            self.panels.append(p_np)
            self.bodies.append(rb)
        self._apply_panel_positions()

    def _apply_panel_positions(self):
        travel = self.progress * (self.height - 0.04)
        for i, p_np in enumerate(self.panels):
            s = (i + 0.5) * self.panel_h + travel
            if s <= self.height - 0.02:
                p_np.setPos(0.0, 0.0, s)
                p_np.setP(0.0)
            else:
                over = s - (self.height - 0.02)
                # curve up then travel horizontally along ceiling track
                arc = min(over, 0.42)
                lin = max(0.0, over - 0.42)
                ang = 90.0 * (arc / 0.42) if arc < 0.42 else 90.0
                p_np.setPos(0.0, arc * 0.5 + lin, self.height + 0.06 + arc * 0.42)
                p_np.setP(-ang)

    def get_prompt(self) -> str:
        action = "close" if self.is_open else "open"
        return f"Press E to {action} {self.name}"

    def set_open(self, open_: bool, silent: bool = False):
        self.is_open = open_
        self.target = 1.0 if open_ else 0.0
        if not silent:
            self.audio_mgr.play_sfx("assets/sounds/garage_open.wav" if open_ else "assets/sounds/garage_close.wav", volume=0.7, category="sfx")

    def interact(self):
        self.set_open(not self.is_open)

    def update(self, dt: float):
        if abs(self.progress - self.target) < 0.002:
            return
        step = self.speed * dt
        if self.progress < self.target:
            self.progress = min(self.target, self.progress + step)
        else:
            self.progress = max(self.target, self.progress - step)
        self._apply_panel_positions()

    def cleanup(self):
        for rb in self.bodies:
            self.interaction_sys.unregister(rb)
            self.physics_world.removeRigidBody(rb)
        self.bodies.clear()
        self.panels.clear()
        self.root.removeNode()
