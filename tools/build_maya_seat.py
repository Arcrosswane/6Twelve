"""Build a car-seat pose for Maya's own skeleton without changing source FBX."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.convert_character_assets import bpy, Matrix, Vector, ROOT, reset_scene, import_fbx, normalize_material_alpha, export_glb

reset_scene()
objects, rig = import_fbx(ROOT / "assets/characters/maya/maya.fbx")
rig.scale = (0.18, 0.18, 0.18)
normalize_material_alpha(objects)
rig.animation_data_clear()
for p in rig.pose.bones:
    p.matrix_basis = Matrix.Identity(4)
rig.animation_data_create()
rig.animation_data.action = bpy.data.actions.new("Maya_car_seat")
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 2
# Maya's FBX armature is Y-up and faces local -X. Aim the thighs
# forward, shins down and toes forward. Other joints inherit the pose.
aim = {}
for side in ("Left", "Right"):
    aim["mixamorig:" + side + "UpLeg"] = (side + "Leg", Vector((-1, -0.08, 0)))
    aim["mixamorig:" + side + "Leg"] = (side + "Foot", Vector((0.78, -0.62, 0)))
    aim["mixamorig:" + side + "Foot"] = (side + "ToeBase", Vector((-1, -0.12, 0)))

def depth(b):
    return 0 if b.parent is None else depth(b.parent) + 1

for frame in (1, 2):
    scene.frame_set(frame)
    matrices = {}
    for bone in sorted(rig.data.bones, key=depth):
        parent = bone.parent
        rest = bone.matrix_local
        base = matrices[parent.name] @ parent.matrix_local.inverted() @ rest if parent else rest.copy()
        desired = base.copy()
        if bone.name in aim:
            child, direction = aim[bone.name]
            child_bone = rig.data.bones["mixamorig:" + child]
            rest_direction = (child_bone.head_local - bone.head_local).normalized()
            inherited = base.to_quaternion() @ rest.to_quaternion().inverted()
            correction = (inherited @ rest_direction).rotation_difference(direction.normalized())
            rotation = correction @ base.to_quaternion()
            desired = Matrix.LocRotScale(base.translation, rotation, Vector((1, 1, 1)))
        matrices[bone.name] = desired
        kwargs = dict(parent_matrix=matrices[parent.name], parent_matrix_local=parent.matrix_local) if parent else {}
        basis = bone.convert_local_to_pose(desired, rest, invert=True, **kwargs)
        pose = rig.pose.bones[bone.name]
        pose.rotation_mode = "QUATERNION"
        pose.matrix_basis = basis
        pose.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
        pose.keyframe_insert(data_path="location", frame=frame, group=bone.name)
scene.frame_set(1)
export_glb(ROOT / "assets/characters/maya/runtime/animations/sitting.glb", objects, animation=True)
