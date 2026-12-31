"""Tracks keyboard state and mouse lock cleanly for Panda3D."""

from panda3d.core import WindowProperties


class InputManager:
    def __init__(self, base):
        self.base = base
        self.keys = {
            "forward": False,
            "backward": False,
            "left": False,
            "right": False,
            "sprint": False,
            "jump": False,
            "run": False,
        }
        self.mouse_locked = False
        self._callbacks = {}
        self._bind_keys()

    def _bind_keys(self):
        bindings = {
            "w": "forward",
            "s": "backward",
            "a": "left",
            "d": "right",
            "shift": "sprint",
            "space": "jump",
        }
        for key, action in bindings.items():
            self.base.accept(key, self._set_key, [action, True])
            self.base.accept(f"{key}-up", self._set_key, [action, False])

        # Handle Shift variants cleanly on Windows (use the same key as WASD for sprint)
        self.base.accept("lshift", self._set_key, ["sprint", True])
        self.base.accept("lshift-up", self._set_key, ["sprint", False])

    def _set_key(self, action, value):
        self.keys[action] = value

    def clear_keys(self):
        for k in self.keys:
            self.keys[k] = False

    def bind_action(self, key, callback):
        self._callbacks[key] = callback
        self.base.accept(key, callback)

    def set_mouse_locked(self, locked: bool):
        self.mouse_locked = locked
        props = WindowProperties()
        props.setCursorHidden(locked)
        if locked:
            # M_confined keeps cursor inside the window on Windows 11 and pairs reliably with movePointer
            props.setMouseMode(WindowProperties.M_confined)
            if self.base.win is not None and self.base.win.getXSize() > 0 and hasattr(self.base.win, "movePointer"):
                cx = self.base.win.getXSize() // 2
                cy = self.base.win.getYSize() // 2
                self.base.win.movePointer(0, cx, cy)
        else:
            props.setMouseMode(WindowProperties.M_absolute)
        if self.base.win is not None and hasattr(self.base.win, "requestProperties"):
            self.base.win.requestProperties(props)

    def toggle_mouse_lock(self):
        self.set_mouse_locked(not self.mouse_locked)

    def get_mouse_delta(self):
        """Return (dx, dy) in pixels since last frame when mouse is locked."""
        if not self.mouse_locked or self.base.mouseWatcherNode is None or not self.base.mouseWatcherNode.hasMouse():
            return 0.0, 0.0
        win = self.base.win
        if win is None or not hasattr(win, "getPointer"):
            return 0.0, 0.0
        cx = win.getXSize() // 2
        cy = win.getYSize() // 2
        pointer = win.getPointer(0)
        dx = pointer.getX() - cx
        dy = pointer.getY() - cy
        if dx != 0 or dy != 0:
            win.movePointer(0, cx, cy)
        return float(dx), float(dy)
