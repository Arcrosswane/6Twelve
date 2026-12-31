# 6TWELVE --- Master Game Design & Development Brief

> **Purpose:** This is the source-of-truth handoff document for any AI
> coding or game-development agent (Codex, Antigravity, Claude Code,
> etc.). Read it before inspecting or changing the project. It explains
> the game's identity, story, world, architecture, gameplay, technical
> constraints, current development history, and the intended ending.
>
> **Project:** 6TWELVE\
> **Genre:** First-person psychological horror / thriller / mystery\
> **Engine:** Panda3D\
> **Language:** Python\
> **Primary target:** Windows 11 PC with integrated Radeon graphics\
> **Design reference:** The grounded atmosphere, pacing, and
> environmental storytelling of *Fears to Fathom* --- while keeping
> 6TWELVE's story, characters, assets, locations, and presentation
> original.

------------------------------------------------------------------------

## 1. Instructions for the AI agent

1.  **Read this entire document before making changes.**
2.  Inspect the existing repository and its current implementation
    before editing anything. Do not assume that an earlier report
    accurately describes the current files.
3.  Preserve the existing Python + Panda3D architecture. **Do not
    migrate the project to Unity, Unreal, or Godot.**
4.  Treat this document as the intended design. If the existing
    implementation conflicts with it, report the conflict and propose a
    safe correction before making broad changes.
5.  Do not replace detailed environment assets with primitive cubes or
    coloured blocks just to make a feature appear implemented.
    Primitives are acceptable for invisible collision geometry and
    architectural geometry where appropriate, but visible furniture and
    props should look like believable real objects.
6.  Do not download large collections of random assets. Select assets
    that fit a specific room, scale, style, and purpose. Verify each
    asset's source and licence.
7.  Do not claim that something works because code was written or
    statically inspected. Clearly distinguish:
    -   implemented,
    -   statically checked,
    -   loaded successfully,
    -   tested in the running game,
    -   visually verified with an actual screenshot.
8.  Do not fabricate screenshots, test results, asset licences, or
    successful runtime checks.
9.  Work in small, reviewable phases. Before major architectural
    changes, explain what will change and which existing systems/files
    are affected.
10. Keep the project playable after each phase. Avoid breaking the
    controller, scene flow, house navigation, doors, lighting, or
    interactions while improving visuals.
11. Preserve the intended continuity of the same house, road, car, and
    world across the story. Do not create unrelated levels for scenes
    that are meant to happen in the same location.
12. When a requirement is ambiguous, inspect the project and ask one
    focused question rather than inventing a major story or architecture
    decision.

## 2. High-level concept

6TWELVE is a grounded, realistic first-person psychological horror game
about Sam, an ordinary person who experiences a series of unsettling
events at home. A home security system sends motion alerts, small
details in the house change, and eventually Sam discovers evidence that
an ordinary human intruder has been secretly staying in the attic.

The horror should come from **believable situations, uncertainty,
silence, environmental clues, and the fear of being discovered** --- not
monsters, supernatural powers, constant jumpscares, or exaggerated
action.

The player should feel that this is a real house that someone lives in.
Rooms should be furnished, connected, and logically laid out. Objects
introduced earlier should matter later.

### Core creative principles

-   Realistic residential architecture and believable interiors.
-   First-person exploration with grounded movement and interactions.
-   Slow-burn tension that builds over time.
-   Environmental storytelling: familiar objects are later found in
    different states.
-   A human intruder, not a monster.
-   Player-controlled investigation, hiding, stealth, and escape.
-   Restrained sound design; silence is an important tool.
-   No unnecessary filler tasks. Every playable section should develop
    character, atmosphere, story, or tension.

## 3. Story and continuity

### Main character

-   **Sam** is the playable protagonist.
-   Sam lives in the main house.
-   The game is experienced primarily from Sam's first-person
    perspective.
-   Sam has a phone with a simple home-security app called **SafeHome**.

### Maya

-   Maya is Sam's companion and is present in the departure/return
    sequence.
-   Maya is in the passenger seat when Sam leaves.
-   During the final house search, Maya remains in the car while Sam
    investigates.
-   Maya is not to be placed inside the house during the intruder search
    unless a future story revision explicitly requires it.

### The intruder

-   The intruder is an ordinary human being.
-   He has been secretly using the attic/storage area as a hiding place.
-   His belongings include a sleeping bag and everyday items.
-   He should behave like a person searching a house, not like a
    supernatural enemy.
