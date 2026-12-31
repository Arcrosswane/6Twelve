"""Ordinary human characters (Maya & the Intruder) with procedural animation.

Built from smooth procedural limbs/spheres so both characters read as grounded
people with natural proportions, clothing and motion â€” no supernatural effects.
"""

import math
from pathlib import Path

from direct.actor.Actor import Actor
from panda3d.core import Filename, Vec3

from tools.procedural_mesh import MeshBuilder, shade

SKIN_A = (0.66, 0.47, 0.36, 1.0)
SKIN_B = (0.58, 0.43, 0.34, 1.0)
SKIN_SHADE = (0.48, 0.33, 0.25, 1.0)


class HumanCharacter:
    """Articulated human. Character faces local +Y when root H = 0."""

    def __init__(self, parent, name, palette, height_scale=1.0, shoulder=0.21, hip=0.095, female=False):
        self.name = name
        self.palette = palette
        self.scale = height_scale
        self.female = female
        self.mode = "idle"
        self.phase = 0.0
        self.time = 0.0
        self.move_speed = 0.0
        self.head_yaw = 0.0
        self.head_yaw_target = 0.0
        self.head_pitch_target = 0.0
        self.head_pitch = 0.0
        self.body_lean = 0.0
        self.root = parent.attachNewNode(f"character_{name}")
        self.rig = self.root.attachNewNode(f"character_{name}_rig")
        self.rig.setScale(self.scale)
        self._build(shoulder, hip)
        self._quality_proxy = self.root.attachNewNode(f"{name}_medium_block_person")
        self._quality_proxy.setScale(self.scale)
        _build_block_person(self._quality_proxy, name, self.palette)
        self._quality_proxy.hide()

    def set_graphics_quality(self, quality):
        if int(quality) == 0:
            self.rig.hide()
            self._quality_proxy.show()
        else:
            self.rig.show()
            self._quality_proxy.hide()

    # ------------------------------------------------------------------ build
    def _build(self, shoulder, hip):
        p = self.palette
        skin, top, sleeve, pants, shoes, hair = p["skin"], p["top"], p["sleeve"], p["pants"], p["shoes"], p["hair"]
        self.hips = self.rig.attachNewNode(f"{self.name}_hips")
        self.hips.setPos(0.0, 0.0, 0.95)

        # pelvis / hips mesh
        mb = MeshBuilder()
        if self.female:
            mb.sphere((0.0, 0.0, 0.02), 0.165, pants, segments=12, rings=7, scale=(1.05, 0.78, 0.72))
        else:
            mb.sphere((0.0, 0.0, 0.02), 0.165, pants, segments=12, rings=7, scale=(0.98, 0.76, 0.70))
        mb.build(f"{self.name}_pelvis", self.hips)

        # torso pivot
        self.torso = self.hips.attachNewNode(f"{self.name}_torso")
        self.torso.setPos(0.0, 0.0, 0.05)
        mb = MeshBuilder()
        waist_r = 0.135 if self.female else 0.155
        chest_w = 1.12 if self.female else 1.22
        # abdomen & chest volumes
        mb.cylinder((0.0, 0.0, 0.0), waist_r, (shoulder + 0.03) * 0.86, 0.46, 14, top)
        mb.sphere((0.0, 0.0, 0.38), (shoulder + 0.04), top, segments=14, rings=8, scale=(1.0, 0.72, 0.62))
        mb.sphere((0.0, 0.0, 0.20), waist_r * 1.12, top, segments=12, rings=6, scale=(chest_w, 0.82, 1.35))
        # shoulder caps
        for sx in (-1.0, 1.0):
            mb.sphere((sx * shoulder, 0.0, 0.43), 0.082, sleeve, segments=9, rings=6, scale=(1.0, 0.95, 0.95))
        # collar / hoodie fold
        mb.cylinder((0.0, 0.0, 0.46), 0.075 if self.female else 0.088, 0.068 if self.female else 0.078, 0.07, 12, p.get("collar", shade(top, 0.82)))
        if p.get("hood"):
            mb.sphere((0.0, -0.07, 0.43), 0.13, p["hood"], segments=10, rings=6, scale=(1.15, 0.75, 0.72))
        if p.get("zip"):
            mb.box((0.0, 0.135, 0.22), (0.018, 0.02, 0.42), p["zip"])
        mb.build(f"{self.name}_torso_mesh", self.torso)

        # neck + head
        self.head = self.torso.attachNewNode(f"{self.name}_head")
        self.head.setPos(0.0, 0.0, 0.50)
        mb = MeshBuilder()
        mb.cylinder((0.0, 0.0, 0.0), 0.050, 0.047, 0.09, 10, shade(skin, 0.92))
        hc = Vec3(0.0, 0.015, 0.175)
        mb.sphere((hc.x, hc.y, hc.z), 0.105, skin, segments=14, rings=9, scale=(0.88, 0.98, 1.12))
        # jaw / chin
        mb.sphere((0.0, 0.035, 0.115), 0.070, skin, segments=10, rings=6, scale=(0.95, 1.0, 0.85))
        # nose hint
        mb.sphere((0.0, 0.118, 0.165), 0.020, shade(skin, 0.95), segments=6, rings=4, scale=(0.8, 1.2, 1.3))
        # ears
        for sx in (-1.0, 1.0):
            mb.sphere((sx * 0.094, 0.0, 0.17), 0.028, shade(skin, 0.9), segments=6, rings=4, scale=(0.5, 0.8, 1.1))
        # eyes (subtle dark)
        for sx in (-1.0, 1.0):
            mb.sphere((sx * 0.035, 0.103, 0.19), 0.012, (0.06, 0.045, 0.04, 1.0), segments=6, rings=4, scale=(1.2, 0.6, 0.8))
        # brows
        for sx in (-1.0, 1.0):
            mb.box((sx * 0.036, 0.104, 0.210), (0.042, 0.010, 0.008), shade(hair, 0.85), r=sx * -6.0)
        # hair
        if p.get("long_hair"):
            hc_col = hair
            mb.sphere((0.0, -0.012, 0.205), 0.112, hc_col, segments=14, rings=8, scale=(0.96, 1.02, 0.98))
            # hair falling behind shoulders and framing face
            mb.sphere((0.0, -0.06, 0.05), 0.115, hc_col, segments=12, rings=7, scale=(1.12, 0.62, 1.75))
            for sx in (-1.0, 1.0):
                mb.sphere((sx * 0.086, -0.005, 0.06), 0.052, hc_col, segments=8, rings=5, scale=(0.72, 0.95, 2.1))
            # fringe
            mb.sphere((0.0, 0.065, 0.245), 0.070, shade(hc_col, 1.08), segments=10, rings=5, scale=(1.15, 0.55, 0.5))
        else:
            # short hair cap, slightly longer on top/back
            mb.sphere((0.0, -0.010, 0.205), 0.110, hair, segments=13, rings=7, scale=(0.92, 0.98, 0.86))
            mb.sphere((0.0, -0.035, 0.16), 0.100, hair, segments=12, rings=6, scale=(0.92, 0.9, 0.85))
            if p.get("beanie"):
                mb.sphere((0.0, -0.005, 0.235), 0.112, p["beanie"], segments=12, rings=6, scale=(0.95, 1.0, 0.72))
                mb.cylinder((0.0, -0.005, 0.195), 0.112, 0.112, 0.05, 12, shade(p["beanie"], 0.86))
        if p.get("glasses"):
            for sx in (-1.0, 1.0):
                mb.box((sx * 0.036, 0.112, 0.188), (0.046, 0.008, 0.030), (0.05, 0.05, 0.06, 1.0))
            mb.box((0.0, 0.114, 0.190), (0.030, 0.007, 0.007), (0.05, 0.05, 0.06, 1.0))
        mb.build(f"{self.name}_head_mesh", self.head)

        # arms
        self.arm_l = self.torso.attachNewNode(f"{self.name}_arm_l")
        self.arm_r = self.torso.attachNewNode(f"{self.name}_arm_r")
        self.arm_l.setPos(-shoulder - 0.015, 0.0, 0.43)
        self.arm_r.setPos(shoulder + 0.015, 0.0, 0.43)
        self.elbow_l = self.arm_l.attachNewNode(f"{self.name}_elbow_l")
        self.elbow_r = self.arm_r.attachNewNode(f"{self.name}_elbow_r")
        upper_len, fore_len = 0.29, 0.27
        self.elbow_l.setPos(0.0, 0.0, -upper_len)
        self.elbow_r.setPos(0.0, 0.0, -upper_len)
        r_arm = 0.052 if self.female else 0.060
        hand_col = p.get("gloves", skin)
        for side, arm, elbow in (("l", self.arm_l, self.elbow_l), ("r", self.arm_r, self.elbow_r)):
            mb = MeshBuilder()
            mb.limb((0.0, 0.0, 0.02), (0.0, 0.0, -upper_len), r_arm, r_arm * 0.86, sleeve, segments=9, caps=True)
            mb.sphere((0.0, 0.0, 0.0), r_arm * 1.02, sleeve, segments=8, rings=5)
            mb.build(f"{self.name}_upperarm_{side}", arm)
            mb = MeshBuilder()
            mb.sphere((0.0, 0.0, 0.0), r_arm * 0.88, sleeve, segments=8, rings=5)
            mb.limb((0.0, 0.0, 0.0), (0.0, 0.0, -fore_len * 0.82), r_arm * 0.88, r_arm * 0.72, sleeve, segments=9, caps=True)
            # cuff + hand
            mb.cylinder((0.0, 0.0, -fore_len * 0.78), r_arm * 0.78, r_arm * 0.76, 0.04, 9, shade(sleeve, 0.85))
            mb.sphere((0.0, 0.0, -fore_len - 0.025), 0.048, hand_col, segments=9, rings=6, scale=(0.78, 1.05, 1.30))
            mb.build(f"{self.name}_forearm_{side}", elbow)

        # legs
        self.leg_l = self.hips.attachNewNode(f"{self.name}_leg_l")
        self.leg_r = self.hips.attachNewNode(f"{self.name}_leg_r")
        self.leg_l.setPos(-hip, 0.0, -0.02)
        self.leg_r.setPos(hip, 0.0, -0.02)
        self.knee_l = self.leg_l.attachNewNode(f"{self.name}_knee_l")
        self.knee_r = self.leg_r.attachNewNode(f"{self.name}_knee_r")
        thigh_len, shin_len = 0.44, 0.44
        self.knee_l.setPos(0.0, 0.0, -thigh_len)
        self.knee_r.setPos(0.0, 0.0, -thigh_len)
        r_leg = 0.080 if self.female else 0.090
        for side, leg, knee in (("l", self.leg_l, self.knee_l), ("r", self.leg_r, self.knee_r)):
            mb = MeshBuilder()
            mb.limb((0.0, 0.0, 0.02), (0.0, 0.0, -thigh_len), r_leg * 1.08, r_leg * 0.86, pants, segments=10, caps=True)
            mb.sphere((0.0, 0.0, 0.0), r_leg * 1.08, pants, segments=8, rings=5)
            mb.build(f"{self.name}_thigh_{side}", leg)
            mb = MeshBuilder()
            mb.sphere((0.0, 0.0, 0.0), r_leg * 0.86, pants, segments=8, rings=5)
            mb.limb((0.0, 0.0, 0.0), (0.0, 0.0, -shin_len + 0.04), r_leg * 0.86, r_leg * 0.66, pants, segments=10, caps=True)
            # ankle + shoe
            mb.sphere((0.0, 0.0, -shin_len + 0.03), 0.052, shoes, segments=8, rings=5)
            mb.box((0.0, 0.065, -shin_len - 0.015), (0.105, 0.255, 0.075), shoes)
            mb.sphere((0.0, 0.175, -shin_len - 0.005), 0.056, shoes, segments=8, rings=5, scale=(0.95, 1.25, 0.72))
            mb.box((0.0, 0.06, -shin_len - 0.049), (0.11, 0.27, 0.022), shade(shoes, 0.55))
            mb.build(f"{self.name}_shin_{side}", knee)

        self._set_standing_pose(0.0)

    # ------------------------------------------------------------------ pose helpers
    def _reset(self):
        for j in (self.torso, self.head, self.arm_l, self.arm_r, self.elbow_l, self.elbow_r, self.leg_l, self.leg_r, self.knee_l, self.knee_r):
            j.setHpr(0.0, 0.0, 0.0)
        self.hips.setPos(0.0, 0.0, 0.95)

    def _set_standing_pose(self, t):
        self._reset()
        self.arm_l.setP(3.0)
        self.arm_r.setP(3.0)
        self.elbow_l.setP(8.0)
        self.elbow_r.setP(8.0)
        self.arm_l.setR(-5.0)
        self.arm_r.setR(5.0)

    def set_mode(self, mode: str):
        self.mode = mode

    def face_heading(self, h: float):
        self.root.setH(h)

    def set_root_pos(self, x, y, z=0.0):
        self.root.setPos(x, y, z)

    def update(self, dt: float):
        self.time += dt
        self.head_yaw += (self.head_yaw_target - self.head_yaw) * min(1.0, dt * 4.5)
        self.head_pitch += (self.head_pitch_target - self.head_pitch) * min(1.0, dt * 4.0)
        if self.mode == "sit":
            self._pose_sit(dt, drive=False)
        elif self.mode == "sit_drive":
            self._pose_sit(dt, drive=True)
        elif self.mode == "walk":
            self._pose_walk(dt, self.move_speed if self.move_speed > 0.1 else 1.25, 0.0, lean=0.0)
        elif self.mode == "chase":
            self._pose_walk(dt, self.move_speed if self.move_speed > 0.1 else 3.2, 1.0, lean=12.0)
        elif self.mode == "search":
            self._pose_search(dt)
        elif self.mode == "startled":
            self._pose_startled()
        elif self.mode == "push":
            self._pose_push()
        else:
            self._pose_idle(dt)
        # apply head look on top of pose
        self.head.setH(self.head.getH() + self.head_yaw)
        self.head.setP(self.head.getP() + self.head_pitch)

    def _pose_idle(self, dt):
        self._reset()
        breath = math.sin(self.time * 1.5) * 1.2
        self.torso.setP(breath * 0.6)
        self.arm_l.setP(3.0 + breath)
        self.arm_r.setP(3.0 - breath * 0.6)
        self.elbow_l.setP(10.0)
        self.elbow_r.setP(10.0)
        self.arm_l.setR(-5.0)
        self.arm_r.setR(5.0)
        self.hips.setZ(0.95 + math.sin(self.time * 1.5) * 0.003)

    def _pose_walk(self, dt, speed, urgency, lean=0.0):
        self._reset()
        stride = 0.72 if urgency < 0.5 else 0.86
        cadence = max(0.6, speed / stride) * 2.0 * math.pi
        self.phase += dt * cadence
        amp = 24.0 if urgency < 0.5 else 36.0
        s = math.sin(self.phase)
        c = math.cos(self.phase)
        # legs: thigh swings, knee bends during swing phase
        self.leg_l.setP(amp * s + 3.0)
        self.leg_r.setP(-amp * s + 3.0)
        knee_l = -(10.0 + max(0.0, -c) * (42.0 if urgency < 0.5 else 62.0))
        knee_r = -(10.0 + max(0.0, c) * (42.0 if urgency < 0.5 else 62.0))
        self.knee_l.setP(knee_l)
        self.knee_r.setP(knee_r)
        # feet stay roughly level while planted
        self.knee_l.setR(0.0)
        # counter-swinging arms
        arm_amp = 17.0 if urgency < 0.5 else 34.0
        self.arm_l.setP(-arm_amp * s)
        self.arm_r.setP(arm_amp * s)
        self.elbow_l.setP(16.0 + max(0.0, -s) * (14.0 + 38.0 * urgency))
        self.elbow_r.setP(16.0 + max(0.0, s) * (14.0 + 38.0 * urgency))
        self.arm_l.setR(-5.0)
        self.arm_r.setR(5.0)
        # torso twist, lean, bob
        self.torso.setR(s * 4.0)
        self.torso.setP(lean + 2.0)
        self.head.setH(-s * 2.5)
        bob = abs(math.sin(self.phase)) * (0.022 if urgency < 0.5 else 0.036)
        self.hips.setZ(0.95 - 0.02 + bob)

    def _pose_sit(self, dt, drive=False):
        self._reset()
        breath = math.sin(self.time * 1.3) * 0.8
        self.hips.setPos(0.0, 0.0, 0.035)
        # thighs forward, shins down
        self.leg_l.setP(84.0)
        self.leg_r.setP(84.0)
        self.leg_l.setR(-4.0)
        self.leg_r.setR(4.0)
        self.knee_l.setP(-84.0)
        self.knee_r.setP(-84.0)
        if drive:
            self.torso.setP(6.0 + breath * 0.4)
            # arms reaching to steering wheel
            for arm, elbow, sx in ((self.arm_l, self.elbow_l, -1.0), (self.arm_r, self.elbow_r, 1.0)):
                arm.setP(48.0 + math.sin(self.time * 1.7 + sx) * 2.0)
                arm.setR(sx * -8.0)
                elbow.setP(46.0)
            self.head_yaw_target = max(-18.0, min(18.0, self.head_yaw_target))
        else:
            self.torso.setP(3.0 + breath * 0.5)
            # relaxed hands resting in lap; small fidget / knee taps for natural idle
            fidget = math.sin(self.time * 0.7) * 2.5
            self.arm_l.setP(26.0 + fidget)
            self.arm_r.setP(26.0 - fidget)
            self.arm_l.setR(7.0)
            self.arm_r.setR(-7.0)
            self.elbow_l.setP(56.0 + fidget)
            self.elbow_r.setP(56.0 - fidget)

    def _pose_search(self, dt):
        """Leaning forward, peering into the cupboard (intruder examining evidence)."""
        self._reset()
        self.hips.setPos(0.0, 0.0, 0.92)
        self.torso.setP(20.0 + math.sin(self.time * 1.2) * 2.0)
        self.leg_l.setP(14.0)
        self.leg_r.setP(-8.0)
        self.knee_l.setP(-26.0)
        self.knee_r.setP(-12.0)
        self.arm_l.setP(30.0 + math.sin(self.time * 1.5) * 8.0)
        self.arm_r.setP(24.0 - math.sin(self.time * 1.5) * 8.0)
        self.elbow_l.setP(34.0)
        self.elbow_r.setP(28.0)

    def _pose_startled(self):
        self._reset()
        self.hips.setPos(0.0, 0.0, 0.93)
        self.torso.setP(-4.0)
        self.arm_l.setP(18.0)
        self.arm_r.setP(18.0)
        self.arm_l.setR(-22.0)
        self.arm_r.setR(22.0)
        self.elbow_l.setP(42.0)
        self.elbow_r.setP(42.0)
        self.leg_l.setP(8.0)
        self.leg_r.setP(-10.0)
        self.knee_l.setP(-14.0)
        self.knee_r.setP(-10.0)

    def _pose_push(self):
        """Brief stagger / push-past pose used when Sam shoves past the intruder."""
        self._reset()
        self.hips.setPos(0.0, -0.08, 0.90)
        self.torso.setP(-14.0)
        self.torso.setR(9.0)
        self.arm_l.setP(-28.0)
        self.arm_r.setP(35.0)
        self.arm_l.setR(-30.0)
        self.elbow_l.setP(20.0)
        self.elbow_r.setP(35.0)
        self.leg_l.setP(20.0)
        self.leg_r.setP(-16.0)
        self.knee_l.setP(-30.0)

    def world_head_pos(self) -> Vec3:
        return self.head.getPos(self.root.getParent() if self.root.getParent() is not None else self.root)

    def cleanup(self):
        self.root.removeNode()


