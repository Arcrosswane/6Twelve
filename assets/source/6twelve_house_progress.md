# 6TWELVE House Production Progress

## Phase A — Architectural shell and game hookup

**Status:** Created and saved in Blender 5.3.1 on 2026-12-27.

**Project:** `6twelve_house.blend`

**Game asset:** `6twelve_house.glb`

The starting Blender scene was empty: no objects, materials, or active camera were present. The existing `home.glb` was left untouched.

### Completed

- Metric scene units, metres, Z up; house-local X is width and Y is front-to-back.
- Main footprint is 14 × 10 m. Ground, first-floor and attic slab tops are at 0.54 m, 3.54 m and 6.54 m. Garage slab top is 0 m.
- Ground floor shell, kitchen partition, foyer/living area, attached garage, raised porch and exactly three 0.18 m exterior steps.
- First-floor shell with bathroom, hallway and bedroom partitions.
- Attic shell with hall and storage-room partition.
- Wall segments leave the planned front door, room doors and window openings clear.
- Separate door leaves and frames; window frames and glass panes; five sectional garage shutter panels.
- Two switchback stair flights with 15 treads per 3 m rise, an intermediate landing, railings and an attic landing. Slabs are split to leave the stairwell open.
- Roof planes, ridge, gutters, downpipes, porch columns, foundation trim and two inspection area lights.
- Meaningful collections for exterior, floors, attic, doors, windows, staircases, garage and lighting.
- Blender reported 245 scene objects after generation.
- Exported the shell to `assets/source/6twelve_house.glb` with mesh materials and no camera or lights.
- Updated Episode 1 to load the GLB at the existing house anchor and build static Bullet collision from its geometry. The old procedural builder remains as a load-failure fallback.
- Updated F7 checkpoints to positions inside the Blender shell.

### Not completed in Phase A

- Furniture, appliances, attic clutter and decorative props (Phases B and C).
- Finished PBR texture sets, UV validation and final lighting pass (Phase D).
- Runtime Panda3D GLB-load validation, collision/walkthrough validation and export compatibility review (Phase E).
- Door leaves and garage shutter panels are static in this phase; the previous procedural door and switchboard interactions are not connected to these GLB objects yet.
- The current shell uses procedural architectural meshes and simple node materials; it is not yet a finished realistic furnished environment.

The GLB export completed in Blender. Panda3D runtime loading and collision have not been verified yet.
