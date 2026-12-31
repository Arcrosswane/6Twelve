# Performance Bottleneck Investigation

## Profiler integration status

`GameManager._update_task()` now times the actual subsystem calls below when F8 profiling is enabled. Each timer starts immediately before the call and ends in `finally`; with profiling disabled, each site takes a direct-call branch and does not call the timer API. F9 clears the current session. Scene/mode or quality changes trigger a profiler session reset through `finish_frame()`.

| Instrumented function | File | Call location / condition | Runtime verification |
|---|---|---|---|
| `SedanVehicle.drive()` | `environments/car/sedan.py` | `core/game_manager.py`, `_update_task()`, car mode; drive input or transition coasting | Not verified this turn |
| `BulletWorld.doPhysics()` | Panda3D Bullet runtime | `_update_task()`, foot and seated modes | Not verified this turn |
| `StoryDirector.update()` | `episodes/episode_01/story_director.py` | `_update_task()`, all active modes unless jumpscare is active | Not verified this turn |
| `SceneManager.update()` | `core/scene_manager.py` | `_update_task()`, every non-paused/non-reset-prompt active frame | Not verified this turn |
| `HouseBuilder.update_local_lighting()` | `episodes/episode_01/house_builder.py` | `_update_task()`, every active frame while house exists; local lighting only, not global preset application | Not verified this turn |
| `WeatherSystem.update()` | `systems/weather/weather_system.py` | `_update_task()`, every active frame | Not verified this turn |
| `AudioManager.update()` | `core/audio_manager.py` | `_update_task()`, every active frame | Not verified this turn |
| `MinimalHUD.update()` | `ui/hud.py` | `_update_task()`, every active frame | Not verified this turn |

The main frame task is also timed. Vehicle and physics timings are absent on frames where their original conditions do not call them; they are not synthesized. Global lighting has no per-frame update call at this site, so it is not reported as a per-frame subsystem. Scene management is the available environment update boundary; vegetation does not have a separate per-frame update call here.

## Controls and capture behavior

- F8 toggles profiling and resets a fresh capture session.
- F9 resets the active session without disabling profiling.
- Capture duration is 20 seconds. Summaries print to the console and the overlay reads the current accumulated frame statistics and subsystem timings.
- Scene/mode and quality changes reset the session so samples are not mixed.
- Frame times are derived from Panda's frame `dt` (clamped to 50 ms in the game loop); subsystem CPU timings use `perf_counter_ns()` through the profiler API.

## Measurements

No runtime capture results are included yet. The game was not launched as part of this integration, and the forest, residential road, driving, and interior captures remain uncollected. GPU time, draw calls, GPU utilization, and GPU memory are unavailable through this instrumentation and are not claimed. CPU process usage/RAM are also not collected by this profiler.

## Manual runtime verification

Launch `python game.py`, press F8 and confirm the green PERF overlay appears. Wait at least 20 seconds; the overlay and console should show frame statistics and nonzero subsystem timings for systems executing in that mode. Press F9 and confirm the session returns to collection. Press F8 again and confirm the overlay disappears. Capture each requested location separately; use F7 test-spot navigation if available for the project's scene checkpoints, and use normal driving/story progression to reach the car and interior states. Record the console `[PERF]` summaries for each scene and preset.

## Prior audit findings

Existing source uses distance LOD for trees and bushes, 512×512 reflection buffers near house mirrors, global directional shadow maps (Good 512², Very Good 2048²), weather updates, and a single main game task. These are code facts, not proven bottlenecks. No FPS improvement or CPU/GPU bottleneck conclusion is claimed until comparable captures exist.

## User-provided runtime captures (Scene 1 / car / Good)

The following console output was supplied by the user. Both captures identify `scene=1/car` and `quality=1` (Good). These are actual profiler readings; they are not measurements of the other requested locations.

| Capture | Frames | Avg FPS | Avg frame ms | Median ms | P95 ms | Worst ms |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 494 | 24.7 | 40.50 | 38.78 | 50.00 | 50.00 |
| 2 | 459 | 22.9 | 43.57 | 44.59 | 50.00 | 50.00 |

| Subsystem | Capture 1 avg / max ms | Capture 2 avg / max ms | Samples |
|---|---:|---:|---:|
| Vehicle `SedanVehicle.drive` | 0.084 / 0.254 | 0.090 / 0.247 | 494 / 459 |
| Story `StoryDirector.update` | 0.240 / 0.853 | 0.233 / 0.714 | 494 / 459 |
| Environment `SceneManager.update` | 0.052 / 0.152 | 0.056 / 0.729 | 494 / 459 |
| House local lighting | 0.030 / 0.239 | 0.034 / 0.303 | 494 / 459 |
| Weather | 0.001 / 0.012 | 0.001 / 0.039 | 494 / 459 |
| Audio | 0.006 / 0.026 | 0.007 / 0.031 | 494 / 459 |
| HUD | 0.006 / 0.022 | 0.007 / 0.074 | 494 / 459 |
| Main frame task | 0.504 / 1.358 | 0.508 / 1.381 | 494 / 459 |
| Physics | Not emitted | Not emitted | Car mode does not call Bullet physics in the inspected loop |

GPU time and draw calls were explicitly unavailable in the captured output. The captures show the instrumented Python main-task work averaging about half a millisecond, versus 40.50–43.57 ms average frame time. This indicates the measured Python update sections account for only a small portion of the frame interval. It does **not** prove GPU-bound behavior: render-thread CPU work, synchronization, VSync/frame pacing, driver overhead, and uninstrumented code remain possible contributors. Also, `dt` is clamped to 50 ms in `_update_task()`, which explains the 50 ms ceiling in these frame statistics and means longer stalls are truncated by this profiler's frame-time input.

The second console sequence ends with a session reset during a camera/scene transition. It does not provide a capture from a distinct environment. F8/F9 interaction is evidenced by the supplied profiler output (session reset and completed captures), but overlay visibility itself is not demonstrated by console text.

### Still unmeasured

Residential road, house interior, a separate driving capture, Very Good preset, GPU time, draw calls, GPU utilization/memory, process RAM, and reliable Python process CPU utilization. Do not infer those values from the Scene 1 captures.