-   Do not give him supernatural awareness or make him magically know
    Sam's exact location.
-   His reactions should be understandable from what he can hear or see.

### SafeHome

-   SafeHome is a simple fictional home-security app, not a full
    smartphone operating system.
-   Notifications should be readable and clearly presented.
-   The system reports motion detected by a sensor. It does not need to
    provide camera footage.
-   Keep notification timing and wording consistent across the story.

### Alert continuity

The intended story uses three important security-alert moments: 1. An
earlier alert/history item is visible during the forest-road sequence,
establishing that the house has already reported motion. 2. A new
first-floor hallway motion alert arrives while Sam is at the
workstation. 3. A further alert occurs around the return to the house,
leading into the final investigation.

Do not accidentally duplicate the third alert in both the car interlude
and the start of the final scene. It is one story event, not two
separate alerts.

------------------------------------------------------------------------

## 4. Main story structure and pacing

The intended expanded game should feel like a substantial, continuous
short horror experience rather than a 15-minute sequence of rushed
scenes. A target of roughly **35--45 minutes** is a pacing guide, not a
requirement to stretch gameplay artificially.

### Scene 1 --- Forest Road

**Suggested duration:** 3--4 minutes

-   Sam drives along a dark, forested road at night.
-   The road has no streetlights.
-   Headlights illuminate the road and nearby trees.
-   The surrounding forest should feel dense and isolated.
-   The radio may be playing quietly.
-   Sam receives or notices the SafeHome history/earlier motion alert:
    **"Motion Detected --- 1st Floor Hallway."**
-   No camera footage is required; it is a sensor notification.
-   Sam continues towards the residential area.

**Purpose:** Establish isolation, driving atmosphere, and the first
unexplained security detail.

### Scene 2 --- Coming Home

**Suggested duration:** 6--7 minutes

-   The scene transitions to dusk/early evening.
-   Sam reaches a residential road with three detached houses on the
    LEFT side.
-   Sam's house is the middle house.
-   Sam turns into the driveway and parks in the attached garage.
-   Sam exits and walks to the car's rear. He presses E to open the trunk
    and E again to take the grocery bags inside.
-   Sam walks to the raised entrance and climbs exactly three visible
    exterior steps.
-   The front door is locked. Sam unlocks it and enters.
-   Sam moves through the ground floor and goes upstairs to the
    first-floor bedroom/workstation.
-   The house should feel lived-in and ordinary.
-   Include a small grocery routine: Sam brings grocery bags inside and
    puts the groceries away in the kitchen.
-   Sam interacts naturally with the fridge and kitchen.
-   **Important fridge continuity:** Sam closes the fridge during this
    ordinary evening sequence. Later, when Sam returns to the kitchen
    during the final investigation, the fridge is found open again. Sam
    closes it again. This is a deliberate, recognizable environmental
    change --- not a kitchen cupboard being left open.
-   Optional ordinary interactions: briefly inspect a family photo, TV,
    shelves, or other familiar objects. Do not force long, pointless
    interactions.
-   Sam puts the groceries away, returns to the living room and sits on
    the couch to watch television, beginning Scene 3.
-   After the upstairs door sound and his investigation, Sam returns to
    the couch, resumes television, then gets up and goes to the bedroom
    workstation. He sits down and puts on headphones before Scene 4.

**Purpose:** Establish the house layout and familiar object states so
later changes are noticeable.

### Scene 3 - The Door Slam

After arrival and groceries, Sam watches television on the couch. An
upstairs door-closing sound prompts him to investigate the hallway,
bedroom and bathroom. He finds nothing unusual and returns to the couch.
The television continues throughout. See section 5 for presentation.

### Scene 4 --- Something Isn't Right

**Suggested duration:** 6--7 minutes

-   Sam is working at the first-floor workstation.
-   The phone receives another SafeHome alert: **"Motion Detected ---
    1st Floor Hallway."**
-   Sam investigates.
-   The main door is still locked.
-   The bathroom door may now be in a slightly different position from
    how Sam left it. Keep the change subtle.
-   Sam checks the hallway and relevant rooms.
-   A faint, ambiguous sound from elsewhere in the house may be used
    sparingly.
-   Sam finds no intruder and returns to the workstation.
-   The scene should create doubt, not confirm the intruder too early.