class AnimatedCharacter:
    """Panda Actor adapter with the same small API used by the story director.

    Supplied Mixamo clips are loaded as separate GLBs converted from the
    original FBXs. Story movement continues to own world position and heading.
    """

    def __init__(self, parent, name, clips, target_height=1.8):
        self.name = name
        self.mode = "idle"
        self.move_speed = 0.0
        self.head_yaw_target = 0.0
        self.head_pitch_target = 0.0
        self.head_yaw = 0.0
        self.head_pitch = 0.0
        self.time = 0.0
        panda_path = lambda path: Filename.fromOsSpecific(str(path))
        self.root = Actor(panda_path(clips["model"]), {key: panda_path(path) for key, path in clips["animations"].items()})
        self.root.setName(f"character_{name}")
        self.root.reparentTo(parent)
        self._clips = clips["animations"]
        self._current_clip = None
        self._looping = False

        # Blender's FBX->glTF conversion preserves the source's root pivot,
        # which sits away from the mesh. Center it in XY and put its feet on
        # the character root's Z=0 plane without altering its skeleton.
        model_part = self.root.getPart("modelRoot")
        self._model_part = model_part
        if model_part:
            model_part.setH(-90)
            bounds = model_part.getTightBounds()
            if bounds:
                lo, hi = bounds
                model_part.setPos(-(lo.x + hi.x) * 0.5, -(lo.y + hi.y) * 0.5, -lo.z)
                height = max(0.01, hi.z - lo.z)
                self.root.setScale(target_height / height)

        self._quality_proxy = self.root.attachNewNode(f"{name}_medium_block_person")
        palette = _block_palette(name)
        # Actor root is scaled to the authored model height. Counter-scale this
        # proxy so the simplified body remains approximately human-sized.
        actor_scale = max(0.01, self.root.getScale().x)
        self._quality_proxy.setScale(1.0 / actor_scale)
        _build_block_person(self._quality_proxy, name, palette)
        self._quality_proxy.hide()

        self._mode_clips = {
            "sit": "sitting", "sit_drive": "sitting",
            "walk": "walking", "chase": "running", "run": "running",
            "crouch_walk": "crouched_walking", "crouch_idle": "crouched_walking",
            "idle": "walking", "search": "walking", "startled": "walking",
            "discovered": "walking", "push": "walking", "approach_b": "walking",
        }
        self.set_mode("idle")

    def set_graphics_quality(self, quality):
        if int(quality) == 0:
            if self._model_part:
                self._model_part.hide()
            self._quality_proxy.show()
        else:
            if self._model_part:
                self._model_part.show()
            self._quality_proxy.hide()

    def set_mode(self, mode):
        self.mode = mode
        if mode == "idle":
            if "stopping" in self._clips:
                if self._current_clip == "stopping":
                    if not self.root.getAnimControl("stopping").isPlaying():
                        self.root.pose("stopping", self.root.getAnimControl("stopping").getNumFrames() - 1)
                    return
                if self._current_clip == "walking":
                    self.root.stop()
                    self._current_clip = "stopping"
                    self._looping = False
                    self.root.play("stopping")
                    return
                if self._current_clip is None:
                    self._current_clip = "stopping"
                    self.root.pose("stopping", self.root.getAnimControl("stopping").getNumFrames() - 1)
                    return
            if self._current_clip is not None:
                self.root.stop()
                bundle = self.root.getPartBundle("modelRoot")
                bundle.clearControlEffects()
                bundle.forceUpdate()
            self._current_clip = None
            self._looping = False
            return
        clip = self._mode_clips.get(mode)
        if "stopping" in self._clips and mode in {"search", "startled", "discovered", "push"}:
            clip = "stopping"
        if clip not in self._clips:
            clip = "walking" if "walking" in self._clips else next(iter(self._clips), None)
        if clip is None or clip not in self._clips:
            return
        wants_loop = mode in {"walk", "chase", "run", "sit", "sit_drive", "crouch_walk"}
        if clip == self._current_clip and self._looping == wants_loop:
            return
        self.root.stop()
        self._current_clip = clip
        self._looping = wants_loop
        if wants_loop:
            self.root.loop(clip)
        else:
            # These story states are stationary. Freeze the first authored
            # frame instead of replaying a locomotion cycle in place.
            self.root.pose(clip, self.root.getAnimControl(clip).getNumFrames() - 1 if clip == "stopping" else 0)

    def face_heading(self, heading):
        self.root.setH(heading)

    def set_root_pos(self, x, y, z=0.0):
        self.root.setPos(x, y, z)

    def update(self, dt):
        self.time += dt
        self.head_yaw += (self.head_yaw_target - self.head_yaw) * min(1.0, dt * 4.5)
        self.head_pitch += (self.head_pitch_target - self.head_pitch) * min(1.0, dt * 4.0)

    def cleanup(self):
        self.root.cleanup()


