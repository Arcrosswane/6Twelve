"""Capture representative poses from every supplied character animation."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

from tools.qa_character_preview import Preview
from panda3d.core import Filename


def main():
    app = Preview()
    out = "qa_out/characters/clips"
    os.makedirs(out, exist_ok=True)
    for actor in app.characters.values():
        actor.root.hide()
    for name, actor in app.characters.items():
        actor.root.show()
        actor.root.setPos(0, 0, 0)
        actor.root.setH(0)
        app.camera.setPos(0, 4.5, 1.55)
        app.camera.lookAt(0, 0, 0.90)
        for clip in actor.root.getAnimNames():
            control = actor.root.getAnimControl(clip)
            for fraction in (0.0, 0.5, 1.0):
                frame = round((control.getNumFrames() - 1) * fraction)
                actor.root.pose(clip, frame)
                actor.root.getPartBundle("modelRoot").forceUpdate()
                app.render.setShaderInput("camera_world_position", app.camera.getPos(app.render))
                app.graphicsEngine.renderFrame()
                app.graphicsEngine.renderFrame()
                path = os.path.abspath(f"{out}/{name}_{clip}_{frame:03d}.png")
                app.win.saveScreenshot(Filename.fromOsSpecific(path))
                print(name, clip, frame)
        actor.root.hide()
    app.cleanup_chars()
    app.destroy()


if __name__ == "__main__":
    main()
