# Performance Optimization Report

## Status

Atmospheric fog and vegetation LOD/culling changes are implemented. Baked lighting is **not implemented**: the active house is constructed procedurally at runtime and the tested GLB assets do not contain a lightmap UV channel. No FPS improvement is claimed because a matching post-change capture has not been collected.

## Baseline and measurement limits

| Area | Baseline FPS | Frame time | GPU time |
|---|---:|---:|---:|
| Forest road | Not measured | Not measured | Not measured |
| Residential road | Not measured | Not measured | Not measured |
| Driving | Not measured | Not measured | Not measured |
| House interior | Not measured | Not measured | Not measured |

The current debug HUD displays Panda3D's average frame rate, but it does not provide controlled per-scene medians or percentile frame times. Panda3D/GPU timer-query availability was not verified. A valid comparison needs identical camera positions, graphics preset, resolution, weather state, and a fixed capture duration.

## Existing architecture findings

### Rendering and visibility

- The game has one `ShowBase` frame task in `core/game_manager.py`. It updates gameplay, story, scene management, local house lighting, weather, audio, and HUD each frame.
- There are separate tasks for mirror updates and other systems. Reflection buffers are 512×512 and are activated only near each mirror. Good graphics now uses a non-reflective mirror face; Very Good retains live reflections.
- No draw-call counter or scene-wide visibility audit was found in the inspected path. Static geometry batching and off-camera culling opportunities need profiling before alteration.

### Vegetation

- `environments/world/world_roads.py` builds per-object LOD nodes for trees and bushes. Near objects use supplied detailed models; farther ranges use simpler geometry, with very distant ranges using minimal block/cube forms.
- Very Good adds extra bushes. LOD ranges and vegetation counts are quality-controlled. Whether the current tree count or transparent foliage is an actual bottleneck is unmeasured.

### Lighting and shadows

- The lighting system uses one global directional shadow caster. Good currently uses a 512² map; Very Good uses 2048².
- The car has two spotlight headlamps, with shadow casting enabled on higher quality levels. The player flashlight also supports shadow settings.
- House and world systems create local point/spot lights. Their combined GPU cost and shadow update cost were not measured. No evidence yet supports removing or reducing nearby lights.

### Textures and materials

- Texture loading is centralized in `tools/material_helper.py` and Panda3D's loader. A full inventory of dimensions, mipmaps, duplicate paths, and resident GPU memory has not been collected.
- Texture compression support and GPU memory use are unverified on the target Radeon device.

### Python/update and physics

- The primary task performs several system updates each frame. House local-light updates and story updates are candidates for profiling, but their measured CPU cost is unknown.
- Bullet physics runs with up to four substeps at 1/60 s in foot/seated modes. The car is kinematic and does not run Bullet physics in car mode.
- No evidence of frequent gameplay object creation in the inspected main loop; timers and story transitions should still be profiled for allocation spikes.

### Effects

- Exponential fog is used by the lighting system.
- Weather and horror effects include transparency. No expensive general post-processing chain was identified in the inspected code.

## Changes implemented: fog and vegetation culling

- Added centralized scene fog and vegetation LOD/culling settings in `config/settings.py`.
- `LightingSystem.set_environment_fog()` applies Panda3D linear distance fog using the existing time-of-day fog colors. It is camera-relative, so it follows the active first-person or car camera without a separate per-frame task.
- Forest gets denser/earlier fog; residential road gets a later start; interior story states clear the world fog. The Good ranges end at 118 m, and Very Good at 285 m, aligned with the respective vegetation cutoff and the Good/Very Good camera far ranges.
- `GameManager._update_task()` changes fog only when scene, mode, quality, preset, or the relevant existing inside-house story state changes. Scene 2 and Scene 5 use their existing state flags to switch indoor fog off without altering story progression.
- Existing tree and bush LOD nodes now use Good transitions at 55 m and 90 m and cull at 118 m. Very Good transitions at 130 m and 230 m and culls at 285 m. Their nearby GLB representation is retained; only distant vegetation reaches low-poly geometry and then disappears. Panda3D's normal frustum culling still applies.
- Roads, houses, collision bodies, interaction targets, characters, gameplay objects and dynamic lights are not placed under these vegetation LOD nodes and are not culled by this change.
- Fog and vegetation culling each have centralized enable switches.

## Baked lighting investigation and blocker

`tools/audit_lightmap_readiness.js` audits glTF/GLB primitive UV channels without modifying assets. The run against the gameplay house source GLB (243 primitives), the current car (14), tree (2), bush (1), and `assets/source/home.glb` (1) found **zero TEXCOORD_1 primitives in all five assets**. The current gameplay house is `BlueprintHouseBuilder` procedural geometry built at runtime; `assets/source/6twelve_house.glb` is not the active house implementation. The installed Blender 5.3 app is present, but there is no existing export path for the live procedural Panda3D house into a bakeable Blender scene and no runtime lightmap/shader integration.

I did not reuse TEXCOORD_0 or bake switch-controlled room lights into permanent illumination. Doing either would corrupt existing textures or keep rooms lit after switches/blackout. A proper bake still needs a deliberate export of the actual built house, generated non-overlapping UV2s, an offline bake for only permanent illumination, and a runtime lightmap shader/material path. Player flashlight, headlights, moving characters, switchboards, blackout and story lights must remain dynamic. This work does not claim a baked-lighting pipeline.

## Validation performed for the fog/culling change

- `python -m py_compile core/game_manager.py systems/lighting/lighting_system.py environments/world/world_roads.py config/settings.py` — passed.
- AST parsing of all four modified Python files — passed.
- Panda3D Fog API check — passed; `Fog.setLinearRange(22, 118)` reports linear mode with onset 22 and opaque point 118.
- `node --check tools/audit_lightmap_readiness.js` — passed.
- `node tools/audit_lightmap_readiness.js ...` — completed for five assets; all reported zero UV1 primitives.
- `python game.py` — Panda3D opened `wglGraphicsPipe`, built the episode and emitted the existing car diagnostics; the process exited with code 0 and no Python exception in captured output. Keyboard input and visual fog/culling were not verified through an interactive session.
- No automated test files were found in the project.

The user-provided pre-change Good driving baseline remains 22.9–24.7 FPS. There is no post-change measurement yet, so improvement is **unavailable**, not assumed. No GPU timing, draw-call or GPU utilization measurements were collected.

## Next measurement pass

Record the profiler for forest road, residential road, car driving, and house interior under Good and Very Good after visually checking fog and transitions. Keep camera position, resolution, weather, and capture duration fixed, and compare profiler enabled/disabled separately. The lightmap pipeline remains a separate task blocked on exporting the runtime-built house and adding UV2 plus a compatible runtime shader.

## Remaining limitations

No post-change baseline comparison was made, so this report does not claim a performance improvement. Draw calls, GPU time, GPU utilization/memory and texture memory remain unmeasured. Interactive visual verification remains incomplete.
