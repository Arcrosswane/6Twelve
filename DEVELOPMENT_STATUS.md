# 6TWELVE — Development Audit, Contradictions & Technical Plan

## Current story order - December 2026

1. Forest Road
2. Arriving Home
3. The Door Slam
4. Something Isn't Right
5. Leaving
6. The House Is Not Safe

The Door Slam takes place in the same house between arrival and the second
alert. Sam watches television, hears an unexplained upstairs door sound,
checks the hallway, bedroom and bathroom, and returns to the couch. The
television continues during the investigation. No person appears and no
door moves. The following workstation sequence and alert chronology remain
in place. Older notes below describe earlier development states.


> **Verification note:** Static checks and an offscreen Panda3D runtime regression test were run for the current Door Slam scene integration. The test boots the game, simulates the playable sequence and Bullet stair traversal, and checks the transition into the existing workstation alert scene. It does not replace a full playthrough on the target computer.

---

## Door Slam scene integration

- The main story now presents six scenes. The Door Slam is public Scene 3,
  while existing internal story state IDs are preserved so alert, departure
  and finale logic retain their previous transitions.
- Added the persistent living-room TV broadcast and its existing ambient TV
  audio, plus a spatial upstairs door-slam cue.
- Added couch, room-inspection, return-to-couch and workstation transitions.
- Added an animated rear trunk with visible grocery bags in Scene 2. E opens
  the trunk and the next E collects the bags for the existing fridge interaction.
- Enabled directional environment shadows and 512px shadows for the car headlights
  and first-person flashlight, which also reach the trunk and grocery models.
- Fixed stair collision with unobstructed visual treads and smooth hidden ramp
  collision on both stair flights. Runtime traversal and return were verified.
- Added tools/qa_door_slam.py and tools/qa_scene2_trunk.py as repeatable offscreen regression checks.
- Audio device playback and a full manual desktop playthrough were not tested.

## 1. Workspace Audit (What Exists Today)

| Module | Current State | Reusable for Master Spec? |
|---|---|---|
| `game.py`, `core/game_manager.py` | Clean ShowBase bootstrap, `simplepbr` + fallback `setShaderAuto()`, Bullet world, input/audio/save/scene managers | **YES** — keep & extend with `SceneDirector` and `HousePowerSystem` |
| `core/input_manager.py` | Keyboard state + `M_confined` mouse lock | **YES** |
| `core/save_manager.py` | JSON-only save/load | **YES** |
| `core/audio_manager.py` | Safe no-op SFX wrapper when audio files are missing | **Extend** with spatial 3D audio (`Audio3DManager`) in Phase 5 |
| `player/controller.py` | Bullet capsule (`r=0.30, h=1.75`), smooth ramp stairs (`maxSlope=50°`), zero-gravity idle hold on stairs | **YES** — working well |
| `player/camera.py` | Eye-height FPS camera (`1.62 m`) | **YES** |
| `player/flashlight.py` | Camera-following spotlight (`F` toggle, `[`/`]` intensity) | **YES** |
| `player/interaction.py` | Bullet raycast (`2.6 m`, `E` interact) | **YES** — reuse for switchboards, deadbolt, workstation, cupboards, car |
| `systems/door_system.py` | Hinged kinematic Bullet door w/ lock state | **Extend** with `lock_visible()`, ajar angle, and cupboard variant |
| `systems/lighting/lighting_system.py` | Unified `night` / `evening` / `day` presets (same world) | **Extend** with `dusk` preset & `HousePowerSystem` blackout hook |
| `systems/weather/weather_system.py` | Lightweight camera-anchored rain streaks + fog boost | **YES** |
| `systems/material_helper.py` | Applies Poly Haven CC0 PBR diffuse + normal maps | **YES** |
| `tools/asset_pipeline.py` | Prefers `.bam`, falls back to `.glb`/`.gltf` | **YES** |
| `tools/fetch_polyhaven_assets.py` & `fetch_polyhaven_textures.py` | Zero-dependency CC0 fetchers (15/16 models already downloaded by user) | **YES** |
| `environments/forest/forest_road.py` | Straight `80 m` forest road with placeholder pine boxes | **Rebuild** as curved `~260 m` forest road + junction + residential road w/ 3 distinct houses |
| `environments/car/sedan.py` | Placeholder multi-part sedan w/ interior, dome light (`L`), headlights (`H`), basic drive/steer | **Extend** with enter/exit (`E`), passenger seat for Maya, collision, real `.glb` sedan |
| `episodes/episode_01/house_builder.py` | Old 3-story prototype (`12×10 m`, ground-grade porch, no garage, different room placement) | **Rebuild** in Phase 2 Greybox to match `HOUSE_BLUEPRINT.md` **exactly** |
| `environments/house/house_exterior.py` & `house_interior.py` | Living room showcase + trim + auto-loaded Poly Haven GLTFs | **Re-anchor** to new `HOUSE_BLUEPRINT.md` coordinates |

