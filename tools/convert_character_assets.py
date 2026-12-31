"""Convert supplied FBX characters and retargeted clips to Panda3D-ready GLB.

Run with the project's Blender Python package:
    .venv/Scripts/python tools/convert_character_assets.py

Source FBX files are only read. Runtime files are written to each character's
``runtime`` subfolder so a conversion can be repeated without touching sources.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
CHARACTERS = {
    "maya": {"model": "maya.fbx", "clips": {"sitting": "Sitting.fbx"}},
    "sam": {"model": "sam.fbx", "clips": {"sitting": "Sitting.fbx", "walking": "Walking.fbx", "running": "Running.fbx"}},
    "thief": {"model": "thief.fbx", "clips": {"walking": "Walking.fbx", "running": "Running.fbx"}},
}
MIXAMO_RE = re.compile(r'pose\.bones\["([^"]+)"\]')


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.actions, bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
        # Images/actions can be shared while a file is being built; clear only
        # after all dependent objects are gone.
        for item in list(datablocks):
            if item.users == 0:
                datablocks.remove(item)


def import_fbx(path: Path):
    if not path.is_file():
        raise FileNotFoundError(path)
    before = {obj.as_pointer() for obj in bpy.context.scene.objects}
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=True, automatic_bone_orientation=False)
    objects = [obj for obj in bpy.context.scene.objects if obj.as_pointer() not in before and obj.type in {"ARMATURE", "MESH"}]
    rigs = [obj for obj in objects if obj.type == "ARMATURE"]
    if not rigs:
        raise RuntimeError(f"No armature imported from {path}")
    return objects, rigs[0]


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        if obj.name in bpy.context.scene.objects and obj.as_pointer() in {item.as_pointer() for item in bpy.context.scene.objects}:
            obj.select_set(True)
    if objects:
        bpy.context.view_layer.objects.active = objects[0]


def export_glb(path: Path, objects, *, animation: bool):
    path.parent.mkdir(parents=True, exist_ok=True)
    select(objects)
    kwargs = dict(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_animations=animation, export_skins=True, export_morph=True,
        export_materials="EXPORT", export_image_format="AUTO",
        export_apply=False, export_force_sampling=True,
    )
    if animation:
        kwargs.update(export_animation_mode="ACTIVE_ACTIONS", export_nla_strips=False)
    bpy.ops.export_scene.gltf(**kwargs)


def normalize_material_alpha(objects):
    """FBX imports sometimes wire an opaque image alpha into Principled alpha.

    That round-trips as glTF BLEND and becomes unreliable in Panda's fixed
    function renderer. The supplied character textures have fully opaque alpha,
    so remove that redundant link and export them as opaque materials.
    """
    for obj in objects:
        if obj.type != "MESH":
            continue
        for slot in obj.material_slots:
            material = slot.material
            if not material or not material.use_nodes:
                continue
            for node in material.node_tree.nodes:
                if node.type != "BSDF_PRINCIPLED":
                    continue
                alpha = node.inputs.get("Alpha")
                if alpha is None:
                    continue
                for link in list(alpha.links):
                    material.node_tree.links.remove(link)
                alpha.default_value = 1.0


def rig_bones(rig):
    return {bone.name for bone in rig.data.bones}


def all_action_curves(action):
    """Return Blender 5.x layered-action curves, with a legacy fallback."""
    try:
        for layer in action.layers:
            for strip in layer.strips:
                bag = strip.channelbag(action.slots[0]) if action.slots else None
                if bag:
                    yield from bag.fcurves
    except (AttributeError, IndexError, TypeError):
        pass
    if hasattr(action, "fcurves"):
        yield from action.fcurves


def remove_unsupported_channels(action, target_rig, clip_name):
    supported = rig_bones(target_rig)
    removed = []
    for layer in action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(action.slots[0]) if action.slots else None
            if not bag:
                continue
            for fc in list(bag.fcurves):
                match = MIXAMO_RE.search(fc.data_path)
                if match and match.group(1) not in supported:
                    removed.append(match.group(1))
                    bag.fcurves.remove(fc)
                    continue
                if not (match and match.group(1).endswith("Hips") and fc.data_path.endswith(".location")):
                    continue
                # Match source hip translations to the enlarged target rig.
                # Locomotion stays in place because story routes own movement.
                start = fc.keyframe_points[0].co.y if fc.keyframe_points else 0.0
                for key in fc.keyframe_points:
                    value = start if clip_name in {"walking", "running"} and fc.array_index == 2 else key.co.y
                    key.co.y = value / 18.0
                    key.handle_left.y /= 18.0
                    key.handle_right.y /= 18.0
                fc.update()
                removed.append("Hips.location (scaled to target units)")
    return sorted(set(removed))


def retarget_action(source, target, clip_name):
    """Bake rest-space rotation changes onto the target's own bone axes.

    Mixamo exports can share names while using different bone rolls and rest
    poses. Copying local quaternion curves directly produces bent limbs.
    """
    action = source.animation_data.action
    first, last = (round(v) for v in action.frame_range)
    source_bones = source.data.bones
    target_bones = target.data.bones
    def depth(bone):
        return 0 if bone.parent is None else 1 + depth(bone.parent)
    ordered = sorted(target_bones, key=depth)
    previous = {}
    target.animation_data_create()
    target.animation_data.action = bpy.data.actions.new(f"{target.name}_{clip_name}")
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = first, last
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        matrices = {}
        for bone in ordered:
            parent = bone.parent
            rest = bone.matrix_local
            base = (matrices[parent.name] @ parent.matrix_local.inverted() @ rest) if parent else rest.copy()
            desired = base.copy()
            if bone.name in source_bones:
                src_rest = source_bones[bone.name].matrix_local
                src_pose = source.pose.bones[bone.name].matrix
                delta = src_pose.to_quaternion() @ src_rest.to_quaternion().inverted()
                rotation = delta @ rest.to_quaternion()
                location = base.translation.copy()
                if bone.name.endswith("Hips"):
                    motion = (src_pose.translation - src_rest.translation) / 18.0
                    # Armature space is Y-up for these FBXs. Keep locomotion
                    # in place while preserving the vertical hip movement.
                    if clip_name in {"walking", "running"}:
                        motion.x = 0
                        motion.z = 0
                    location += motion
                desired = Matrix.LocRotScale(location, rotation, Vector((1, 1, 1)))
            matrices[bone.name] = desired
            kwargs = dict(parent_matrix=matrices[parent.name], parent_matrix_local=parent.matrix_local) if parent else {}
            basis = bone.convert_local_to_pose(desired, rest, invert=True, **kwargs)
            pose = target.pose.bones[bone.name]
            loc, rot, scale = basis.decompose()
            if bone.name in previous:
                rot.make_compatible(previous[bone.name])
            previous[bone.name] = rot.copy()
            pose.rotation_mode = "QUATERNION"
            pose.rotation_quaternion = rot
            pose.location = loc if bone.name.endswith("Hips") else (0, 0, 0)
            pose.scale = (1, 1, 1)
            pose.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
            if bone.name.endswith("Hips"):
                pose.keyframe_insert(data_path="location", frame=frame, group=bone.name)
    scene.frame_set(first)
    return first, last


def build_character(char_id, config):
    char_dir = ROOT / "assets" / "characters" / char_id
    runtime = char_dir / "runtime"
    model_path = char_dir / config["model"]

    reset_scene()
    model_objects, target_rig = import_fbx(model_path)
    # Imported FBX objects use a 0.01 unit scale. A uniform 18x model scale
    # maps the source character to a roughly 1.8m game-world height.
    target_rig.scale = (0.18, 0.18, 0.18)
    normalize_material_alpha(model_objects)
    bpy.context.view_layer.update()
    export_glb(runtime / f"{char_id}.glb", model_objects, animation=False)
    target_bones = rig_bones(target_rig)

    manifest = {"character": char_id, "model": f"{char_id}.glb", "scale": 0.18, "animations": {}, "unsupported_channels_removed": {}}
    for clip_name, clip_filename in config["clips"].items():
        reset_scene()
        model_objects, target_rig = import_fbx(model_path)
        target_rig.scale = (0.18, 0.18, 0.18)
        normalize_material_alpha(model_objects)
        clip_objects, source_rig = import_fbx(char_dir / "animations" / clip_filename)
        action = source_rig.animation_data.action if source_rig.animation_data else None
        if action is None:
            raise RuntimeError(f"No action in {clip_filename}")
        retarget_action(source_rig, target_rig, clip_name)
        removed = sorted(rig_bones(source_rig) - rig_bones(target_rig))
        # Remove the clip FBX rig and its meshes. Keep only the original
        # character mesh/rig so exported animations are retargeted assets.
        for obj in clip_objects:
            if obj.name in bpy.context.scene.objects:
                bpy.data.objects.remove(obj, do_unlink=True)
        bpy.context.view_layer.update()
        rel = Path("animations") / f"{clip_name}.glb"
        export_glb(runtime / rel, model_objects, animation=True)
        manifest["animations"][clip_name] = str(rel).replace("\\", "/")
        manifest["unsupported_channels_removed"][clip_name] = removed

    (runtime / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{char_id}: wrote model + {len(config['clips'])} clips; target bones={len(target_bones)}")
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--character", choices=[*CHARACTERS, "all"], default="all")
    args = parser.parse_args()
    selected = CHARACTERS if args.character == "all" else {args.character: CHARACTERS[args.character]}
    for char_id, config in selected.items():
        build_character(char_id, config)
        if char_id == "maya":
            # The generic retargeted sit twists Maya's legs. Replace that
            # generated clip with her calibrated car-seat pose.
            import runpy
            runpy.run_path(str(ROOT / "tools/build_maya_seat.py"), run_name="__main__")
        if char_id == "thief":
            import runpy
            runpy.run_path(str(ROOT / "tools/build_thief_gait.py"), run_name="__main__")
            if all((ROOT / "assets/characters/thief/animations" / name).is_file()
                   for name in ("Walking (1).fbx", "Stop Walking.fbx")):
                runpy.run_path(str(ROOT / "tools/build_thief_supplied.py"), run_name="__main__")


if __name__ == "__main__":
    main()
