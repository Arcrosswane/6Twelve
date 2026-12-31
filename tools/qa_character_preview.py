"""Visual and load check for each converted character and supplied clip."""
from __future__ import annotations

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

from panda3d.core import AmbientLight, DirectionalLight, Filename, Vec4, loadPrcFileData

loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 1280 720\n")

from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText
from systems.character_system import make_intruder, make_maya, make_sam


class Preview(ShowBase):
    def __init__(self):
        super().__init__()
        self.disableMouse()
        import simplepbr
        simplepbr.init(use_normal_maps=True)
        self.setBackgroundColor(0.12, 0.15, 0.20, 1)
        self.camLens.setFov(45)
        self.camera.setPos(0, -5.5, 2.10)
        self.camera.lookAt(0, 0, 0.92)

        ambient = AmbientLight("qa-ambient")
        ambient.setColor(Vec4(0.78, 0.78, 0.78, 1))
        self.render.setLight(self.render.attachNewNode(ambient))
        sun = DirectionalLight("qa-key")
        sun.setColor(Vec4(0.85, 0.82, 0.75, 1))
        sun_np = self.render.attachNewNode(sun)
        sun_np.setHpr(-35, -45, 0)
        self.render.setLight(sun_np)

        floor = self.loader.loadModel("models/misc/rgbCube")
        floor.reparentTo(self.render)
        floor.setPos(0, 0, -0.14)
        floor.setScale(6, 5, 0.06)
        floor.setColor(0.30, 0.32, 0.35, 1)
        self.characters = {
            "Maya": make_maya(self.render, "qa_maya"),
            "Sam": make_sam(self.render, "qa_sam"),
            "Thief": make_intruder(self.render, "qa_thief"),
        }
        positions = {"Maya": (-2.15, 0, 0), "Sam": (0, 0, 0), "Thief": (2.15, 0, 0)}
        for name, actor in self.characters.items():
            actor.root.setPos(*positions[name])
            actor.root.setH(0)
            actor.root.show()
        self.characters["Maya"].set_mode("sit")
        self.characters["Sam"].set_mode("idle")
        self.characters["Thief"].set_mode("walk")
        for name, x in (("Maya", -0.55), ("Sam", 0), ("Thief", 0.55)):
            OnscreenText(text=name, pos=(x, 0.86), scale=0.055, fg=(1, 1, 1, 1), shadow=(0, 0, 0, 0.8))

    def cleanup_chars(self):
        for char in self.characters.values():
            char.cleanup()


def main():
    out = "qa_out/characters"
    os.makedirs(out, exist_ok=True)
    app = Preview()
    app.taskMgr.step()
    for _ in range(3):
        app.taskMgr.step()
    shot = os.path.abspath(os.path.join(out, "characters_active.png"))
    app.graphicsEngine.renderFrame()
    app.win.saveScreenshot(Filename.fromOsSpecific(shot))
    print("preview", shot)
    for name, char in app.characters.items():
        names = char.root.getAnimNames()
        for clip in names:
            control = char.root.getAnimControl(clip)
            frames = control.getNumFrames()
            rate = control.getFrameRate()
            assert frames > 1 and rate > 0, f"{name}/{clip}: empty animation"
            char.root.loop(clip)
            for _ in range(5):
                app.taskMgr.step()
            print(f"tested {name}/{clip}: {frames} frames @ {rate:g} fps")
    app.cleanup_chars()
    app.destroy()


if __name__ == "__main__":
    main()
