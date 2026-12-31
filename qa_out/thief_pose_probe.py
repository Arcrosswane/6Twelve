from panda3d.core import loadPrcFileData
loadPrcFileData("", "window-type none")
from direct.showbase.ShowBase import ShowBase
from systems.character_system import make_intruder
b=ShowBase(); a=make_intruder(b.render)
for mode in ["idle","walk","run"]:
 a.set_mode(mode)
 if mode!="idle": a.root.pose(a._current_clip,0)
 a.root.getPartBundle("modelRoot").forceUpdate()
 print(mode, a.root.getTightBounds())
 for n in ["Hips","LeftUpLeg","LeftLeg","LeftFoot","LeftArm","LeftForeArm","LeftHand","Head","LeftToeBase","RightToeBase"]:
  p=a.root.exposeJoint(None,"modelRoot","mixamorig:"+n)
  a.root.getPartBundle("modelRoot").forceUpdate()
  print(n,p.getPos(b.render))
b.destroy()