**Purpose:** Turn an apparently routine security alert into a personal
concern.

### Interlude A --- An Ordinary Evening

**Suggested duration:** 3--4 minutes

-   Use this as a natural character moment, not a disconnected cutscene.
-   Maya and Sam communicate. The exact staging must remain consistent
    with the car sequence: Maya can contact Sam before arriving, or the
    conversation can happen once she is already in the passenger seat
    later. Do not create a continuity error where Maya is simultaneously
    elsewhere and already in the car.
-   Sam mentions the repeated hallway alerts.
-   Maya suggests that the sensor may be faulty.
-   Sam tries to dismiss the concern.
-   A subtle sound or small uncertainty may occur, but do not add
    another major alert here.

**Purpose:** Give the player a brief emotional breather and establish a
reasonable explanation for the alerts.

### Scene 5 --- Leaving the House

**Suggested duration:** 3--4 minutes

-   Sam prepares to leave.
-   Sam checks the house and visibly locks the main door.
-   Show the deadbolt/lock interaction clearly: the player should hear
    the lock and see Sam test the handle.
-   Maya is already in the passenger seat.
-   Sam enters the driver seat and drives away.
-   The scene ends after a short drive.

**Purpose:** Establish that Sam deliberately secured the house. This
makes the later open door more disturbing.

### Interlude B --- The Return

**Suggested duration:** 2--3 minutes

-   Sam and Maya are returning at night.
-   Keep the conversation ordinary and restrained.
-   The third important SafeHome alert occurs around this return.
-   As they approach, Sam notices that the front door is wide open.
-   The car stops.
-   Maya remains in the car while Sam takes a flashlight and
    investigates.
-   Do not show the intruder yet.

**Purpose:** Transition from uncertainty into the final house
investigation.

### Scene 6 --- The House Is Not Safe

**Suggested duration:** 12--16 minutes or longer if the stealth sequence
needs room to breathe.

This is the main climax. It must not feel rushed. It should be a
connected exploration of the same house the player has already learned.

#### Phase 1 --- Entrance

-   Maya stays in the car.
-   Sam takes the flashlight.
-   The front door is wide open, despite Sam having locked it before
    leaving.
-   Sam enters cautiously.
-   The house power fails shortly after entry.
-   The flashlight continues to work.
-   All normal house lights go out.

#### Phase 2 --- Something Has Changed

Sam explores the ground floor and recognizes small changes from earlier
scenes. Use the same objects and placements established previously.

Possible clues: - A chair has been displaced. - A previously closed
cupboard is now open. - A small kitchen object is on the floor. - The TV
or another familiar object is in a different state. - A curtain moves
slightly. - **The fridge Sam closed earlier is now open. Sam closes it
again.**

Do not add every possible clue at once. Choose a few strong, readable
changes and make sure the earlier scenes establish their original
states.

Sam tries the room switchboards. The switches remain interactive but
display **\[NO POWER\]**. The flashlight remains functional.

#### Phase 3 --- First-Floor Clues

-   Sam explores the first-floor hallway, bathroom, and
    bedroom/workstation.
-   The bathroom door is now open or in a different position.
-   A towel or small bathroom item may have fallen.
-   A cabinet may be ajar.
-   The workstation chair or headphones may have moved.
-   A sound from above suggests that the house may not be empty.
-   Keep the evidence subtle. Do not reveal the intruder prematurely.

#### Phase 4 --- Attic Discovery

-   Sam reaches the second-floor hallway and attic/storage room.
-   The attic contains storage racks, boxes, old household objects, and
    containers.
-   One cupboard (Cupboard A) is slightly open.
-   Inside are signs that someone has been staying there:
    -   a used sleeping bag,
    -   clothes,
    -   food wrappers or containers,
    -   empty bottles,
    -   a charger and other ordinary belongings.
-   The evidence should feel used and believable, not like a staged
    horror prop display.
-   A handwritten note is optional. Avoid overly obvious or cheesy
    exposition such as a note that directly explains the entire mystery.
-   Sam realizes that someone may have been living in the attic.

#### Phase 5 --- Hiding in Cupboard B

-   Cupboard B is directly around the corner from Cupboard A, on the
    adjacent wall. It is not opposite Cupboard A.
-   Sam hides inside Cupboard B.
-   The intruder enters the attic and notices that his sleeping bag and
    belongings have been disturbed.
