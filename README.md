# 6TWELVE — Episode 1: The Hallway Sensor (Phase 1 Foundation)

First-person psychological horror game built with **Python + Panda3D** (Bullet physics).

> **Note:** Phase 1 uses **clearly marked placeholder geometry** for the three-story house so movement, collisions, stairs, hinged doors, and atmospheric lighting can be tested before importing real 3D assets from `ASSET_CATALOG.md`.

## Setup (Windows 11)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python game.py
```

## Controls

| Key | Action |
|---|---|
| `WASD` | Move |
| `Shift` | Sprint |
| `Mouse` | Look around |
| `E` | Interact (open/close doors) |
| `F` | Toggle flashlight |
| `[` / `]` | Decrease / increase flashlight intensity |
| `F4` | Toggle **Car Driver Seat** (forest road) ↔ **On-Foot House Porch** |
| `F5` | Cycle **Time of Day** (`Night` → `Evening` → `Daylight`) |
| `F6` | Toggle **Rain** (lightweight camera streaks + fog boost) |
| `H` | Toggle car headlights |
| `Tab` | Toggle mouse lock |
| `F3` | Toggle debug info (FPS / position / floor / lighting) |
| `Esc` | Quit |

## Project Structure

- `game.py` — entry point
- `config/settings.py` — graphics, player, lighting & key settings
- `core/` — `game_manager.py`, `scene_manager.py`, `input_manager.py`, `save_manager.py`, `audio_manager.py`
- `player/` — `controller.py`, `camera.py`, `interaction.py`, `flashlight.py`
- `environments/`
  - `forest/forest_road.py` — 3D forest road leading into the house driveway (varied procedural pines, bushes, poles)
  - `car/sedan.py` — 3D sedan exterior + interior + translucent windshield + dual Spotlight headlights
  - `house/house_exterior.py` — roof slopes, porch overhang/columns, windows, fence, street lamp
  - `house/house_interior.py` — scaled placeholder furniture blocking for all 3 floors
- `systems/` — `door_system.py`, `lighting/lighting_system.py` (Day/Evening/Night), `weather/weather_system.py` (Rain/Fog)
- `tools/asset_pipeline.py` — reusable `.glb`/`.gltf`/`.bam` loader for Phase 3 asset drops
- `ui/hud.py` — minimal crosshair, interaction prompt, optional debug overlay
- `episodes/episode_01/` — `episode.py`, `house_builder.py` (Phase 1 house layout, stairs & hinged doors)
