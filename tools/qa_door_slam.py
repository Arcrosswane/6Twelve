"""Offscreen regression test for the Door Slam scene. Run from the project root."""
from panda3d.core import loadPrcFileData, Vec3
loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 960 540")
from core.game_manager import GameManager
a=GameManager(); s=a.story
assert len(s.SCENES)==6 and len(a.hud.scene_buttons)==6
assert s.SCENES[2]=="Scene 3 | The Door Slam"
assert s.SCENES[3]=="Scene 4 | Something Isn't Right"
s.jump_to_scene(2)
s.mode="foot"
s._camera_on_player()
s._place_player_local(7.8,8.60,0.54)
s.house.set_groceries_stored()
s.house.set_fridge_open(False)
assert s.handle_interaction(None)
assert s.scene==6 and s.mode=="seated" and s.tv.playing
s._update_door_slam(3.1)
assert s._door_stage=="heard" and s.tv.playing
s.handle_interaction(None)
assert s.mode=="foot" and s._door_stage=="inspect"
for d in s.house.doors:
 if d.name in ("Stairs Door","Bedroom Door","Bathroom Door"): d.set_open_state(True)
for _ in range(90):
 for d in s.house.doors: d.update(1/60)
 a.physics_world.doPhysics(1/60,1,1/60)
def pos(): return s.house.world_to_local(s.player.np.getPos())
def walk(x,y):
 for i in range(600):
  p=pos(); v=Vec3(x-p.x,y-p.y,0)
  if v.length()<.18: break
  v.normalize()
  s.player.node.setLinearMovement(a.render.getRelativeVector(s.house.root,v*2.4),False)
  a.physics_world.doPhysics(1/60,1,1/60)
 assert i<599,(x,y,pos())
 print("reached",x,y,round(pos().z,2),flush=True)
for x,y in [(9.4,6.5),(10.3,7.1),(11.3,7.1),(14,7.3),(14,10.9),(11.8,11.1),(11.8,7.1),(8.5,4.8)]:
 walk(x,y)
assert s._door_room()=="hallway"
s.handle_interaction(None)
walk(6.9,6.9); walk(6.9,7.5)
assert s._door_room()=="bedroom"
s.handle_interaction(None)
walk(6.9,5.5); walk(3.2,3.1); walk(2,3)
assert s._door_room()=="bathroom"
s.handle_interaction(None)
assert s._door_stage=="return" and s._door_rooms=={"hallway","bedroom","bathroom"}
for x,y in [(3.2,3.1),(6.9,5.5),(8.5,4.8),(11.8,7.1),(11.8,11.1),(14,10.9),(14,7.3),(11.3,7.1),(10.3,7.1),(9.4,6.5),(7.8,8.60)]:
 walk(x,y)
s.player.node.setLinearMovement(Vec3(0),False)
assert s._near_couch()
s.handle_interaction(None); assert s.mode=="seated" and s._door_stage=="resume"
s.handle_interaction(None); assert s.mode=="foot" and s._door_stage=="done"
for x,y in [(9.4,6.5),(10.3,7.1),(11.3,7.1),(14,7.3),(14,10.9),(11.8,11.1),(11.8,7.1),(8.5,4.8),(6.9,6.9),(6.9,7.5),(6.9,9.7)]:
 walk(x,y)
s.player.node.setLinearMovement(Vec3(0),False)
assert s._near_workstation()
s.handle_interaction(None)
assert s.mode=="seated" and s._door_stage=="workseat"
s.handle_interaction(None)
for _ in range(240):
 s._run_timers(1/60)
 a.hud.update(1/60)
assert s.scene==3 and s._scene_title()==s.SCENES[3] and not s.tv.playing and not s.phone.visible
print("PASS arrival, physical route, inspections, couch resume and next scene",flush=True)
a.destroy()
