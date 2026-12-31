# Jumpscare system audit

## Existing architecture

- `game.py` starts `core/game_manager.py:GameManager`, a Panda3D ShowBase with one frame task.
- `player/controller.py` owns the Bullet character, Sam avatar and movement. `player/camera.py` owns the camera pivot, yaw and pitch.
- `systems/character_system.py` loads skinned GLB Actors and selects animation modes. Maya and the thief have runtime assets under `assets/characters`.
- `core/audio_manager.py` provides cached one-shots, positional audio and faded loop scales with master, SFX and ambience volumes.
- `systems/lighting/lighting_system.py` owns ambient, directional, fog and registered local lights. Night, evening and day presets are shared across scenes.
- The game initializes simplepbr when available, with a shader-auto fallback. Existing soft spotlight customization lives in `systems/soft_lighting.py`. The bathroom mirror uses a separate render buffer.
- `episodes/episode_01/story_director.py` owns story states, timers, fades and scene jumps. The catch event previously created its own fullscreen portrait and animation task.
- `player/interaction.py` uses Bullet ray tests for contextual interactions. `ui/hud.py` owns prompts, subtitles and screen fades.
- Restart calls the story reset path. Pause stops the main frame update.

## Constraints

Keep the five scenes, geometry, story events and input bindings intact. Use existing character and audio assets. A screen-space portrait is already available for the catch event. Any additional reveal configurations should remain opt-in until explicitly attached to story events.
