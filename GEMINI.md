# 6TWELVE — Workspace Rules

Source of truth: [Game Design Document (GDD).txt](file:///C:/Users/virat/OneDrive/Desktop/Projects/Game/Game%20Design%20Document%20(GDD).txt)

## Project Overview
- **Title:** 6TWELVE (Initial release: **Episode 1 — The Hallway Sensor**)
- **Genre:** First-person psychological horror, thriller, mystery, exploration
- **Core Philosophy:** *"Make ordinary places feel unsafe."* Slow-burn realism and environmental storytelling inspired by *Fears to Fathom* (no copyrighted assets, maps, or scenes; no constant monsters, jump scares, or combat).
- **Episode 1 Premise:** Sam lives in a three-story suburban house with his wife Maya (away initially). "False" hallway motion-sensor alerts turn out to be an ordinary-looking intruder secretly living in the third-floor attic/crawlspace using a spare key. Five acts: **Act 1 — The Glitch**, **Act 2 — The Escalation**, **Act 3 — The Open Door**, **Act 4 — The Climax**, **Act 5 — The Escape and Ending**.

## Tech Stack & Target Hardware
- **Engine / Language:** Python + **Panda3D** (Bullet physics & Panda3D audio) on Windows PC
- **Asset formats:** Prefer GLB/GLTF; convert FBX/OBJ when needed. Preserve textures, licences, and attribution in `ASSET_CATALOG.md`.
- **Target laptop:** AMD Ryzen 7 7730U, 16 GB RAM, integrated Radeon graphics, Windows 11.
  - Keep geometry efficient, reuse models, optimize textures, avoid excessive real-time lights, and avoid loading multiple episodes simultaneously.

## Architecture & Conventions
- **Modular structure:** Keep core (`core/`), player (`player/`), reusable systems (`systems/`), episodes (`episodes/episode_01/`), UI (`ui/`), config (`config/`), assets (`assets/`), and tools (`tools/`) separate. Do not dump everything into one file or hardcode story events in the main game loop.
- **No fake implementations:** Do not present primitive-cube environments, nonfunctional buttons, teleporting doors, or placeholder dialogue as finished work. Clearly mark temporary placeholders.
- **Door & UI realism:** Doors rotate on hinges with lock states and sounds. Keep HUD minimal (no permanent health bars or minimaps). Saves use JSON (no engine object serialization).
- **Development workflow:** Inspect existing files first, make real edits, run and test after major changes, inspect terminal output, and fix errors. Ask before changing core story, characters, episode structure, or visual direction.