def _runtime_character(parent, name, character_id):
    runtime = Path(__file__).resolve().parents[1] / "assets" / "characters" / character_id / "runtime"
    model = runtime / f"{character_id}.glb"
    animations = runtime / "animations"
    if not model.is_file():
        return None
    clips = {path.stem: path for path in animations.glob("*.glb")}
    if not clips:
        return None
    target_height = {"maya": 1.55, "sam": 1.78, "thief": 1.80}[character_id]
    return AnimatedCharacter(parent, name, {"model": model, "animations": clips}, target_height=target_height)


def _block_palette(name):
    key = str(name).lower()
    if "maya" in key:
        return {"skin": SKIN_A, "top": (0.40, 0.16, 0.16, 1), "pants": (0.12, 0.15, 0.22, 1), "hair": (0.08, 0.05, 0.04, 1)}
    if "sam" in key:
        return {"skin": SKIN_A, "top": (0.20, 0.25, 0.30, 1), "pants": (0.12, 0.14, 0.18, 1), "hair": (0.06, 0.05, 0.04, 1)}
    return {"skin": SKIN_B, "top": (0.10, 0.11, 0.13, 1), "pants": (0.13, 0.14, 0.12, 1), "hair": (0.06, 0.05, 0.04, 1)}


def _build_block_person(parent, name, palette):
    """Low-cost chunky standing figure used by the Medium graphics preset."""
    mb = MeshBuilder()
    skin = palette.get("skin", SKIN_A)
    top = palette.get("top", (0.22, 0.24, 0.28, 1))
    pants = palette.get("pants", (0.12, 0.14, 0.18, 1))
    hair = palette.get("hair", (0.06, 0.05, 0.04, 1))
    mb.box((0, 0, 1.25), (0.48, 0.30, 0.68), top)
    mb.box((0, 0, 1.78), (0.30, 0.30, 0.34), skin)
    mb.box((0, -0.015, 1.96), (0.31, 0.31, 0.13), hair)
    for x in (-0.32, 0.32):
        mb.box((x, 0, 1.28), (0.16, 0.27, 0.60), top)
        mb.box((x * 0.40, 0, 0.50), (0.19, 0.30, 0.85), pants)
        mb.box((x * 0.40, 0.10, 0.09), (0.22, 0.42, 0.16), (0.07, 0.065, 0.06, 1))
    mb.build(f"{name}_block_person_mesh", parent)


