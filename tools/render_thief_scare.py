"""Render the thief portrait used by the catch scare."""
import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,os.getcwd())
from panda3d.core import loadPrcFileData,Filename,AmbientLight,DirectionalLight,Vec4
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 960 540")
from direct.showbase.ShowBase import ShowBase
from systems.character_system import make_intruder
app=ShowBase()
import simplepbr
simplepbr.init(use_normal_maps=True)
app.setBackgroundColor(0.025,0.012,0.015,1)
app.render.setShaderInput('camera_world_position', (0,0.83,1.61))
app.setBackgroundColor(0.025,0.012,0.015,1)
a=make_intruder(app.render,"portrait")
a.set_mode("idle")
ambient=AmbientLight("portrait_fill");ambient.setColor(Vec4(.65,.55,.52,1))
app.render.setLight(app.render.attachNewNode(ambient))
key=DirectionalLight("portrait_key");key.setColor(Vec4(.9,.76,.68,1))
node=app.render.attachNewNode(key);node.setHpr(145,-25,0);app.render.setLight(node)
app.camLens.setFov(32)
app.camLens.setNear(0.05)
app.camera.setPos(0,1.08,1.66)
app.camera.lookAt(0,0,1.63)
a.root.getPartBundle('modelRoot').forceUpdate()
print('bounds',a.root.getTightBounds(), 'camera',app.camera.getHpr())
for _ in range(8): app.graphicsEngine.renderFrame()
path=Path("assets/ui/thief_scare.png");path.parent.mkdir(parents=True,exist_ok=True)
app.win.saveScreenshot(Filename.fromOsSpecific(str(path.resolve())))
from panda3d.core import PNMImage, Vec3
image = PNMImage()
image.read(Filename.fromOsSpecific(str(path.resolve())))
background = image.getXel(0, 0)
for y in range(image.getYSize()):
    for x in range(image.getXSize()):
        color = image.getXel(x, y)
        if (color - background).lengthSquared() < 0.0001:
            color = Vec3(0.025, 0.009, 0.012)
        dx = (x / image.getXSize() - 0.5) * 2
        dy = (y / image.getYSize() - 0.5) * 2
        color *= max(0.46, 1.0 - 0.27 * (dx * dx + dy * dy))
        image.setXel(x, y, color)
image.write(Filename.fromOsSpecific(str(path.resolve())))
a.cleanup();app.destroy()
