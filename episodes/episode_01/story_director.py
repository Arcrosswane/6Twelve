"""Six-scene narrative director for 6TWELVE on one persistent world.

Public order: Forest Road, Arriving Home, The Door Slam, Something Isn't Right,
Leaving The House, The House Is Not Safe. Internal state IDs remain stable.
"""

import math
import random

from panda3d.core import Vec3

from config import settings
from episodes.episode_01.house_builder import Z_F1, Z_F2, Z_GROUND, Z_MID_1, Z_MID_2
from environments.world.world_roads import forest_road_center_x
from systems.bathroom_mirror import WORLD_CAMERA
from systems.character_system import make_intruder, make_maya
from systems.living_room_tv import LivingRoomTV

WOOD_STEPS = [f"assets/sounds/footstep_wood_{i}.wav" for i in (1, 2, 3)]
STAIR_STEPS = [f"assets/sounds/footstep_stair_{i}.wav" for i in (1, 2)]
CONCRETE_STEPS = [f"assets/sounds/footstep_concrete_{i}.wav" for i in (1, 2, 3)]
GRASS_STEPS = [f"assets/sounds/footstep_grass_{i}.wav" for i in (1, 2)]
CREAKS = [f"assets/sounds/floor_creak_{i}.wav" for i in (1, 2, 3)]
INTRUDER_STEPS = [f"assets/sounds/intruder_footstep_{i}.wav" for i in (1, 2, 3)]
RUMMAGE = [f"assets/sounds/object_rummage_{i}.wav" for i in (1, 2)]
CLOTHING = [f"assets/sounds/clothing_rustle_{i}.wav" for i in (1, 2)]

# Intruder entry path through the attic to Cupboard A (house-local x, y, z)
INGRESS_ROUTE = [
    (2.40, 5.55, Z_F2), (2.40, 6.95, Z_F2), (3.25, 8.50, Z_F2), (5.20, 9.15, Z_F2),
    (7.35, 9.15, Z_F2), (8.45, 8.45, Z_F2), (8.72, 8.12, Z_F2),
]
# Intruder chase route from the attic to the front porch (house-local x, y, z)
ESCAPE_ROUTE = [
    (8.20, 8.45, Z_F2), (7.35, 9.15, Z_F2), (5.20, 9.15, Z_F2), (3.25, 8.50, Z_F2),
    (2.45, 6.95, Z_F2), (2.45, 5.75, Z_F2), (7.00, 5.55, Z_F2), (11.70, 5.70, Z_F2),
    (11.80, 7.25, Z_F2), (11.80, 9.50, None), (11.80, 11.25, Z_MID_2), (13.95, 11.25, Z_MID_2),
    (14.00, 9.60, None), (14.00, 7.30, Z_F1), (12.60, 5.90, Z_F1), (11.80, 6.60, Z_F1),
    (11.80, 7.50, Z_F1), (11.80, 9.60, None), (11.80, 11.25, Z_MID_1), (13.95, 11.25, Z_MID_1),
    (14.00, 9.60, None), (14.00, 7.30, Z_GROUND), (12.90, 7.10, Z_GROUND), (10.95, 7.10, Z_GROUND),
    (9.20, 7.30, Z_GROUND), (8.40, 4.90, Z_GROUND), (6.90, 2.70, Z_GROUND), (6.90, 1.05, Z_GROUND),
    (6.90, -0.25, Z_GROUND), (6.90, -1.05, 0.18), (6.90, -1.75, 0.02), (6.60, -2.60, 0.02),
]

# The post-discovery walk stays indoors and visits both lower floors.
HOUSE_WALK_ROUTE = ESCAPE_ROUTE[:-5]
HOUSE_WALK_RETURN = HOUSE_WALK_ROUTE[8:]
HOUSE_WALK_SPEED = 2.1


