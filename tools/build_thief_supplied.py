"""Retarget the supplied thief walk and stop clips by anatomical directions."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.convert_character_assets import bpy, Matrix, Vector, ROOT, reset_scene, import_fbx, normalize_material_alpha, export_glb

def depth(b):
    return 0 if b.parent is None else depth(b.parent) + 1

def anatomical_basis(rig):
    b = rig.data.bones
    up = (b["mixamorig:Head"].head_local - b["mixamorig:Hips"].head_local).normalized()
    forward = sum((b["mixamorig:" + side + "ToeBase"].head_local -
                   b["mixamorig:" + side + "Foot"].head_local for side in ("Left","Right")), Vector())
    forward = (forward - up * forward.dot(up)).normalized()
    lateral = up.cross(forward).normalized()
    return Matrix((forward, lateral, up)).transposed()

def build(clip, filename):
    reset_scene()
    objects, rig = import_fbx(ROOT / "assets/characters/thief/thief.fbx")
    rig.scale = (0.18, 0.18, 0.18)
    normalize_material_alpha(objects)
    rig.animation_data_clear()
    for p in rig.pose.bones:
        p.matrix_basis = Matrix.Identity(4)
    source_objects, source = import_fbx(ROOT / "assets/characters/thief/animations" / filename)
    action = source.animation_data.action
    first, last = (round(v) for v in action.frame_range)
    mapping = anatomical_basis(rig) @ anatomical_basis(source).transposed()
    rig.animation_data_create()
    rig.animation_data.action = bpy.data.actions.new("Thief_" + clip)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = first, last
    bones = rig.data.bones
    ordered = sorted(bones, key=depth)
    previous = {}
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        matrices = {}
        for bone in ordered:
            parent = bone.parent
            rest = bone.matrix_local
            base = matrices[parent.name] @ parent.matrix_local.inverted() @ rest if parent else rest.copy()
            desired = base.copy()
            short = bone.name.removeprefix("mixamorig:")
            for side in ("Left", "Right"):
                pairs = {"UpLeg":"Leg", "Leg":"Foot", "Foot":"ToeBase",
                         "Arm":"ForeArm", "ForeArm":"Hand"}
                child = next((side + end for start,end in pairs.items() if short == side + start), None)
                if child is None:
                    continue
                child = "mixamorig:" + child
                if child not in source.data.bones or bone.name not in source.data.bones:
                    continue
                src_dir = source.pose.bones[child].head - source.pose.bones[bone.name].head
                rest_dir = bones[child].head_local - bone.head_local
                inherited = base.to_quaternion() @ rest.to_quaternion().inverted()
                correction = (inherited @ rest_dir.normalized()).rotation_difference((mapping @ src_dir).normalized())
                desired = Matrix.LocRotScale(base.translation, correction @ base.to_quaternion(), Vector((1,1,1)))
                break
            matrices[bone.name] = desired
            kwargs = dict(parent_matrix=matrices[parent.name], parent_matrix_local=parent.matrix_local) if parent else {}
            loc,rot,scale = bone.convert_local_to_pose(desired, rest, invert=True, **kwargs).decompose()
            if bone.name in previous:
                rot.make_compatible(previous[bone.name])
            previous[bone.name] = rot.copy()
            p = rig.pose.bones[bone.name]
            p.rotation_mode = "QUATERNION"
            p.rotation_quaternion = rot
            p.location = loc
            p.scale = (1,1,1)
            p.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
            p.keyframe_insert(data_path="location", frame=frame, group=bone.name)
    scene.frame_set(first)
    for obj in source_objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    export_glb(ROOT / f"assets/characters/thief/runtime/animations/{clip}.glb", objects, animation=True)

if __name__ == "__main__":
    build("walking", "Walking (1).fbx")
    build("stopping", "Stop Walking.fbx")
