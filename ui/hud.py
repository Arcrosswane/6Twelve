"""Minimal, diegetic-friendly HUD: prompts, subtitles, fades, ending card and optional debug."""

from direct.gui.DirectGui import DirectButton, DirectFrame, DirectLabel
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode


class MinimalHUD:
    def __init__(self):
        self.show_debug = False
        self.phone_visible = False
        self.demo_qa = False
        self._story_timer = 0.0
        self._story_hold = 7.0
        self._story_fade = 1.5
        self._hint_timer = 0.0
        self._sub_timer = 0.0
        self._sub_duration = 0.0
        # fade state
        self.fade_alpha = 0.0
        self._fade_from = 0.0
        self._fade_to = 0.0
        self._fade_dur = 0.0
        self._fade_t = 0.0
        self._fade_cb = None
        # ending state
        self._ending_active = False
        self._ending_time = 0.0
        self._ending_lines = []
        self._ending_footer = None
        self.reset_prompt_visible = False
        self.reset_prompt = OnscreenText(
            text="Press [E] to retry at the closet", pos=(0, -0.82), scale=0.045,
            fg=(0.95, 0.92, 0.87, 1), shadow=(0, 0, 0, 1),
            align=TextNode.ACenter, drawOrder=120,
        )
        self.reset_prompt.hide()

        self.crosshair = OnscreenText(
            text="+", pos=(0.0, -0.012), scale=0.042, fg=(1, 1, 1, 0.68),
            align=TextNode.ACenter, mayChange=False, drawOrder=12,
        )
        self.prompt = OnscreenText(
            text="", pos=(0.0, -0.79), scale=0.036, fg=(0.96, 0.95, 0.90, 0.95),
            shadow=(0, 0, 0, 0.85), align=TextNode.ACenter, mayChange=True, drawOrder=14,
        )
        self.hint_text = OnscreenText(
            text="", pos=(0.0, -0.925), scale=0.025, fg=(0.78, 0.80, 0.84, 0.80),
            shadow=(0, 0, 0, 0.85), align=TextNode.ACenter, mayChange=True, drawOrder=13,
        )
        self.flashlight_reminder = OnscreenText(
            text="[F] for flashlight", pos=(0.0, -0.975), scale=0.027,
            fg=(0.92, 0.91, 0.86, 0.95), shadow=(0, 0, 0, 0.9),
            align=TextNode.ACenter, drawOrder=16,
        )
        self.flashlight_reminder.hide()
        self.subtitle = OnscreenText(
            text="", pos=(0.0, -0.665), scale=0.034, fg=(0.98, 0.96, 0.90, 0.96),
            shadow=(0, 0, 0, 0.9), align=TextNode.ACenter, mayChange=True, drawOrder=15, wordwrap=34,
        )
        self.story_text = OnscreenText(
            text="", pos=(0.0, 0.895), scale=0.030, fg=(0.92, 0.90, 0.85, 0.86),
            align=TextNode.ACenter, shadow=(0, 0, 0, 0.8), mayChange=True, drawOrder=11,
        )
        self.debug_text = OnscreenText(
            text="", pos=(-1.30, 0.78), scale=0.028, fg=(0.78, 0.84, 0.92, 0.85),
            shadow=(0, 0, 0, 0.8), align=TextNode.ALeft, mayChange=True, drawOrder=150,
        )
        self.debug_text.hide() if hasattr(self.debug_text, "hide") else None

        # Compact clickable scene shortcuts for quickly jumping around the episode.
        self.scene_buttons = []
        for scene_number in range(1, 7):
            button = DirectButton(
                text=str(scene_number), text_scale=0.034, text_fg=(0.96, 0.94, 0.88, 0.95),
                frameColor=(0.08, 0.09, 0.11, 0.76), frameSize=(-0.035, 0.035, -0.030, 0.030),
                relief=1, borderWidth=(0.004, 0.004), pos=(-1.24 + (scene_number - 1) * 0.085, 0, 0.91),
                command=lambda n=scene_number: self._jump_to_scene(n),
                sortOrder=20,
            )
            self.scene_buttons.append(button)
        self._scene_jump_callback = None

        # full-screen fade overlay
        self.fade_frame = DirectFrame(
            frameColor=(0, 0, 0, 0.0), frameSize=(-2.6, 2.6, -1.6, 1.6),
            sortOrder=100, relief=1,
        )
        self.fade_frame.setTransparency(1)

        # ending card (DirectLabels live in the GUI bin so they draw above the fade frame)
        self.ending_title = DirectLabel(
            text="", text_fg=(0.92, 0.88, 0.80, 0.0), text_align=TextNode.ACenter,
            frameColor=(0, 0, 0, 0), relief=None, sortOrder=112, text_shadow=(0.04, 0.04, 0.04, 0.6),
        )
        self.ending_title.setScale(0.14)
        self.ending_title.setPos(0.0, 0.0, 0.30)
        self.ending_body = DirectLabel(
            text="", text_fg=(0.86, 0.84, 0.80, 0.0), text_align=TextNode.ACenter, text_wordwrap=42,
            frameColor=(0, 0, 0, 0), relief=None, sortOrder=112,
        )
        self.ending_body.setScale(0.052)
        self.ending_body.setPos(0.0, 0.0, 0.02)
        self.ending_footer = DirectLabel(
            text="", text_fg=(0.72, 0.72, 0.70, 0.0), text_align=TextNode.ACenter,
            frameColor=(0, 0, 0, 0), relief=None, sortOrder=112,
        )
        self.ending_footer.setScale(0.038)
        self.ending_footer.setPos(0.0, 0.0, -0.55)

    # ------------------------------------------------------------------ text helpers
    def set_story(self, scene: str, objective: str):
        if self.demo_qa:
            text = f"{scene}\n{objective}" if objective else scene
        else:
            text = f"{scene}\n{objective}" if objective else scene
        self.story_text.setText(text)
        self.story_text.setFg((0.92, 0.90, 0.85, 0.86))
        self._story_timer = 0.0
        self._story_hold = 6.5

    def set_prompt(self, text: str):
        self.prompt.setText(text or "")

    def set_phone_visible(self, visible: bool):
        """Keep phone-reading text on the handset instead of the world HUD."""
        self.phone_visible = bool(visible)
        widgets = (self.prompt, self.hint_text, self.subtitle, self.story_text, self.crosshair)
        for widget in widgets:
            if self.phone_visible:
                widget.hide()
            else:
                widget.show()

    def set_flashlight_reminder(self, visible: bool):
        if visible:
            self.flashlight_reminder.show()
        else:
            self.flashlight_reminder.hide()

    def set_scene_jump_callback(self, callback):
        self._scene_jump_callback = callback

    def _jump_to_scene(self, scene_number):
        if self._scene_jump_callback is not None:
            self._scene_jump_callback(scene_number)

    def set_hint(self, text: str, hold: float = 7.0):
        if not text:
            self.hint_text.setText("")
            self._hint_timer = 0.0
            return
        self.hint_text.setText(text)
        self.hint_text.setFg((0.78, 0.80, 0.84, 0.85))
        self._hint_timer = hold

    def say(self, speaker: str, text: str, duration: float = 3.6):
        self.subtitle.setText(f"{speaker}: {text}" if speaker else text)
        self.subtitle.setFg((0.98, 0.96, 0.90, 0.96))
        self._sub_duration = duration
        self._sub_timer = duration

    def set_crosshair(self, visible: bool):
        if visible:
            self.crosshair.show()
        else:
            self.crosshair.hide()

    # ------------------------------------------------------------------ fades
    @property
    def fade_busy(self) -> bool:
        return self._fade_dur > 0.0 and self._fade_t < self._fade_dur

    def set_fade(self, alpha: float):
        self.fade_alpha = max(0.0, min(1.0, alpha))
        self.fade_frame["frameColor"] = (0.0, 0.0, 0.0, self.fade_alpha)

    def reset_transitions(self):
        """Discard callbacks and fades belonging to the previous scene."""
        self._fade_dur = self._fade_t = 0.0
        self._fade_from = self._fade_to = 0.0
        self._fade_cb = None
        self.set_fade(0.0)

    def fade_to(self, alpha: float, duration: float, callback=None):
        self._fade_from = self.fade_alpha
        self._fade_to = max(0.0, min(1.0, alpha))
        self._fade_dur = max(0.0001, duration)
        self._fade_t = 0.0
        self._fade_cb = callback

    def fade_now_to(self, alpha: float, duration: float, callback=None):
        """Ensure fade starts after any in-progress fade finishes."""
        if self.fade_busy:
            self._fade_cb = callback
            self._fade_from = self.fade_alpha
            self._fade_to = alpha
            self._fade_dur = max(0.0001, duration)
            self._fade_t = 0.0
        else:
            self.fade_to(alpha, duration, callback)

    # ------------------------------------------------------------------ ending card
    def show_reset_prompt(self):
        self.reset_prompt_visible = True
        self.reset_transitions()
        self.reset_prompt.show()
        for button in self.scene_buttons:
            button.hide()

    def hide_reset_prompt(self):
        if self.reset_prompt_visible:
            for button in self.scene_buttons:
                button.show()
        self.reset_prompt_visible = False
        self.reset_prompt.hide()

    def show_ending(self, title: str, lines, footer: str):
        self._ending_active = True
        self._ending_time = 0.0
        self._ending_lines = list(lines)
        self._ending_footer = footer
        self.ending_title["text"] = title
        self.ending_body["text"] = "\n".join(lines)
        self.ending_footer["text"] = footer
        self.ending_title["text_fg"] = (0.92, 0.88, 0.80, 0.0)
        self.ending_body["text_fg"] = (0.86, 0.84, 0.80, 0.0)
        self.ending_footer["text_fg"] = (0.72, 0.72, 0.70, 0.0)
        self.story_text.setText("")
        self.prompt.setText("")
        self.hint_text.setText("")
        self.subtitle.setText("")
        self.crosshair.hide()

    def hide_ending(self):
        self._ending_active = False
        self.ending_title["text"] = ""
        self.ending_body["text"] = ""
        self.ending_footer["text"] = ""

    @property
    def ending_active(self) -> bool:
        return self._ending_active

    # ------------------------------------------------------------------ per-frame
    def update(self, dt: float):
        # fade interpolation
        if self._fade_dur > 0.0:
            self._fade_t = min(self._fade_dur, self._fade_t + dt)
            k = self._fade_t / self._fade_dur
            self.set_fade(self._fade_from + (self._fade_to - self._fade_from) * k)
            if self._fade_t >= self._fade_dur:
                self._fade_dur = 0.0
                cb = self._fade_cb
                self._fade_cb = None
                if cb is not None:
                    cb()
        # story text fade
        self._story_timer += dt
        if self._story_timer > self._story_hold:
            a = max(0.0, 1.0 - (self._story_timer - self._story_hold) / self._story_fade)
            self.story_text.setFg((0.92, 0.90, 0.85, 0.86 * a))
        # hint fade
        if self._hint_timer > 0.0:
            self._hint_timer = max(0.0, self._hint_timer - dt)
            a = min(1.0, self._hint_timer / 1.2)
            self.hint_text.setFg((0.78, 0.80, 0.84, 0.85 * a))
            if self._hint_timer == 0.0:
                self.hint_text.setText("")
        # subtitle fade
        if self._sub_timer > 0.0:
            self._sub_timer = max(0.0, self._sub_timer - dt)
            a = min(1.0, self._sub_timer / 0.6)
            self.subtitle.setFg((0.98, 0.96, 0.90, 0.96 * a))
            if self._sub_timer == 0.0:
                self.subtitle.setText("")
        # ending reveal
        if self._ending_active:
            self._ending_time += dt
            t = self._ending_time
            def ramp(start, dur):
                return max(0.0, min(1.0, (t - start) / max(0.001, dur)))
            self.ending_title["text_fg"] = (0.92, 0.88, 0.80, ramp(0.3, 1.4))
            self.ending_body["text_fg"] = (0.86, 0.84, 0.80, ramp(1.8, 1.6))
            self.ending_footer["text_fg"] = (0.72, 0.72, 0.70, ramp(4.0, 1.2) * 0.9)

    # ------------------------------------------------------------------ debug
    def toggle_debug(self):
        self.show_debug = not self.show_debug
        if not self.show_debug:
            self.debug_text.setText("")
            self.debug_text.hide()
        else:
            self.debug_text.show()

    def update_debug(self, fps: float, pos, floor_label: str, flashlight_on: bool):
        if not self.show_debug:
            return
        fl = "ON" if flashlight_on else "OFF"
        self.debug_text.setText(
            f"[DEBUG]  {floor_label}\n"
            f"FPS: {fps:.0f}   Pos: ({pos.x:.1f}, {pos.y:.1f}, {pos.z:.1f})   Flashlight: {fl}\n"
            f"F7 checkpoint  F5 lighting  F6 rain  F4 car/on-foot"
        )
