import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,os.getcwd())
from tools.qa_character_preview import Preview
from panda3d.core import Filename
app=Preview()
for a in app.characters.values(): a.root.hide()
a=app.characters["Thief"]; a.root.show(); a.root.setPos(0,0,0)
app.camera.setPos(4.2,1.7,1.5); app.camera.lookAt(0,0,.9)
for clip in ["walking","running","stopping"]:
 c=a.root.getAnimControl(clip)
 for f in (0,.25,.5,.75):
  a.root.pose(clip,int((c.getNumFrames()-1)*f))
  a.root.getPartBundle("modelRoot").forceUpdate()
  app.render.setShaderInput("camera_world_position",app.camera.getPos(app.render))
  app.graphicsEngine.renderFrame(); app.graphicsEngine.renderFrame()
  app.win.saveScreenshot(Filename.fromOsSpecific(os.path.abspath(f"qa_out/thief_{clip}_{int(f*100):02d}.png")))
app.cleanup_chars();app.destroy()
