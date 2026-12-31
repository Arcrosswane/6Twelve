"""Reusable, time-based horror presentation for Panda3D."""
from dataclasses import dataclass
import math
import random

from direct.gui.OnscreenImage import OnscreenImage
from panda3d.core import AmbientLight, DirectionalLight, PNMImage, Texture, TransparencyAttrib, Vec3


@dataclass(frozen=True)
class SoundCue:
    time: float
    path: str
    volume: float = 0.65
    pitch: float = 1.0


@dataclass(frozen=True)
class ScareSpec:
    duration: float = 0.95
    attack: float = 0.12
    release: float = 0.22
    visual: str = "camera"
    portrait: str = ""
    actor_offset: tuple = (0.0, 1.15, -1.57)
    actor_heading: float = 180.0
    actor_mode: str = "idle"
    camera_push: float = 0.035
    shake: float = 0.28
    zoom_degrees: float = 2.0
    light_scale: float = 0.80
    vignette: float = 0.38
    screen_warp: float = 0.0
    vhs: float = 0.0
    turn_time: float = 0.0
    hold_at: float = 0.0
    sounds: tuple = ()
    drone: str = ""
    drone_volume: float = 0.20


SOUND = "assets/sounds/"
SCREENS = {
    "catch": ScareSpec(visual="turn", duration=1.05, attack=0.035, release=0.14,
                       shake=1.1, camera_push=0, zoom_degrees=0, light_scale=1,
                       vhs=.85, turn_time=.16, vignette=.72, hold_at=.38,
                       sounds=(SoundCue(0, SOUND + "horror_impact.wav", .75),)),
    "appearance": ScareSpec(sounds=(SoundCue(0, SOUND + "horror_impact.wav", .62),)),
    "doorway": ScareSpec(visual="world", duration=1.4, attack=.22,
                         actor_mode="idle", shake=.12,
                         sounds=(SoundCue(0, SOUND + "door_open.wav", .55),
                                 SoundCue(.24, SOUND + "clothing_rustle_1.wav", .4))),
    "window": ScareSpec(visual="world", duration=1.25, attack=.16, shake=.14,
                        sounds=(SoundCue(0, SOUND + "floor_creak_1.wav", .58),)),
    "environment": ScareSpec(visual="effects", duration=.85, shake=.12,
                             sounds=(SoundCue(0, SOUND + "object_rummage_1.wav", .55),)),
    "audio_visual": ScareSpec(visual="effects", duration=1.5, shake=.16, screen_warp=.012,
                              drone=SOUND + "heartbeat_loop.wav", drone_volume=.16,
                              sounds=(SoundCue(.30, SOUND + "floor_creak_3.wav", .55),)),
    "cinematic": ScareSpec(visual="world", duration=2.0, attack=.35, release=.35,
                           actor_mode="search", shake=.08, camera_push=.06,
                           sounds=(SoundCue(.15, SOUND + "clothing_rustle_2.wav", .45),)),
}


def _vignette_texture(red=False):
    image = PNMImage(128, 128, 4)
    for y in range(128):
        for x in range(128):
            r = math.hypot((x - 63.5) / 63.5, (y - 63.5) / 63.5)
            a = max(0.0, min(1.0, (r - .42) / .85)) ** 2
            image.setXelA(x, y, *((.42, .025, .018) if red else (.025, .008, .012)), a)
    texture = Texture("horror-vignette")
    texture.load(image)
    return texture


def _vhs_frames():
    """Small repeating analog noise frames, generated once."""
    rng = random.Random(612)
    frames = []
    for frame in range(6):
        image = PNMImage(192, 108, 4)
        for y in range(108):
            band = abs(y - (frame * 19 + 9) % 108) < 3
            for x in range(192):
                grain = rng.random()
                if y % 3 == 0:
                    image.setXelA(x, y, .03, .02, .04, .42 + .22 * grain)
                elif band:
                    image.setXelA(x, y, .75, .25 + .3 * grain, .36, .22 * grain)
                else:
                    # Offset colored noise gives the interference a chromatic fringe.
                    red = rng.random()
                    image.setXelA(x, y, red, grain * .65, 1 - red, .19 * grain)
        tex = Texture(f"vhs_{frame}")
        tex.load(image)
        frames.append(tex)
    return frames


