import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,os.getcwd())
from panda3d.core import loadPrcFileData
loadPrcFileData("", "window-type offscreen\naudio-library-name null")
from core.game_manager import GameManager
app=GameManager()
app.flashlight.set_enabled(True)
app.story._scene3_mid()
assert not app.flashlight.enabled
app.story.transitioning=False
app.hud._fade_dur=0;app.hud.set_fade(0)
app.taskMgr.step()
assert not app.hud.flashlight_reminder.isHidden()
app.flashlight.set_enabled(True)
app.taskMgr.step()
assert app.hud.flashlight_reminder.isHidden()
print("Scene 3 flashlight and reminder verified")
app.destroy()