-   He realizes someone has discovered his hiding place.
-   He becomes alert and starts searching.
-   Sam must remain hidden while the intruder searches the attic.
-   Use restrained audio and visual cues: footsteps, floor creaks,
    pauses, objects being moved, and a shadow or partial movement
    through the cupboard-door gap.
-   The intruder should not automatically know Sam is inside Cupboard B.
-   The player should have enough information to understand where the
    intruder is, without turning the sequence into a visible enemy
    radar.

#### Phase 6 --- The Intruder Searches the House

**This is a key part of the revised ending. Do not replace it with an
immediate scripted chase.**

After noticing that his sleeping bag and belongings have been disturbed,
the intruder leaves the attic and searches the house. Sam must get out
safely without being caught.

The search may cover: 1. Attic/storage room. 2. Second-floor hallway. 3.
First-floor bedroom and bathroom. 4. First-floor hallway. 5.
Ground-floor living room and kitchen. 6. Foyer and entrance area.

The search should feel systematic but not perfectly predictable. The
intruder can move between rooms, pause, listen, inspect disturbed
objects, and react to noticeable sounds.

**Stealth gameplay expectations:** - Sam can observe the intruder's
position through sound and limited visual opportunities. - Sam can wait
for the intruder to move away before leaving a hiding place. - Sam can
move carefully and avoid unnecessary noise. - Doors, stairs, and floor
surfaces can produce sound where appropriate. - The intruder reacts to
sounds he could plausibly hear. - Do not make the intruder omniscient or
teleport between rooms. - Do not make every tiny movement trigger
instant detection. - Give the player fair warning through footsteps,
room sounds, and visible movement. - Keep stealth readable and fair.
Avoid arbitrary instant failure. - The intruder's search routine may
have controlled variation, but it must remain understandable and
testable.

The player should have to decide when it is safe to leave the attic and
how to navigate down to the ground floor.

#### Phase 7 --- Escape

-   Sam leaves the attic when there is a believable opportunity.
-   Sam navigates the stairs and ground floor while avoiding the
    intruder.
-   The intended primary escape route is the main entrance and driveway.
-   Sam reaches the car where Maya is waiting.
-   Sam gets inside and Maya drives away.
-   The intruder may notice Sam escaping, but do not automatically turn
    the ending into a long action chase.
-   The emotional payoff is that Sam has escaped a house in which
    someone had been hiding, while the intruder was actively searching
    for him.
-   End with a restrained conclusion, such as Maya driving away and the
    characters contacting the appropriate emergency services. Do not
    over-explain the mystery.

**The final attic-to-car sequence should be the longest uninterrupted
tension sequence in the game.** The strongest horror comes from the
player knowing that the intruder is somewhere in the same house and
having to choose when to move.

------------------------------------------------------------------------

## 5. The Door Slam

The Door Slam is Scene 3, between arrival and the second alert. Sam sits on
the living-room couch watching television. A loud door-closing sound comes
from upstairs while the television continues playing. Sam gets up, checks
the first-floor hallway, bedroom and bathroom, finds nothing unusual, and
returns to the couch to resume watching. He can then continue to the
workstation. No person appears and no door visibly moves. Keep the sound
unexplained, with no jumpscare, dramatic music or additional alert.

------------------------------------------------------------------------

## 6. World layout

### Residential road

-   Three detached homes are positioned on the LEFT side of the
    residential road.
-   The player's house is the middle house.
-   The houses must be distinct, not three copies with identical
    appearance.
-   Vegetation separates the properties.
-   Dense trees and bushes occupy the RIGHT side of the road.
-   The player's driveway connects cleanly to the road and garage.
-   The driveway must not extend or overlap incorrectly into the road.
-   Road, driveway, terrain, grass, bushes, property boundaries, and
    trees should have believable proportions and transitions.

### Forest road

-   A separate forest-road section connects to the residential area
    through a believable junction.
-   The road extends through dense forest.
-   There are no streetlights.
-   Nighttime visibility comes primarily from the car headlights.
-   Trees should look like trees, not boxes or simple coloured geometric
    shapes.

### Main house exterior

-   Main house is the middle property on the LEFT side of the
    residential road.
-   Attached garage sized to fit the intended sedan.
-   Driveway connects to the road without clipping or extending
    unnaturally.
