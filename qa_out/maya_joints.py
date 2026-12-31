from panda3d.core import loadPrcFileData
loadPrcFileData("", "window-type none")
from direct.showbase.ShowBase import ShowBase
from systems.character_system import make_maya
b=ShowBase()
a=make_maya(b.render)
print(a.root.getJoints())
for j in a.root.getJoints():
 n=j.getName()
 p=a.root.exposeJoint(None,"modelRoot",n)
 if any(x in n for x in ['Hips','Leg','Foot','Arm','Head','Spine','Neck']):
  print(n, p.getPos(b.render),p.getHpr(b.render))
b.destroy()
