"""Boot + Scene 1 alert + pause menu visual smoke test."""
import os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from panda3d.core import Filename, loadPrcFileData
loadPrcFileData("", "window-type offscreen\naudio-library-name null\n")
from core.game_manager import GameManager

def shot(app, path):
    app.graphicsEngine.renderFrame(); app.graphicsEngine.renderFrame()
    app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath(path)))
    print("[shot]", path)

out = "qa_out/boot"; os.makedirs(out, exist_ok=True)
t0 = time.time()
app = GameManager()
print("boot", round(time.time()-t0,1), "scene", app.story.scene, "mode", app.story.mode)
for i in range(20): app.taskMgr.step()
shot(app, out + "/s1_start.png")
# advance story to the first alert
for _ in range(60):
    app.story.elapsed += 0.1
    app.taskMgr.step()
print("elapsed", round(app.story.elapsed,2), "alert", app.story._alert1_sent, "phone", app.phone.visible, "peek", round(app.story._phone_peek,2))
shot(app, out + "/s1_alert.png")
app.story.on_phone_click()
for i in range(6): app.taskMgr.step()
shot(app, out + "/s1_alert_detail.png")
app.story.on_phone_click()
print("phone after dismiss", app.phone.visible)
app._pause(); shot(app, out + "/pause_main.png")
app.pause_menu.show_settings(); shot(app, out + "/pause_settings.png")
app._resume()
print("done", round(time.time()-t0,1))
app.destroy()
