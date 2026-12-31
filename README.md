# 6TWELVE
### A First-Person Psychological Horror Experience

<p align="center">
  <strong>Something isn't right. And you're not alone.</strong>
</p>

---

## About the Game

**6TWELVE** is a first-person psychological horror game developed using Python and Panda3D. It focuses on atmospheric storytelling, realistic environments, immersive exploration and slow-building suspense.

Inspired by realistic, story-driven horror experiences, 6TWELVE aims to create an unsettling atmosphere through environmental details, sound design, lighting and carefully crafted gameplay sequences.

The project is being developed with a particular focus on balancing visual quality and performance, making the experience accessible on modest hardware.

## Episode 1 — The Hallway Sensor

An ordinary night. A quiet neighbourhood. A familiar home.

Sam returns home after a grocery trip, expecting nothing more than a normal evening. But a notification from his home security system changes everything.

**"Motion Detected - 1st Floor Hallway."**

At first, it seems like another false alarm. However, strange details around the house begin to raise questions.

What happened inside the house?

And more importantly, is someone still there?

## Features

### Immersive Environments
- Detailed residential neighbourhood.
- Multi-storey house with explorable interiors.
- Forest roads and outdoor environments.
- First-person exploration and vehicle sequences.
- Atmospheric weather and environmental effects.

### Lighting and Atmosphere
- Dynamic flashlight and vehicle headlights.
- Interactive house lighting.
- Story-driven blackout sequences.
- Atmospheric fog and darkness.
- Cinematic environmental presentation.

### Gameplay and Storytelling
- First-person exploration.
- Interactive environmental objects.
- Story-driven events and sequences.
- Environmental storytelling.
- Immersive sound effects and ambience.

### Performance and Optimisation
Performance is an important part of the development process.

Planned and ongoing optimisation work includes:

- Static baked lighting.
- Distance-based fog and object culling.
- Level of Detail (LOD) systems.
- Polygon and geometry optimisation.
- Texture compression and material optimisation.
- Efficient resource management.
- Rendering and Python performance improvements.

*Feature availability may change as development progresses.*

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Panda3D | 3D game engine |
| GLSL | Custom rendering shaders |
| GLB / glTF | 3D model assets |
| Mixamo | Character rigging and animation assets |
| Blender-compatible asset pipeline | 3D asset preparation |

## Project Structure

The project uses a modular architecture to separate gameplay, rendering, environment management and other systems.

```text
Game/
├── assets/
│   ├── audio/
│   ├── models/
│   ├── textures/
│   └── ...
│
├── config/
│   └── settings.py
│
├── core/
│   └── game_manager.py
│
├── systems/
│   ├── lighting/
│   ├── environment/
│   ├── audio/
│   └── ...
│
├── docs/
│
├── game.py
└── README.md
```

*This is a simplified overview. Actual directories and modules may evolve during development.*

## Getting Started

### Requirements

- Windows 10 or Windows 11.
- Python 3.11 or a compatible project-supported version.
- Panda3D and the project's required Python dependencies.
- A graphics-capable computer.

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/Arcrosswane/6TWELVE.git
```

**2. Enter the project directory**

```bash
cd 6TWELVE
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate the environment**

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

**5. Install dependencies**

If a `requirements.txt` file is present:

```bash
pip install -r requirements.txt
```

**6. Launch the game**

```bash
python game.py
```

Make sure the required assets are present before launching.

## Development

6TWELVE is an actively developed project. Its systems, environments, assets and gameplay mechanics are continuously being improved.

Current development priorities include:

- Improving overall rendering performance.
- Developing a reusable fog and culling system.
- Implementing a baked-lighting workflow.
- Improving environmental geometry and vegetation LOD.
- Refining character models and animations.
- Improving lighting, sound and atmospheric presentation.
- Polishing gameplay interactions and story sequences.

## Performance Goals

The project aims to deliver a visually immersive experience on modest hardware.

Development testing includes systems running on:

- AMD Ryzen 7 7730U.
- 16 GB RAM.
- Integrated AMD Radeon graphics.
- Windows 11.

These are development test specifications, not confirmed minimum system requirements.

## Screenshots and Gameplay

*Screenshots, gameplay footage and development previews will be added here as the project progresses.*

## Credits and Acknowledgements

6TWELVE is an independent game development project.

Thanks to the creators of the tools, libraries and resources used throughout development, including:

- [Panda3D](https://www.panda3d.org/)
- [Python](https://www.python.org/)
- [Mixamo](https://www.mixamo.com/)
- [glTF](https://www.khronos.org/gltf/)

Individual asset credits and licences should be documented as the project is finalised.

## License

The project's source code and original assets are subject to the repository's licensing terms.

Third-party assets, libraries and resources remain subject to their respective licences.

---

<p align="center">
  <strong>6TWELVE</strong><br/>
  <em>Sometimes, the scariest things are the ones you cannot see.</em>
</p>