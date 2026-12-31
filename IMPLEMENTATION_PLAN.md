# 6TWELVE implementation plan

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


## Door Slam integration status

The new playable public Scene 3 is implemented on the existing house. Scene 2
now opens with groceries in an animated rear trunk, then collects and stores
them before Sam goes to the couch. Scene 3 returns Sam to the workstation
before the existing alert scene. The offscreen regression test
in tools/qa_door_slam.py verifies both stair flights, all three room checks,
the couch return, TV playback and the following scene transition.

## Existing foundation retained

- Panda3D application and Bullet player controller.
- Persistent residential and forest road geometry.
- Three-floor house builder, stairs, garage shutter, furnishings, room lights, and eight switchboards.
- Existing door, sedan, flashlight, lighting, and save systems.

## Delivery sequence

1. **Project audit and architecture:** inspect entry point, scene lifecycle, movement, interaction, environment, and house systems. Preserve existing modules.
2. **World and house:** validate the shared road and house layout, then correct inaccessible geometry and room furnishing gaps.
3. **Narrative foundation:** integrate the six-scene story sequence on one persistent world, with readable SafeHome alerts and scene-specific lighting.
4. **Interactions:** add workstation, lock/deadbolt, vehicle entry and exit, hiding, and story-aware door behavior.
5. **Characters and final sequence:** add Maya and the ordinary intruder with restrained movement and the attic discovery/escape progression.
6. **Audio and polish:** add licensed or original sound assets, spatial playback, pause/settings, visual polish, and performance tuning.
7. **Validation:** launch and play from the opening drive through the ending on the target Windows setup; record any unverified behavior.

## Implemented in this pass

- Added a SafeHome notification system with timed display on the held phone and optional notification SFX.
- Added a `StoryDirector` for the opening drive, first alert, arrival, workstation repeat alert, departure setup, and nighttime return/blackout.
- Connected the director to the game loop and changed startup from the test-room preset to the forest-road opening.
- Hid the debug HUD by default and kept test/debug controls available for development.
- Replaced the screen-level phone popup with a camera-held 3D handset on the right side of view. Each SafeHome alert or Maya text automatically raises it beside the steering wheel; its white screen stays readable without a phone key.
- Added a short original two-note notification chime and a brief handset raise animation.
- Locked head movement to the windshield view only while Sam is inside the car. The first alert arrives after five seconds and tilts the in-car view toward the phone; after exiting, a single screen tap dismisses the phone and normal head movement resumes.
- Increased sedan acceleration and top speed, with braking and coasting so W/S remain responsive rather than setting a fixed instant velocity.
- Strengthened the flashlight beam and added a camera-held torch model that appears with the light outside the car.
- Added a Blender-authored home decor GLB with patterned woven rugs, pleated window curtains, modeled potted plants, framed landscape art, and a table-lamp/books vignette; attached it to the active interactive house without replacing its collision or switchboards.
- Replaced the flashlight placeholder with a Blender-made aluminum torch, visible lens and LED, textured grip, side switch, and modeled hand. Its spotlight casts a 1024px shadow map so walls occlude the beam.
- Connected front-door lock prompts, a same-car return drive, attic evidence props, and enter/exit behavior for the existing Cupboard B.
- Kept the interactive Blueprint house active because the Blender shell does not yet provide story-connected doors or switchboards.

## Remaining work

The project is not yet the complete experience described in the master specification. The current story layer does not yet implement a Maya character model, reliable car entry interaction, workstation sit/headphone animation, an intruder character and search behavior, the escape sequence, emergency call ending, pause/settings UI, or finished spatial soundscape. The structural house shell still uses interactive greybox architecture, though the furnished rooms now include a Blender-made decor pass and the player visibly holds a detailed torch. The Blender house shell is not active because it has no connected interactive doors or switchboards. These are the next implementation stages, not completed features.

## Validation status

The Python modules compile, story/episode imports pass, and an offscreen Panda3D render visibly verified the phone body, white screen, SafeHome layout, automatic raise, and tap-to-open/dismiss behavior. The notification chime and car acceleration/braking checks passed. The asset audit now loads all 25 discovered models, including the Blender-made cozy decor and held flashlight GLBs; edited Python modules compile. Full end-to-end playthrough remains unverified.