---

## 2. Contradictions Resolved (Old GDD / Prototype vs. New Master Spec)

> [!WARNING]
> **These conflicts exist between the old prototype code and the new authoritative Master Spec.** They must be resolved in the Phase 2 Greybox rebuild:

| # | Area | Old Prototype / Old GDD | New Master Spec (Authoritative) |
|---|---|---|---|
| 1 | **World Road Layout** | Single straight road ending at 1 house | **Two distinct roads**: long curved **Forest Road** (no streetlights) joining a **Residential Road** with **3 distinct houses on the LEFT** (ours in middle) and dense forest on the RIGHT |
| 2 | **Attached Garage & 3 Steps** | No garage; flat ground porch | **Attached garage** sized for Sam's car + **raised main entrance platform with EXACTLY 3 visible steps** (`0.18 m` each) |
| 3 | **Ground Floor Sides** | Living room West, Kitchen North-West, Stairs East | **Kitchen on LEFT**, **Staircase on RIGHT**, Foyer/Living centered & forward |
| 4 | **Second Floor Layout** | Bedroom West, Bathroom North-Center, no left hallway window | Hallway on **RIGHT** with **LEFT wall window** overlooking neighbor trees, **Bathroom directly ahead**, **Main Bedroom on RIGHT** |
| 5 | **Workstation Location & Monitors** | Ground-floor alcove desk | Inside **2nd-floor Main Bedroom** with **EXACTLY ONE large monitor** and **CPU tower ON TOP OF THE DESK** + headset holder & headphones |
| 6 | **Third Floor / Attic Cupboards** | Large west closet room | Smaller floor, tiny hallway, **1 attic room** on RIGHT, and **TWO ADJACENT cupboards around the corner** (Cupboard A on shared stair/hall wall, Cupboard B on right wall for hiding) |
| 7 | **Switchboards & Blackout** | No light switches; static dim lights | **8 interactive switchboards** (one per major room) wired to a central `HousePowerSystem` (`normal` vs `blackout`) |
| 8 | **Scene 2 Time of Day** | Midnight darkness on arrival | **Dusk** (normal slightly dim evening, house clearly visible) in Scene 2; **Night blackout** in Scene 5 |
| 9 | **Streetlights** | `street_lamp_01` at driveway apron | **NO streetlights** in the forest road or final nighttime scene |
| 10 | **Maya & Story Flow** | Text-only Maya initially; car optional | Maya waits in **passenger seat** in Scene 5 departure & Scene 6 return; **6 main scenes** |

---

## 3. Missing Technical Decisions / Assets