class StoryDirector:
    SCENES = (
        "Scene 1 | Forest Road",
        "Scene 2 | Arriving Home",
        "Scene 3 | The Door Slam",
        "Scene 4 | Something Isn't Right",
        "Scene 5 | Leaving",
        "Scene 6 | The House Is Not Safe",
    )
    # Keep existing episode state IDs stable. Display and shortcut numbers
    # follow the story order, with state 6 reserved for The Door Slam.
    SCENE_INDEX = {1: 0, 2: 1, 6: 2, 3: 3, 4: 4, 5: 5}

    def _scene_title(self):
        return self.SCENES[self.SCENE_INDEX[self.scene]]

    LOOP_DEFS = (
        ("forest_amb", "assets/sounds/forest_ambience.wav", 0.62, "ambience"),
        ("res_amb", "assets/sounds/residential_ambience.wav", 0.55, "ambience"),
        ("wind", "assets/sounds/wind_loop.wav", 0.32, "ambience"),
        ("house_amb", "assets/sounds/house_ambience.wav", 0.34, "ambience"),
        ("attic_amb", "assets/sounds/attic_ambience.wav", 0.50, "ambience"),
        ("fridge_hum", "assets/sounds/fridge_hum.wav", 0.30, "ambience"),
        ("computer_fan", "assets/sounds/computer_fan.wav", 0.42, "ambience"),
        ("heartbeat", "assets/sounds/heartbeat_loop.wav", 0.55, "ambience"),
        ("rain", "assets/sounds/rain_loop.wav", 0.45, "ambience"),
        ("engine_idle", "assets/sounds/car_engine_loop.wav", 0.40, "sfx"),
        ("engine_drive", "assets/sounds/car_drive_loop.wav", 0.50, "sfx"),
        ("tyres", "assets/sounds/tyre_roll_loop.wav", 0.42, "sfx"),
    )

    def __init__(self, base, episode, player, lighting, phone, hud):
        self.base = base
        self.episode = episode
        self.house = episode.house
        self.car = episode.car
        self.world = episode.world
        self.player = player
        self.lighting = lighting
        self.phone = phone
        self.hud = hud
        self.audio = base.audio_mgr
        self.weather = getattr(base, "weather_sys", None)
        self.flashlight = getattr(base, "flashlight", None)

        self.scene = 1
        self.elapsed = 0.0
        self.mode = "cutscene"
        self.transitioning = True
        self.can_drive = False
        self.car_look_enabled = False
        self.hiding = False
        self.ending_started = False
        self.paused = False

        self.maya = None
        self.intruder = None
        self.graphics_quality = 1
        self._timers = []
        self._loop_values = {}
        self._last_objective = None
        self._rng = random.Random(612)
        self.tv = LivingRoomTV(self.house.root, self.audio)
        self.couch_anchor = self.house.root.attachNewNode("couch_eye")
        self.couch_anchor.setPos(6.9, 9.43, Z_GROUND + 1.17)
        self.couch_anchor.setHpr(180, -7, 0)
        self.slam_source = self.house.root.attachNewNode("upstairs_door_sound")
        self.slam_source.setPos(8.6, 4.6, Z_F1 + 1.35)
        self._reset_state()

    def set_graphics_quality(self, quality: int):
        self.graphics_quality = max(0, min(2, int(quality)))
        for character in (self.maya, self.intruder):
            if character is not None and hasattr(character, "set_graphics_quality"):
                character.set_graphics_quality(self.graphics_quality)

    # ============================== state ====================================
    def _reset_state(self):
        self.elapsed = 0.0
        self.hiding = False
        self.ending_started = False
        self._timers = []
        self._last_objective = None
        self._phone_peek = 0.0
        self._car_look_yaw = 0.0
        self._car_look_pitch = 0.0
        self._drive_camera_roll = 0.0
        self._drive_camera_bob = 0.0
        self._seat_yaw = 0.0
        self._seat_pitch = 0.0
        self._hide_yaw = 0.0
        self._hide_pitch = 0.0
        self._engine_on = False
        self._auto_drive_active = False
        self._auto_drive_time = 0.0
        self._door_close_timer = 0.0
        self._cabin_light_timer = 0.0
        # scene 1 / 2
        self._alert1_sent = False
        self._maya_text_sent = False
        self._scene1_close_timer = 0.0
        self._s1_peek = 0.0
        self._garage_auto_opened = False
        self._exited_car = False
        self._entered_house = False
        self._s2_headphones_started = False
        self._last_kitchen_feedback = None
        self._door_stage = "idle"
        self._door_timer = 0.0
        self._door_rooms = set()
        # scene 3
        self._alert2_sent = False
        self._alert2_dismissed = False
        self._door_checked = False
        self._expect_door_check = False
        self._s3_resuming = False
        # scene 4
        self._door_secured = False
        self._maya_spawned = False
        self._s4_car_entered = False
        # scene 5
        self._alert3_sent = False
        self._return_hint_shown = False
        self._far_hint_shown = False
        self._arrived_home = False
        self._exited_at_house = False
        self._exit_dialogue = False
        self._blackout_done = False
        self._visited = set()
        self._clue_found = False
        self._pending_clue_from_a = False
        self._hiding_started = False
        self._hiding_done = False
        self._intruder_state = "idle"
        self._intruder_timer = 0.0
        self._intruder_wp = 0
        self._intruder_step_timer = 0.0
        self._intruder_route = []
        self._discover_time = 0.0
        self._escape_active = False
        self._escape_grace = 0.0
        self._catch_timer = 0.0
        self._caught_count = 0
        self._visited_rooms_count = 0
        self._last_room = None
        # footsteps
        self._last_player_pos = None
        self._step_dist = 0.0

    def _cleanup_characters(self):
        for attr in ("maya", "intruder"):
            ch = getattr(self, attr, None)
            if ch is not None:
                try:
                    ch.cleanup()
                except Exception:
                    pass
                setattr(self, attr, None)

    # ================================================================== start / restart
    def start(self):
        self.tv.set_playing(False)
        self.base.jumpscares.reset()
        self.player.set_crouched(False, force=True)
        self._timers = []
        self._cleanup_characters()
        self._reset_state()
        self._loop_values = {}
        self.audio.stop_all_loops()
        self.audio.set_muffled(0.0)
        self.phone.dismiss()
        self.hud.hide_ending()
        self.hud.reset_transitions()
        self.hud.demo_qa = False
        self.hud.set_crosshair(False)

        # house + power reset
        self.house.reset_doors_for_new_game()
        self.house.reset_kitchen()
        self.house.set_glows_visible(True)
        self.house.set_monitor(False)
        for sb in self.house.switchboards.values():
            sb.is_on = True
        self.episode.power_sys.set_power(True)
        self.world.set_neighbor_lights(True)
        if self.lighting.current_preset != "night":
            self.lighting.apply_preset("night")

        # car reset on the forest road, facing along the curve toward the junction
        y0 = -570.0
        x0 = forest_road_center_x(y0)
        ahead = forest_road_center_x(y0 + 4.0)
        heading = math.degrees(math.atan2(-(ahead - x0), 4.0))
        self.car.root.setPos(x0, y0, 0.0)
        self.car.root.setH(heading)
        self.car.speed = 0.0
        self.car.occupied = True
        self.car._apply_doors()
        self.car.set_door("driver", False)
        self.car.set_door("passenger", False)
        self.car.set_headlights(True)
        self.car.set_cabin_light(True)
        self.car.set_glass_visible(False)
        self._engine_on = True
        self._cabin_light_timer = 0.0

        for key, path, vol, cat in self.LOOP_DEFS:
            self.audio.start_loop(key, path, vol, cat, fade_in=0.05)

        self.scene = 1
        self.mode = "car"
        self.can_drive = True
        self.car_look_enabled = False
        self.transitioning = False
        self.paused = False
        self._camera_in_car()
        self._place_sam_in_driver_seat(True)
        if self.flashlight is not None:
            self.flashlight.set_enabled(False)
        self._last_player_pos = None
        self.hud.set_story(self.SCENES[0], "Drive through the forest road toward home.")
        self.hud.set_hint("W/S accelerate / brake   |   A/D steer   |   Click phone alerts to read them", 11.0)

    def jump_to_scene(self, scene_number):
        """Start a selected scene directly from the HUD scene shortcuts."""
        scene_number = int(scene_number)
        if scene_number < 1 or scene_number > len(self.SCENES):
            return
        self.start()
        if scene_number == 1:
            return
        self.transitioning = False
        if scene_number == 2:
            self._scene2_mid()
            self._resume_drive_scene2()
        elif scene_number == 3:
            self._begin_door_slam()
        elif scene_number == 4:
            self._scene3_mid()
            self._after_scene3_fade_in()
        elif scene_number == 5:
            self.car.root.setPos(-10.2, 5.9, 0.0)
            self.car.root.setH(90.0)
            self.car.speed = 0.0
            self.car.occupied = False
            self._scene4_mid()
            self._after_scene4_fade_in()
        else:
            self._scene5_mid(from_north=True)

    def restart(self):
        self.start()

    def cleanup(self):
        self.tv.cleanup()
        self.couch_anchor.removeNode()
        self.slam_source.removeNode()
        self.base.jumpscares.reset()
        self._cleanup_characters()
        self.audio.stop_all_loops()

    # ================================================================== small helpers
    def _schedule(self, delay, cb):
        self._timers.append([delay, cb])

    def _run_timers(self, dt):
        for t in list(self._timers):
            t[0] -= dt
            if t[0] <= 0.0:
                try:
                    self._timers.remove(t)
                except ValueError:
                    pass
                t[1]()

    def _objective(self, text, hint=None, hint_hold=7.0):
        if text != self._last_objective:
            self._last_objective = text
            self.hud.set_story(self._scene_title(), text)
        if hint:
            self.hud.set_hint(hint, hint_hold)

    def _say(self, speaker, text, duration=3.4):
        self.hud.say(speaker, text, duration)

    def _player_world(self):
        return self.player.np.getPos()

    def _player_local(self):
        return self.house.world_to_local(self.player.np.getPos())

    def _player_local_floor(self):
        p = self.house.world_to_local(self.player.np.getPos())
        return p, p.z - 0.88

    def _place_player_local(self, hx, hy, floor_z, yaw_local=0.0, pitch=0.0):
        self.player.np.setPos(*self.house.local_to_world(hx, hy, floor_z + 0.88))
        self.player.camera.set_yaw(90.0 + yaw_local)
        self.player.camera.pitch = pitch
        self.player.camera.pivot.setP(pitch)
        self._last_player_pos = self.player.np.getPos()
        self._step_dist = 0.0

    def _camera_in_car(self):
        self.base.camera.reparentTo(self.car.driver_eye_anchor)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(self._car_look_yaw, -2.0 + self._car_look_pitch, 0.0)
        cam = self.base.camera
        print("[CAR-DIAG] camera world pos", self.car._fmt_vec(cam.getPos(self.base.render)),
              "world HPR", self.car._fmt_vec(cam.getHpr(self.base.render)),
              "car-relative pos", self.car._fmt_vec(cam.getPos(self.car.root)),
              "car-relative HPR", self.car._fmt_vec(cam.getHpr(self.car.root)),
              "FOV", self.base.camLens.getFov())
        model = self.car._supplied_model
        if model is not None:
            b = model.getTightBounds(self.car.root)
            p = cam.getPos(self.car.root)
            inside = bool(b and all(b[0][i] <= p[i] <= b[1][i] for i in range(3)))
            print("[CAR-DIAG] camera inside GLB axis-aligned bounds:", inside,
                  "(rough test; bounds include exterior and do not prove mesh intersection)")

    def _place_sam_in_driver_seat(self, seated):
        avatar = getattr(self.player, "avatar", None)
        if avatar is None:
            return
        body = getattr(self.player, "body", None)
        if seated:
            avatar.root.reparentTo(self.car.driver_seat_anchor)
            avatar.root.setPos(0.0, 0.0, -0.05)
            avatar.root.setH(0.0)
            avatar.seated_in_vehicle = True
            avatar.set_mode("sit_drive")
            avatar.root.show(WORLD_CAMERA)
            if body is not None:
                body.root.hide(WORLD_CAMERA)
        else:
            avatar.root.reparentTo(self.player.np)
            avatar.root.setPos(0.0, 0.18, -settings.PLAYER_HEIGHT * 0.5)
            avatar.root.setH(0.0)
            avatar.seated_in_vehicle = False
            avatar.set_mode("idle")
            avatar.root.hide(WORLD_CAMERA)
            if body is not None:
                body.root.show(WORLD_CAMERA)

    def _camera_on_player(self):
        self.base.camera.reparentTo(self.player.camera.pivot)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(0.0, 0.0, 0.0)

    def _transition(self, out_dur, mid_cb, in_dur, done_cb=None):
        self.transitioning = True
        self.hud.set_prompt("")

        def _mid():
            mid_cb()

            def _after():
                self.transitioning = False
                if done_cb is not None:
                    done_cb()

            self.hud.fade_to(0.0, in_dur, _after)

        self.hud.fade_to(1.0, out_dur, _mid)

    def _garage_open(self):
        gd = self.house.garage_door
        return gd.is_open or gd.progress > 0.72

    def _near_workstation(self):
        p, fz = self._player_local_floor()
        return 2.7 < fz < 4.4 and 6.2 < p.x < 9.4 and 9.5 < p.y < 11.2 and math.hypot(p.x - 6.9, p.y - 10.78) < 1.95

    def _near_cupboard_b(self):
        p, fz = self._player_local_floor()
        if not (5.9 < fz < 7.3):
            return False
        return 8.35 < p.x < 10.02 and 7.28 < p.y < 8.75 and math.hypot(p.x - 9.75, p.y - 8.0) < 1.95

    def _car_exit_world(self, z=0.9):
        # Convert the driver-door point from car-local space into world space.
        return self.base.render.getRelativePoint(self.car.root, Vec3(-1.52, 0.08, z))

    def _near_car_door(self, radius=2.4):
        return (self.player.np.getPos() - self._car_exit_world(0.9)).length() < radius

    def _prereq_done(self):
        return {"living", "kitchen", "hall1", "bath", "bed", "hall2"} <= self._visited

    # ================================================================== environment audio / footsteps
    def _set_loop(self, key, scale):
        scale = max(0.0, min(1.5, scale))
        if abs(self._loop_values.get(key, -99.0) - scale) < 0.02:
            return
        self._loop_values[key] = scale
        self.audio.set_loop_scale(key, scale)

    def _update_car_audio(self, dt):
        in_car = self.mode == "car"
        if in_car or self._auto_drive_active or self._engine_on:
            spd = abs(self.car.speed)
            self._set_loop("engine_idle", 0.42 if (in_car or self._auto_drive_active) else 0.30)
            self._set_loop("engine_drive", min(0.55, (spd / 16.0) * 0.55))
            self._set_loop("tyres", min(0.42, (spd / 14.0) * 0.42))
            self.audio.set_loop_pitch("engine_idle", 0.95 + min(0.30, spd / 40.0))
            self.audio.set_loop_pitch("engine_drive", 0.80 + min(1.0, spd / 16.0))
            self.audio.set_loop_pitch("tyres", 0.80 + min(0.9, spd / 16.0))
        else:
            self._set_loop("engine_idle", 0.0)
            self._set_loop("engine_drive", 0.0)
            self._set_loop("tyres", 0.0)

    def _update_env_audio(self, dt):
        if self.scene == 1:
            self._set_loop("forest_amb", 0.70)
            self._set_loop("wind", 0.38)
            self._set_loop("res_amb", 0.0)
        else:
            self._set_loop("forest_amb", 0.0)
        mode = self.mode
        if mode in ("foot", "seated", "hiding"):
            p, fz = self._player_local_floor()
        else:
            p, fz = None, 0.0
        inside = p is not None and 0.0 <= p.x <= 15.2 and 0.0 <= p.y <= 12.6 and fz > -0.15
        garage = inside and p.x > 10.6 and p.y < 6.4 and fz < 1.0
        ground = fz < 2.2
        first = 2.6 < fz < 4.4
        third = fz > 5.6
        attic_region = inside and third and p.y > 6.4 and p.x < 10.6
        if self.scene >= 2:
            if mode == "car":
                self._set_loop("res_amb", 0.30)
                self._set_loop("wind", 0.12)
            elif inside:
                self._set_loop("res_amb", 0.06)
                self._set_loop("wind", 0.05)
            else:
                self._set_loop("res_amb", 0.55 if self.scene < 5 else 0.42)
                self._set_loop("wind", 0.30 if self.scene < 5 else 0.22)
        self._set_loop("house_amb", (0.34 if not garage else 0.25) if inside and mode in ("foot", "hiding", "seated") else 0.0)
        if mode in ("foot", "hiding") and inside:
            self._set_loop("attic_amb", 0.55 if (attic_region or mode == "hiding") else (0.16 if third else 0.0))
        elif mode == "seated":
            self._set_loop("attic_amb", 0.16)
        else:
            self._set_loop("attic_amb", 0.0)
        # kitchen fridge hum when near the kitchen
        if inside and ground and mode in ("foot", "seated") and self.scene in (2, 3, 4, 5, 6):
            d_kit = math.hypot(p.x - 1.6, p.y - 9.2)
            near = max(0.0, 1.0 - d_kit / 6.5)
            self._set_loop("fridge_hum", 0.34 * near if not (self.scene == 5 and self._blackout_done) else 0.0)
        else:
            self._set_loop("fridge_hum", 0.0)
        # workstation fan (stops in blackout)
        fan = 0.0
        if self.scene in (2, 3, 4) or (self.scene == 5 and not self._blackout_done):
            if mode == "seated":
                fan = 0.55
            elif inside and first and math.hypot(p.x - 6.9, p.y - 11.3) < 4.2:
                fan = 0.34
        self._set_loop("computer_fan", fan)
        # heartbeat + hiding
        hb = 0.0
        if self.mode == "hiding":
            hb = 0.50 if self._intruder_state != "discovered" else 0.95
        elif self._escape_active and self.mode == "foot":
            hb = 0.42
        self._set_loop("heartbeat", hb)
        self._set_loop("rain", 0.5 if (self.weather is not None and self.weather.rain_enabled) else 0.0)

    def _update_footsteps(self, dt):
        if self.mode != "foot" or self.transitioning:
            self._last_player_pos = self._player_world()
            self._step_dist = 0.0
            return
        pos = self._player_world()
        if self._last_player_pos is None:
            self._last_player_pos = pos
            return
        delta = pos - self._last_player_pos
        dist = math.hypot(delta.x, delta.y)
        self._last_player_pos = pos
        if dist > 0.3 or dist < 0.0005:
            # teleported / standing still
            return
        self._step_dist += dist
        sprinting = bool(self.base.input_mgr.keys.get("sprint")) and dist > 0.01
        stride = 0.66 if sprinting else 0.56
        if self._step_dist >= stride:
            self._step_dist = 0.0
            self._play_footstep(pos, sprinting)

    def _play_footstep(self, pos, sprinting=False):
        p = self.house.world_to_local(pos)
        fz = p.z - 0.88
        in_footprint = 0.0 <= p.x <= 15.2 and 0.0 <= p.y <= 12.6 and fz > -0.15
        if in_footprint:
            if p.x > 10.6 and p.y < 6.4 and fz < 0.9:
                pool = CONCRETE_STEPS
            elif p.x > 10.6 and p.y > 6.4:
                pool = STAIR_STEPS
            elif p.y < 1.25 and fz < 0.9:
                pool = CONCRETE_STEPS
            else:
                pool = WOOD_STEPS
        else:
            # outside: concrete on porch/walkway/driveway/road, grass elsewhere
            world_x = pos.x
            pool = CONCRETE_STEPS if (p.y < 1.3 and fz < 0.75) or (world_x > -8.6) else GRASS_STEPS
        vol = 0.46 if sprinting else 0.34
        pitch = self._rng.uniform(0.93, 1.07)
        self.audio.play_sfx(self._rng.choice(pool), volume=vol, pitch=pitch)
        if in_footprint and pool is WOOD_STEPS:
            chance = 0.22 if self.scene == 5 else 0.07
            if self._rng.random() < chance:
                self.audio.play_sfx(self._rng.choice(CREAKS), volume=0.22 if self.scene == 5 else 0.14, pitch=self._rng.uniform(0.9, 1.08))
        if p.x > 10.6 and p.y > 6.4 and pool is STAIR_STEPS and self._rng.random() < 0.3:
            self.audio.play_sfx(self._rng.choice(CREAKS), volume=0.30, pitch=self._rng.uniform(0.72, 0.9))

    # ================================================================== main update
    def update(self, dt):
        if self.paused:
            return
        self.elapsed += dt
        self._run_timers(dt)
        self.phone.update(dt)
        self.tv.update(dt)
        self.car.update_trunk(dt)

        # car door auto-close timer
        if self._door_close_timer > 0.0:
            self._door_close_timer -= dt
            if self._door_close_timer <= 0.0:
                self.car.set_door("driver", False)
                self.audio.play_sfx("assets/sounds/car_door_close.wav", volume=0.55)
        if self._cabin_light_timer > 0.0:
            self._cabin_light_timer -= dt
            if self._cabin_light_timer <= 0.0 and self.scene == 1:
                self.car.set_cabin_light(False)

        if self.mode == "ending":
            self._update_car_audio(dt)
            self._update_env_audio(dt)
            return

        self._update_car_audio(dt)
        self._update_env_audio(dt)
        self._update_footsteps(dt)

        if self.scene == 1:
            self._update_scene1(dt)
        elif self.scene == 2:
            self._update_scene2(dt)
        elif self.scene == 3:
            self._update_scene3(dt)
        elif self.scene == 4:
            self._update_scene4(dt)
        elif self.scene == 5:
            self._update_scene5(dt)
        elif self.scene == 6:
            self._update_door_slam(dt)

        if self.maya is not None:
            self.maya.update(dt)
        if self.intruder is not None:
            self.intruder.update(dt)
        if self.mode == "car":
            self._update_car_camera(dt)

    # ================================================================== Scene 1
    def _update_scene1(self, dt):
        if self.mode != "car":
            return
        if self.elapsed >= 5.5 and not self._alert1_sent:
            self._alert1_sent = True
            self.phone.notify("first-floor hallway", "11:42 PM", hold=True)
            self.hud.set_hint("Click (or press E) to read the SafeHome alert, then dismiss it.", 9.0)
        if self._scene1_close_timer > 0.0:
            self._scene1_close_timer -= dt
            if self._scene1_close_timer <= 0.0 and not self.transitioning:
                self.can_drive = False
                self.car.speed = 0.0
                self._transition(0.5, self._scene2_mid, 0.75, done_cb=self._resume_drive_scene2)

    def _scene2_mid(self):
        self.scene = 2
        self.elapsed = 0.0
        # Scene 2 opens on the residential house street, just south of the
        # homes, facing north toward the player's house and driveway.
        self.car.root.setPos(0.0, -38.0, 0.0)
        self.car.root.setH(0.0)
        self.car.speed = 0.0
        self.phone.dismiss()
        self._phone_peek = 0.0
        self.car.set_trunk_open(False)
        self.car.set_trunk_groceries_visible(True)
        self.house.set_groceries_in_trunk()
        self.lighting.apply_preset("evening")
        self.world.set_neighbor_lights(True)
        self._car_look_yaw = 0.0
        self._car_look_pitch = 0.0
        self._phone_peek = 0.0
        self._camera_in_car()
        self.hud.set_story(self.SCENES[1], "Dusk. Drive to your house - the middle of the three on the left.")
        self.hud.set_hint("Follow the road north. Turn left into your driveway; the garage opens as you turn in.", 11.0)

    def _resume_drive_scene2(self):
        self.can_drive = True
        self.car_look_enabled = True

    # ================================================================== Scene 2
    def _update_scene2(self, dt):
        kitchen = (self.house.grocery_state, self.house.fridge_open)
        if kitchen != self._last_kitchen_feedback:
            self._last_kitchen_feedback = kitchen
            if kitchen[0] == "carrying":
                self.hud.set_hint("Groceries collected. Open the kitchen fridge to put them away.", 7.0)
            elif kitchen[0] == "stored" and kitchen[1]:
                self.hud.set_hint("Groceries stored. Close the fridge with E.", 5.0)
            elif kitchen[0] == "stored":
                self._objective("Sit on the living-room couch.", hint="Groceries away. Press E beside the couch.", hint_hold=7.0)
        if self.mode == "car":
            x, y = self.car.root.getX(), self.car.root.getY()
            if not self._garage_auto_opened and x < -3.15 and 4.5 < y < 7.3:
                self._garage_auto_opened = True
                if not self.house.garage_door.is_open:
                    self.house.garage_door.set_open(True)
                self.hud.set_hint("Park inside the garage, stop (S), then press E to get out.", 8.0)
            if self.car.is_parked_in_garage() and abs(self.car.speed) < 0.5:
                self._objective("Parked. Press E to get out of the car.")
        elif self.mode == "foot" and not self.transitioning:
            p, fz = self._player_local_floor()
            # Once Sam is inside the foyer, shut the front door and the garage shutter behind him
            if not self._entered_house and fz < 2.2 and 2.2 < p.y < 6.2 and 3.2 < p.x < 10.6:
                self._entered_house = True
                if self.house.main_door.is_open:
                    self.house.main_door.set_open_state(False)
                    self.audio.play_sfx("assets/sounds/door_close.wav", volume=0.6)
                if self.house.garage_door.is_open or self.house.garage_door.target > 0.0:
                    self.house.garage_door.set_open(False, silent=True)
                if self.house.grocery_state == "in_trunk":
                    self._objective("Bring the groceries in from the trunk.",
                                    hint="The grocery bags are still in the car trunk in the garage. Press E by the rear of the car.", hint_hold=12.0)
                else:
                    self._objective("Put the groceries away, then sit on the living-room couch.",
                                    hint="Carry the groceries to the kitchen, open the fridge, then press E to store them.", hint_hold=12.0)

    # ================================================================== The Door Slam
    def _near_couch(self):
        p, fz = self._player_local_floor()
        return abs(fz - Z_GROUND) < 0.35 and 5.6 < p.x < 8.2 and 8.45 < p.y < 10.1

    def _near_car_trunk(self, radius=2.1):
        return (self.player.np.getPos() - self.car.get_trunk_world()).length() <= radius

    def _sit_on_couch(self):
        self.mode = "seated"
        self._seat_yaw = self._seat_pitch = 0.0
        self.base.camera.reparentTo(self.couch_anchor)
        self.base.camera.setPos(0, 0, 0)
        self.base.camera.setHpr(0, 0, 0)
        self.hud.set_crosshair(False)
        self.hud.set_prompt("")

    def _begin_door_slam(self):
        self.scene = 6
        self.elapsed = 0.0
        self.transitioning = False
        self._door_stage = "watch"
        self._door_timer = 0.0
        self._door_rooms = set()
        self.house.set_groceries_stored()
        self.house.set_fridge_open(False)
        self.lighting.apply_preset("evening")
        self.world.set_neighbor_lights(True)
        self.hud.set_hint("", 0.1)
        self.tv.set_playing(True)
        self.car.set_trunk_open(False)
        self.car.set_trunk_groceries_visible(False)
        self._sit_on_couch()
        self._objective("Watch television.")

    def _leave_couch(self):
        self.mode = "foot"
        self._camera_on_player()
        self._place_player_local(8.15, 8.65, Z_GROUND, yaw_local=-90)
        self.hud.set_crosshair(True)

    def _update_door_slam(self, dt):
        if self._door_stage == "watch":
            self._door_timer += dt
            if self._door_timer >= 3.0:
                self.audio.play_3d("assets/sounds/door_slam_upstairs.wav", self.slam_source, volume=1.0, max_distance=22.0)
                self._door_stage = "heard"
                self._objective("A door slammed upstairs. Get up and check.")
    def _door_room(self):
        p, fz = self._player_local_floor()
        if abs(fz - Z_F1) >= 0.35:
            return None
        if 0.0 < p.x < 3.05 and 0.2 < p.y < 12.3:
            return "bathroom"
        if 3.4 < p.x < 10.3 and 6.65 < p.y < 12.3:
            return "bedroom"
        if 3.4 < p.x < 15.0 and 0.2 < p.y < 6.15:
            return "hallway"
        return None

    def _inspect_door_room(self):
        room = self._door_room()
        if room is None or room in self._door_rooms:
            return False
        self._door_rooms.add(room)
        if {"hallway", "bedroom", "bathroom"} <= self._door_rooms:
            self._door_stage = "return"
            self._objective("Nothing seems out of place. Return to the couch.")
        else:
            self.hud.set_hint("Nothing unusual here. Check the remaining upstairs rooms.", 5.0)
        return True

    # ================================================================== workstation
    def _sit_down(self):
        self.mode = "seated"
        self._seat_yaw = 0.0
        self._seat_pitch = 0.0
        self.base.camera.reparentTo(self.house.seat_anchor)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(0.0, 0.0, 0.0)
        self.house.set_monitor(True)
        self.hud.set_crosshair(False)
        self.hud.set_prompt("")
        self.audio.set_muffled(0.0)
        self.audio.play_sfx("assets/sounds/clothing_rustle_1.wav", volume=0.35)

    def _stand_up(self, yaw_local=-90.0):
        self.mode = "foot"
        self._camera_on_player()
        self._place_player_local(7.64, 10.26, Z_F1, yaw_local)
        self.hud.set_crosshair(True)
        self.audio.set_muffled(0.0)
        self.hud.set_hint("WASD move  |  Shift run  |  E interact  |  F flashlight  |  Esc pause", 7.0)

    def _put_on_headphones(self):
        if self._s2_headphones_started:
            return
        self._s2_headphones_started = True
        self.transitioning = True
        self.audio.set_muffled(0.92)
        self.audio.play_sfx("assets/sounds/clothing_rustle_2.wav", volume=0.4)
        self.hud.set_prompt("")
        self.hud.set_hint("Headphones on. The house fades away...", 3.0)

        def _mid():
            self._scene3_mid()

        self._schedule(1.7, lambda: self.hud.fade_to(1.0, 0.8, _mid))

    def _scene3_mid(self):
        self.tv.set_playing(False)
        self.scene = 3
        self.elapsed = 0.0
        if self.flashlight is not None:
            self.flashlight.set_enabled(False)
        self.phone.dismiss()
        self._phone_peek = 0.0
        self.mode = "seated"
        self._seat_yaw = 0.0
        self._seat_pitch = 0.0
        self.base.camera.reparentTo(self.house.seat_anchor)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(0.0, 0.0, 0.0)
        self.house.set_monitor(True)
        door = self.house.main_door
        door.force_closed(locked=True)
        door.lockable = True
        self.episode.power_sys.set_power(True)
        self.lighting.apply_preset("evening")
        self.audio.set_muffled(0.62)
        self._alert2_sent = False
        self._alert2_dismissed = False
        self._door_checked = False
        self._s3_resuming = False
        self._last_objective = None
        self.hud.set_crosshair(False)
        self._objective("Focus on your work.")
        self.hud.set_hint("", 0.1)
        self.hud.set_prompt("")
        self.hud.fade_to(0.0, 1.0, self._after_scene3_fade_in)

    def _after_scene3_fade_in(self):
        self.transitioning = False

    # ================================================================== Scene 3
    def _update_scene3(self, dt):
        if self.elapsed >= 7.5 and not self._alert2_sent:
            self._alert2_sent = True
            self.phone.notify("first-floor hallway", "8:47 PM", hold=True)
            if self.mode == "seated":
                self.audio.set_muffled(0.30)
            self.hud.set_hint("Click (or press E) to read the alert.", 9.0)

        if self.mode == "seated":
            if self._s3_resuming:
                return
            if self._alert2_sent and self._alert2_dismissed:
                self._objective("That hallway sensor again... Check the front door downstairs.",
                                hint="E to get up. Down the stairs, across the living room to the front door.", hint_hold=9.0)
            elif not self._alert2_sent:
                self._objective("Focus on your work.")
        elif self.mode == "foot" and not self.transitioning:
            if self._expect_door_check and self.house.main_door.last_feedback == "still_locked":
                self._expect_door_check = False
                if not self._door_checked:
                    self._door_checked = True
                    self._say("Sam", "Still locked... Deadbolt's on. Nothing's been forced.", 4.0)
                    self.audio.play_sfx("assets/sounds/floor_creak_1.wav", volume=0.25, pitch=0.85)
                    if self._alert2_sent and not self._alert2_dismissed:
                        pass
                    self._objective("The door is locked. Go back upstairs to your workstation.",
                                    hint="The stairs are by the living room. Sit down at the desk again.", hint_hold=9.0)
            if self._alert2_dismissed and self._door_checked:
                self._objective("The door is locked. Go back upstairs to your workstation.")

    def _resume_work(self):
        self.transitioning = True
        self._s3_resuming = True
        self.mode = "seated"
        self._seat_yaw = 0.0
        self._seat_pitch = 0.0
        self.base.camera.reparentTo(self.house.seat_anchor)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(0.0, 0.0, 0.0)
        self.house.set_monitor(True)
        self.hud.set_crosshair(False)
        self.hud.set_prompt("")
        self._objective("Back to work...")
        self.audio.play_sfx("assets/sounds/clothing_rustle_1.wav", volume=0.3)
        self._schedule(1.9, lambda: self._transition(0.8, self._scene4_mid, 0.9, done_cb=self._after_scene4_fade_in))

    def _scene4_mid(self):
        self.scene = 4
        self.elapsed = 0.0
        self.mode = "foot"
        self._s3_resuming = False
        self.house.set_monitor(False)
        self.lighting.apply_preset("evening")
        self.episode.power_sys.set_power(True)
        self.audio.set_muffled(0.0)
        door = self.house.main_door
        door.force_closed(locked=False)
        door.lockable = True
        door.current_angle = 0.0
        door.target_angle = 0.0
        door.pivot.setH(door.closed_yaw)
        # make sure the garage is closed (it is opened again in Scene 4)
        self.house.garage_door.set_open(False, silent=True)
        self.house.garage_door.progress = 0.0
        self.house.garage_door.target = 0.0
        self.house.garage_door._apply_panel_positions()
        self._door_secured = False
        self._spawn_maya()
        self.car.set_cabin_light(True)
        self.car.set_door("passenger", False)
        self._camera_on_player()
        self._place_player_local(7.64, 10.26, Z_F1, -90.0)
        self.hud.set_crosshair(True)
        self._last_objective = None
        self.hud.set_story(self.SCENES[4], "Go downstairs and lock the front door behind you.")
        self.hud.set_hint("E interact  |  The front door is downstairs at the end of the foyer.", 9.0)

    def _after_scene4_fade_in(self):
        self.can_drive = False
        self.car_look_enabled = False

    def _spawn_maya(self):
        if self.maya is not None:
            return
        self.maya = make_maya(self.car.passenger_anchor, "maya")
        self.maya.set_graphics_quality(self.graphics_quality)
        self.maya.root.setPos(0.0, 0.04, -0.82)
        self.maya.root.setH(0.0)
        self.maya.set_mode("sit")
        self.maya.head_yaw_target = 46.0     # glancing toward the driver seat
        self.maya.head_pitch_target = -4.0
        self._maya_spawned = True

    # ================================================================== Scene 4
    def _update_scene4(self, dt):
        door = self.house.main_door
        if self.mode == "foot" and not self.transitioning:
            if door.is_locked and door.lockable and not self._door_secured:
                self._door_secured = True
                door.lockable = False
                self._say("Sam", "Deadbolt's set. House is locked.", 3.2)
                self._objective("House secured. Go out through the garage to the car.",
                                hint="Garage entry door is on the right wall of the living room. Open the shutter, then get in.", hint_hold=10.0)
            elif self._door_secured:
                self._objective("House secured. Go out through the garage to the car.")
            else:
                self._objective("Go downstairs and lock the front door behind you.")
        elif self.mode == "car" and self.can_drive and not self.transitioning:
            self._objective("Drive away with Maya.", hint="S brake / reverse  |  W accelerate  |  A/D steer  |  Mouse look", hint_hold=7.0)
            y = self.car.root.getY()
            if y > 30.0 or y < -26.0:
                self.can_drive = False
                self.car.speed = 0.0

                def _mid():
                    self._scene5_mid(from_north=(y > 0.0))

                self._transition(0.9, _mid, 0.9, done_cb=self._after_scene5_fade_in)

    def _enter_car_scene4(self):
        if self.transitioning:
            return
        self.transitioning = True
        self.hud.set_prompt("")
        self.car.set_door("driver", True)
        self.audio.play_sfx("assets/sounds/car_door_open.wav", volume=0.65)

        def _mid():
            self.car.set_door("driver", False)
            self.car._apply_doors()
            self.car.root.setPos(-5.0, 5.90, 0.0)
            self.car.root.setH(-90.0)
            self.car.speed = 0.0
            self.car.occupied = True
            self._engine_on = True
            self._s4_car_entered = True
            self.mode = "car"
            self.can_drive = True
            self.car_look_enabled = True
            self._car_look_yaw = 0.0
            self._car_look_pitch = 0.0
            self._camera_in_car()
            self.car.set_glass_visible(False)
            self.car.set_cabin_light(True)
            self.audio.play_sfx("assets/sounds/car_door_close.wav", volume=0.6)
            self.audio.play_sfx("assets/sounds/car_start.wav", volume=0.8)
            self.hud.set_crosshair(False)
            self._objective("Drive away with Maya.", hint="W accelerate onto the road  |  A/D steer  |  S brake  |  Mouse look", hint_hold=8.0)
            self._say("Maya", "Took you long enough. Let's go.", 3.4)
            self._schedule(1.6, lambda: self._say("Sam", "Everything's locked. We can relax tonight.", 3.4))

        def _finish_entry():
            _mid()
            self.hud.fade_to(0.0, 0.65, lambda: setattr(self, "transitioning", False))

        self.hud.fade_to(1.0, 0.50, _finish_entry)

    # ================================================================== Scene 5
    def _scene5_mid(self, from_north=True):
        self.scene = 5
        self.elapsed = 0.0
        self.house.set_groceries_stored()
        self.house.set_fridge_open(True)
        self.mode = "car"
        self.hiding = False
        self._arrived_home = False
        self._alert3_sent = False
        self._return_hint_shown = False
        self._far_hint_shown = False
        self._exited_at_house = False
        self._exit_dialogue = False
        self._blackout_done = False
        self._visited = set()
        self._clue_found = False
        self._pending_clue_from_a = False
        self._hiding_started = False
        self._hiding_done = False
        self._escape_active = False
        self._door_secured = True
        self._last_objective = None
        self.lighting.apply_preset("night")
        self.world.set_neighbor_lights(False)
        # Start with every room switch off. The scripted power cut still
        # occurs when Sam reaches the foyer.
        for sb in self.house.switchboards.values():
            sb.is_on = False
        self.episode.power_sys.set_power(True)
        self.house.set_glows_visible(True)
        self.house.set_monitor(False)
        # front door left wide open
        door = self.house.main_door
        door.force_closed(locked=False)
        door.lockable = False
        door.is_open = True
        door.current_angle = door.open_angle
        door.target_angle = door.open_angle
        door.pivot.setH(door.closed_yaw + door.open_angle)
        # cupboards: A is ajar, B closed
        self.house.set_cupboard_a_ajar(True)
        self.house.set_cupboard_b(False)
        self.house.cupboard_b_door.current_angle = 0.0
        self.house.cupboard_b_door.target_angle = 0.0
        self.house.cupboard_b_door.pivot.setH(self.house.cupboard_b_door.closed_yaw)
        # stairs door left open, attic door closed (intruder will push it open later)
        self.house.stairs_door_open()
        # reset car + crew
        if from_north:
            y0, h0 = 62.0, 180.0
        else:
            y0, h0 = -64.0, 0.0
        x0 = forest_road_center_x(y0)
        self.car.root.setPos(x0, y0, 0.0)
        self.car.root.setH(h0)
        self.car.speed = 8.0
        self.car.occupied = True
        self.car._apply_doors()
        self.car.set_door("driver", False)
        self.car.set_door("passenger", False)
        if not self.car.headlights_enabled:
            self.car.toggle_headlights()
        self.car.set_cabin_light(True)
        self.car.set_glass_visible(False)
        self._engine_on = True
        self._car_look_yaw = 0.0
        self._car_look_pitch = 0.0
        self._phone_peek = 0.0
        self._spawn_maya()
        if self.maya is not None:
            self.maya.root.reparentTo(self.car.passenger_anchor)
            self.maya.root.setPos(0.0, 0.04, -0.82)
            self.maya.root.setH(0.0)
            self.maya.set_mode("sit")
            self.maya.head_yaw_target = 46.0
        self.phone.dismiss()
        if self.flashlight is not None:
            self.flashlight.set_enabled(False)
        self._camera_in_car()
        self.hud.set_crosshair(False)
        self.hud.set_story(self.SCENES[5], "Maya: The house is dark. Drive back to the house.")
        self.hud.set_hint("S brake  |  A/D steer  |  Stop at the house and press E to get out", 10.0)

    def _after_scene5_fade_in(self):
        self.can_drive = True
        self.car_look_enabled = True

    def _update_scene5(self, dt):
        car_y = self.car.root.getY()
        if self.mode == "car":
            self._update_scene5_car(car_y)
            return

        if self.mode == "hiding":
            self._update_intruder_dt(dt)
            return

        if self.mode in ("cutscene", "ending"):
            self._update_escape_cutscene(dt)
            return

        # ---- foot mode ----
        if self.transitioning:
            return
        p, fz = self._player_local_floor()

        if not self._blackout_done and self._arrived_home:
            if fz < 2.2 and 2.2 < p.y < 6.0 and 3.2 < p.x < 10.6:
                self._blackout()
            return

        if self._blackout_done and not self._escape_active:
            self._update_checklist(p, fz)
            # clue discovery by proximity or after interacting with Cupboard A
            if self._prereq_done() and not self._clue_found and 5.9 < fz < 7.3 and p.y > 6.4 and p.x < 10.0:
                if self._pending_clue_from_a or math.hypot(p.x - 9.0, p.y - 7.35) < 1.85:
                    self._pending_clue_from_a = False
                    self._find_clue()
            if self._clue_found and not self._hiding_started:
                self._objective("Footsteps! Hide in the cupboard around the corner.",
                                hint="Open the hiding cupboard (E), then press E again to get inside and close the door.", hint_hold=9.0)
        if self._escape_active:
            self._update_escape_foot(dt)
            if self.intruder is not None:
                self._update_intruder_dt(dt)

    def _update_scene5_car(self, car_y):
        if not self._alert3_sent and self.elapsed >= 2.4:
            self._alert3_sent = True
            self.phone.notify("ground-floor entrance", "11:57 PM", hold=True)
            self.hud.set_hint("Click (or press E) to read the alert.", 8.0)
        dist_house = abs(car_y - 4.0)
        if not self._return_hint_shown and dist_house < 30.0:
            self._return_hint_shown = True
            self._objective("The front door is wide open. Stop at the house and get out.",
                            hint="Brake with S, then press E to get out. Maya stays in the car.", hint_hold=9.0)
        if not self._far_hint_shown and dist_house > 58.0:
            self._far_hint_shown = True
            self._say("Maya", "You drove past it! Turn around!", 3.0)
            self.hud.set_hint("Turn around and drive back to the house.", 7.0)
        if self._return_hint_shown and self._alert3_sent:
            self._objective("The front door is wide open. Stop at the house and get out.")
        if self.can_drive and not self.transitioning and self._can_exit_scene5():
            self.hud.set_prompt("Press E to get out (Maya stays in the car)")
        elif not self.transitioning and self.phone.visible:
            self.hud.set_prompt("")

    def _can_exit_scene5(self):
        return (self.scene == 5 and self.mode == "car" and self._arrived_home is False
                and abs(self.car.root.getY() - 4.0) < 26.0 and abs(self.car.speed) < 1.3)

    def _exit_car_at_house(self):
        self.car.speed = 0.0
        self.car.occupied = False
        self.car.set_door("driver", True)
        self.audio.play_sfx("assets/sounds/car_door_open.wav", volume=0.65)
        self._door_close_timer = 0.55
        self._arrived_home = True
        self.mode = "foot"
        self.can_drive = False
        self.car_look_enabled = False
        self._camera_on_player()
        exit_w = self._car_exit_world(0.0)
        # keep exit position on the road/driveway surface and out of the building
        self.player.np.setPos(exit_w.x + 0.15, exit_w.y - 0.10, 0.90)
        target = Vec3(*self.house.local_to_world(6.9, 0.6, 1.5))
        d = target - self.player.np.getPos()
        yaw = math.degrees(math.atan2(-d.x, d.y))
        self.player.camera.set_yaw(yaw)
        self.player.camera.pitch = 0.0
        self.player.camera.pivot.setP(0.0)
        self._last_player_pos = self.player.np.getPos()
        self._step_dist = 0.0
        self.car.set_cabin_light(True)
        self.car.set_glass_visible(True)
        self.hud.set_crosshair(True)
        self._engine_on = True      # engine left idling, headlights stay on the house
        self._say("Sam", "Stay in the car. Lock the doors.", 3.2)
        self._schedule(3.3, lambda: self._say("Maya", "Hurry back, Sam.", 2.6))
        self._last_objective = None
        self._objective("The front door is wide open. Go inside. Maya is waiting in the car.",
                        hint="F flashlight  |  E interact  |  Walk up the steps and through the open door", hint_hold=10.0)
        if self.maya is not None:
            self.maya.head_yaw_target = -20.0

    # ------------------------------------------------------------------ blackout & search
    def _blackout(self):
        self._blackout_done = True
        self.episode.power_sys.set_power(False)
        # Power state dims the fixtures while their physical housings remain visible.
        self.house.set_glows_visible(True)
        self.house.set_monitor(False)
        self.world.set_neighbor_lights(False)
        self.audio.play_sfx("assets/sounds/light_switch.wav", volume=0.9, pitch=0.55)
        self.audio.play_sfx("assets/sounds/door_close.wav", volume=0.25, pitch=0.45)
        self._say("Sam", "Power's out... Someone cut it.", 3.4)
        self._visited.add("foyer")
        self._objective("The power is out. Search the house: living room and kitchen.",
                        hint="F flashlight  |  Switchboards click but show [NO POWER]. Search downstairs first.", hint_hold=10.0)

    def _update_checklist(self, p, fz):
        room = None
        if 0.1 < fz < 1.1:
            if 3.2 <= p.x <= 10.6 and 5.3 <= p.y <= 12.6:
                room = "living"
            elif 0.0 <= p.x <= 3.2 and 1.4 <= p.y <= 12.6:
                room = "kitchen"
        elif 2.6 < fz < 4.4:
            if 3.2 <= p.x <= 15.2 and 0.0 <= p.y <= 6.4:
                room = "hall1"
            if 0.0 <= p.x <= 3.2 and 0.0 <= p.y <= 12.6:
                room = "bath"
            if 3.2 <= p.x <= 10.6 and 6.4 <= p.y <= 12.6:
                room = "bed"
        elif 5.6 < fz < 7.4:
            if 0.0 <= p.x <= 15.2 and 0.0 <= p.y <= 6.4:
                room = "hall2"
            if 0.0 <= p.x <= 10.6 and 6.4 <= p.y <= 12.6:
                room = "attic"
        if room and room not in self._visited:
            self._visited.add(room)
            self._checklist_announce(room)
            if room == "kitchen" and self.house.fridge_open:
                self.hud.set_hint("The fridge is open again. Press E on it to close it.", 7.0)

    def _checklist_announce(self, room):
        v = self._visited
        if self._clue_found:
            return
        if not {"living", "kitchen"} <= v:
            self._objective("The power is out. Search the house: living room and kitchen.")
        elif not {"hall1", "bath", "bed"} <= v:
            if "hall1" not in v:
                self._objective("Go upstairs and check the hallway, bathroom and bedroom.",
                                hint="Take the stairs on the right side of the living room to the first floor.", hint_hold=8.0)
            else:
                self._objective("Check the bathroom and bedroom off the upstairs hallway.")
        elif "hall2" not in v:
            self._objective("Head up to the second-floor hallway.",
                            hint="From the first-floor hall, take the stairs up again.", hint_hold=8.0)
        elif "attic" not in v:
            self._objective("Check the attic storage room at the top of the stairs.",
                            hint="The attic door is on the second-floor hallway.", hint_hold=8.0)
        else:
            self._objective("Search the attic.")

    def _find_clue(self):
        self._clue_found = True
        self.house.open_cupboard_a()
        self.audio.play_sfx("assets/sounds/cupboard_door.wav", volume=0.8, pitch=0.9)
        self._say("Sam", "Someone's been living in here...", 4.0)
        self._objective("Footsteps! Hide in the cupboard around the corner.",
                        hint="Open the hiding cupboard (E), then press E again to get inside and close the door.", hint_hold=10.0)

    # ------------------------------------------------------------------ hiding & intruder
    def _enter_hiding(self):
        self._hiding_started = True
        self.hiding = True
        self.mode = "hiding"
        self.house.set_cupboard_b(False)
        self.audio.play_sfx("assets/sounds/cupboard_door.wav", volume=0.8)
        self.audio.play_sfx("assets/sounds/clothing_rustle_2.wav", volume=0.35)
        self.base.camera.reparentTo(self.house.hide_anchor)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(0.0, 0.0, 0.0)
        self._hide_yaw = 0.0
        self._hide_pitch = 0.0
        self.hud.set_crosshair(False)
        self.hud.set_prompt("")
        self._last_objective = None
        self.hud.set_story(self.SCENES[5], "Stay quiet. Watch through the gaps.")
        self.hud.set_hint("", 0.1)
        self.audio.set_muffled(0.25)
        self._spawn_intruder()
        self._intruder_state = "closing"
        self._intruder_timer = 0.0

    def restore_closet_checkpoint(self):
        """Resume the attic hiding sequence without replaying the house search."""
        self.scene = 5
        self.transitioning = False
        self._escape_active = False
        self._hiding_done = False
        self._hiding_started = False
        self._clue_found = True
        self._blackout_done = True
        self._arrived_home = True
        self._catch_timer = 0.0
        self._timers = []
        self._place_player_local(9.10, 8.02, Z_F2, yaw_local=104.0)
        self._enter_hiding()

    def _spawn_intruder(self):
        if self.intruder is not None:
            self.intruder.cleanup()
        self.intruder = make_intruder(self.house.root, "intruder")
        self.intruder.set_graphics_quality(self.graphics_quality)
        self.intruder.root.setPos(2.40, 5.50, Z_F2)
        self.intruder.root.setH(0.0)
        self.intruder.set_mode("idle")
        self._intruder_route = INGRESS_ROUTE
        self._intruder_wp = 0
        self._intruder_step_timer = 0.0
        self._intruder_rummage_stage = 0
        self._return_search_route = None

    def _intruder_face(self, dx, dy, dt, rate=300.0):
        desired = math.degrees(math.atan2(-dx, dy))
        cur = self.intruder.root.getH()
        diff = (desired - cur + 180.0) % 360.0 - 180.0
        step = max(-rate * dt, min(rate * dt, diff))
        self.intruder.root.setH(cur + step)

    def _intruder_walk_route(self, dt, speed):
        route = self._intruder_route
        if self._intruder_wp >= len(route):
            return True
        tx, ty, tz = route[self._intruder_wp]
        cur = self.intruder.root.getPos()
        dx, dy = tx - cur.x, ty - cur.y
        dist = math.hypot(dx, dy)
        if dist < 0.06:
            self._intruder_wp += 1
            if self._intruder_wp >= len(route):
                return True
            return False
        step = min(dist, speed * dt)
        nx, ny = cur.x + dx / dist * step, cur.y + dy / dist * step
        remaining = dist - step
        # height: target z is authoritative on flat segments; interpolate on stairs (tz None)
        if tz is None:
            # on stairs: interpolate between previous and next waypoint heights
            prev_z = cur.z
            nxt = route[self._intruder_wp + 1] if self._intruder_wp + 1 < len(route) else None
            next_z = nxt[2] if nxt is not None and nxt[2] is not None else cur.z
            # estimate fraction along segment using distance covered
            seg_total = max(dist, 1e-4)
            frac = step / seg_total
            nz = cur.z + (next_z - cur.z) * frac
        else:
            nz = tz + (cur.z - tz) * (remaining / max(dist, 1e-4))
        self.intruder.root.setPos(nx, ny, nz)
        self._intruder_face(dx, dy, dt)
        self.intruder.move_speed = speed
        # footsteps
        self._intruder_step_timer -= dt
        if self._intruder_step_timer <= 0.0:
            self._intruder_step_timer = 0.50 if speed < 1.8 else 0.34
            self.audio.play_3d(self._rng.choice(INTRUDER_STEPS), self.intruder.root, volume=0.95, category="sfx", max_distance=22.0)
            if self._rng.random() < 0.28:
                self.audio.play_3d(self._rng.choice(CREAKS), self.intruder.root, volume=0.55, category="sfx", max_distance=20.0)
        return False

    def _update_intruder_dt(self, dt):
        st = self._intruder_state
        tim = self._intruder_timer
        if st == "closing":
            self._intruder_timer += dt
            self.intruder.set_mode("idle")
            if self._intruder_timer >= 1.35:
                # intruder pushes the attic door open and steps in
                adoor = self.house.attic_door
                if adoor is not None and not adoor.is_open:
                    adoor.set_open_state(True)
                    self.audio.play_sfx("assets/sounds/door_open.wav", volume=0.55)
                self._intruder_state = "enter"
                self._intruder_timer = 0.0
                self.intruder.set_mode("walk")
                self.intruder.move_speed = 1.25
        elif st == "enter":
            self.intruder.set_mode("walk")
            self.intruder.move_speed = 1.25
            if self._intruder_walk_route(dt, 1.25):
                self._intruder_state = "search"
                self._intruder_timer = 0.0
                self._intruder_rummage_stage = 0
                self.intruder.set_mode("search")
                # face Cupboard A
                self._intruder_face(9.0 - self.intruder.root.getX(), 6.85 - self.intruder.root.getY(), 1.0, rate=360.0)
                self.intruder.head_pitch_target = 18.0
        elif st == "search":
            self._intruder_timer += dt
            self.intruder.set_mode("search")
            self.intruder.move_speed = 0.0
            if self._intruder_rummage_stage == 0 and self._intruder_timer >= 0.7:
                self._intruder_rummage_stage = 1
                self.audio.play_3d(RUMMAGE[0], self.intruder.root, volume=0.95, max_distance=16.0)
            elif self._intruder_rummage_stage == 1 and self._intruder_timer >= 2.3:
                self._intruder_rummage_stage = 2
                self.audio.play_3d(RUMMAGE[1], self.intruder.root, volume=0.95, max_distance=16.0)
            elif self._intruder_rummage_stage == 2 and self._intruder_timer >= 3.5:
                self._intruder_rummage_stage = 3
                self.audio.play_3d(CLOTHING[0], self.intruder.root, volume=0.8, max_distance=14.0)
            if self._intruder_timer >= 4.6:
                self._intruder_state = "search_house"
                self._intruder_timer = 0.0
                self._intruder_route = list(HOUSE_WALK_ROUTE)
                self._intruder_wp = 0
                self.intruder.set_mode("walk")
                self.intruder.head_pitch_target = 0.0
                self.intruder.head_yaw_target = 0.0
                self.hud.set_hint("Press E to leave the cupboard", 6.0)
        elif st == "search_house":
            self.intruder.set_mode("walk")
            if self._intruder_walk_route(dt, HOUSE_WALK_SPEED):
                if self._intruder_route[-1] == HOUSE_WALK_RETURN[-1]:
                    self._intruder_route = list(reversed(HOUSE_WALK_RETURN))
                else:
                    self._intruder_route = list(HOUSE_WALK_RETURN)
                self._intruder_wp = 0
        elif st == "stagger":
            self._intruder_timer += dt
            self.intruder.set_mode("push")
            if self._intruder_timer >= 1.15:
                self._intruder_state = "chase"
                self._intruder_timer = 0.0
                self._intruder_route = self._return_search_route or list(ESCAPE_ROUTE)
                self._return_search_route = None
                self._intruder_wp = 0
                self._intruder_step_timer = 0.1
                self.intruder.head_pitch_target = 0.0
        elif st == "chase":
            self._update_chase(dt)

    def _burst_out(self):
        if self.mode != "hiding":
            return
        self.hiding = False
        self._hiding_done = True
        self.mode = "foot"
        self._camera_on_player()
        self.hud.set_crosshair(True)
        d = self.house.cupboard_b_door
        d.is_open = True
        d.target_angle = d.open_angle
        d.current_angle = d.open_angle * 0.45
        self.audio.play_sfx("assets/sounds/cupboard_door.wav", volume=1.0, pitch=1.15)
        self.audio.play_sfx("assets/sounds/clothing_rustle_1.wav", volume=0.65)
        self.audio.set_muffled(0.0)
        self._place_player_local(9.10, 8.02, Z_F2, yaw_local=104.0)
        search_pos = self.intruder.root.getPos()
        # Preserve the actor's actual position. Continue from the nearest
        # point on the route toward the stairs without visiting Cupboard B.
        nearest = min(range(len(HOUSE_WALK_ROUTE)), key=lambda i:
                      (Vec3(*HOUSE_WALK_ROUTE[i][:2], HOUSE_WALK_ROUTE[i][2]
                            if HOUSE_WALK_ROUTE[i][2] is not None else search_pos.z) - search_pos).lengthSquared())
        self._return_search_route = list(HOUSE_WALK_ROUTE[nearest:])
        self.intruder.set_mode("idle")
        self._intruder_state = "stagger"
        self._intruder_timer = 0.0
        self._escape_active = True
        self._escape_grace = 2.1
        self._catch_timer = 0.0
        self._caught_count = 0
        self._say("Sam", "Move! Move!", 2.0)
        self._last_objective = None
        self._objective("RUN! Get out of the house!",
                        hint="Shift = sprint  |  Down the stairs, through the living room, out the front door!", hint_hold=10.0)
        # make the escape route passable
        self.house.stairs_door_open()

    def _update_escape_foot(self, dt):
        # optional heartbeat/escape timers
        pass

    def _update_chase(self, dt):
        if self.intruder is None:
            return
        intr = self.intruder
        p, fz = self._player_local_floor()
        cur = intr.root.getPos()
        same_level = abs(cur.z - fz) < 0.75
        d_direct = math.hypot(p.x - cur.x, p.y - cur.y)
        speed = 2.55
        if same_level and d_direct < 5.2:
            # direct pursuit
            dx, dy = p.x - cur.x, p.y - cur.y
            step = min(max(0.0, d_direct - 0.35), speed * dt)
            divisor = max(d_direct, 0.0001)
            nx, ny = cur.x + dx / divisor * step, cur.y + dy / divisor * step
            nz = cur.z + max(-1.6 * dt, min(1.6 * dt, (fz - cur.z)))
            # keep the intruder inside the house unless already outside
            nx = max(-3.0, min(16.0, nx))
            ny = max(-5.0, min(13.6, ny))
            intr.root.setPos(nx, ny, max(0.0, min(Z_F2, nz)))
            if d_direct > 0.01:
                self._intruder_face(dx, dy, dt, rate=420.0)
            intr.move_speed = speed
            intr.set_mode("chase")
            self._intruder_step_timer -= dt
            if self._intruder_step_timer <= 0.0:
                self._intruder_step_timer = 0.34
                self.audio.play_3d(self._rng.choice(INTRUDER_STEPS), intr.root, volume=1.0, max_distance=24.0)
        else:
            intr.set_mode("chase")
            intr.move_speed = speed
            if self._intruder_walk_route(dt, speed):
                self._intruder_route = list(ESCAPE_ROUTE)
                self._intruder_wp = 0
        # catch logic
        if self._escape_grace > 0.0:
            self._escape_grace -= dt
            self._catch_timer = 0.0
            return
        # Both positions must use house-local floor coordinates.
        distance = math.hypot(p.x - intr.root.getX(), p.y - intr.root.getY())
        if same_level and distance < 0.85:
            self._catch_timer += dt
            if self._catch_timer >= 0.18:
                self._caught()
        else:
            self._catch_timer = max(0.0, self._catch_timer - dt * 0.7)

    def _caught(self):
        if self.transitioning:
            return
        self.transitioning = True
        self._escape_active = False
        self.mode = "cutscene"
        self._caught_count += 1
        self.audio.play_sfx("assets/sounds/floor_creak_2.wav", volume=0.9, pitch=0.7)
        self.hud.set_prompt("")
        self.hud.set_hint("", 0.1)

        self._play_catch_scare(self.hud.show_reset_prompt)

    def _play_catch_scare(self, callback):
        """Keep the catch presentation visible until the player retries."""
        if not self.base.jumpscares.play("catch", trigger_id=f"catch_{self._caught_count}",
                                        actor=self.intruder, on_complete=callback):
            callback()

    # ------------------------------------------------------------------ escape cutscene & ending
    def _escape_drive_off(self):
        if self.transitioning:
            return
        self.transitioning = True
        self._escape_active = False
        self.mode = "cutscene"
        self.can_drive = False
        self.car_look_enabled = False
        self.hud.set_prompt("")
        self.hud.set_crosshair(False)
        self.hud.set_hint("", 0.1)
        # Sam jumps into the passenger seat; Maya slides behind the wheel and floors it
        self.car.occupied = True
        self.car.speed = 0.0
        self.car.set_door("passenger", True)
        self.car.set_door("driver", True)
        self.audio.play_sfx("assets/sounds/car_door_open.wav", volume=0.7)
        if self.maya is not None:
            self.maya.root.reparentTo(self.car.driver_seat_anchor)
            self.maya.root.setPos(0.0, 0.04, -0.82)
            self.maya.root.setH(0.0)
            self.maya.set_mode("sit_drive")
            self.maya.head_yaw_target = 0.0
        self.base.camera.reparentTo(self.car.passenger_eye_anchor)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(-16.0, -3.0, 0.0)
        self._engine_on = True
        self._auto_drive_active = True
        self._auto_drive_time = 0.0
        self.car.set_cabin_light(True)
        self.car.set_glass_visible(False)
        if not self.car.headlights_enabled:
            self.car.toggle_headlights()
        self._say("Maya", "Hold on! I'm calling 911!", 3.6)
        self.audio.play_sfx("assets/sounds/car_door_close.wav", volume=0.8)
        self._schedule(0.18, lambda: self.audio.play_sfx("assets/sounds/car_start.wav", volume=0.9))
        self._schedule(0.2, lambda: self.car.set_door("passenger", False))
        self._schedule(0.2, lambda: self.car.set_door("driver", False))

    def _update_escape_cutscene(self, dt):
        if self._auto_drive_active:
            self._auto_drive_time += dt
            # scripted drive along the road
            self.car.auto_drive(15.0, dt, along_road=True)
            if self.intruder is not None:
                self.intruder.set_mode("idle")
            if self._auto_drive_time >= 2.6 and self.phone.view != "call" and not self.phone.visible:
                self.phone.call_emergency("11:58 PM")
                self._say("Sam", "Go, go, go!", 2.2)
            if self._auto_drive_time >= 4.6:
                self._auto_drive_active = False
                self.hud.fade_to(1.0, 1.5, self._ending_mid)

    def _ending_mid(self):
        self._auto_drive_active = False
        self.car.speed = 0.0
        self.mode = "ending"
        self.ending_started = True
        self.transitioning = False
        self.phone.dismiss()
        self.audio.stop_all_loops()
        self.audio.set_muffled(0.0)
        self.audio.play_sfx("assets/sounds/ending_pad.wav", volume=0.55)
        self.hud.set_prompt("")
        self.hud.set_hint("", 0.1)
        self.hud.set_fade(1.0)
        self.hud.show_ending(
            "6TWELVE",
            [
                "Sam and Maya reached the road and called 911.",
                "The intruder was found hiding in the attic and arrested.",
                "Someone had been living inside the house.",
                "The house was not safe.",
            ],
            "Press E to play again   |   Esc to quit",
        )

    # ================================================================== input handlers
    def on_phone_click(self):
        if not self.phone.visible:
            return False
        res = self.phone.tap_anywhere()
        if res == "dismiss":
            self.on_phone_dismissed()
        return True

    def on_phone_dismissed(self):
        if self.scene == 1 and not self._maya_text_sent:
            self._maya_text_sent = True
            self.phone.text_message(
                "Mayaâ¤ï¸",
                "Hey had you locked the main door when you left",
                "11:42 PM",
                hold=True,
                reply="Yes, I locked the door.",
            )
        elif self.scene == 1:
            # The player has finished reading the opening message and closed
            # the phone. Give them a short beat before moving to Scene 2.
            self._scene1_close_timer = 2.0
        if self.scene == 3:
            self._alert2_dismissed = True
            if self.mode == "foot" and not self._door_checked:
                self._objective("Go downstairs and check that the front door is locked.",
                                hint="Down the stairs, across the living room to the front door.", hint_hold=9.0)

    def show_phone(self):
        if self.mode == "ending" or self.transitioning:
            return
        if not self.phone.visible:
            self.phone.reshow()

    def apply_car_look(self, dx, dy):
        if self.mode != "car" or not self.car_look_enabled or self.transitioning:
            return
        if dx == 0.0 and dy == 0.0:
            return
        self._car_look_yaw = max(-78.0, min(78.0, self._car_look_yaw - dx * settings.MOUSE_SENSITIVITY * 0.85))
        self._car_look_pitch = max(-24.0, min(18.0, self._car_look_pitch - dy * settings.MOUSE_SENSITIVITY * 0.85))

    def apply_seat_look(self, dx, dy):
        if self.mode != "seated" or self.transitioning:
            return
        if dx == 0.0 and dy == 0.0:
            return
        self._seat_yaw = max(-38.0, min(38.0, self._seat_yaw - dx * settings.MOUSE_SENSITIVITY * 0.85))
        self._seat_pitch = max(-26.0, min(24.0, self._seat_pitch - dy * settings.MOUSE_SENSITIVITY * 0.85))
        self.base.camera.setHpr(self._seat_yaw, self._seat_pitch, 0.0)

    def apply_hiding_look(self, dx, dy):
        if self.mode != "hiding" or self.transitioning:
            return
        if dx == 0.0 and dy == 0.0:
            return
        self._hide_yaw = max(-24.0, min(24.0, self._hide_yaw - dx * settings.MOUSE_SENSITIVITY * 0.62))
        self._hide_pitch = max(-17.0, min(14.0, self._hide_pitch - dy * settings.MOUSE_SENSITIVITY * 0.62))
        self.base.camera.setHpr(self._hide_yaw, self._hide_pitch, 0.0)

    def _update_car_camera(self, dt):
        if self.mode != "car":
            return
        show_peek = self.phone.visible and self.phone.view in ("notification", "detail", "message") and self.scene in (1, 5)
        if show_peek and not self.transitioning:
            self._phone_peek = min(1.0, self._phone_peek + dt / 0.42)
        else:
            self._phone_peek = max(0.0, self._phone_peek - dt / 0.22)
        amt = self._phone_peek * self._phone_peek * (3.0 - 2.0 * self._phone_peek)
        if self.scene == 1:
            yaw = self._car_look_yaw - 11.0 * amt
            pitch = -2.0 + self._car_look_pitch - 9.0 * amt
        else:
            yaw = self._car_look_yaw - 9.0 * amt
            pitch = -2.0 + self._car_look_pitch - 5.0 * amt
        self.base.camera.setHpr(yaw, pitch, 0.0)
        if not self.transitioning:
            lateral = max(-1.0, min(1.0, self.car._steer_angle / 28.0))
            speed = min(1.0, abs(self.car.speed) / 18.0)
            roll_target = -lateral * 0.7 * speed
            self._drive_camera_roll += (roll_target - self._drive_camera_roll) * min(1.0, dt * 2.0)
            bob_target = -0.004 if self.car._braking else (0.003 if self.car.speed > 0.5 else 0.0)
            self._drive_camera_bob += (bob_target - self._drive_camera_bob) * min(1.0, dt * 2.5)
            self.base.camera.setZ(self._drive_camera_bob)
            self.base.camera.setR(self._drive_camera_roll)
        else:
            self.base.camera.setZ(0.0)
            self.base.camera.setR(0.0)

    # ================================================================== prompts
    def _seated_prompt(self):
        if self.scene == 6:
            if self._door_stage == "watch":
                return ""
            if self._door_stage in ("heard", "resume"):
                return "Press E to get up"
            if self._door_stage == "workseat":
                return "Press E to put on your headphones"
        if self.scene == 2:
            if not self._s2_headphones_started:
                return "Press E to put on your headphones"
            return "Headphones on..."
        if self.scene == 3:
            if self._s3_resuming:
                return "Back to work..."
            if self.phone.visible:
                return ""
            if self._alert2_sent and self._alert2_dismissed:
                return "Press E to stand up"
            if not self._alert2_sent:
                return "Press E to stand up"
            return "Click to read the alert on your phone"
        return ""

    def get_interaction_prompt(self, target):
        if self.mode == "ending" or self.transitioning:
            return ""
        if self.phone.visible and self.phone.view != "call":
            if self.phone.view == "notification":
                return "Click (or E) to open the SafeHome alert"
            return "Click (or E) to dismiss"
        if self.mode == "seated":
            return self._seated_prompt()
        if self.mode == "hiding":
            if self._intruder_state == "search_house":
                return "Press E to leave the cupboard"
            return "Stay quiet. Watch through the gaps."
        if self.mode == "car":
            if self._can_exit_scene5() and self._return_hint_shown:
                return "Press E to get out (Maya stays in the car)"
            if self.scene == 2 and self.car.is_parked_in_garage() and abs(self.car.speed) < 0.7:
                return "Press E to exit the car"
            return ""
        if self.mode != "foot":
            return ""
        if self.scene == 2 and self._near_car_trunk():
            if self.car.trunk_open and self.house.grocery_state == "in_trunk":
                return "Press E to take the grocery bags from the trunk"
            return "Press E to " + ("close" if self.car.trunk_open else "open") + " the trunk"
        if self.scene == 2 and self._near_couch():
            if self.house.grocery_state != "stored" or self.house.fridge_open:
                return "Put the groceries away and close the fridge first"
            return "Press E to sit on the couch"
        if self.scene == 6:
            if self._door_stage == "inspect" and target is None:
                room = self._door_room()
                if room and room not in self._door_rooms:
                    return "Press E to look around the " + room
            if self._door_stage == "return" and self._near_couch():
                return "Press E to sit on the couch"
            if self._door_stage == "done" and self._near_workstation():
                return "Press E to sit at the workstation"
        if self.scene == 2 and self._near_workstation():
            return "Sit on the living-room couch first"
        if self.scene == 3 and self._near_workstation():
            return "Press E to sit at the workstation"
        if self.scene == 4 and self._door_secured and self._near_car_door(2.5):
            if not self._garage_open():
                return "Press E to open the garage shutter"
            return "Press E to get in the car"
        if self.scene == 5:
            if self._escape_active:
                if self._near_car_door(3.0):
                    return "Press E - GET IN THE CAR!"
            elif self._clue_found and not self._hiding_started and self._near_cupboard_b():
                if not self.house.cupboard_b_door.is_open:
                    return "Press E to open the hiding cupboard"
                return "Press E to hide inside and close the door"
            if target is self.house.attic_door and not self._prereq_done() and not self.house.attic_door.is_open and self._blackout_done:
                return "Attic Door - check the rest of the house first"
        return target.get_prompt() if target is not None else ""

    # ================================================================== interaction router
    def handle_interaction(self, target):
        if self.mode == "ending":
            if self.hud._ending_time >= 1.2:
                self.base.restart_game()
            return True
        if self.transitioning:
            return True
        if self.phone.visible and self.phone.view != "call":
            self.on_phone_click()
            return True
        if self.mode == "seated":
            return self._seated_interact()
        if self.mode == "hiding":
            if self._intruder_state in ("discovered", "search_house"):
                self._burst_out()
            return True
        if self.mode == "car":
            return self._car_interact()
        if self.mode != "foot":
            return False

        if self.scene == 6:
            if self._door_stage == "inspect" and target is None:
                return self._inspect_door_room()
            if self._door_stage == "return" and self._near_couch():
                self._door_stage = "resume"
                self._sit_on_couch()
                self._objective("Resume watching television.")
                return True
            if self._door_stage == "done" and self._near_workstation():
                self._sit_down()
                self._door_stage = "workseat"
                return True
            return False

        if self.scene == 2:
            if self._near_car_trunk():
                if self.car.trunk_open and self.house.grocery_state == "in_trunk":
                    self.house.take_groceries_from_trunk()
                    self.car.set_trunk_groceries_visible(False)
                    self.car.set_trunk_open(False)
                    self.audio.play_sfx("assets/sounds/door_close.wav", volume=0.45)
                    self.hud.set_hint("Groceries collected. Take them to the kitchen fridge.", 7.0)
                else:
                    self.car.set_trunk_open(not self.car.trunk_open)
                    self.audio.play_sfx("assets/sounds/door_open.wav" if self.car.trunk_open else "assets/sounds/door_close.wav", volume=0.45)
                return True
            if self._near_couch():
                if self.house.grocery_state == "stored" and not self.house.fridge_open:
                    self._begin_door_slam()
                else:
                    self.hud.set_hint("Put the groceries in the fridge and close it first.", 5.0)
                return True
            if (target is not None and getattr(target, "kind", "") == "workstation") or self._near_workstation():
                self.hud.set_hint("Sit on the living-room couch first.", 5.0)
                return True
        if self.scene == 3:
            if (target is not None and getattr(target, "kind", "") == "workstation") or self._near_workstation():
                if not self._door_checked:
                    self._say("Sam", "I should check that the front door is locked first.", 3.0)
                    return True
                self._resume_work()
                return True
            if target is self.house.main_door and self.house.main_door.is_locked:
                self._expect_door_check = True
            return False

        if self.scene == 4:
            if self._door_secured and self._near_car_door(2.5):
                if not self._garage_open():
                    self.house.garage_door.set_open(True)
                    return True
                self._enter_car_scene4()
                return True
            return False

        if self.scene == 5:
            if self._escape_active:
                if self._near_car_door(3.0):
                    self._escape_drive_off()
                    return True
                return False
            if self._clue_found and not self._hiding_started and self._near_cupboard_b():
                d = self.house.cupboard_b_door
                if not d.is_open:
                    self.house.set_cupboard_b(True)
                    self.audio.play_sfx("assets/sounds/cupboard_door.wav", volume=0.85)
                    return True
                self._enter_hiding()
                return True
            if target is self.house.cupboard_a_door and self._prereq_done() and not self._clue_found:
                self._pending_clue_from_a = True
                return False
            if target is self.house.attic_door and self._blackout_done and not self._prereq_done() and not self.house.attic_door.is_open:
                self._say("Sam", "Not yet. Let me check the rest of the house first.", 2.8)
                self.audio.play_sfx("assets/sounds/door_locked.wav", volume=0.55)
                return True
            return False
        return False

    def _seated_interact(self):
        if self.scene == 6:
            if self._door_stage == "heard":
                self._door_stage = "inspect"
                self._leave_couch()
                self._objective("Check the upstairs hallway, bedroom and bathroom.")
            elif self._door_stage == "resume":
                self._door_stage = "done"
                self._leave_couch()
                self._objective("Head upstairs to the workstation.")
            elif self._door_stage == "workseat":
                self._put_on_headphones()
            return True
        if self.scene == 2:
            if not self._s2_headphones_started:
                self._put_on_headphones()
            return True
        if self.scene == 3:
            if self._s3_resuming:
                return True
            if self.phone.visible:
                self.on_phone_click()
                return True
            self._stand_up(yaw_local=-90.0)
            if self._alert2_sent and self._alert2_dismissed:
                self._objective("Go downstairs and check that the front door is locked.",
                                hint="Down the stairs, across the living room to the front door.", hint_hold=9.0)
            else:
                self._objective("Head downstairs and check the front door.",
                                hint="Down the stairs, across the living room to the front door.", hint_hold=9.0)
            return True
        return True

    def _car_interact(self):
        if self.scene == 2:
            if self.car.is_parked_in_garage() and abs(self.car.speed) < 0.7 and not self.transitioning:
                self._exit_car_in_garage()
                return True
            return False
        if self.scene == 5 and not self._arrived_home:
            if self._can_exit_scene5() and not self.transitioning:
                self._exit_car_at_house()
                return True
        return False

    def _exit_car_in_garage(self):
        self.car.speed = 0.0
        self.car.occupied = False
        self._place_sam_in_driver_seat(False)
        self.car.set_door("driver", True)
        self.audio.play_sfx("assets/sounds/car_door_open.wav", volume=0.65)
        self.audio.play_sfx("assets/sounds/car_key.wav", volume=0.55)
        self._engine_on = False
        self._door_close_timer = 0.5
        self.mode = "foot"
        self.can_drive = False
        self.car_look_enabled = False
        self._exited_car = True
        self._camera_on_player()
        exit_w = self._car_exit_world(0.0)
        loc = self.house.world_to_local(Vec3(exit_w.x, exit_w.y, 0.0))
        floor_z = 0.0 if loc.x > 10.6 else Z_GROUND
        self._place_player_local(loc.x, loc.y, floor_z, yaw_local=90.0)
        if self.flashlight is not None:
            self.flashlight.set_enabled(False)
        self.car.set_glass_visible(True)
        self.hud.set_crosshair(True)
        if self.car.cabin_light_enabled:
            self.car.set_cabin_light(False)
        self._last_objective = None
        self._objective("Open the trunk and collect the grocery bags.",
                        hint="Walk to the back of the car. Press E to open the trunk, then E again to take the bags.", hint_hold=10.0)