-   Raised front entrance with exactly three visible exterior steps.
-   Porch platform is approximately Z = +0.54 m; three steps are
    approximately 0.18 m each.
-   Front door, handle, deadbolt, porch, windows, yard, and vegetation
    should look believable.
-   Garage door should be a **sectional overhead shutter**, not a hinged
    door. Its panels move vertically and then along ceiling tracks.

------------------------------------------------------------------------

## 7. House architecture and floor plan

The house has three accessible levels: ground floor, first floor, and
second floor/attic. All levels must be connected by properly walkable
stairs.

### Ground floor

Required spaces: - Foyer/entrance. - Living room. - Kitchen on the
LEFT. - Staircase on the RIGHT. - Attached garage.

Living room should include: - Sofa. - Coffee table. - TV and TV
cabinet. - Side tables. - Carpet. - Curtains. - Wall decor/family
photographs. - Plants and ordinary household objects.

Kitchen should include: - Cabinets and drawers. - Counters. - Fridge. -
Microwave. - Sink. - Cooking area. - Dining furniture. - Bottles,
utensils, food containers, and everyday kitchen objects.

Foyer should include: - Shoe rack. - Console or small table. - Wall
art. - Main door and visible locking hardware.

Garage: - Must fit the intended sedan with believable clearance. -
Garage floor and ground-floor interior elevation differ; resolve the
elevation transition with walkable internal steps or a properly designed
ramp/transition. - Garage shutter must operate as a sectional overhead
door.

### First floor

Required spaces: - Stair landing and hallway on the RIGHT. - A window on
the left/south wall looking towards trees between neighbouring houses. -
Bathroom directly ahead from the hallway. - Main bedroom on the RIGHT. -
Workstation in the bedroom.

Hallway: - Hall runner. - Decorations. - Cabinet or small furniture. -
Window and light source.

Bathroom: - Toilet. - Basin. - Mirror. - Shower or bathtub. -
Partition/curtain. - Cabinets. - Towels and accessories. - Appropriate
tile/material detail.

Bedroom: - Double bed. - Bedside tables. - Wardrobe. - Bookshelf. -
Curtains. - Carpet. - Laundry basket. - Decor and ordinary personal
items.

Workstation: - Exactly **one large monitor**. - Keyboard and mouse. -
Desktop CPU tower **on top of the desk**, not underneath it. - Chair. -
Headset holder/headphones. - Books, papers, and accessories. - The
player sits and puts on headphones as part of the story.

### Second floor / attic

-   Smaller footprint than the lower floors.
-   Stairs lead to a small hallway.
-   One door on the RIGHT leads to one attic/storage room.
-   Storage racks, cardboard boxes, old household objects, containers,
    clothing, and dusty objects.
-   Two cupboards are adjacent around a corner:
    -   **Cupboard A:** on the wall shared with the staircase/hallway.
        Its door is slightly open. It contains the intruder's sleeping
        bag and belongings.
    -   **Cupboard B:** directly adjacent around the corner on the
        neighbouring RIGHT wall. Sam can enter, close the door, and
        observe through a small gap.
-   The cupboards are around the corner from one another, not opposite
    each other.
-   Cupboard A clear internal size: approximately 1.50 × 0.85 × 2.15 m.
-   Cupboard B clear internal size: approximately 1.10 × 0.95 × 2.15 m.
-   Sam's player capsule radius is approximately 0.30 m.
-   The doors should swing away from one another and not block each
    other.

### Staircase requirements

-   All three levels must be accessible.
-   The ground-floor staircase must have a clear, walkable approach; it
    must not begin directly against a wall in a way that forces the
    player to jump.
-   Switchback stairs must include a proper horizontal landing between
    flights.
-   Steps must have consistent rise/run and suitable headroom.
-   Add believable railings where appropriate.
-   Collision geometry must match the visible stairs and landings.
-   The player must be able to walk up and down without jumping,
    snagging, or falling through the structure.
-   Verify all floor transitions in the running game.

------------------------------------------------------------------------

## 8. Electrical and lighting system

There are eight switchboards:

  ID      Location
  ------- -----------------------------------
  SB-F    Foyer (also controls porch light)
  SB-LR   Living room
  SB-K    Kitchen
  SB-H2   First-floor hallway
  SB-BA   Bathroom
  SB-BR   Bedroom
  SB-H3   Second-floor hallway
  SB-AT   Attic

