"""Retarget crouch walk by anatomical bone directions onto Sam's rig."""
from tools.convert_character_assets import (
    bpy, Matrix, Vector, ROOT, reset_scene, import_fbx, normalize_material_alpha, export_glb,
)


def depth(bone):
    return 0 if bone.parent is None else depth(bone.parent) + 1


def basis(rig):
    bones = rig.data.bones
    up = (bones["mixamorig:Head"].head_local - bones["mixamorig:Hips"].head_local).normalized()
    forward = sum((bones["mixamorig:" + side + "ToeBase"].head_local -
                   bones["mixamorig:" + side + "Foot"].head_local for side in ("Left", "Right")), Vector())
    forward = (forward - up * forward.dot(up)).normalized()
    return Matrix((forward, up.cross(forward).normalized(), up)).transposed()


reset_scene()
objects, target = import_fbx(ROOT / "assets/characters/sam/sam.fbx")
target.scale = (0.18, 0.18, 0.18)
normalize_material_alpha(objects)
target.animation_data_clear()
for pose in target.pose.bones:
    pose.matrix_basis = Matrix.Identity(4)
source_objects, source = import_fbx(ROOT / "assets/characters/sam/animations/Crouched Walking.fbx")
first, last = (round(v) for v in source.animation_data.action.frame_range)
source_basis, target_basis = basis(source), basis(target)
mapping = target_basis @ source_basis.transposed()
up_src, up_dst = source_basis.col[2].copy(), target_basis.col[2].copy()
src_hips = source.data.bones["mixamorig:Hips"].head_local
dst_hips = target.data.bones["mixamorig:Hips"].head_local
ratio = (target.data.bones["mixamorig:Head"].head_local - dst_hips).length / (
    source.data.bones["mixamorig:Head"].head_local - src_hips).length
target.animation_data_create()
target.animation_data.action = bpy.data.actions.new("Sam_crouched_walking")
scene = bpy.context.scene
scene.frame_start, scene.frame_end = first, last
pairs = {"Hips": "Spine", "Spine": "Spine1", "Spine1": "Spine2",
         "Spine2": "Neck", "Neck": "Head", "Head": "HeadTop_End"}
for side in ("Left", "Right"):
    for bone, child in (("UpLeg", "Leg"), ("Leg", "Foot"), ("Foot", "ToeBase"),
                        ("Arm", "ForeArm"), ("ForeArm", "Hand")):
        pairs[side + bone] = side + child
bones = target.data.bones
previous = {}
for frame in range(first, last + 1):
    scene.frame_set(frame)
    matrices = {}
    for bone in sorted(bones, key=depth):
        parent, rest = bone.parent, bone.matrix_local
        base = matrices[parent.name] @ parent.matrix_local.inverted() @ rest if parent else rest.copy()
        desired = base.copy()
        short = bone.name.removeprefix("mixamorig:")
        child = "mixamorig:" + pairs[short] if short in pairs else None
        if child and child in source.data.bones and child in bones and bone.name in source.data.bones:
            src_dir = source.pose.bones[child].head - source.pose.bones[bone.name].head
            rest_dir = bones[child].head_local - bone.head_local
            inherited = base.to_quaternion() @ rest.to_quaternion().inverted()
            correction = (inherited @ rest_dir.normalized()).rotation_difference((mapping @ src_dir).normalized())
            loc = base.translation.copy()
            if short == "Hips":
                delta = source.pose.bones[bone.name].head - src_hips
                loc += up_dst * delta.dot(up_src) * ratio
            desired = Matrix.LocRotScale(loc, correction @ base.to_quaternion(), Vector((1, 1, 1)))
        matrices[bone.name] = desired
        kwargs = dict(parent_matrix=matrices[parent.name], parent_matrix_local=parent.matrix_local) if parent else {}
        loc, rot, _ = bone.convert_local_to_pose(desired, rest, invert=True, **kwargs).decompose()
        if bone.name in previous:
            rot.make_compatible(previous[bone.name])
        previous[bone.name] = rot.copy()
        pose = target.pose.bones[bone.name]
        pose.rotation_mode = "QUATERNION"
        pose.rotation_quaternion = rot
        pose.location = loc if short == "Hips" else (0, 0, 0)
        pose.scale = (1, 1, 1)
        pose.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
        if short == "Hips":
            pose.keyframe_insert(data_path="location", frame=frame, group=bone.name)
scene.frame_set(first)
for obj in source_objects:
    if obj.name in bpy.context.scene.objects:
        bpy.data.objects.remove(obj, do_unlink=True)
bpy.context.view_layer.update()
export_glb(ROOT / "assets/characters/sam/runtime/animations/crouched_walking.glb", objects, animation=True)
