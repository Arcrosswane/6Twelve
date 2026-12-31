# Car Model and Driver Camera Investigation

Status: source review plus user-provided GLB inspection notes. Gameplay and Panda3D scene-graph results are NOT VERIFIED. No model, camera, pivot, or vehicle behavior was changed during this pass.

## GLB inspection evidence

The supplied inspection notes identify `assets/models/vehicles/mercedes_300_cd_w123.glb` (337,564 bytes) and report these independently accessible groups: `W123i_Body_0`, `W123i_Liner_1`, `W123i_Wheel_FR_2`, `W123i_Wheel_FL_3`, `W123i_Wheel_RR_4`, `W123i_Wheel_RL_5`, `W123i_ArchWalls_6`, `W123i_Seat_7`, `W123i_Seat_2_8`, `W123i_Bench_9`, `W123i_Dash_10`, `W123i_Shell_11`, `W123i_DashTop_12`, and `W123i_SteeringWheel_13` with mesh `Object_14`. It reports glass as node `Object_5`, mesh `Object_1`, material `W123i_PS1_Glass`, alpha mode BLEND, and no GLB animations.

These names and properties are from the supplied inspection text, not independently parsed in this workspace. The note explicitly says mesh-node local transforms are identity and parent transforms/vertex geometry matter. Component geometry bounds, parent hierarchy, world transforms, windshield subregions, material factors/textures, and wheel/steering axes remain NOT VERIFIED here. No wiper component is listed; absence of wipers is NOT VERIFIED without complete hierarchy/geometry inspection.

## Python and tool status

`.venv/pyvenv.cfg` points to Python 3.13.14 in `C:\Users\virat\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.13.14` (exact configured path: `C:\Users\virat\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.13_nqbz5kfra8p0\python.exe` per the environment file). Invocation of `.venv\Scripts\python.exe` previously returned Access is denied. The PATH includes Node, Git, Java, VS Code and other tools; `py`, Python aliases, Blender, `gltf-transform`, and Assimp were not found as executable commands. Standard install locations and the Local Python bin directory checked did not reveal a usable interpreter. No package downloads, security changes, or virtual-environment deletion were done. Recovery remains NOT VERIFIED.

## Confirmed source implementation

### Loading and graphics paths

`SedanVehicle._install_supplied_model()` loads `assets/models/vehicles/mercedes_300_cd_w123.glb`, reparents it to the car root, applies HPR `(90, 90, 0)`, then centers X/Y tight bounds and puts the minimum Z on the root. The source comment describes the asset as Y-up and nose along -X; this orientation description has not been independently checked.

In Good/Very Good quality, `set_graphics_quality()` shows the supplied model and hides registered procedural exterior nodes. Procedural interior visual nodes are still shown by the current implementation. The procedural steering wheel is one of those nodes, so it can remain visible alongside the supplied model. Whether it aligns with the GLB's steering wheel is NOT VERIFIED.

### Steering and wheels

The procedural wheel is built below `steer_pivot` at car local `(-0.42, 0.60, 0.955)`, initially pitched -38 degrees. This is a definite pivot for the procedural wheel only. `_update_visuals()` rotates that pivot about its local R axis by `-_steer_angle * 2.4`.

The supplied inspection names a separate GLB steering wheel parent node `W123i_SteeringWheel_13` and mesh `Object_14`. The source does not currently find or animate this GLB node. Whether that parent is a valid wheel pivot and which local axis matches the steering column remain NOT VERIFIED, so no GLB rotation was added.

`core/game_manager.py` maps right/left input to +1/-1 and calls `car.drive()`. `drive()` eases `_steer_angle` toward `steer_input * 28`; procedural front pivot H is set to `_steer_angle * 0.8`. Wheel spin uses `speed * dt / 0.34`, converted to degrees and applied as P rotation. These are confirmed code paths for procedural nodes. Actual GLB wheel animation and rotation axes remain NOT VERIFIED. The supplied inspection reports separate wheel nodes but does not provide their parent transforms or geometry axes.

### Camera, seats, windshield

Current driver eye anchor: `(-0.42, 0.12, 1.255)` in car-root coordinates. Driver seat anchor: `(-0.42, -0.10, 0.66)`. `_camera_in_car()` reparents the base camera to the eye anchor, sets camera local position `(0,0,0)`, and HPR `(_car_look_yaw, -2 + _car_look_pitch, 0)`. `player/camera.py` sets the shared lens FOV to 72 degrees. These are source values, not measurements against the supplied GLB.

The procedural fallback windshield is a four-corner pane from x ±0.81, y 0.90 at z 0.99 to x ±0.74, y 0.64 at z 1.44. The supplied model's glass is reported separate, but its actual dimensions and whether it includes front/side/rear glazing are NOT VERIFIED. No transparency settings were changed. Driver eye fit, roof obstruction, wheel placement in view, dashboard clipping, and windshield visibility require runtime inspection.

### Movement

Vehicle motion is kinematic: speed integration for acceleration, brake, reverse and drag, then heading-based X/Y movement subject to `_allowed()`. This confirms the code path, not its collision behavior in gameplay. No suspension simulation was established by this inspection.

## Changes and tests

No code or asset changes were made in this pass. Static source review covered GLB loading, quality visibility, procedural steering wheel, wheel pivots/spin, game-loop input mapping, driver anchors/camera HPR, FOV, and fallback windshield vertices. No game launch, Panda3D import, GLB parse, or visual test could be performed. The provided GLB notes were not reproduced by an installed parser.

## Remaining work and needed capability

- Inspect the loaded GLB hierarchy and geometry with Panda3D or a glTF parser/viewer to establish parent/world transforms, bounds, materials, textures and local axes.
- Confirm whether the steering-wheel parent node is a usable pivot; then animate it without moving the dashboard or distorting the mesh.
- Establish each wheel's rotation and steering axes and pivot positions from actual transforms/geometry before connecting animation.
- Compare driver camera presets in a running game, then adjust eye anchor/FOV only from observed windshield, roof and dashboard relationships.
- Verify glass appearance and wiper presence from the complete model.
- Needed: a normally accessible Python installation with project dependencies, or an installed glTF viewer/parser; runtime visual inspection is required for final camera and animation validation.