A central `HousePowerSystem.power_available: bool` controls house power.

### Normal operation

-   Each switchboard toggles its corresponding light.
-   Switches should be interactive and visibly respond.
-   Room lights should illuminate the correct room and should not leak
    through walls unnaturally.

### Blackout operation

-   When power is unavailable, all house lights turn off.
-   Switchboards remain clickable/interactive.
-   Switchboards display **\[NO POWER\]**.
-   The player's flashlight continues to function.
-   Do not fake a blackout by disabling all player interaction.

### Visual lighting direction

-   Dusk for the arrival scene.
-   Night for the final investigation.
-   Realistic, restrained lighting.
-   Use windows and practical lights to create believable illumination.
-   Avoid excessive bloom, pitch-black rooms with no readable
    navigation, or unrealistic light beams.
-   Optimize shadow casting for integrated graphics.

------------------------------------------------------------------------

## 9. Player, car, phone, and interactions

### Player

-   First-person controller.
-   WASD movement.
-   Mouse look.
-   E to interact.
-   F to toggle flashlight.
-   ESC for pause.
-   Additional developer/test controls may exist, but verify actual
    bindings in code and document them accurately.
-   Crouching or careful movement may be added for the final stealth
    section.
-   Do not make movement feel like a fast arcade shooter.

### Phone

-   Simple in-game phone interface.
-   SafeHome branding.
-   Readable motion alerts.
-   No need to simulate a complete smartphone operating system.
-   Phone interactions should be short and useful to the story.

### Car

The car should have: - Exterior body. - Interior dashboard. - Steering
wheel. - Seats. - Windshield and windows. - Mirrors. - Headlights. -
Doors. - Believable enter/exit/drive/park interactions. - Maya in the
passenger seat when required by the story.

### Interactions

-   Door handles and locks.
-   Main door deadbolt.
-   Sectional garage shutter.
-   Switchboards.
-   Fridge and selected kitchen objects.
-   TV and workstation interactions where required.
-   Flashlight.
-   Hiding in Cupboard B.
-   Car entry and driving.

Interactions should be consistent and readable. Avoid making every
decorative object interactable if it adds no value.

------------------------------------------------------------------------

## 10. Audio design

Audio is central to the horror experience.

Use: - Forest wind and night ambience. - Engine and tire sounds. - Car
doors. - Footsteps on different surfaces. - Door handles and
deadbolts. - Stair creaks. - Light switches. - Computer/workstation
sounds. - Phone notification sounds. - Room ambience. - Flashlight
interaction. - Attic and cupboard sounds. - Intruder footsteps and
movement.

Guidelines: - Use spatial audio where practical. - Footsteps should help
the player estimate the intruder's location. - Silence should be used
intentionally. - Avoid constant horror music. - Avoid random loud noises
that have no story or gameplay purpose. - Do not use a loud sting every
time something moves. - Audio cues must be fair: the player should be
able to interpret important sounds.

------------------------------------------------------------------------

## 11. Visual quality and asset direction

The target is realistic indie-horror presentation, not PS1/low-poly
cartoon graphics.

### Environment expectations

-   Believable furnished rooms.
-   Detailed architecture and interior surfaces.
-   Appropriate furniture scale and placement.
-   Realistic materials: wood, plaster, paint, tile, glass, fabric,
    metal, etc.
-   Natural-looking trees, bushes, and vegetation.
-   Properly fitted doors, windows, stairs, and trim.
-   Lived-in details without cluttering every surface.

### Asset rules

-   Prefer suitable, well-made 3D models for visible furniture and
    props.
-   Use Poly Haven, AmbientCG, properly licensed Sketchfab assets, and
    other reputable sources where suitable.
-   Verify the licence of each asset individually. "Free" does not
    automatically mean unrestricted commercial use.
-   GLB/GLTF compatibility must be tested in Panda3D; successful file
    parsing does not guarantee correct materials, textures, animations,
    scale, orientation, or collisions.
-   Calibrate imported models:
    -   measure bounds,
    -   normalize scale,
    -   correct pivot/origin where needed,
    -   align to floor or target surface,
    -   verify rotation,
    -   check intersections and room fit.
-   Avoid using a single generic object for several unrelated props.
-   Do not leave visible wireframe-looking furniture or untextured
    placeholder blocks in the final environment.
