import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,os.getcwd())
from panda3d.core import loadPrcFileData,Filename
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 960 540")
from core.game_manager import GameManager
from episodes.episode_01.house_builder import Z_F1
app=GameManager()
app.taskMgr.remove("game_update_task")
app.hud._fade_dur=0;app.hud.set_fade(0)
app.story.lighting.apply_preset("night")
app.camera.reparentTo(app.player.camera.pivot)
app.camera.setPos(0,0,0);app.camera.setHpr(0,0,0)
app.player.np.setPos(*app.episode._local_to_world(2.5,3.9,Z_F1+0.875))
app.player.camera.set_yaw(90+20)
app.player.camera.pivot.setP(-10)
app.flashlight.set_enabled(True)
for _ in range(6):
 app.render.setShaderInput("camera_world_position",app.camera.getPos(app.render))
 app.graphicsEngine.renderFrame()
app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath("qa_out/soft_flashlight.png")))
app.destroy()
