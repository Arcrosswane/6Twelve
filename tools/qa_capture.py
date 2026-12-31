"""Offscreen QA harness: launches the real GameManager and captures a view.

Usage: .venv/Scripts/python.exe tools/qa_capture.py <out_dir> [mode]
"""
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)

from panda3d.core import Filename, loadPrcFileData

loadPrcFileData("", "window-type offscreen\naudio-library-name null\ntextures-power-2 none\n")

from core.game_manager import GameManager


def shot(base, path):
    base.graphicsEngine.renderFrame()
    base.graphicsEngine.renderFrame()
    ok = base.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath(path)))
    print("[shot]", path, "ok" if ok else "FAILED")


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "qa_out"
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    app = GameManager()
    print(f"[qa] boot {time.time() - t0:.1f}s")
    for i in range(40):
        app.taskMgr.step()
    shot(app, os.path.join(out_dir, "baseline_scene1.png"))

    # Checkpoint: on foot at porch in evening.
    app.story._enter_scene2()
    app.in_car_view = False
    app.story.in_vehicle = False
    for i in range(30):
        app.taskMgr.step()
    shot(app, os.path.join(out_dir, "baseline_porch_dusk.png"))

    # Living room with lights on.
    app.story.lighting.apply_preset("evening")
    app.player.np.setPos(*app.episode._local_to_world(6.9, 5.2, 1.6))
    app.player.camera.set_yaw(180.0)
    for i in range(30):
        app.taskMgr.step()
    shot(app, os.path.join(out_dir, "baseline_living.png"))
    print("[qa] done", time.time() - t0)
    app.destroy()


if __name__ == "__main__":
    main()