def make_maya(parent, name="maya"):
    animated = _runtime_character(parent, name, "maya")
    if animated is not None:
        return animated
    palette = {
        "skin": SKIN_A,
        "hair": (0.085, 0.055, 0.04, 1.0),
        "top": (0.34, 0.13, 0.14, 1.0),        # muted burgundy knit
        "sleeve": (0.32, 0.125, 0.135, 1.0),
        "collar": (0.40, 0.17, 0.17, 1.0),
        "zip": (0.16, 0.06, 0.06, 1.0),
        "pants": (0.115, 0.145, 0.215, 1.0),   # dark denim
        "shoes": (0.78, 0.77, 0.73, 1.0),
        "long_hair": True,
    }
    return HumanCharacter(parent, name, palette, height_scale=0.955, shoulder=0.175, hip=0.088, female=True)


def make_intruder(parent, name="intruder"):
    animated = _runtime_character(parent, name, "thief")
    if animated is not None:
        return animated
    palette = {
        "skin": SKIN_B,
        "hair": (0.075, 0.06, 0.05, 1.0),
        "top": (0.105, 0.11, 0.125, 1.0),      # plain charcoal hoodie
        "sleeve": (0.10, 0.105, 0.12, 1.0),
        "collar": (0.06, 0.06, 0.07, 1.0),
        "hood": (0.09, 0.095, 0.11, 1.0),
        "zip": (0.22, 0.22, 0.24, 1.0),
        "pants": (0.13, 0.135, 0.11, 1.0),     # worn olive cargo trousers
        "shoes": (0.055, 0.055, 0.06, 1.0),
        "gloves": SKIN_B,
    }
    return HumanCharacter(parent, name, palette, height_scale=1.035, shoulder=0.215, hip=0.10, female=False)


def make_sam(parent, name="sam"):
    """Create Sam's supplied player avatar when runtime assets are present."""
    return _runtime_character(parent, name, "sam")
