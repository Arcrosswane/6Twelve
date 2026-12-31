from panda3d.core import *
from direct.showbase.ShowBase import ShowBase
loadPrcFileData("", "window-type none")
b=ShowBase()
from systems.character_system import make_sam
a=make_sam(b.render)
for p in a.root.findAllMatches("**/+GeomNode"):
 n=p.node()
 for j in range(n.getNumGeoms()):
  d=n.getGeom(j).getVertexData(); r=GeomVertexReader(d,"vertex"); m=p.getMat(b.render); zs=[]
  while not r.isAtEnd():
   v=m.xformPoint(r.getData3()); zs.append(v.z)
  print(p, len(zs),min(zs),max(zs), sorted(zs)[len(zs)//2])
b.destroy()
