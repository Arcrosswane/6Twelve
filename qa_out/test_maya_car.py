import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,os.getcwd())
from panda3d.core import loadPrcFileData,Filename
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 1280 720")
from core.game_manager import GameManager
app=GameManager()
app.story.paused=True
app.taskMgr.remove("game_update_task")
app.story._enter_car_scene4()
app.story._spawn_maya()
app.story.lighting.apply_preset("day")
car=app.story.car
app.camera.reparentTo(car.root)
app.camera.setPos(0.42,3.1,1.35)
app.camera.lookAt(car.root,0.42,-0.1,1.02)
app.hud.set_story("","")
for _ in range(12):
 app.story.maya.root.getPartBundle("modelRoot").forceUpdate()
 app.render.setShaderInput('camera_world_position',app.camera.getPos(app.render))
 app.graphicsEngine.renderFrame()
app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath("qa_out/maya_car.png")))
for n in ["Hips","LeftLeg","RightLeg","LeftFoot","RightFoot","Head"]:
 p=app.story.maya.root.exposeJoint(None,"modelRoot","mixamorig:"+n)
 app.story.maya.root.getPartBundle("modelRoot").forceUpdate()
 print(n,p.getPos(car.root))
app.destroy()