-   Use custom Blender geometry where suitable models are unavailable.

### Performance target

The developer machine has: - Windows 11. - AMD Ryzen 7 7730U. - 16 GB
RAM. - Integrated Radeon graphics. - No dedicated gaming GPU.

The current project has shown low performance in some visual tests
(roughly 13--21 FPS in earlier screenshots). Treat performance as a
major issue to measure and improve.

Guidelines: - Use 1K--2K textures where appropriate. - Reduce
unnecessary draw calls and material changes. - Use sensible
visibility/culling and level-of-detail strategies. - Limit expensive
dynamic shadows and lights. - Avoid loading unnecessary high-poly
assets. - Keep memory use reasonable. - Measure FPS in the actual
running game after visual changes. - Do not claim performance is fixed
without a measured runtime result.

------------------------------------------------------------------------

## 12. Technical stack and project conventions

-   Python.
-   Panda3D.
-   `panda3d-gltf` for GLB/GLTF loading where appropriate.
-   Panda3D Bullet for physics/collision where appropriate.
-   `panda3d-simplepbr` where suitable.
-   Blender may be used for modelling, scene assembly, and asset
    preparation.
-   Keep the existing project structure unless inspection shows a clear
    reason to adjust it.

Previously reported project location:

`C:\Users\virat\OneDrive\Desktop\Projects\Game`

Previously reported files/modules include: - `game.py` -
`requirements.txt` - `README.md` - `ASSET_CATALOG.md` - `GEMINI.md` -
`Game Design Document (GDD).txt` - `config/settings.py` -
`core/game_manager.py` - `core/scene_manager.py` -
`core/input_manager.py` - `core/audio_manager.py` -
`core/save_manager.py` - `player/controller.py` - `player/camera.py` -
`player/interaction.py` - `player/flashlight.py` -
`systems/door_system.py` - `ui/hud.py` -
`episodes/episode_01/episode.py` -
`episodes/episode_01/house_builder.py` -
`environments/house/house_exterior.py` -
`environments/house/house_interior.py` -
`tools/fetch_polyhaven_assets.py` - `tools/asset_pipeline.py`

These paths are historical context, **not a guarantee that every file
still exists or is current**. Inspect the repository first.

------------------------------------------------------------------------

## 13. Development history and known issues to verify

Earlier phases reportedly implemented: - Panda3D foundation and
first-person controller. - Flashlight, doors, HUD, and basic house
geometry. - A three-level house blueprint. - World road and forest-road
layout. - Eight switchboards and central power system. - Blackout test
behaviour. - Asset import and placement utilities. - A GLB inspection
utility.

However, several issues were reported during actual playtesting. Verify
whether each has been fixed in the current repository:

1.  Driveway extended into or overlapped the road.
2.  Garage was too small.
3.  Garage door behaved like a hinged door instead of an overhead
    sectional shutter.
4.  Ground-floor staircase approach was blocked by a wall and required
    jumping.
5.  Switchback stairs lacked a proper horizontal landing.
6.  Only two floors appeared accessible; the first floor was missing or
    inaccessible.
7.  Some imported models were too few, misplaced, incorrectly scaled, or
    incorrectly oriented.
8.  Several key visible objects were still primitive geometry, including
    earlier versions of the sofa, kitchen counter, bed, office chair,
    monitor, CPU tower, and headset stand.
9.  Trees and neighbouring houses were previously assembled from simple
    boxes.
10. Some imported GLTF models failed to load through the asset pipeline.
    A loader/path fallback and more detailed audit logging were
    reportedly added, but the latest successful audit result is not
    established here.
11. Earlier runtime screenshots showed sparse rooms, incomplete
    kitchen/workstation details, and low FPS.
12. A generated `home.glb` was inspected and found to be a single
    untextured mesh with no materials or textures. Its Panda3D bounds
    were extremely large (hundreds of metres), so it should **not** be
    integrated blindly. Reinspect and visually validate any replacement
    house model before using it.

Do not assume these historical issues remain or are fixed. Check the
current code and run the game.

------------------------------------------------------------------------

## 14. Testing and acceptance criteria

A feature is not complete merely because its code exists.

### Required runtime checks

