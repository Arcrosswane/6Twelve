# 6TWELVE — Six-Scene Gameplay Flow

> **Strict Rule:** Exactly **six main scenes**, executed in order. All scenes reuse the **exact same persistent world** (`WORLD_LAYOUT.md`) and **exact same three-story house** (`HOUSE_BLUEPRINT.md`).

---

## Scene Transition Overview

```text
Scene 1 - Forest Road -> Scene 2 - Arriving Home
Scene 2 - Arrive -> open rear trunk with E -> collect groceries -> store -> couch
Scene 3 - The Door Slam -> investigate upstairs -> return to couch
           -> get up -> workstation and headphones
Scene 4 - Something Isn't Right -> check front door -> return to workstation
Scene 5 - Leaving The House -> lock door -> drive away
Scene 6 - The House Is Not Safe -> existing ending
```

---

## Scene-by-Scene Breakdown

### Scene 1 — The Forest Road
- **Time / Weather:** Night. Pitch dark beyond headlights. **No streetlights.** Optional light wind/rain.
- **House Power:** N/A (driving away from residential area).
- **Phone Alert #1:** SafeHome Security notification — *"Motion detected — 1st Floor Hallway."*
- **Player Control:** Full car steering/driving along the curved ~260 m forest road. Phone readable at any time.
- **Prohibitions:** No intruder reveal, no supernatural events.

### Scene 2 — Arriving Home
- **Time / Weather:** **Dusk** (normal slightly dim evening — NOT morning, NOT pitch night). House clearly visible without artificial lights.
- **House Power:** **NORMAL** (all 8 switchboards work individually).
- **Key Steps:**
  1. Reach the residential road and drive into the attached garage.
  2. Exit the car, go to the rear trunk and press E to open it. Press E again to collect the grocery bags.
  3. Walk up exactly three entrance steps. Unlock the main door and enter.
  4. Carry the groceries to the kitchen, use E at the fridge to store them, then close the fridge.
  5. Sit on the living-room couch to begin Scene 3.

### Scene 3 - The Door Slam
- After putting groceries away, return to the living-room couch and watch television.
- A loud door-closing sound comes from upstairs. The television keeps playing.
- Press E to get up, walk upstairs and look around the hallway, bedroom and bathroom.
- Press E in each room to inspect it. Nothing unusual appears.
- Return to the couch, sit down and resume watching. Press E to get up and continue to the first-floor workstation. Interacting there starts the existing next scene.
- No door moves during the sound. No character, jumpscare or additional alert appears.

### Scene 4 - Something Isn't Right
- **Time / Weather:** Evening.
- **House Power:** **NORMAL**.
- **Phone Alert #2:** *"Motion detected — 1st Floor Hallway."*
- **Key Steps:** Leave workstation → exit bedroom → walk downstairs → check main door (**still locked**) → return upstairs to workstation → resume working → **cut to Scene 5**.
- **Goal:** Quiet suspicion only. No obvious reveal yet.

### Scene 5 — Leaving The House
- **Time / Weather:** Evening.
- **House Power:** **NORMAL**.
- **Key Steps:**
  1. Finish at workstation → downstairs → reach main entrance.
  2. **VISIBLY lock the main door** (animated deadbolt/key action — never hidden off-screen).
  3. Exit down 3 steps → **Maya is already waiting inside the car passenger seat**.
  4. Sam enters driver seat → drives away down the residential road → **cut to Scene 6**.

### Scene 6 — The House Is Not Safe
- **Time / Weather:** **Night** (pitch-black forest, no streetlights, headlights & flashlight drive illumination).
- **House Power:** **BLACKOUT** (all 8 switchboards click when interacted with, **zero light produced**; flashlight works normally).
- **Part A — The Open Door:** Returning with Maya, **Phone Alert #3** arrives. Sam parks, exits (Maya stays inside car), climbs 3 steps, sees the **main door WIDE OPEN**.
- **Part B — Entering:** Sam turns on flashlight, tries foyer switchboard → nothing. Confirms power is out.
- **Part C — Room-by-Room Search:** Required exploration checklist (cannot skip with cutscene):
  1. Entrance / Foyer
  2. Living Room
  3. Kitchen
  4. Ground-floor areas
  5. Second-floor Hallway
  6. Bathroom
  7. Main Bedroom
  8. Third-floor Hallway
  9. Attic / Storage Room
- **Part D — Attic Discovery:** Open slightly-ajar **Cupboard A** → reveal used sleeping bag, clothes, wrappers, empty bottles, charger.
- **Part E — Hiding:** Enter adjacent **Cupboard B** → pull door nearly shut (peek through narrow gap) → ordinary-looking **human intruder** enters attic, notices disturbed sleeping bag, searches, eventually discovers Sam.
- **Part F — Escape:** Brief escape window → throw open Cupboard B door → push past intruder → sprint downstairs → out front door → down 3 steps → into car with Maya → drive away.
- **Part G — Ending:** Cut to pure black screen with understated text explaining Sam and Maya escaped and called 911. No extra monster reveal.
