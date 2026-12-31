import os,sys,time
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,os.getcwd())
from panda3d.core import loadPrcFileData,Filename
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 960 540")
from core.game_manager import GameManager
app=GameManager()
app.story.paused=True
app.camera.reparentTo(app.player.camera.pivot)
app.camera.setPos(0,0,0);app.camera.setHpr(0,0,0)
app.hud._fade_dur=0
app.hud.set_fade(0)
app.story._play_catch_scare(lambda: print("scare finished"))
start=time.monotonic()
while time.monotonic()-start<0.25:
 app.render.setShaderInput("camera_world_position",app.camera.getPos(app.render))
 app.taskMgr.step()
 time.sleep(.015)
app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath("qa_out/thief_scare.png")))
for _ in range(30):
 app.taskMgr.step();time.sleep(.015)
app.destroy()
