"""Separate Temporary Panda3D Inspection Viewer for assets/source/home.glb (Phase 4.1).

Does NOT modify home.glb and is completely separate from game.py.
Uses neutral diagnostic lighting, ground plane, XYZ axes, and a measurement grid.

Usage (interactive fly viewer):
    python tools/preview_home_glb.py

Usage (auto-capture genuine screenshots to assets/inspection/home_glb/):
    python tools/preview_home_glb.py --capture

Controls:
    WASD / Arrow keys  Fly horizontally
    Q / E              Fly down / up
    Shift              Move faster
    Mouse (right-drag) Look around (or Tab to toggle mouse lock)
    1..7               Jump to preset angles (front/back/left/right/top/closeup/interior)
    P                  Save a screenshot to assets/inspection/home_glb/
    Esc                Quit
"""

import argparse
import os
import sys

from direct.gui.OnscreenText import OnscreenText
from direct.showbase.ShowBase import ShowBase
from panda3d.core import (
    AmbientLight,
    CardMaker,
    DirectionalLight,
    Filename,
    LineSegs,
    NodePath,
    TextNode,
    Vec3,
    WindowProperties,
    loadPrcFileData,
)

GLB_PATH = "assets/source/home.glb"
OUT_DIR = "assets/inspection/home_glb"


def build_axes(parent: NodePath, length: float = 12.0):
    segs = LineSegs("xyz_axes")
    segs.setThickness(2.5)
    # X = Red
    segs.setColor(0.95, 0.25, 0.25, 1.0)
    segs.moveTo(0, 0, 0.02)
    segs.drawTo(length, 0, 0.02)
    # Y = Green
    segs.setColor(0.25, 0.90, 0.30, 1.0)
    segs.moveTo(0, 0, 0.02)
    segs.drawTo(0, length, 0.02)
    # Z = Blue
    segs.setColor(0.28, 0.55, 0.98, 1.0)
    segs.moveTo(0, 0, 0.02)
    segs.drawTo(0, 0, length)
    parent.attachNewNode(segs.create())


def build_grid(parent: NodePath, half_size: float = 30.0, step: float = 2.0):
    segs = LineSegs("measure_grid")
    segs.setThickness(1.0)
    i = -half_size
    while i <= half_size + 0.001:
        is_major = abs(round(i / (step * 5.0)) * (step * 5.0) - i) < 0.01
        c = 0.42 if is_major else 0.24
        segs.setColor(c, c, c + 0.04, 1.0)
        segs.moveTo(i, -half_size, 0.0)
        segs.drawTo(i, half_size, 0.0)
        segs.moveTo(-half_size, i, 0.0)
        segs.drawTo(half_size, i, 0.0)
        i += step
    parent.attachNewNode(segs.create())


def build_ground_plane(parent: NodePath, size: float = 120.0):
    cm = CardMaker("diag_ground")
    cm.setFrame(-size * 0.5, size * 0.5, -size * 0.5, size * 0.5)
    g = parent.attachNewNode(cm.generate())
    g.setP(-90.0)
    g.setZ(-0.01)
    g.setColor(0.18, 0.19, 0.21, 1.0)


def load_glb(loader, abs_path: str) -> NodePath:
    fn = Filename.fromOsSpecific(abs_path)
    np = None
    try:
        np = loader.loadModel(fn)
    except Exception:
        np = None
    if np is None or np.isEmpty():
        import gltf
        node = gltf.load_model(fn)
        np = NodePath(node)
    return np


