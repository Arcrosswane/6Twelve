"""Bake grounded walk and run cycles on the thief's own bind skeleton."""
import sys
import math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.convert_character_assets import bpy, Matrix, Vector, ROOT, reset_scene, import_fbx, normalize_material_alpha, export_glb
from mathutils import Quaternion

def depth(bone):
    return 0 if bone.parent is None else 1 + depth(bone.parent)

def build(clip):
    reset_scene()
    objects, rig = import_fbx(ROOT / "assets/characters/thief/thief.fbx")
    rig.scale = (0.18, 0.18, 0.18)
    normalize_material_alpha(objects)
    rig.animation_data_clear()
    for pose in rig.pose.bones:
        pose.matrix_basis = Matrix.Identity(4)
    rig.animation_data_create()
    rig.animation_data.action = bpy.data.actions.new("Thief_" + clip)
    scene = bpy.context.scene
    count = 30 if clip == "walking" else 18
    scene.frame_start, scene.frame_end = 1, count + 1
    previous = {}
    bones = rig.data.bones
    ordered = sorted(bones, key=depth)
    running = clip == "running"
    for frame in range(1, count + 2):
        phase = 2 * math.pi * (frame - 1) / count
        scene.frame_set(frame)
        matrices = {}
        for bone in ordered:
            parent = bone.parent
            rest = bone.matrix_local
            base = matrices[parent.name] @ parent.matrix_local.inverted() @ rest if parent else rest.copy()
            desired = base.copy()
            name = bone.name.removeprefix("mixamorig:")
            if name == "Spine":
                lean = math.radians((9 if running else 3) + 0.8 * math.cos(2 * phase))
                twist = math.radians(4 * math.sin(phase))
                rotation = (Quaternion(Vector((0, 0, 1)), lean)
                            @ Quaternion(Vector((0, 1, 0)), twist)
                            @ base.to_quaternion())
                desired = Matrix.LocRotScale(base.translation, rotation, Vector((1, 1, 1)))
            targets = {}
            for side, offset, lateral in (("Left", 0, 1), ("Right", math.pi, -1)):
                p = phase + offset
                thigh = math.radians((43 if running else 28) * math.sin(p))
                bend = math.radians((18 if running else 8) + (75 if running else 42) * max(0, math.cos(p)))
                arm = -thigh * (1.35 if running else 1.05)
                elbow = arm + math.radians(75 if running else 18)
                def down(angle, spread=0):
                    return Vector((-math.sin(angle), -math.cos(angle), spread)).normalized()
                targets[side + "UpLeg"] = (side + "Leg", down(thigh))
                targets[side + "Leg"] = (side + "Foot", down(thigh - bend))
                targets[side + "Foot"] = (side + "ToeBase", Vector((-1, -0.10, 0)).normalized())
                targets[side + "Arm"] = (side + "ForeArm", down(arm, lateral * 0.16))
                targets[side + "ForeArm"] = (side + "Hand", down(elbow, lateral * 0.08))
            if name in targets:
                child, direction = targets[name]
                child_bone = bones["mixamorig:" + child]
                rest_dir = (child_bone.head_local - bone.head_local).normalized()
                rotation = base.to_quaternion()
                inherited = rotation @ rest.to_quaternion().inverted()
                correction = (inherited @ rest_dir).rotation_difference(direction)
                desired = Matrix.LocRotScale(base.translation, correction @ rotation, Vector((1, 1, 1)))
            matrices[bone.name] = desired
            kwargs = dict(parent_matrix=matrices[parent.name], parent_matrix_local=parent.matrix_local) if parent else {}
            basis = bone.convert_local_to_pose(desired, rest, invert=True, **kwargs)
            pose = rig.pose.bones[bone.name]
            loc, rot, scale = basis.decompose()
            if bone.name in previous:
                rot.make_compatible(previous[bone.name])
            previous[bone.name] = rot.copy()
            pose.rotation_mode = "QUATERNION"
            pose.rotation_quaternion = rot
            pose.location = loc
            pose.scale = (1, 1, 1)
            pose.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
            pose.keyframe_insert(data_path="location", frame=frame, group=bone.name)
        # Plant the lowest shoe against the ground. The hip correction is
        # expressed in armature space and inherited by the entire skeleton.
        feet = ["mixamorig:" + side for side in ("Left", "Right")]
        floor = min(min(bones[s + "ToeBase"].head_local.y,
                        bones[s + "Foot"].head_local.y - 0.75) for s in feet)
        sole = min(min(matrices[s + "ToeBase"].translation.y,
                       matrices[s + "Foot"].translation.y - 0.75) for s in feet)
        hip = bones["mixamorig:Hips"]
        hip_matrix = matrices[hip.name].copy()
        hip_matrix.translation.y += floor - sole
        parent = hip.parent
        kwargs = dict(parent_matrix=matrices[parent.name], parent_matrix_local=parent.matrix_local) if parent else {}
        hip_pose = rig.pose.bones[hip.name]
        hip_pose.location = hip.convert_local_to_pose(hip_matrix, hip.matrix_local, invert=True, **kwargs).translation
        hip_pose.keyframe_insert(data_path="location", frame=frame, group=hip.name)
    scene.frame_set(1)
    export_glb(ROOT / f"assets/characters/thief/runtime/animations/{clip}.glb", objects, animation=True)

if __name__ == "__main__":
    for clip in ("walking", "running"):
        build(clip)
