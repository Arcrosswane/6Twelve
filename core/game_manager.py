"""Core ShowBase orchestrator for 6TWELVE."""

import json
import os

from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText
from panda3d.bullet import BulletWorld
from panda3d.core import ClockObject, Vec3, WindowProperties, loadPrcFileData

from config import settings
from core.audio_manager import AudioManager
from core.input_manager import InputManager
from core.save_manager import SaveManager
from core.scene_manager import SceneManager
from episodes.episode_01.episode import Episode01
from episodes.episode_01.story_director import StoryDirector
from player.controller import FirstPersonController
from player.flashlight import Flashlight
from player.interaction import InteractionSystem
from systems.lighting.lighting_system import LightingSystem
from systems.phone_system import PhoneSystem
from systems.weather.weather_system import WeatherSystem
from tools.asset_pipeline import ensure_asset_dirs
from tools.performance_profiler import PerformanceProfiler
from ui.hud import MinimalHUD
from ui.pause_menu import PauseMenu, RESOLUTIONS


DEFAULT_SETTINGS = {
    "master": 0.9,
    "sfx": 0.9,
    "ambience": 0.8,
    "sens": 0.14,
    "res_index": 0,
    "fullscreen": False,
    "quality": 1,
}
QUALITY_FAR = (100.0, 120.0, 300.0)