class JumpscareManager:
    """One presentation at a time. Story code supplies the trigger and anchor."""
    def __init__(self, base, audio, lighting):
        self.base, self.audio, self.lighting = base, audio, lighting
        self.active = False
        self.holding = False
        self.seen = set()
        self._vignette_texture = _vignette_texture()
        self._red_vignette_texture = _vignette_texture(red=True)
        self._actor = self._owned_actor = self._portrait = self._vignette = None
        self._actor_state = self._camera_state = self._light_state = None
        self._drone_key = None
        self._callback = None
        self._hidden_buttons = []
        self._hidden_hud = None
        self._actor_fill = None
        self._vhs_frames = _vhs_frames()
        self._vhs = None
        self._turn_hpr = None

    def play(self, name, *, trigger_id=None, condition=True, anchor=None, actor=None, on_complete=None):
        """World reveals require an anchor. Supplied actors remain owned by the caller."""
        if not condition or self.active or (trigger_id is not None and trigger_id in self.seen):
            return False
        spec = SCREENS[name]
        if spec.visual == "world" and anchor is None and actor is None:
            raise ValueError("A world reveal requires an anchor or an existing actor")
        self.spec = spec
        self.holding = False
        self._callback = on_complete
        self.elapsed = 0.0
        self._fired = set()
        self._camera_state = (self.base.camera.getParent(), self.base.camera.getTransform(),
                              self.base.camLens.getFov())
        self._light_state = (self.lighting.ambient.getColor(), self.lighting.key_light.getColor())
        self.active = True
        try:
            if spec.visual in {"turn", "portrait"}:
                self._hidden_buttons = [b for b in self.base.hud.scene_buttons if not b.isHidden()]
                for button in self._hidden_buttons:
                    button.hide()
            if spec.visual == "turn":
                if actor is None:
                    raise ValueError("A camera turn requires an existing actor")
                self._actor = actor
                self._actor_state = actor.mode
                target = actor.root.getPos(self.base.render) + Vec3(0, 0, 1.45)
                aim = self.base.camera.getParent().attachNewNode("scare_aim")
                aim.setPos(self.base.camera.getPos())
                aim.lookAt(self.base.render, target)
                self._turn_hpr = aim.getHpr()
                aim.removeNode()
            elif spec.visual == "portrait":
                self._portrait = OnscreenImage(image=spec.portrait, parent=self.base.render2d,
                                               scale=(1, 1, 1))
                self._portrait.setDepthTest(False)
                self._portrait.setDepthWrite(False)
                self._portrait.setBin("fixed", 2000)
            elif spec.visual in {"camera", "world"}:
                if actor is not None:
                    self._actor = actor
                    self._actor_state = actor.mode
                    actor.set_mode(spec.actor_mode)
                    light = AmbientLight("existing_scare_actor_fill")
                    light.setColor((.12, .10, .09, 1))
                    self._actor_fill = actor.root.attachNewNode(light)
                    actor.root.setLight(self._actor_fill)
                else:
                    from systems.character_system import make_intruder
                    parent = self.base.camera if spec.visual == "camera" else anchor
                    self._owned_actor = self._actor = make_intruder(parent, "scare_thief")
                    self._actor.root.setPos(*spec.actor_offset if spec.visual == "camera" else (0, 0, 0))
                    self._actor.root.setH(spec.actor_heading if spec.visual == "camera" else 0)
                    self._actor.set_mode(spec.actor_mode)
                    ambient = AmbientLight("scare_fill")
                    ambient.setColor((.42, .36, .34, 1))
                    fill = self._actor.root.attachNewNode(ambient)
                    key = DirectionalLight("scare_key")
                    key.setColor((.65, .52, .46, 1))
                    key_np = self._actor.root.attachNewNode(key)
                    key_np.setHpr(-35, -25, 0)
                    self._actor.root.setLight(fill)
                    self._actor.root.setLight(key_np)
            vignette = self._red_vignette_texture if spec.visual == "turn" else self._vignette_texture
            self._vignette = OnscreenImage(image=vignette, parent=self.base.render2d,
                                         scale=(1, 1, 1))
            self._vignette.setTransparency(TransparencyAttrib.MAlpha)
            self._vignette.setDepthTest(False)
            self._vignette.setDepthWrite(False)
            self._vignette.setBin("fixed", 2001)
            if spec.vhs:
                self._vhs = OnscreenImage(image=self._vhs_frames[0], parent=self.base.render2d,
                                          scale=(1, 1, 1))
                self._vhs.setTransparency(TransparencyAttrib.MAlpha)
                self._vhs.setDepthTest(False)
                self._vhs.setDepthWrite(False)
                self._vhs.setBin("fixed", 2002)
            if spec.drone:
                self._drone_key = "horror_tension"
                self.audio.start_loop(self._drone_key, spec.drone, spec.drone_volume, "sfx", fade_in=.18)
            self._update_visuals(0)
            self._play_cues()
            if trigger_id is not None:
                self.seen.add(trigger_id)
        except Exception:
            self.cancel()
            raise
        return True

    def _play_cues(self):
        for i, cue in enumerate(self.spec.sounds):
            if i not in self._fired and self.elapsed >= cue.time:
                self._fired.add(i)
                self.audio.play_sfx(cue.path, volume=max(0, min(.85, cue.volume)), pitch=cue.pitch)

    def hide_hud(self):
        """Call after the normal HUD update while a presentation is active."""
        hud = self.base.hud
        widgets = (hud.prompt, hud.hint_text, hud.subtitle, hud.story_text, hud.crosshair,
                   hud.flashlight_reminder)
        if self._hidden_hud is None:
            self._hidden_hud = [widget for widget in widgets if not widget.isHidden()]
        for widget in widgets:
            widget.hide()

    def _envelope(self):
        s = self.spec
        return min(1.0, self.elapsed / max(.001, s.attack),
                   max(0.0, (s.duration - self.elapsed) / max(.001, s.release)))

    def _update_visuals(self, dt):
        s = self.spec
        strength = self._envelope()
        parent, transform, fov = self._camera_state
        camera = self.base.camera
        if camera.getParent() == parent:
            pos = transform.getPos()
            quat = transform.getQuat()
            hpr = transform.getHpr()
            offset = Vec3(s.shake * .012 * math.sin(self.elapsed * 43),
                          s.camera_push, s.shake * .009 * math.cos(self.elapsed * 37)) * strength
            camera.setPos(pos + quat.xform(offset))
            if self._turn_hpr is not None and s.turn_time:
                t = min(1.0, self.elapsed / s.turn_time)
                t = t * t * (3 - 2 * t)
                target = self._turn_hpr
                heading = hpr.x + ((target.x - hpr.x + 180) % 360 - 180) * t
                pitch = hpr.y + (target.y - hpr.y) * t
                roll = hpr.z + (target.z - hpr.z) * t
            else:
                heading, pitch, roll = hpr.x, hpr.y, hpr.z
            camera.setHpr(heading + s.shake * strength * math.sin(self.elapsed * 39),
                          pitch + s.shake * strength * math.cos(self.elapsed * 31), roll)
            self.base.camLens.setFov(max(10, fov.x - s.zoom_degrees * strength),
                                     max(10, fov.y - s.zoom_degrees * strength))
        for light, original in zip((self.lighting.ambient, self.lighting.key_light), self._light_state):
            factor = 1 + (s.light_scale - 1) * strength
            light.setColor((original.x * factor, original.y * factor, original.z * factor, original.w))
        if self._vignette:
            self._vignette.setColorScale(1, 1, 1, s.vignette * strength)
            warp = s.screen_warp * strength * math.sin(self.elapsed * 24)
            self._vignette.setScale(1 + abs(warp), 1, 1 - abs(warp))
        if self._portrait:
            warp = s.screen_warp * strength * math.sin(self.elapsed * 24)
            self._portrait.setScale(1 + .10 * strength + abs(warp), 1,
                                    1 + .10 * strength - abs(warp))
        if self._vhs:
            self._vhs.setTexture(self._vhs_frames[int(self.elapsed * 24) % len(self._vhs_frames)], 1)
            self._vhs.setColorScale(1, 1, 1, s.vhs * strength)
        if self._actor:
            self._actor.update(dt)
        if self._drone_key and self.elapsed >= s.duration - s.release:
            self.audio.set_loop_scale(self._drone_key, max(0, strength))

    def update(self, dt):
        if not self.active or self.holding:
            return
        self.elapsed = min(self.spec.duration, self.elapsed + max(0.0, dt))
        if self.spec.hold_at:
            self.elapsed = min(self.elapsed, self.spec.hold_at)
        self._play_cues()
        self._update_visuals(dt)
        if self.spec.hold_at and self.elapsed >= self.spec.hold_at:
            self.holding = True
            self.hide_hud()
            # Leave the in-world reveal readable while the retry prompt waits.
            if self._vhs:
                self._vhs.setColorScale(1, 1, 1, .32)
            if self._vignette:
                self._vignette.setColorScale(1, 1, 1, .30)
            callback, self._callback = self._callback, None
            if callback:
                callback()
            return
        if self.elapsed >= self.spec.duration:
            callback = self._callback
            self.cancel()
            if callback:
                callback()

    def cancel(self):
        """Restore state even on restart, scene change or interrupted playback."""
        if not self.active:
            return
        if self._camera_state:
            parent, transform, fov = self._camera_state
            if self.base.camera.getParent() == parent:
                self.base.camera.setTransform(transform)
            self.base.camLens.setFov(fov.x, fov.y)
        if self._light_state:
            self.lighting.ambient.setColor(self._light_state[0])
            self.lighting.key_light.setColor(self._light_state[1])
        for image in (self._portrait, self._vignette, self._vhs):
            if image:
                image.destroy()
        for button in self._hidden_buttons:
            button.show()
        self._hidden_buttons = []
        for widget in self._hidden_hud or ():
            widget.show()
        self._hidden_hud = None
        if self._actor_fill and self._actor:
            self._actor.root.clearLight(self._actor_fill)
            self._actor_fill.removeNode()
            self._actor_fill = None
        if self._owned_actor:
            self._owned_actor.cleanup()
            self._owned_actor.root.removeNode()
        elif self._actor and self._actor_state:
            self._actor.set_mode(self._actor_state)
        if self._drone_key:
            self.audio.stop_loop(self._drone_key)
        self._actor = self._owned_actor = self._portrait = self._vignette = None
        self._vhs = self._turn_hpr = None
        self._camera_state = self._light_state = self._actor_state = None
        self._drone_key = self._callback = None
        self.active = False
        self.holding = False

    def reset(self):
        self.cancel()
        self.seen.clear()
