from panda3d.core import loadPrcFileData
loadPrcFileData("", "window-type none")
from direct.showbase.ShowBase import ShowBase
from systems.character_system import make_maya
b=ShowBase(); a=make_maya(b.render)
for n in ['mixamorig:Hips','mixamorig:LeftUpLeg','mixamorig:LeftLeg']:
 e=a.root.exposeJoint(None,'modelRoot',n)
 c=a.root.controlJoint(None,'modelRoot',n)
 print(n,'exposed',e.getTransform(), 'control',c.getTransform(), 'parent',c.getParent())
a.root.getPartBundle('modelRoot').forceUpdate()
for n in ['mixamorig:Hips','mixamorig:LeftUpLeg','mixamorig:LeftLeg']:
 print(n,a.root.find('**/control*'))
b.destroy()
