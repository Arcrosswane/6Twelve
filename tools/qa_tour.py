"""Visual tour capture (offscreen) for the 6TWELVE house & world.

Runs without the narrative director finishing; teleports the camera to key views.
Usage: .venv/Scripts/python.exe tools/qa_tour.py [out_dir]
"""
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)

from panda3d.core import Filename, loadPrcFileData

loadPrcFileData("", "window-type offscreen\naudio-library-name null\n")

from core.game_manager import GameManager


def shot(app, out_dir, name):
    app.graphicsEngine.renderFrame()
    app.graphicsEngine.renderFrame()
    path = os.path.join(out_dir, name)
    ok = app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath(path)))
    print("[shot]", name, "ok" if ok else "FAILED")


def look_local(app, hx, hy, hz_capsule, yaw=0.0, pitch=0.0, world=False):
    """Place the player capsule at local (hx,hy,hz_capsule) and aim camera."""
    # Interior location uses (hx, hy, z_capsule) in house-local space with a LOCAL yaw
    # (0 = facing +hy into the house, +90 = facing -hx/left). World camera yaw = local + 90.
    if world:
        app.player.np.setPos(hx, hy, hz_capsule)
        app.player.camera.set_yaw(yaw)
    else:
        app.player.np.setPos(*app.episode._local_to_world(hx, hy, hz_capsule))
        app.player.camera.set_yaw(yaw + 90.0)
    app.player.camera.pitch = pitch
    app.player.camera.pivot.setP(pitch)
    for _ in range(10):
        app.taskMgr.step()


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "qa_out/tour"
    os.makedirs(out_dir, exist_ok=True)
    app = GameManager()
    app.qa_mode = True
    t0 = time.time()
    print(f"[tour] boot {t0:.1f}")
    # stop the story from moving the player around
    app.story.paused = True
    app.camera.reparentTo(app.player.camera.pivot)
    app.camera.setPos(0.0, 0.0, 0.0)
    app.camera.setHpr(0.0, 0.0, 0.0)
    app.story.lighting.apply_preset("day")
    app.flashlight.set_enabled(False)
    app.episode.world.set_neighbor_lights(True)
    app.hud.set_story("QA Tour", "")
    app.hud.set_prompt("")

    zb = 0.54 + 0.875
    z1 = 3.54 + 0.875
    z2 = 6.54 + 0.875

    # Exterior from road looking at our house in daylight
    look_local(app, -1.5, 0.0, 1.2, yaw=90.0, pitch=2.0, world=True)
    shot(app, out_dir, "01_ext_house_day.png")
    look_local(app, -2.0, -10.0, 0.2, yaw=-35.0, pitch=6.0, world=True)
    shot(app, out_dir, "02_ext_street_day.png")

    # Foyer looking toward living (from main door)
    look_local(app, 6.9, 2.2, zb, yaw=0.0, pitch=-4.0)
    shot(app, out_dir, "03_foyer.png")
    # Living room from foyer side
    look_local(app, 6.4, 4.3, zb, yaw=8.0, pitch=-4.0)
    shot(app, out_dir, "04_living.png")
    # Kitchen from entry
    look_local(app, 2.7, 4.5, zb, yaw=55.0, pitch=-5.0)
    shot(app, out_dir, "05_kitchen.png")
    # Kitchen counters
    look_local(app, 2.45, 9.4, zb, yaw=100.0, pitch=-10.0)
    shot(app, out_dir, "06_kitchen_counter.png")
    # Garage
    look_local(app, 12.9, 1.2, zb, yaw=0.0, pitch=-2.0)
    shot(app, out_dir, "07_garage.png")
    # Hall 1F
    look_local(app, 10.1, 5.9, z1, yaw=-75.0, pitch=-4.0)
    shot(app, out_dir, "08_hall1.png")
    # Bathroom
    look_local(app, 2.6, 3.9, z1, yaw=20.0, pitch=-5.0)
    shot(app, out_dir, "09_bath.png")
    # Bathroom back (tub)
    look_local(app, 2.2, 8.9, z1, yaw=15.0, pitch=-8.0)
    shot(app, out_dir, "10_bath_tub.png")
    # Bedroom
    look_local(app, 7.5, 7.2, z1, yaw=20.0, pitch=-5.0)
    shot(app, out_dir, "11_bedroom.png")
    # Workstation
    look_local(app, 7.3, 9.8, z1, yaw=22.0, pitch=-16.0)
    shot(app, out_dir, "12_workstation.png")
    # Attic
    look_local(app, 3.2, 7.2, z2, yaw=-75.0, pitch=-5.0)
    shot(app, out_dir, "13_attic.png")
    # Cupboard A evidence (open door)
    app.episode.house.open_cupboard_a()
    for _ in range(60):
        app.taskMgr.step()
    look_local(app, 8.95, 8.55, z2, yaw=8.0, pitch=-16.0)
    shot(app, out_dir, "14_cupboard_a.png")
    print(f"[tour] done {time.time() - t0:.1f}s")
    app.destroy()


if __name__ == "__main__":
    main()
