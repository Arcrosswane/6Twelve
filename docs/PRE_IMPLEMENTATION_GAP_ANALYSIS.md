# Pre-implementation gap analysis

## Authority and scope

The owner-provided [master brief](6TWELVE_Master_Game_Design_Brief.md) governs this review. Existing GDD, blueprint, world layout and scene flow remain useful references. Their older story decisions require reconciliation before implementation. No source code or original assets were changed in this review.

## Current state

| Area | Assessment | Evidence and next validation |
|---|---|---|
| Engine and structure | Implemented | Python/Panda3D, Bullet controller, modular systems and episode director are present. Preserve them. |
| World and house | Partial | World roads and a three-level blueprint builder exist. Walkability, stairs, garage clearance, shutter motion and driveway joins need a complete in-game traversal. |
| Lighting | Partial | Eight switchboard design and central power system exist. Verify room boundaries, blackout timing and outside light leakage visually. |
| Phone and story | Partial | Story director and SafeHome UI exist. Boot test showed alert display and dismissal. The captured phone extends past the right edge and the Maya heading contains malformed glyphs. Check all three alert timings. |
| Character assets | Partial | Sam, Maya and the intruder have original FBX files and runtime GLBs with manifests. Available clips differ by character. Confirm poses and alignment in the active scene. |
| Environment art | Partial | Asset files load, but load success does not establish material quality or room fit. Review furniture, exterior vegetation, surfaces and placement in context. |
| Daily routine | Needs verification | Confirm grocery handling, workstation/headphone interaction and the fridge being closed initially and open on return. |
| Final sequence | Needs reconciliation | Existing story flow includes a scripted escape sequence. The master calls for a longer, player-controlled conclusion. Preserve story continuity and review the implementation scope before changing it. |
| Audio | Partial | Audio manager and generated sounds exist. A complete spatial listening pass and licensing review remain. |
| Performance | Unverified | Earlier spot readings are not a target-hardware benchmark. Measure frame times and memory across representative scenes on the target laptop. |

## Checks performed

- Read the master brief and inspected the existing GDD, blueprint, world layout, scene flow, development status, asset catalogue, implementation plan and character report.
- Inspected the project tree, story and house entry points, character manifests and asset audit utility.
- Ran tools/audit_assets.py with the project virtual environment. Result 27 discovered, 27 loaded, 0 failed. This covers model loading, including glTF structure checks where applicable, and does not validate visual placement or licences.
- Ran tools/qa_boot_test.py using offscreen rendering. The game booted in scene 1, the first alert appeared and phone dismissal returned false for visibility. Screenshots are in qa_out/boot. The alert-detail image shows phone cropping and malformed text.
- No full manual playthrough, target-hardware FPS benchmark or comprehensive visual review was performed. Boot emitted framebuffer and font warnings.

## Document conflicts

- SCENE_FLOW.md describes an older five-scene sequence with a forced discovery and immediate escape. The master calls for player-controlled escape and one return alert.
- The older GDD contains alternative story events, lighting assumptions and scene descriptions. The master specifies a power failure after entry and a restrained ending.
- The optional door-slam epilogue remains undecided. Do not implement it as an accepted ending.
- The asset catalogue contains historical selection and missing labels. Reconcile those labels against files actually present and record unverified licences individually.

## Proposed phases

1. Validate the shared world in play. Record stairs, doors, garage, driveway, floor access and the three-step entrance.
2. Review visual placement and materials room by room. Correct phone readability and clipping. Record asset provenance and remaining gaps.
3. Measure baseline performance on the target laptop. Prioritize expensive rendering work using measured results.
4. Reconcile narrative continuity and ordinary interactions, including grocery and fridge states, alerts and Maya's location.
5. Review the final sequence against the master and validate player-controlled progression and escape without changing the established world.
6. Polish spatial audio and lighting, then complete a full playthrough with screenshots and a performance report.

Implementation awaits the owner's next instruction.
