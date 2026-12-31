"""Capture first-person feet and bathroom reflection in the actual game."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

from panda3d.core import Filename, loadPrcFileData
loadPrcFileData("", "window-type offscreen\naudio-library-name null\n")
from core.game_manager import GameManager
from episodes.episode_01.house_builder import Z_F1


def main():
    app = GameManager()
    app.story.paused = True
    app.taskMgr.remove("game_update_task")
    app.story.mode = "foot"
    app.camera.reparentTo(app.player.camera.pivot)
    app.camera.setPos(0, 0, 0)
    app.camera.setHpr(0, 0, 0)
    app.story.lighting.apply_preset("day")
    app.player.np.setPos(*app.episode._local_to_world(1.65, 4.95, Z_F1 + 0.875))
    app.player.camera.set_yaw(0)
    app.bathroom_mirror.update()
    print('player', app.player.np.getPos(), 'camera', app.camera.getPos(app.render), 'house camera', app.camera.getPos(app.episode.house.root))
    print('cam actual', app.cam.getPos(app.render), app.cam.getHpr(app.render), 'camera', app.camera.getHpr(app.render), 'mirror', app.bathroom_mirror.camera.getPos(app.episode.house.root), app.bathroom_mirror.camera.getHpr(app.episode.house.root))
    os.makedirs("qa_out/player_mirror", exist_ok=True)
    for label, pitch in (("mirror", 0), ("feet", -82)):
        app.player.camera.pitch = pitch
        app.player.camera.pivot.setP(pitch)
        for _ in range(8):
            app.bathroom_mirror.update()
            app.render.setShaderInput("camera_world_position", app.camera.getPos(app.render))
            app.graphicsEngine.renderFrame()
        app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath(f"qa_out/player_mirror/{label}.png")))
        if label == "mirror":
            app.bathroom_mirror.buffer.saveScreenshot(Filename.fromOsSpecific(os.path.abspath("qa_out/player_mirror/reflection.png")))
    app.bathroom_mirror.cleanup()
    app.player.cleanup()
    app.destroy()


if __name__ == "__main__":
    main()