class GameManager(ShowBase):
    def __init__(self):
        self._saved = self._read_settings()
        res = RESOLUTIONS[self._saved["res_index"]] if 0 <= self._saved.get("res_index", 0) < len(RESOLUTIONS) else RESOLUTIONS[0]
        fullscreen = bool(self._saved.get("fullscreen", False))
        loadPrcFileData(
            "",
            f"""
            window-title {settings.WINDOW_TITLE}
            win-size {res[0]} {res[1]}
            fullscreen {"true" if fullscreen else "false"}
            sync-video {"true" if settings.VSYNC else "false"}
            show-frame-rate-meter {"true" if settings.SHOW_FPS_METER else "false"}
            audio-library-name p3openal_audio
            """,
        )
        super().__init__()

        settings.MOUSE_SENSITIVITY = float(self._saved["sens"])
        self.setBackgroundColor(*settings.BG_COLOR)

        if settings.ENABLE_SIMPLE_PBR:
            try:
                import simplepbr
                from systems.soft_lighting import configure_soft_spotlights
                configure_soft_spotlights()
                simplepbr.init(use_normal_maps=True, enable_shadows=True)
            except ImportError:
                print("[GameManager] panda3d-simplepbr not installed; falling back to setShaderAuto().")
                self.render.setShaderAuto()
        else:
            self.render.setShaderAuto()

        # Physics world (Bullet, Z-up)
        self.physics_world = BulletWorld()
        self.physics_world.setGravity(Vec3(0.0, 0.0, -settings.GRAVITY))

        ensure_asset_dirs()

        # Core systems
        self.input_mgr = InputManager(self)
        self.audio_mgr = AudioManager(self)
        self.audio_mgr.set_volumes(master=self._saved["master"], sfx=self._saved["sfx"], ambience=self._saved["ambience"])
        self.save_mgr = SaveManager(settings.SETTINGS_FILE)
        self.interaction_sys = InteractionSystem(self, self.physics_world)
        self.scene_mgr = SceneManager(self, self.physics_world)
        self.lighting_sys = LightingSystem(self)
        self.weather_sys = WeatherSystem(self, self.lighting_sys)
        self.hud = MinimalHUD()
        from systems.horror.jumpscare_manager import JumpscareManager
        self.jumpscares = JumpscareManager(self, self.audio_mgr, self.lighting_sys)

        # Episode 1 persistent world
        self.episode = Episode01(self.interaction_sys, self.audio_mgr, self.lighting_sys, loader=self.loader)
        self.scene_mgr.load_episode(self.episode)

        # Player, flashlight, phone, story
        self.player = FirstPersonController(self, self.physics_world, spawn_pos=self.episode.spawn_pos, spawn_yaw=self.episode.spawn_yaw)
        from systems.bathroom_mirror import BathroomMirror
        from episodes.episode_01.house_builder import Z_F1, Z_GROUND
        self.bathroom_mirror = BathroomMirror(self, self.episode.house.root, Z_F1)
        self.living_room_mirror = BathroomMirror(
            self, self.episode.house.root, Z_GROUND,
            name="living-room-mirror", plane_x=10.45, mirror_y=3.62,
            center_z=Z_GROUND + 1.68, half_width=0.44, half_height=0.52,
            occluder_patterns=("**/int_g_gar*", "**/int_g_stair_w*", "**/foyer_mirror_frame*"),
        )
        self.flashlight = Flashlight(self)
        self.flashlight.set_enabled(False)
        self.phone = PhoneSystem(self, self.audio_mgr)
        self.story = StoryDirector(self, self.episode, self.player, self.lighting_sys, self.phone, self.hud)
        self.perf_profiler = PerformanceProfiler(capture_seconds=20.0)
        self.accept("f8", self.perf_profiler.toggle,
                    [lambda: f"scene={self.story.scene}/{self.story.mode}",
                     lambda: f"quality={self.story.graphics_quality}"])
        self.perf_overlay = OnscreenText(text="", pos=(-1.28, 0.92), scale=0.035,
                                         align=0, fg=(0.85, 1.0, 0.85, 1), mayChange=True)
        self.perf_overlay.hide()
        self.accept("f9", self._reset_performance_session)
        self.story.start()
        self.hud.set_scene_jump_callback(self.story.jump_to_scene)
        self._spot_idx = 0
        self.paused = False

        # Pause / settings UI
        self.pause_menu = PauseMenu(self, on_resume=self._resume, on_quit=self.quit_game, on_setting=self._on_setting)
        self.pause_menu.on_restart = self.restart_game
        self._sync_pause_state()
        self._apply_quality(int(self._saved.get("quality", 1)), save=False)

        # Bindings
        self.input_mgr.bind_action("e", self._interact)
        self.input_mgr.bind_action("enter", self._interact)
        self.input_mgr.bind_action("f", self._toggle_flashlight)
        self.input_mgr.bind_action("c", self._toggle_crouch)
        self.input_mgr.bind_action("bracketleft", lambda: self.flashlight.adjust_intensity(-0.2))
        self.input_mgr.bind_action("bracketright", lambda: self.flashlight.adjust_intensity(0.2))
        self.input_mgr.bind_action("h", self._toggle_headlights)
        self.input_mgr.bind_action("l", self._lock_target)
        self.input_mgr.bind_action("p", self._show_phone)
        self.input_mgr.bind_action("f3", self.hud.toggle_debug)
        self.input_mgr.bind_action("f5", self._dev_cycle_lighting)
        self.input_mgr.bind_action("f6", self._dev_toggle_rain)
        self.input_mgr.bind_action("f7", self._next_test_spot)
        self.input_mgr.bind_action("tab", self.input_mgr.toggle_mouse_lock)
        self.input_mgr.bind_action("escape", self._on_escape)
        self.accept("mouse1", self._on_mouse1)

        self.input_mgr.set_mouse_locked(True)
        self._prev_pause_mouse = False
        self._fog_state_key = None
        self.taskMgr.add(self._update_task, "game_update_task")

    # ------------------------------------------------------------------ settings persistence
    def _read_settings(self):
        data = dict(DEFAULT_SETTINGS)
        try:
            if os.path.exists(settings.SETTINGS_FILE):
                with open(settings.SETTINGS_FILE, "r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
                if isinstance(loaded, dict):
                    for k in DEFAULT_SETTINGS:
                        if k in loaded:
                            data[k] = loaded[k]
        except Exception:
            pass
        return data

    def _write_settings(self):
        try:
            with open(settings.SETTINGS_FILE, "w", encoding="utf-8") as fh:
                json.dump(self._saved, fh, indent=2)
        except OSError as exc:
            print(f"[GameManager] Could not write settings: {exc}")

    def _sync_pause_state(self):
        self.pause_menu.set_state({
            "res_index": int(self._saved.get("res_index", 0)),
            "quality_index": int(self._saved.get("quality", 1)),
            "fullscreen": bool(self._saved.get("fullscreen", False)),
            "master": float(self._saved.get("master", DEFAULT_SETTINGS["master"])),
            "sfx": float(self._saved.get("sfx", DEFAULT_SETTINGS["sfx"])),
            "ambience": float(self._saved.get("ambience", DEFAULT_SETTINGS["ambience"])),
            "sens": float(self._saved.get("sens", DEFAULT_SETTINGS["sens"])),
        })

    def _on_setting(self, key, value):
        self._saved[key] = value
        if key in ("master", "sfx", "ambience"):
            self.audio_mgr.set_volumes(master=self._saved["master"], sfx=self._saved["sfx"], ambience=self._saved["ambience"])
        elif key == "sens":
            settings.MOUSE_SENSITIVITY = float(value)
        elif key == "resolution":
            self._apply_resolution(value)
        elif key == "fullscreen":
            self._apply_fullscreen(bool(value))
        elif key == "quality":
            self._apply_quality(int(value), save=False)
        self._write_settings()

    def _apply_resolution(self, wh):
        w, h = int(wh[0]), int(wh[1])
        if self.win is not None and hasattr(self.win, "requestProperties"):
            props = WindowProperties()
            props.setSize(w, h)
            self.win.requestProperties(props)

    def _apply_fullscreen(self, on: bool):
        if self.win is not None and hasattr(self.win, "requestProperties"):
            props = WindowProperties()
            props.setFullscreen(bool(on))
            self.win.requestProperties(props)

    def _apply_quality(self, idx: int, save: bool = True):
        idx = max(0, min(1, int(idx)))
        # The public menu now exposes Good and Very Good only. Both map to the
        # existing detailed model path (quality >= 1) in scene systems.
        idx += 1
        self.camLens.setFar(QUALITY_FAR[idx])
        # Apply the selected preset to the persistent scene and runtime actors.
        if getattr(self, "episode", None) is not None:
            self.episode.set_graphics_quality(idx)
        if getattr(self, "story", None) is not None:
            self.story.set_graphics_quality(idx)
        if getattr(self, "lighting_sys", None) is not None:
            self.lighting_sys.set_graphics_quality(idx)
        if getattr(self, "flashlight", None) is not None:
            self.flashlight.set_graphics_quality(idx)
        for mirror_name in ("bathroom_mirror", "living_room_mirror"):
            mirror = getattr(self, mirror_name, None)
            if mirror is not None:
                mirror.set_graphics_quality(idx)
        self._saved["quality"] = idx
        if save:
            self._write_settings()

    # ------------------------------------------------------------------ pause / restart
    def _on_escape(self):
        if self.hud.ending_active:
            self.quit_game()
            return
        if self.pause_menu.visible:
            self._resume()
        else:
            self._pause()

    def _pause(self):
        if self.paused or self.hud.ending_active:
            return
        self.paused = True
        self.story.paused = True
        self.input_mgr.clear_keys()
        self.input_mgr.set_mouse_locked(False)
        self.hud.set_prompt("")
        self.pause_menu.show()

    def _resume(self):
        self.pause_menu.hide()
        self.paused = False
        self.story.paused = False
        self.input_mgr.clear_keys()
        self.input_mgr.set_mouse_locked(True)

    def restart_game(self):
        self.jumpscares.reset()
        self.hud.hide_reset_prompt()
        self.pause_menu.hide()
        self.paused = False
        self.story.paused = False
        self.hud.hide_ending()
        self.hud.reset_transitions()
        self.hud.set_prompt("")
        self.input_mgr.clear_keys()
        self.story.restart()
        self.input_mgr.set_mouse_locked(True)

    def retry_closet_checkpoint(self):
        self.jumpscares.reset()
        self.hud.hide_reset_prompt()
        self.hud.reset_transitions()
        self.input_mgr.clear_keys()
        self.story.restore_closet_checkpoint()
        self.input_mgr.set_mouse_locked(True)

    # ------------------------------------------------------------------ bindings
    def _next_test_spot(self):
        if not self.episode.test_spots or self.story.mode != "foot" or self.story.transitioning:
            return
        self._spot_idx = (self._spot_idx + 1) % len(self.episode.test_spots)
        _label, pos, yaw = self.episode.test_spots[self._spot_idx]
        self.player.np.setPos(*pos)
        self.player.camera.set_yaw(yaw)
        self.player.camera.pitch = 0.0
        self.player.camera.pivot.setP(0.0)

    def _dev_cycle_lighting(self):
        name = self.lighting_sys.cycle_preset()
        self.hud.set_hint(f"[dev] Lighting preset: {self.lighting_sys.get_label()}", 2.5)

    def _dev_toggle_rain(self):
        on = self.weather_sys.toggle_rain()
        self.hud.set_hint(f"[dev] Rain: {'ON' if on else 'OFF'}", 2.5)

    def _toggle_headlights(self):
        if self.story.mode == "car":
            self.episode.car.toggle_headlights()

    def _toggle_cabin_light(self):
        if self.story.mode == "car":
            self.episode.car.toggle_cabin_light()

    def _toggle_crouch(self):
        if self.paused or self.story.mode != "foot" or self.story.transitioning or self.phone.visible:
            return
        if self.player.set_crouched(not self.player.crouched):
            self.hud.set_hint("Crouched  |  C to stand" if self.player.crouched else "Standing  |  C to crouch", 2.5)
        else:
            self.hud.set_hint("Not enough room to stand", 2.5)

    def _toggle_flashlight(self):
        if self.paused or self.story.mode != "foot" or self.story.transitioning:
            return
        self.flashlight.toggle()
        self.audio_mgr.play_sfx("assets/sounds/flashlight_click.wav", volume=0.5)

    def _show_phone(self):
        if self.paused:
            return
        self.story.show_phone()

    def _interact(self):
        if self.paused:
            return
        if self.hud.reset_prompt_visible:
            self.retry_closet_checkpoint()
            return
        if self.jumpscares.active or self.story.transitioning:
            return
        if self.story.handle_interaction(self.interaction_sys.current_target):
            return
        # default world interaction (doors, switchboards, garage shutter, etc.)
        target = self.interaction_sys.current_target
        if target is not None and hasattr(target, "interact"):
            target.interact()
            if getattr(target, "lockable", False):
                if target.last_feedback == "still_locked":
                    self.hud.set_hint("The door is locked.", 2.5)
                elif target.last_feedback == "close_to_lock":
                    self.hud.set_hint("Close the door before locking it.", 2.5)

    def _lock_target(self):
        if self.paused:
            return
        target = self.interaction_sys.current_target
        if target is not None and getattr(target, "lockable", False):
            target.interact(action="toggle_lock")
            if target.last_feedback == "close_to_lock":
                self.hud.set_hint("Close the door before locking it.", 2.5)
            else:
                self.hud.set_hint("Door locked." if target.is_locked else "Door unlocked.", 2.5)
        else:
            self._toggle_cabin_light()

    def _on_mouse1(self):
        if self.paused:
            return
        if self.hud.reset_prompt_visible:
            return
        if self.hud.ending_active:
            if self.hud._ending_time >= 1.2:
                self.restart_game()
            return
        self.story.on_phone_click()

    # ------------------------------------------------------------------ frame loop
    def _reset_performance_session(self):
        self.perf_profiler.reset(f"scene={self.story.scene}/{self.story.mode}",
                                 f"quality={self.story.graphics_quality}")
        print("[PERF] session reset")

    def _update_task(self, task):
        clock = ClockObject.getGlobalClock()
        dt = min(0.05, clock.getDt())
        if self.paused:
            return task.cont
        if self.hud.reset_prompt_visible:
            self.hud.update(dt)
            self.audio_mgr.update(dt)
            return task.cont

        story = self.story
        profiling = self.perf_profiler.enabled
        if profiling:
            frame_start = self.perf_profiler.start()
        scare_active = self.jumpscares.active
        self.jumpscares.update(dt)
        mode = story.mode
        transitioning = story.transitioning or self.hud.fade_busy or scare_active

        if mode == "car":
            dx, dy = self.input_mgr.get_mouse_delta()
            story.apply_car_look(dx, dy)
            fwd = (1.0 if self.input_mgr.keys["forward"] else 0.0) - (1.0 if self.input_mgr.keys["backward"] else 0.0)
            steer = (1.0 if self.input_mgr.keys["right"] else 0.0) - (1.0 if self.input_mgr.keys["left"] else 0.0)
            if story.can_drive and not transitioning:
                if profiling:
                    started = self.perf_profiler.start()
                    try: self.episode.car.drive(fwd, steer, dt)
                    finally: self.perf_profiler.end("vehicle: SedanVehicle.drive", started)
                else: self.episode.car.drive(fwd, steer, dt)
            elif self.episode.car.speed != 0.0:
                # coast / hold still while scene transitions
                if profiling:
                    started = self.perf_profiler.start()
                    try: self.episode.car.drive(0.0, 0.0, dt)
                    finally: self.perf_profiler.end("vehicle: SedanVehicle.drive (coast)", started)
                else: self.episode.car.drive(0.0, 0.0, dt)
        elif mode == "foot":
            if transitioning:
                self.player.node.setLinearMovement(Vec3(0.0, 0.0, 0.0), True)
            else:
                self.player.update(self.input_mgr, dt)
            if profiling:
                started = self.perf_profiler.start()
                try: self.physics_world.doPhysics(dt, 4, 1.0 / 60.0)
                finally: self.perf_profiler.end("physics: BulletWorld.doPhysics", started)
            else: self.physics_world.doPhysics(dt, 4, 1.0 / 60.0)
            if not transitioning:
                self.interaction_sys.update()
        elif mode == "seated" and not scare_active:
            dx, dy = self.input_mgr.get_mouse_delta()
            story.apply_seat_look(dx, dy)
            if profiling:
                started = self.perf_profiler.start()
                try: self.physics_world.doPhysics(dt, 4, 1.0 / 60.0)
                finally: self.perf_profiler.end("physics: BulletWorld.doPhysics", started)
            else: self.physics_world.doPhysics(dt, 4, 1.0 / 60.0)
        elif mode == "hiding" and not scare_active:
            dx, dy = self.input_mgr.get_mouse_delta()
            story.apply_hiding_look(dx, dy)

        if not scare_active:
            if profiling:
                started = self.perf_profiler.start()
                try: story.update(dt)
                finally: self.perf_profiler.end("story: StoryDirector.update", started)
            else: story.update(dt)
        # Panda3D's ordinary scene fog is evaluated from the active camera,
        # keeping its distance profile centred on the player without a task.
        in_house = (bool(getattr(story, "_entered_house", False))
                    if story.scene == 2 else
                    bool(getattr(story, "_blackout_done", False)) if story.scene == 5 else
                    story.scene in (3, 4, 6))
        fog_key = (story.scene, story.mode, story.graphics_quality, self.lighting_sys.current_preset, in_house)
        if fog_key != self._fog_state_key:
            # Several story beats change between outside and inside without
            # changing their scene ID; use the existing story state flags.
            fog_scene = 3 if in_house else story.scene
            self.lighting_sys.set_environment_fog(fog_scene, story.mode, story.graphics_quality)
            self._fog_state_key = fog_key
        if profiling:
            started = self.perf_profiler.start()
            try: self.scene_mgr.update(dt)
            finally: self.perf_profiler.end("environment: SceneManager.update", started)
        else: self.scene_mgr.update(dt)
        if self.episode.house is not None:
            if profiling:
                started = self.perf_profiler.start()
                try: self.episode.house.update_local_lighting(self.camera, dt)
                finally: self.perf_profiler.end("house-local lighting: HouseBuilder.update_local_lighting", started)
            else: self.episode.house.update_local_lighting(self.camera, dt)
        if profiling:
            started = self.perf_profiler.start()
            try: self.weather_sys.update(dt)
            finally: self.perf_profiler.end("weather: WeatherSystem.update", started)
            started = self.perf_profiler.start()
            try: self.audio_mgr.update(dt)
            finally: self.perf_profiler.end("audio: AudioManager.update", started)
        else:
            self.weather_sys.update(dt)
            self.audio_mgr.update(dt)

        mode = story.mode
        target = self.interaction_sys.current_target if mode == "foot" else None
        self.hud.set_phone_visible(self.phone.visible)
        self.hud.set_flashlight_reminder(story.scene == 3 and not self.flashlight.enabled
                                         and not self.phone.visible and not story.transitioning)
        self.hud.set_prompt("" if self.phone.visible else story.get_interaction_prompt(target))
        want_crosshair = (mode == "foot" and not story.transitioning and not self.phone.visible and not self.hud.ending_active)
        self.hud.set_crosshair(want_crosshair)
        if profiling:
            started = self.perf_profiler.start()
            try: self.hud.update(dt)
            finally: self.perf_profiler.end("HUD: MinimalHUD.update", started)
        else: self.hud.update(dt)
        if self.jumpscares.active:
            self.jumpscares.hide_hud()

        fps = clock.getAverageFrameRate()
        mode_label = f"Scene {story.scene} | {mode}"
        pwr = self.episode.power_sys.get_status_label()
        self.hud.update_debug(
            fps=fps,
            pos=self.player.get_position(),
            floor_label=f"{mode_label} | Power: {pwr} | {self.lighting_sys.get_label()} | Rain: {'ON' if self.weather_sys.rain_enabled else 'OFF'}",
            flashlight_on=self.flashlight.enabled,
        )
        if profiling:
            self.perf_profiler.end("main frame task", frame_start)
            self.perf_profiler.finish_frame(dt, f"scene={story.scene}/{story.mode}",
                                            f"quality={story.graphics_quality}")
            if not self.perf_overlay.isHidden():
                self.perf_overlay.setText(self.perf_profiler.overlay_text())
        if self.perf_profiler.enabled:
            self.perf_overlay.show()
        else:
            self.perf_overlay.hide()
        return task.cont

    @property
    def in_car_view(self):
        return self.story.mode == "car"

    def quit_game(self):
        self.input_mgr.set_mouse_locked(False)
        try:
            self.story.cleanup()
            self.bathroom_mirror.cleanup()
            self.living_room_mirror.cleanup()
            self.player.cleanup()
            self.audio_mgr.shutdown()
            self.phone.destroy()
            if getattr(self, "pause_menu", None) is not None:
                self.pause_menu.root.removeNode()
            self.scene_mgr.unload_current()
        except Exception as exc:
            print(f"[GameManager] cleanup warning: {exc}")
        self.userExit()
