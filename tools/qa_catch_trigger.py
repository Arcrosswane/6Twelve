import os,sys,time
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,os.getcwd())
from panda3d.core import loadPrcFileData,Filename
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 960 540")
from core.game_manager import GameManager
app=GameManager()
app.taskMgr.remove("game_update_task")
app.hud._fade_dur=0;app.hud.set_fade(0)
s=app.story
s._spawn_intruder()
s.mode="foot";s.scene=5;s.transitioning=False;s._escape_active=True
s._place_player_local(9.1,8.02,6.54)
p,fz=s._player_local_floor()
s.intruder.root.setPos(p.x-0.5,p.y,fz)
s._escape_grace=0;s._catch_timer=0
for _ in range(6): s._update_chase(.05)
print("caught",s.transitioning,s._caught_count)
assert s.transitioning and s._caught_count>0
start=time.monotonic()
while time.monotonic()-start<.3:
 app.render.setShaderInput("camera_world_position",app.camera.getPos(app.render))
 app.taskMgr.step();time.sleep(.01)
app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath("qa_out/catch_trigger.png")))
while time.monotonic()-start<2:
 app.hud.update(.02)
 app.taskMgr.step();time.sleep(.02)
app.destroy()
