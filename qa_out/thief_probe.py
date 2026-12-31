import sys
sys.path.insert(0,'.')
from tools.convert_character_assets import *
reset_scene()
objs,r=import_fbx(ROOT/'assets/characters/thief/thief.fbx')
print('MATRIX',r.matrix_world)
for n in ['Hips','Head','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','LeftArm','LeftForeArm','LeftHand']:
 b=r.data.bones.get('mixamorig:'+n)
 print(n,'local',tuple(round(x,3) for x in b.head_local),'world',tuple(round(x,3) for x in r.matrix_world @ b.head_local))
