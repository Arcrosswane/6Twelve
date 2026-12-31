"""Exercise the horror manager with the actual game and save presentation frames."""
import os
import sys
import time
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0, os.getcwd())
from panda3d.core import Filename, loadPrcFileData
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 960 540")
from core.game_manager import GameManager
from systems.horror.jumpscare_manager import SCREENS

app = GameManager()
app.taskMgr.remove("game_update_task")
app.hud._fade_dur = 0
app.hud.set_fade(0)
app.camera.reparentTo(app.player.camera.pivot)
app.camera.setPos(0, 0, 0)
app.camera.setHpr(0, 0, 0)
manager = app.jumpscares
out = Path("qa_out/jumpscares")
out.mkdir(parents=True, exist_ok=True)
anchor = app.camera.attachNewNode("qa-reveal-anchor")
anchor.setPos(0, 2.0, -1.55)
anchor.setH(180)
results = []
for name in SCREENS:
    original = app.camera.getTransform()
    fov = app.camLens.getFov()
    ambient = app.lighting_sys.ambient.getColor()
    key = app.lighting_sys.key_light.getColor()
    assert manager.play(name, trigger_id=name, anchor=anchor)
    assert not manager.play(name, trigger_id=name, anchor=anchor)
    manager.update(.25)
    app.render.setShaderInput("camera_world_position", app.camera.getPos(app.render))
    for _ in range(3):
        app.graphicsEngine.renderFrame()
    app.win.saveScreenshot(Filename.fromOsSpecific(str((out / (name + ".png")).resolve())))
    t0 = time.perf_counter()
    for _ in range(150):
        manager.update(1/60)
    ms = (time.perf_counter() - t0) * 1000 / 150
    assert not manager.active
    assert app.camera.getMat().almostEqual(original.getMat(), 0.0001)
    assert (app.camLens.getFov() - fov).length() < .001
    assert (app.lighting_sys.ambient.getColor() - ambient).length() < .001
    assert (app.lighting_sys.key_light.getColor() - key).length() < .001
    assert not manager.play(name, trigger_id=name, anchor=anchor)
    results.append(f"{name}: restored, duplicate rejected, update {ms:.3f} ms")
manager.reset()
assert manager.play("appearance", trigger_id="cancel")
manager.cancel()
assert not manager.active
anchor.removeNode()
for line in results:
    print(line)
app.destroy()
