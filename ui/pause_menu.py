"""Pause menu with settings (audio, mouse sensitivity, resolution, display mode, render distance)."""

from direct.gui.DirectGui import DirectButton, DirectFrame, DirectLabel
from panda3d.core import TextNode

RESOLUTIONS = [(1280, 720), (1600, 900), (1920, 1080), (1024, 576)]
QUALITY_LABELS = ["Good", "Very Good"]
SLIDER_ROWS = [
    ("master", "Master Volume", 0.0, 1.0, 0.05),
    ("sfx", "Effects Volume", 0.0, 1.0, 0.05),
    ("ambience", "Ambience Volume", 0.0, 1.0, 0.05),
    ("sens", "Mouse Sensitivity", 0.04, 0.36, 0.02),
]


class PauseMenu:
    def __init__(self, base, on_resume, on_quit, on_setting):
        self.base = base
        self.on_resume = on_resume
        self.on_quit = on_quit
        self.on_setting = on_setting
        self.on_restart = None
        self.visible = False
        self.page = "main"
        self.res_index = 0
        self.quality_index = 0
        self.fullscreen = False
        self.values = {"master": 0.9, "sfx": 0.9, "ambience": 0.8, "sens": 0.14}
        self._value_labels = {}
        self._fills = {}
        self._labels = {}

        self.root = base.aspect2d.attachNewNode("pause_menu_root")
        self.root.hide()
        DirectFrame(parent=self.root, frameColor=(0.0, 0.0, 0.0, 0.70), frameSize=(-2.6, 2.6, -1.6, 1.6), relief=1, sortOrder=200)
        DirectFrame(parent=self.root, frameColor=(0.055, 0.062, 0.072, 0.97), frameSize=(-0.55, 0.55, -0.70, 0.70), relief=1, sortOrder=201)
        DirectFrame(parent=self.root, frameColor=(0.34, 0.10, 0.09, 0.95), frameSize=(-0.55, 0.55, 0.672, 0.70), relief=1, sortOrder=202)
        DirectFrame(parent=self.root, frameColor=(0.20, 0.22, 0.25, 0.9), frameSize=(-0.55, -0.545, -0.70, 0.70), relief=1, sortOrder=202)
        DirectFrame(parent=self.root, frameColor=(0.20, 0.22, 0.25, 0.9), frameSize=(0.545, 0.55, -0.70, 0.70), relief=1, sortOrder=202)

        self._label("6TWELVE", (0.0, 0.0, 0.585), 0.10, (0.93, 0.89, 0.80, 1.0), TextNode.ACenter, 212, shadow=True)
        self.subtitle = self._label("PAUSED", (0.0, 0.0, 0.485), 0.038, (0.68, 0.71, 0.76, 1.0), TextNode.ACenter, 212)
        self.footer = self._label("", (0.0, 0.0, -0.645), 0.028, (0.62, 0.65, 0.70, 0.95), TextNode.ACenter, 212)

        # ---------------- main page ----------------
        self.main_nodes = []
        for i, (text, cmd) in enumerate((("Resume", self.resume), ("Settings", self.show_settings), ("Restart Story", self._restart), ("Quit to Desktop", self.on_quit))):
            btn = self._button(text, (0.0, 0.0, 0.32 - i * 0.155), cmd, width=4.4)
            self.main_nodes.append(btn)

        # ---------------- settings page ----------------
        self.settings_nodes = []
        self.settings_nodes.append(self._label("SETTINGS", (0.0, 0.0, 0.41), 0.040, (0.82, 0.80, 0.74, 1.0), TextNode.ACenter, 212))
        z0 = 0.31
        for i, (key, label, lo, hi, step) in enumerate(SLIDER_ROWS):
            z = z0 - i * 0.105
            self._labels[key] = (lo, hi, step)
            self.settings_nodes.append(self._label(label, (-0.45, 0.0, z), 0.036, (0.90, 0.90, 0.86, 1.0), TextNode.ALeft, 212))
            vtxt = self._label("", (0.45, 0.0, z), 0.034, (0.80, 0.82, 0.86, 1.0), TextNode.ARight, 212)
            self._value_labels[key] = vtxt
            self.settings_nodes.append(vtxt)
            track = DirectFrame(parent=self.root, frameColor=(0.20, 0.22, 0.25, 1.0), frameSize=(-0.35, 0.35, -0.011, 0.011), pos=(0.0, 0.0, z - 0.055), sortOrder=210, relief=1)
            fill = DirectFrame(parent=self.root, frameColor=(0.78, 0.68, 0.46, 1.0), frameSize=(0.0, 0.70, -0.011, 0.011), pos=(-0.35, 0.0, z - 0.055), sortOrder=211, relief=1)
            self._fills[key] = fill
            self.settings_nodes.extend([track, fill])
            minus = self._small_button("-", (-0.47, 0.0, z - 0.055), (lambda k=key: self._nudge(k, -1)))
            plus = self._small_button("+", (0.47, 0.0, z - 0.055), (lambda k=key: self._nudge(k, +1)))
            self.settings_nodes.extend([minus, plus])

        self.cyc_buttons = {}
        for i, (key, label) in enumerate((("resolution", "Resolution"), ("display", "Display Mode"), ("quality", "Graphics Quality"))):
            z = -0.17 - i * 0.105
            self.settings_nodes.append(self._label(label, (-0.45, 0.0, z), 0.036, (0.90, 0.90, 0.86, 1.0), TextNode.ALeft, 212))
            btn = self._button("", (0.0, 0.0, z - 0.062), (lambda k=key: self._cycle(k)), width=5.6, height=0.78, scale=0.050)
            self.cyc_buttons[key] = btn
            self.settings_nodes.append(btn)
        back = self._button("Back", (0.0, 0.0, -0.55), self.show_main, width=3.2)
        self.settings_nodes.append(back)

        for n in self.settings_nodes:
            n.hide()
        self._refresh_values()
        self.show_main()

    # ------------------------------------------------------------------ widgets
    def _label(self, text, pos, scale, color, align, order=212, shadow=False):
        kw = dict(text=text, parent=self.root, text_fg=color, text_align=align,
                  frameColor=(0, 0, 0, 0), relief=None, sortOrder=order)
        if shadow:
            kw["text_shadow"] = (0.05, 0.05, 0.05, 0.7)
        lbl = DirectLabel(**kw)
        lbl.setScale(scale)
        lbl.setPos(*pos)
        return lbl

    def _button(self, label, pos, cmd, width=4.0, height=0.72, scale=0.058):
        return DirectButton(
            parent=self.root, text=label, scale=scale, pos=pos, command=cmd, relief=1,
            frameSize=(-width, width, -height, height),
            frameColor=((0.12, 0.14, 0.17, 0.95), (0.07, 0.08, 0.10, 0.95), (0.26, 0.12, 0.11, 0.98), (0.12, 0.14, 0.17, 0.95)),
            pressEffect=1, text_fg=(0.93, 0.91, 0.86, 1.0), text_scale=0.82, text_pos=(0, -0.20),
            text_shadow=(0.03, 0.03, 0.03, 0.6), sortOrder=216,
        )

    def _small_button(self, label, pos, cmd):
        return DirectButton(
            parent=self.root, text=label, scale=0.052, pos=pos, command=cmd, relief=1,
            frameSize=(-0.52, 0.52, -0.52, 0.52),
            frameColor=((0.16, 0.18, 0.22, 1.0), (0.08, 0.09, 0.11, 1.0), (0.30, 0.15, 0.13, 1.0), (0.16, 0.18, 0.22, 1.0)),
            pressEffect=1, text_fg=(0.92, 0.90, 0.86, 1.0), text_scale=0.95, text_pos=(0, -0.26),
            sortOrder=216,
        )

    @staticmethod
    def _fmt(key, value):
        if key == "sens":
            return f"{value:.2f}"
        return f"{int(round(value * 100))}%"

    # ------------------------------------------------------------------ settings actions
    def _nudge(self, key, direction):
        lo, hi, step = self._labels[key]
        val = max(lo, min(hi, self.values[key] + direction * step))
        self.values[key] = val
        self._refresh_values()
        self.on_setting(key, val)
        self.base.audio_mgr.play_sfx("assets/sounds/ui_click.wav", volume=0.35)

    def _cycle(self, key):
        if key == "resolution":
            self.res_index = (self.res_index + 1) % len(RESOLUTIONS)
            self.on_setting("resolution", RESOLUTIONS[self.res_index])
        elif key == "display":
            self.fullscreen = not self.fullscreen
            self.on_setting("fullscreen", self.fullscreen)
        elif key == "quality":
            self.quality_index = (self.quality_index + 1) % len(QUALITY_LABELS)
            self.on_setting("quality", self.quality_index)
        self._refresh_values()
        self.base.audio_mgr.play_sfx("assets/sounds/ui_click.wav", volume=0.35)

    def _refresh_values(self):
        for key, (lo, hi, _step) in self._labels.items():
            val = self.values.get(key, lo)
            frac = 0.0 if hi <= lo else max(0.0, min(1.0, (val - lo) / (hi - lo)))
            self._value_labels[key]["text"] = self._fmt(key, val)
            self._fills[key]["frameSize"] = (0.0, max(0.012, 0.70 * frac), -0.011, 0.011)
        if "resolution" in self.cyc_buttons:
            w, h = RESOLUTIONS[self.res_index]
            self.cyc_buttons["resolution"]["text"] = f"<   {w} x {h}   >"
        if "display" in self.cyc_buttons:
            self.cyc_buttons["display"]["text"] = f"<   {'Fullscreen' if self.fullscreen else 'Windowed'}   >"
        if "quality" in self.cyc_buttons:
            self.cyc_buttons["quality"]["text"] = f"<   {QUALITY_LABELS[self.quality_index]}   >"

    def set_state(self, values: dict):
        self.res_index = max(0, min(len(RESOLUTIONS) - 1, int(values.get("res_index", 0))))
        self.quality_index = max(0, min(len(QUALITY_LABELS) - 1, int(values.get("quality_index", 0))))
        self.fullscreen = bool(values.get("fullscreen", False))
        for key in ("master", "sfx", "ambience", "sens"):
            if key in values:
                self.values[key] = float(values[key])
        self._refresh_values()

    # ------------------------------------------------------------------ pages
    def show_main(self):
        self.page = "main"
        if hasattr(self, "settings_nodes"):
            for n in self.settings_nodes:
                n.hide()
        for n in self.main_nodes:
            n.show()
        self.subtitle["text"] = "PAUSED"
        self.footer["text"] = "WASD move  |  Shift run  |  E interact  |  F flashlight  |  P phone  |  Esc pause"

    def show_settings(self):
        self.page = "settings"
        for n in self.main_nodes:
            n.hide()
        for n in self.settings_nodes:
            n.show()
        self._refresh_values()
        self.subtitle["text"] = "SETTINGS"
        self.footer["text"] = "Changes apply immediately and are saved automatically."

    def show(self):
        self.visible = True
        self.root.show()
        self.show_main()

    def hide(self):
        self.visible = False
        self.root.hide()

    def resume(self):
        self.hide()
        if self.on_resume is not None:
            self.on_resume()

    def _restart(self):
        self.hide()
        if self.on_restart is not None:
            self.on_restart()