-   Game launches cleanly.
-   Mouse look and player movement work.
-   Player can walk through all three floors without jumping.
-   Stairs, landings, doors, and collision geometry work.
-   Garage fits the car.
-   Garage shutter follows an overhead sectional motion.
-   Driveway joins the road correctly.
-   Three houses and forest-side environment are correctly positioned.
-   Forest-road headlights illuminate nearby scenery.
-   Main door locking/unlocking works.
-   All eight switchboards work under normal power.
-   Blackout disables house lights but leaves switches interactive and
    flashlight working.
-   Fridge can be closed during the ordinary evening and is later found
    open during the final investigation.
-   SafeHome alerts appear at the intended story moments, without
    duplicate alerts.
-   Cupboard A and Cupboard B are correctly positioned around the
    corner.
-   Sam can enter and exit Cupboard B.
-   Intruder search behaviour works and does not teleport or detect the
    player unfairly.
-   Player can move between hiding places/rooms and reach the main
    entrance.
-   Maya remains in the car during the final house search.
-   Sam can reach the car and complete the escape.
-   Audio cues help communicate movement and location.
-   Performance is measured on the target laptop.

### Evidence standards

For each development phase, report: - Files inspected. - Files
changed. - Assets added/removed and their licences. - Static checks
performed. - Runtime checks performed. - Actual screenshots captured, if
any. - Known remaining issues. - FPS and test conditions where
performance is discussed.

If the agent cannot launch Panda3D or capture screenshots in its
environment, say so clearly and provide exact local test steps for the
user. Do not imply that runtime verification occurred.

------------------------------------------------------------------------

## 15. Suggested implementation order

Do not attempt to rebuild the whole game in one unreviewable change. A
sensible order is:

1.  **Repository audit:** inspect current files, scene flow,
    architecture, assets, and known issues.
2.  **World/architecture validation:** fix house dimensions, floor
    access, staircases, driveway, garage, doors, and collision.
3.  **Visual environment pass:** replace important visible placeholders
    with calibrated, appropriate assets; finish the living room,
    kitchen, bedroom/workstation, bathroom, attic, and exterior.
4.  **Performance pass:** measure FPS, identify expensive systems,
    optimize without destroying visual quality.
5.  **Story interaction pass:** implement grocery routine, fridge state
    continuity, SafeHome notifications, door/room state changes, and
    scene transitions.
6.  **Final stealth sequence:** implement the intruder's discovery of
    disturbed belongings, attic hiding, house search, sound-based
    awareness, and player-controlled escape.
7.  **Audio and polish:** spatial footsteps, doors, switches, ambience,
    lighting, and restrained tension.
8.  **Full playthrough validation:** test the entire story in order and
    verify continuity.

Do not start by adding complex AI behaviour if the house layout,
collision, and basic navigation are still unreliable.

------------------------------------------------------------------------

## 16. What the AI agent must preserve

The following are high-priority design requirements:

-   The game remains **6TWELVE**.
-   It remains a first-person realistic psychological horror/thriller.
-   It remains Python + Panda3D.
-   The story uses the same house, road, and car across the relevant
    scenes.
-   The house has three accessible levels.
-   The intruder is human, not supernatural.
-   The attic contains evidence of the intruder's stay.
-   Cupboard A contains the intruder's sleeping bag and belongings.
-   Cupboard B is around the corner and is Sam's hiding place.
-   The intruder notices his belongings have been disturbed, then
    searches the house.
-   Sam must avoid being caught and reach the car where Maya is waiting.
-   The final escape is player-controlled and based on stealth, not an
    immediate automatic chase.
-   The fridge is closed by Sam in the ordinary evening scene and found
    open later during the final investigation; Sam closes it again.
- The Door Slam is part of the main story as Scene 3.
-   Never claim a feature is tested unless it has actually been tested.

## 17. First task for a new AI agent

Before changing code, do the following:

1.  Inspect the current repository structure.
2.  Read the existing GDD, blueprint, world layout, scene flow,
    development status, and asset catalogue if present.
3.  Identify which requirements in this document are already
    implemented, partially implemented, missing, or contradicted by the
    current project.
4.  Run the existing game and asset audit if the environment allows it.
5.  Provide a concise gap analysis with:
    -   current state,
    -   critical blockers,
    -   visual/asset gaps,
    -   gameplay gaps,
    -   performance risks,
    -   proposed implementation phases.
6.  **Do not begin a large rewrite until the project owner has reviewed
    the gap analysis.**

This document is the design handoff. The current repository is the
evidence of what has actually been built.