class HomeGLBPreview(ShowBase):
    def __init__(self, glb_path: str, auto_capture: bool = False):
        loadPrcFileData(
            "",
            """
            window-title 6TWELVE — Phase 4.1 Forensic Preview (home.glb)
            win-size 1280 720
            sync-video true
            """,
        )
        super().__init__()
        self.auto_capture = auto_capture
        self.setBackgroundColor(0.12, 0.14, 0.18, 1.0)
        self.disableMouse()
        self.render.setShaderAuto()

        abs_path = os.path.abspath(glb_path)
        if not os.path.exists(abs_path):
            print(f"[ERROR] Model not found: {abs_path}")
            sys.exit(1)

        # Neutral diagnostic lighting (model has 0 materials / 0 textures)
        amb = AmbientLight("diag_amb")
        amb.setColor((0.36, 0.37, 0.40, 1.0))
        self.render.setLight(self.render.attachNewNode(amb))

        key = DirectionalLight("diag_key")
        key.setColor((0.88, 0.86, 0.82, 1.0))
        k_np = self.render.attachNewNode(key)
        k_np.setHpr(40, -45, 0)
        self.render.setLight(k_np)

        fill = DirectionalLight("diag_fill")
        fill.setColor((0.38, 0.44, 0.56, 1.0))
        f_np = self.render.attachNewNode(fill)
        f_np.setHpr(-140, -25, 0)
        self.render.setLight(f_np)

        # Load GLB WITHOUT modifying source file
        self.model = load_glb(self.loader, abs_path)
        self.model.reparentTo(self.render)
        # Temporary clay-grey diagnostic tint + two-sided so inverted faces are visible
        self.model.setColor(0.76, 0.74, 0.70, 1.0)
        self.model.setTwoSided(True)

        raw_bounds = self.model.getTightBounds()
        if raw_bounds is None:
            print("[ERROR] Loaded GLB has empty bounds.")
            sys.exit(1)
        mn, mx = raw_bounds
        self.raw_size = mx - mn
        print(f"RAW Bounds Size (m): {self.raw_size.x:.3f} x {self.raw_size.y:.3f} x {self.raw_size.z:.3f}")

        # Center & scale in MEMORY ONLY so preview grid (2m spacing) is readable
        target_h = 9.5  # Reference 3-story house height in meters
        scale_factor = target_h / max(0.001, self.raw_size.z)
        self.preview_scale = scale_factor
        self.model.setScale(scale_factor)
        nb = self.model.getTightBounds()
        nmn, nmx = nb
        cx = (nmn.x + nmx.x) * 0.5
        cy = (nmn.y + nmx.y) * 0.5
        self.model.setPos(-cx, -cy, -nmn.z)
        nb2 = self.model.getTightBounds()
        self.disp_size = nb2[1] - nb2[0]
        self.camLens.setFar(260.0)

        build_ground_plane(self.render, size=120.0)
        build_grid(self.render, half_size=30.0, step=2.0)
        build_axes(self.render, length=12.0)

        # Camera presets around centered preview model
        span = max(self.disp_size.x, self.disp_size.y)
        dist = span * 1.15
        mid_z = self.disp_size.z * 0.45
        self.presets = [
            ("exterior_front", (0.0, -dist, mid_z + 2.5), (0.0, -10.0, 0.0)),
            ("exterior_back", (0.0, dist, mid_z + 2.5), (180.0, -10.0, 0.0)),
            ("exterior_left", (-dist, 0.0, mid_z + 2.5), (-90.0, -10.0, 0.0)),
            ("exterior_right", (dist, 0.0, mid_z + 2.5), (90.0, -10.0, 0.0)),
            ("top_down", (0.0, -2.0, dist * 1.35), (0.0, -82.0, 0.0)),
            ("closeup_front", (span * 0.25, -span * 0.62, 2.2), (18.0, -4.0, 0.0)),
            ("interior_center", (0.0, 0.0, 2.0), (0.0, 0.0, 0.0)),
        ]

        self.yaw = 0.0
        self.pitch = -10.0
        self.go_preset(0)

        # Minimal HUD
        OnscreenText(
            text=(
                f"DIAGNOSTIC PREVIEW (NO ORIGINAL MATERIALS) — Raw: "
                f"{self.raw_size.x:.1f}x{self.raw_size.y:.1f}x{self.raw_size.z:.1f}m | "
                f"Preview-scaled (~9.5m H, x{self.preview_scale:.4f}): "
                f"{self.disp_size.x:.1f}x{self.disp_size.y:.1f}x{self.disp_size.z:.1f}m"
            ),
            pos=(-1.30, 0.92),
            scale=0.032,
            fg=(0.92, 0.92, 0.90, 0.92),
            align=TextNode.ALeft,
            mayChange=False,
        )
        OnscreenText(
            text="WASD Fly | Q/E Down/Up | Shift Fast | 1-7 Views | P Screenshot | Tab Mouse | Esc Quit",
            pos=(0.0, -0.94),
            scale=0.030,
            fg=(0.80, 0.82, 0.86, 0.80),
            align=TextNode.ACenter,
            mayChange=False,
        )

        # Controls
        self.keys = {"w": False, "s": False, "a": False, "d": False, "q": False, "e": False, "shift": False}
        for k in self.keys:
            self.accept(k, self._set_key, [k, True])
            self.accept(f"{k}-up", self._set_key, [k, False])
        self.accept("lshift", self._set_key, ["shift", True])
        self.accept("lshift-up", self._set_key, ["shift", False])
        for idx in range(len(self.presets)):
            self.accept(str(idx + 1), self.go_preset, [idx])
        self.accept("p", self.save_shot, ["manual"])
        self.accept("tab", self.toggle_mouse)
        self.accept("escape", self.quit_clean)

        self.mouse_locked = False
        os.makedirs(OUT_DIR, exist_ok=True)
        self._capture_idx = 0
        self._capture_wait = 0

        if auto_capture:
            self.taskMgr.add(self._auto_capture_task, "auto_capture_task")
        else:
            self.taskMgr.add(self._update_task, "preview_update_task")

    def _set_key(self, k: str, val: bool):
        self.keys[k] = val

    def toggle_mouse(self):
        self.mouse_locked = not self.mouse_locked
        props = WindowProperties()
        props.setCursorHidden(self.mouse_locked)
        props.setMouseMode(WindowProperties.M_confined if self.mouse_locked else WindowProperties.M_absolute)
        self.win.requestProperties(props)

    def go_preset(self, idx: int):
        _name, pos, hpr = self.presets[idx]
        self.camera.setPos(*pos)
        self.yaw, self.pitch = hpr[0], hpr[1]
        self.camera.setHpr(self.yaw, self.pitch, 0.0)

    def save_shot(self, label: str):
        out = os.path.abspath(os.path.join(OUT_DIR, f"{label}.png"))
        self.graphicsEngine.renderFrame()
        self.win.saveScreenshot(Filename.fromOsSpecific(out))
        print(f"[SCREENSHOT] Saved: {out}")

    def _auto_capture_task(self, task):
        if self._capture_idx >= len(self.presets):
            print(f"[DONE] Saved {len(self.presets)} screenshots to {os.path.abspath(OUT_DIR)}")
            self.quit_clean()
            return task.done
        if self._capture_wait == 0:
            name = self.presets[self._capture_idx][0]
            self.go_preset(self._capture_idx)
            self._capture_wait = 3
        elif self._capture_wait == 1:
            name = self.presets[self._capture_idx][0]
            self.save_shot(name)
            self._capture_idx += 1
            self._capture_wait = 0
        else:
            self._capture_wait -= 1
        return task.cont

    def _update_task(self, task):
        dt = min(0.05, self.taskMgr.globalClock.getDt()) if hasattr(self.taskMgr, "globalClock") else 1.0 / 60.0
        if self.mouse_locked and self.mouseWatcherNode.hasMouse():
            cx, cy = self.win.getXSize() // 2, self.win.getYSize() // 2
            pt = self.win.getPointer(0)
            dx, dy = pt.getX() - cx, pt.getY() - cy
            if dx != 0 or dy != 0:
                self.win.movePointer(0, cx, cy)
                self.yaw -= dx * 0.14
                self.pitch = max(-85.0, min(85.0, self.pitch - dy * 0.14))
                self.camera.setHpr(self.yaw, self.pitch, 0.0)
        spd = (18.0 if self.keys["shift"] else 7.0) * dt
        mv = Vec3(
            (1 if self.keys["d"] else 0) - (1 if self.keys["a"] else 0),
            (1 if self.keys["w"] else 0) - (1 if self.keys["s"] else 0),
            (1 if self.keys["e"] else 0) - (1 if self.keys["q"] else 0),
        )
        if mv.lengthSquared() > 0:
            mv.normalize()
            self.camera.setPos(self.camera, mv * spd)
        return task.cont

    def quit_clean(self):
        self.userExit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default=GLB_PATH)
    parser.add_argument("--capture", action="store_true", help="Auto-save 7 screenshots and exit")
    args = parser.parse_args()
    app = HomeGLBPreview(args.path, auto_capture=args.capture)
    app.run()


if __name__ == "__main__":
    main()