### Systems Still Needed (Phase 4–6)
1. **Phone UI Overlay (`systems/phone_system.py`):** Realistic lock-screen/notification popup (SafeHome Security alerts #1, #2, #3), always accessible.
2. **House Power & Switchboard System (`systems/electrical/house_power.py`):** 8 interactive switchboards with click feedback & blackout mode.
3. **Workstation Interaction:** Sit animation/camera anchor + headphone put-on transition.
4. **Cupboard Hiding System:** Enter Cupboard B, restrict yaw/pitch, peek through narrow door gap.
5. **Intruder & Maya Character Models + Animations:** Generate realistic CC0 humans via **MakeHuman / MPFB2** + **Mixamo** animations (walk, idle, search, sit in car).
6. **Real 3D Sedan `.glb` (with interior):** Still needs a verified Sketchfab model page check or custom Blender model.
7. **Real Pine/Forest Tree `.glb`s (3–4 distinct archetypes):** Still needed so the forest stops using box-tier trees.
8. **3D Audio Assets:** Footsteps, rain, wind, car engine, deadbolt click, light switch click, attic creak, cupboard hinge, phone chime.

---

## 4. Applied Architectural Decisions (Phase 2 Greybox)
1. **Garage-to-house elevation:** **EXACTLY 3 internal steps** (`0.18 m` rise each, `Z = 0.00 → +0.54 m`) inside the garage leading up to `Garage Entry Door` (`D-G1`).
2. **Garage width:** Kept at **`3.40 m`** (`hx: 10.6..14.0`) for greybox car parking & exit clearance testing.
3. **Staircase landing:** Kept specified shaft (`hx: 10.6..14.0, hy: 5.4..10.0`, 15 risers @ `0.20 m` rise × `0.25 m` tread, `0.85 m` landing) with smooth inclined Bullet ramps (no spacebar needed).
4. **First-floor hallway window:** Added South/side window `W-H2-S` at `(14.0, 2.70)` overlooking the trees between neighboring houses (plus front window `W-H2`).

## 5. Phase 2.1 Critical Architectural & Geometry Corrections

| Item | Before (Phase 2) | After (Phase 2.1) | Root Cause Fixed |
|---|---|---|---|
| **Garage Dimensions** | `3.40 m × 5.40 m` (`0.58 m` clear side) | **`4.60 m × 6.40 m`** (`~1.18 m` clear BOTH sides of `1.84 m` sedan, `~0.85 m` front/back) | Expanded right wing `hx: 10.60..15.20, hy: 0.00..6.40` |
| **Driveway & Walkway** | `9.2 m` wide spanning `X: -8.60..+0.60` (overlapped road!) | **`4.80 m` wide spanning `X: -8.00..-3.20`** (stops strictly at road asphalt edge!) | Road spans `X: -3.20..+3.20` |
| **Garage Door** | Hinged side-swinging door | **Overhead sectional shutter** (`OverheadGarageDoor`, 4 panels traveling up & horizontally onto ceiling tracks, `E` toggle) | Replaced `HingedDoor` with `OverheadGarageDoor` |
| **Staircases & Mid-Landings** | Blocked entry at `hy=5.4`, fake ramp, no mid-landing (skipped 1F!) | Open entry from Living Room, **discrete walkable steps** (`0.1875 m` rise ≤ `0.38 m` `step_height` → zero jumping!), **REAL solid horizontal mid-landings** (`4.40 m × 2.40 m`) at `Z = +2.04 m` and `Z = +5.04 m` | Two full switchback flights (`1A→ML1→1B→1F Hall`, `2A→ML2→2B→2F Hall`) |
| **Floor Elevations (3 Accessible Levels)** | 1F effectively skipped | **Ground (`+0.54 m`) → First Floor (`+3.54 m`, Hall + Bath + Bed + Workstation) → Second Floor/Attic (`+6.54 m`, Hall + Attic + Cupboards A & B)** | Restored clear landing arrival on First Floor Hall |
| **Lights-Off / Blackout Darkness** | High ambient glow kept off rooms visible | Near-zero night ambient `(0.006, 0.007, 0.012)` + **cool moonlight `Spotlight` beams** through `W-LR1`, `W-LR2`, `W-K1`, `W-H2`, `W-H2-S`, `W-BR1` | Dark rooms show ONLY window beams + flashlight |

## 6. Phase 3.1 — GLTF Loading Pipeline Diagnosis & Repair
- **Observed failure (`assets/audit_report.txt`):** `23/23` models failed with Panda3D's generic `Could not load model file(s): ['assets/models/...']`.
- **Sample JSON verification:** Checked `sofa_02_1k.gltf`, `wooden_bowl_01_1k.gltf`, and `street_lamp_01_1k.gltf` — all contain valid Khronos glTF 2.0 JSON referencing `.bin` and `textures/*.jpg`.
- **Root causes fixed:**
  1. [tools/asset_pipeline.py](tools/asset_pipeline.py): Converted paths with `Filename.fromOsSpecific(os.path.abspath(path))` and added direct `gltf.load_model(fn)` fallback if Panda3D's loader plugin entry point isn't registered.
  2. [tools/audit_assets.py](tools/audit_assets.py): Now prints CWD, Python, Panda3D version, `panda3d-gltf` import status, `LoaderFileTypeRegistry` mapping, checks JSON/`.bin`/textures separately for every model, and uses the exact game `load_model_or_none()` pipeline.
- **Honesty Note:** Statically reviewed only (`powershell` is unavailable in this sandbox). Re-run `python tools/audit_assets.py` locally to confirm the exact `OK / FAILED` counts and any remaining plugin/file issues.

1. **[DONE — Phase 1.5] Blueprint Integration & Validation:** [HOUSE_BLUEPRINT.md](HOUSE_BLUEPRINT.md), [WORLD_LAYOUT.md](WORLD_LAYOUT.md), [SCENE_FLOW.md](SCENE_FLOW.md), and `DEVELOPMENT_STATUS.md` finalized.
2. **[IMPLEMENTED — Awaiting Local Runtime Test] Phase 2 — Complete Walkable Greybox:**
   - [systems/electrical/house_power.py](systems/electrical/house_power.py): Central `HousePowerSystem` + **8 interactive switchboards** (`SB-F`, `SB-LR`, `SB-K`, `SB-H2`, `SB-BA`, `SB-BR`, `SB-H3`, `SB-AT`) with `B` blackout toggle.
   - [environments/world/world_roads.py](environments/world/world_roads.py): Persistent curved ~260 m Forest Road (no streetlights) + Junction + Residential Road + 2 distinct neighboring houses (left) + dense right-side forest + driveway & walkway.
   - [episodes/episode_01/house_builder.py](episodes/episode_01/house_builder.py): Exact blueprint 3-story house (`3 exterior steps`, `3 internal garage steps`, Kitchen LEFT, Living Room center, Garage right-front, aligned switchback `Stairs` right-rear, 1F `Bathroom` left + `Hall` front w/ side window + `Bedroom` w/ **1-large-monitor workstation & CPU tower ON TOP OF DESK**, 2F/Attic `Hall` + 1 `Attic` storage room + adjacent **Cupboard A (`Sleeping bag`)** & **Cupboard B (`Hiding`)**).
   - **Honesty Note:** Statically reviewed only (`powershell` is unavailable in this sandbox). Needs local Windows 11 runtime testing before marking Phase 2 complete.
3. **[NEXT] Phase 3 — Real Asset & PBR Integration.**
4. **Phase 4 — Dusk / Night / Blackout Lighting Verification.**
5. **Phase 5 — Phone, Workstation, Car Enter/Exit, Deadbolt Lock Animation, Cupboard Hiding & Intruder Systems.**
6. **Phase 6 — Full 5-Scene Narrative Director.**
7. **Phase 7 — Audio, Optimization & Final End-to-End Windows 11 Testing.**

## Live check and fixes — 2026-12-27

- Launched the actual `Projects/Game` build with its `.venv` (Panda3D 1.10.16). `compileall` completed, and `tools/audit_assets.py` loaded **25/25** discovered models.
- Viewed the live opening and a first-floor checkpoint. The checkpoint was mostly a close, flat grey wall, the forest road uses conspicuously block-shaped trees, and the rooms still read as a greybox. These are visible quality gaps; the asset audit does not imply finished visuals.
- The manual F4 exit and F7 checkpoint put the player in a near-black night view with no flashlight. F5 was documented but not bound. Bound F5 to the existing lighting cycle so checkpoints can be inspected in evening/day presets.
- Removed the 1024px flashlight shadow map after observing low frame rate in the live view. A later checkpoint screenshot reported about 25 FPS; this is a spot reading, not a performance pass.
- Corrected the Scene 2/5 walkway spawn heading so Sam faces the front door.
- Added a Scene 4 E interaction and prompt near the parked sedan, allowing the existing car controls to start the departure and return drive.
- Moved the debug HUD away from the scene title to avoid overlap.

The live check did not cover an end-to-end playthrough. The five-scene flow still lacks Maya and intruder character behavior, workstation sit/headphone interaction, authored escape/chase behavior, emergency call ending, and finished audio/visual assets. The project remains an in-progress greybox, not a completed game.
