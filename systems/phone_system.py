"""Camera-held smartphone with the SafeHome security notifications + emergency call."""

from direct.gui.DirectGui import DirectFrame, DirectLabel
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import Point2, Point3, TextNode

from systems.door_system import make_colored_box


class PhoneSystem:
    def __init__(self, base, audio_mgr):
        self.base = base
        self.audio_mgr = audio_mgr
        self.visible = False
        self.remaining = 0.0
        self.view = "notification"
        self.handset_scale = 0.70
        self.handset_width_scale = 0.76
        self.target_pos = (0.17, 0.46, -0.055)
        self.start_pos = (0.33, 0.58, -0.16)
        # The screen sits just in front of the bezel's front face.
        self.screen_y = -0.040
        self.location = "first-floor hallway"
        self.time_label = "11:42 PM"
        self.hold_until_tap = True
        self.raise_progress = 1.0
        self._call_timer = 0.0
        self._message_timer = 0.0
        self._message_stage = 0
        self._reply_delay = 2.2
        self.last_type = "alert"

        self.root = base.camera.attachNewNode("sam_held_phone")
        self.root.setScale(self.handset_width_scale, self.handset_scale, self.handset_scale)
        self.root.setPos(*self.target_pos)
        self.root.setDepthTest(False)
        self.root.setDepthWrite(False)
        make_colored_box(self.root, "phone_body", (0.300, 0.060, 0.302), (0.0, 0.0, 0.0), (0.025, 0.030, 0.035, 1.0))
        make_colored_box(self.root, "phone_bezel", (0.288, 0.062, 0.292), (0.0, -0.004, 0.0), (0.05, 0.055, 0.06, 1.0))
        screen = make_colored_box(self.root, "phone_screen", (0.257, 0.006, 0.277), (0.0, self.screen_y, 0.0), (0.93, 0.95, 0.94, 1.0))
        screen.setLightOff()
        make_colored_box(self.root, "phone_notch", (0.05, 0.008, 0.014), (0.0, self.screen_y - 0.004, 0.125), (0.02, 0.02, 0.025, 1.0)).setLightOff()
        make_colored_box(self.root, "phone_speaker", (0.07, 0.008, 0.008), (0.0, self.screen_y - 0.004, 0.124), (0.12, 0.12, 0.13, 1.0)).setLightOff()
        # hand / fingers holding the phone from below-right
        make_colored_box(self.root, "phone_hand", (0.12, 0.075, 0.085), (0.03, 0.022, -0.175), (0.44, 0.29, 0.21, 1.0))
        make_colored_box(self.root, "phone_thumb", (0.030, 0.045, 0.070), (-0.070, 0.018, -0.135), (0.47, 0.31, 0.23, 1.0)).setP(-22.0)

        self.overlay = base.aspect2d.attachNewNode("phone_screen_overlay")
        self.panel = DirectFrame(
            parent=self.overlay, relief=1,
            frameColor=(0.93, 0.95, 0.94, 1.0),
            frameSize=(-0.06, 0.06, -0.12, 0.12),
            pos=(0.0, 0.0, 0.0), sortOrder=40,
        )
        self.header_bar = DirectFrame(
            parent=self.overlay, relief=1, frameColor=(0.05, 0.30, 0.32, 1.0),
            frameSize=(-0.06, 0.06, -0.012, 0.012), pos=(0.0, 0.0, 0.0), sortOrder=41,
        )
        self.status = self._text("11:42 PM  |  87%", 0.020, (0.28, 0.32, 0.33, 1.0))
        self.header = self._text("SafeHome", 0.034, (0.96, 0.98, 0.96, 1.0))
        self.title = self._text("Motion detected", 0.030, (0.07, 0.09, 0.10, 1.0))
        self.body = self._text("First-floor hallway", 0.026, (0.10, 0.13, 0.14, 1.0))
        self.timestamp = self._text("Just now", 0.019, (0.32, 0.36, 0.37, 1.0))
        self.footer_brand = self._text("SafeHome Security", 0.017, (0.05, 0.36, 0.38, 1.0))
        self.action = self._text("Click to open", 0.022, (0.05, 0.34, 0.36, 1.0))
        self.message_bubble = DirectFrame(
            parent=self.overlay, relief=1,
            frameColor=(0.10, 0.53, 0.73, 1.0),
            frameSize=(-0.06, 0.06, -0.04, 0.04),
            pos=(0.0, 0.0, 0.0), sortOrder=42,
        )
        self.message_reply_bubble = DirectFrame(
            parent=self.overlay, relief=1,
            frameColor=(0.86, 0.95, 1.0, 1.0),
            frameSize=(-0.06, 0.06, -0.04, 0.04),
            pos=(0.0, 0.0, 0.0), sortOrder=42,
        )
        self.notification_card = DirectFrame(
            parent=self.overlay, relief=1,
            frameColor=(1.0, 1.0, 1.0, 0.92),
            frameSize=(-0.06, 0.06, -0.04, 0.04),
            pos=(0.0, 0.0, 0.0), sortOrder=42,
        )
        self.message_text = self._text("", 0.020, (0.08, 0.12, 0.14, 1.0))
        self.message_reply = self._text("", 0.020, (0.08, 0.12, 0.14, 1.0))
        self.message_back = self._text("<", 0.020, (1.0, 1.0, 1.0, 1.0))
        self.message_bubble.hide()
        self.message_reply_bubble.hide()
        self.notification_card.hide()
        self.message_text.hide()
        self.message_reply.hide()
        self.message_back.hide()
        self.root.hide()
        self.overlay.hide()

    def _text(self, value, scale, color=(0.08, 0.10, 0.11, 1.0)):
        lbl = DirectLabel(
            text=value, parent=self.overlay, text_fg=color, text_align=TextNode.ALeft,
            frameColor=(0.0, 0.0, 0.0, 0.0), relief=None, sortOrder=43,
        )
        lbl.setScale(scale)
        lbl.setPos(0.0, 0.0, 0.0)
        return lbl

    # ------------------------------------------------------------------ content
    def _pretty_location(self, loc: str) -> str:
        loc = loc.strip()
        return loc[0].upper() + loc[1:] if loc else loc

    def _wrap_text(self, value: str, limit: int = 20) -> str:
        lines = []
        line = ""
        for word in str(value).split():
            candidate = f"{line} {word}".strip()
            if line and len(candidate) > limit:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        return "\n".join(lines)

    def _text_box_size(self, value: str, scale: float) -> tuple:
        lines = str(value).splitlines() or [""]
        longest = max(len(line) for line in lines)
        width = max(0.025, longest * scale * 0.55)
        height = max(0.018, len(lines) * scale * 1.15)
        return width, height

    def notify(self, location: str, time_label: str, message: str = "", hold: bool = True):
        self.last_type = "alert"
        self.location = location
        self.time_label = time_label
        self.message_override = message
        self.view = "notification"
        self.hold_until_tap = hold
        self._show(sound="assets/sounds/phone_notification.wav", volume=0.75)

    def text_message(
        self,
        sender: str,
        message: str,
        time_label: str,
        hold: bool = False,
        reply: str = "Yes, I locked the door.",
    ):
        self.last_type = "message"
        self.sender = sender
        self.sms = message
        self.reply = reply
        self.time_label = time_label
        self.view = "message"
        self.hold_until_tap = hold
        self._message_timer = 0.0
        self._message_stage = 0
        self._show(sound="assets/sounds/phone_notification.wav", volume=0.55)

    def call_emergency(self, time_label: str = "11:58 PM"):
        self.last_type = "call"
        self.time_label = time_label
        self.view = "call"
        self.hold_until_tap = True
        self._call_timer = 0.0
        self._show(sound="assets/sounds/emergency_call.wav", volume=0.8)

    def reshow(self):
        """P key: bring back the phone with the latest content."""
        if self.last_type == "alert":
            self.view = "notification"
            self.hold_until_tap = True
            self._show(sound=None)
        elif self.last_type == "message":
            self.view = "message"
            self._show(sound=None)
        elif self.last_type == "call":
            self.view = "call"
            self._show(sound=None)

    def _show(self, sound=None, volume=0.7):
        self.root.setPos(*self.start_pos)
        self.root.show()
        self.overlay.show()
        self.visible = True
        self.raise_progress = 0.0
        if self.hold_until_tap:
            self.remaining = 0.0
        else:
            self.remaining = 14.0
        if sound:
            self.audio_mgr.play_sfx(sound, volume=volume)
        self._refresh_texts()
        self._sync_overlay()

    def _refresh_texts(self):
        loc = self._pretty_location(self.location)
        self.header["text_fg"] = (0.08, 0.12, 0.14, 1.0)
        self.header.component("text0").setShadow((0, 0, 0, 0))
        # Reset view-specific widgets before drawing another phone screen.
        self.body.show()
        self.timestamp.show()
        self.footer_brand.show()
        self.action.show()
        self.message_bubble.hide()
        self.message_reply_bubble.hide()
        self.message_text.hide()
        self.message_reply.hide()
        self.message_back.hide()
        self.notification_card.hide()
        if self.view == "notification":
            self.panel["frameColor"] = (0.73, 0.83, 0.89, 1.0)
            self.status["text"] = self.time_label
            self.header["text"] = "Wednesday, 11 November 2020"
            self.title["text"] = "SafeHome Alert"
            self.body["text"] = self._wrap_text(f"Motion detected in the {loc}", limit=18)
            self.timestamp["text"] = "now"
            self.notification_card.show()
            self.header_bar.hide()
            self.footer_brand.hide()
            self.action.hide()
        elif self.view == "detail":
            self.status["text"] = f"{self.time_label}  |  87%"
            self.header["text"] = "SafeHome Alert"
            self.title["text"] = "Motion detected"
            msg = getattr(self, "message_override", "") or f"Motion detected in the\n{self.location}."
            self.body["text"] = self._wrap_text(msg)
            self.timestamp["text"] = f"Detected at {self.time_label}"
            self.footer_brand["text"] = "Check your home now"
            self.action["text"] = "Click to dismiss"
        elif self.view == "message":
            self.panel["frameColor"] = (1.0, 1.0, 1.0, 1.0)
            self.header_bar["frameColor"] = (0.08, 0.49, 0.72, 1.0)
            self.status["text"] = "10:01"
            sender = getattr(self, "sender", "Maya❤️")
            self.header["text"] = "Maya" if sender.startswith("Maya") else sender.encode("ascii", "ignore").decode("ascii")
            self.header["text_fg"] = (1.0, 1.0, 1.0, 1.0)
            self.header.component("text0").setShadow((0, 0, 0, 0))
            self.title["text"] = "online"
            self.body["text"] = ""
            self.message_text["text"] = self._wrap_text(getattr(self, "sms", ""), limit=18)
            self.message_text["text_fg"] = (1.0, 1.0, 1.0, 1.0)
            self.timestamp["text"] = "Now"
            self.footer_brand["text"] = "Text message"
            self.action["text"] = "Click to dismiss"
            self.message_bubble.show()
            self.message_text.show()
            self.message_back.show()
            self.body.hide()
            self.timestamp.hide()
            self.footer_brand.hide()
            self.action.hide()
            self.header_bar.show()
            self.message_reply["text"] = self._wrap_text(getattr(self, "reply", ""), limit=24)
            if self._message_stage:
                self.message_reply_bubble.show()
                self.message_reply.show()
            else:
                self.message_reply_bubble.hide()
                self.message_reply.hide()
        elif self.view == "call":
            self.status["text"] = f"{self.time_label}  |  Emergency"
            self.header["text"] = "Emergency Call"
            self.title["text"] = "911"
            if self._call_timer < 1.4:
                self.body["text"] = "Calling 911..."
            else:
                self.body["text"] = "911 connected.\nPolice are on the way."
            self.timestamp["text"] = "Speakerphone"
            self.footer_brand["text"] = "Location shared: 6TWELVE"
            self.action["text"] = "Stay on the line"

        if self.view != "message":
            self.panel["frameColor"] = (0.93, 0.95, 0.94, 1.0)
            self.header_bar["frameColor"] = (0.05, 0.30, 0.32, 1.0)
            self.message_bubble.hide()
            self.message_reply_bubble.hide()
            self.message_text.hide()
            self.message_reply.hide()
            self.message_back.hide()

        if self.view != "notification":
            self.notification_card.hide()
            if self.view != "message":
                self.header_bar.show()
                self.footer_brand.show()
                self.action.show()

    # ------------------------------------------------------------------ input
    def tap_anywhere(self):
        if not self.visible:
            return "miss"
        if self.view == "notification":
            self.dismiss()
            return "dismiss"
        if self.view in ("detail", "message"):
            self.dismiss()
            return "dismiss"
        return "call"

    def dismiss(self):
        self.visible = False
        self.remaining = 0.0
        self.root.hide()
        self.overlay.hide()

    # ------------------------------------------------------------------ layout
    def _sync_overlay(self):
        aspect2d_x = max(0.01, self.base.aspect2d.getSx())
        scale = self.root.getScale()
        sx = scale.x
        sz = scale.z
        y = self.root.getY() + self.screen_y * scale.y
        center = Point3(self.root.getX(), y, self.root.getZ())
        center_p = Point2()
        if not self.base.camLens.project(center, center_p):
            return

        offset = 0.01
        x_p = Point2()
        z_p = Point2()
        if not self.base.camLens.project(
            Point3(center.x + offset, center.y, center.z), x_p
        ):
            return
        if not self.base.camLens.project(
            Point3(center.x, center.y, center.z + offset), z_p
        ):
            return

        center_x = center_p.x
        center_y = center_p.y
        width = abs(x_p.x - center_x) * (2.0 * 0.126 * sx / offset)
        height = abs(z_p.y - center_y) * (2.0 * 0.137 * sz / offset)
        # Keep the entire screen in the camera frame, including while it rises.
        # Move the handset in camera space so the GUI follows the same surface.
        safe_x = max(-0.96 + width * 0.5, min(0.96 - width * 0.5, center_x))
        safe_y = max(-0.96 + height * 0.5, min(0.96 - height * 0.5, center_y))
        dx = x_p.x - center_x
        dz = z_p.y - center_y
        if abs(dx) > 1e-8 and abs(dz) > 1e-8:
            self.root.setX(self.root.getX() + (safe_x - center_x) * offset / dx)
            self.root.setZ(self.root.getZ() + (safe_y - center_y) * offset / dz)
            center_x, center_y = safe_x, safe_y
        # camLens.project returns horizontal coordinates in [-1, 1], while aspect2d
        # spans [-aspect, aspect]. Convert the phone screen bounds into GUI space.
        center_x /= aspect2d_x
        width /= aspect2d_x
        self.overlay.setPos(center_x, 0.0, center_y)
        hw, hh = width * 0.5, height * 0.5
        self.panel["frameSize"] = (-hw, hw, -hh, hh)
        self.header_bar["frameSize"] = (-hw * 0.94, hw * 0.94, hh * 0.50, hh * 0.80)
        self.header_bar.setPos(0.0, 0.0, 0.0)
        # font scales proportional to the handset screen height
        # Enlarge the handset while keeping the on-screen text at the current size.
        u = height
        if self.view == "notification":
            self.status.setScale(u * 0.060)
            self.header.setScale(u * 0.034)
            self.title.setScale(u * 0.046)
            self.body.setScale(u * 0.034)
            self.timestamp.setScale(u * 0.030)
        elif self.view == "message":
            self.status.setScale(u * 0.035)
            self.header.setScale(u * 0.075)
            self.title.setScale(u * 0.030)
            self.body.setScale(u * 0.034)
            self.timestamp.setScale(u * 0.035)
        else:
            self.status.setScale(u * 0.035)
            self.header.setScale(u * 0.060)
            self.title.setScale(u * 0.050)
            self.body.setScale(u * (0.034 if self.view == "message" else 0.043))
            self.timestamp.setScale(u * 0.035)
        self.footer_brand.setScale(u * 0.034)
        self.action.setScale(u * 0.040)
        self.message_text.setScale(u * 0.034)
        self.message_reply.setScale(u * 0.034)
        self.message_back.setScale(u * 0.065)
        left = -hw * 0.86
        if self.view == "notification":
            self.notification_card["frameSize"] = (-hw * 0.86, hw * 0.86, -hh * 0.25, hh * 0.25)
            self.notification_card.setPos(0.0, 0.0, -hh * 0.12)
            self.status.setPos(-hw * 0.38, 0.0, hh * 0.72)
            self.header.setPos(-hw * 0.48, 0.0, hh * 0.50)
            self.title.setPos(-hw * 0.74, 0.0, -hh * 0.045)
            self.body.setPos(-hw * 0.74, 0.0, -hh * 0.155)
            self.timestamp.setPos(hw * 0.64, 0.0, -hh * 0.045)
            self.status.show()
            self.header.show()
            self.title.show()
            self.body.show()
            self.timestamp.show()
            # Fit each notification line within its allotted screen area.
            measure = TextNode("phone_text_measure")
            for label, limit in ((self.status, hw * 1.25), (self.header, hw * 1.38),
                                 (self.title, hw * 1.25), (self.body, hw * 1.48),
                                 (self.timestamp, hw * .24)):
                text = label["text"]
                extent = max((measure.calcWidth(line) for line in text.split("\n")), default=0)
                if extent > 0:
                    label.setScale(min(label.getScale().x, limit / extent))
        elif self.view == "message":
            self.header_bar["frameSize"] = (-hw * 0.94, hw * 0.94, -hh * 0.16, hh * 0.16)
            self.header_bar.setPos(0.0, 0.0, hh * 0.58)
            self.status.setPos(-hw * 0.84, 0.0, hh * 0.85)
            self.message_back.setPos(-hw * 0.82, 0.0, hh * 0.56)
            self.header.setPos(-hw * 0.60, 0.0, hh * 0.59)
            self.title.setPos(-hw * 0.60, 0.0, hh * 0.49)
            outgoing_scale = u * 0.034
            reply_scale = u * 0.034
            outgoing_width, outgoing_height = self._text_box_size(
                self.message_text["text"], outgoing_scale
            )
            reply_width, reply_height = self._text_box_size(
                self.message_reply["text"], reply_scale
            )
            outgoing_width = min(outgoing_width, hw * 1.75)
            reply_width = min(reply_width, hw * 1.75)
            outgoing_width += u * 0.055
            outgoing_height += u * 0.055
            reply_width += u * 0.055
            reply_height += u * 0.055
            bubble_margin = u * 0.018
            outgoing_x = hw - outgoing_width * 0.5 - bubble_margin
            reply_x = -hw + reply_width * 0.5 + bubble_margin
            outgoing_z = hh * 0.12
            reply_z = -hh * 0.22
            self.message_bubble["frameSize"] = (
                -outgoing_width * 0.5,
                outgoing_width * 0.5,
                -outgoing_height * 0.5,
                outgoing_height * 0.5,
            )
            self.message_bubble.setPos(outgoing_x, 0.0, outgoing_z)
            self.message_text.setPos(
                outgoing_x - outgoing_width * 0.42,
                0.0,
                outgoing_z + outgoing_height * 0.18,
            )
            self.message_reply_bubble["frameSize"] = (
                -reply_width * 0.5,
                reply_width * 0.5,
                -reply_height * 0.5,
                reply_height * 0.5,
            )
            self.message_reply_bubble.setPos(reply_x, 0.0, reply_z)
            self.message_reply.setPos(
                reply_x - reply_width * 0.42,
                0.0,
                reply_z + reply_height * 0.18,
            )
        else:
            self.body.setPos(left, 0.0, hh * 0.10)
        if self.view not in ("notification", "message"):
            self.status.setPos(left, 0.0, hh * 0.855)
            self.header.setPos(left, 0.0, hh * 0.595)
            self.title.setPos(left, 0.0, hh * 0.38)
            self.timestamp.setPos(left, 0.0, -hh * 0.16)
            self.footer_brand.setPos(left, 0.0, -hh * 0.52)
            self.action.setPos(left, 0.0, -hh * 0.78)

    def update(self, dt: float):
        if not self.visible:
            return
        self.raise_progress = min(1.0, self.raise_progress + dt / 0.34)
        t = self.raise_progress * self.raise_progress * (3.0 - 2.0 * self.raise_progress)
        pos = tuple(a + (b - a) * t for a, b in zip(self.start_pos, self.target_pos))
        self.root.setPos(*pos)
        if self.view == "message":
            self._message_timer += dt
            if self._message_stage == 0 and self._message_timer >= self._reply_delay:
                self._message_stage = 1
                self._refresh_texts()
        if self.view == "call":
            self._call_timer += dt
            if int(self._call_timer * 2) != int((self._call_timer - dt) * 2):
                self._refresh_texts()
        self._sync_overlay()
        if not self.hold_until_tap and self.remaining > 0.0:
            self.remaining = max(0.0, self.remaining - dt)
            if self.remaining == 0.0:
                self.dismiss()

    def destroy(self):
        self.root.removeNode()
        self.overlay.removeNode()
