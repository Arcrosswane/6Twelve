# 6TWELVE — World Layout & Environmental Blueprint

> **Coordinate System:** Panda3D right-handed, **Z-up** (1 unit = 1 meter).
> **Compass Convention:** Driving from the Forest Road **North (+Y)** toward the Residential Area.
> - **LEFT side** of the residential road = **West (`-X`)**.
> - **RIGHT side** of the residential road = **East (`+X`)**.
> **Continuity Rule:** This is **one single persistent world** reused across Scenes 1–5. Trees, houses, roads, driveways, and props never swap into unrelated maps.

---

## 1. High-Level Top-Down World Map

```text
                        +Y (North — Road continues into deep forest)
                                    |     |
                         Tree Wall  |  R  |  Dense Forest
                                    |  E  |
   ┌─────────────────┐              |  S  |  *  *  *  *  *  *
   │ Neighbor House  │   Driveway   |  I  |   *  Bushes  *  *
   │ North (Lot 3)   │══════════════|  D  |  *   Dense    *
   │ X: -22..-10     │              |  E  |    Pines &    *
   │ Y: +22..+34     │              |  N  |   Understory
   └─────────────────┘              |  T  |  *  *  *  *  *  *
      * Trees / Buffer *            |  I  |
   ┌────────────────────────┐       |  A  |  *  *  *  *  *  *
   │ OUR HOUSE (Middle Lot) │ Drive |  L  |    Dense Forest
   │ Attached Garage (South)│═══════|     |   (No streetlights)
   │ X: -18..-5  Y: -6..+6  │       |  R  |  *  *  *  *  *  *
   └────────────────────────┘       |  O  |
      * Trees / Buffer *            |  A  |  *  *  *  *  *  *
   ┌─────────────────┐              |  D  |    Dense Forest
   │ Neighbor House  │   Driveway   |     |  *  *  *  *  *  *
   │ South (Lot 1)   │══════════════|     |
   │ X: -22..-10     │              |  X  |
   │ Y: -34..-22     │              | = 0 |
   └─────────────────┘              |     |
                                    |     |
                         (Y = -48)  |     \   <-- Road Junction (gentle curve)
                                           \
                                            \   SEPARATE FOREST ROAD
                                             \  (Dense trees BOTH sides, curves,
                                              \  NO streetlights, extends ~260m)
                                               \
                                           (Y = -310, X = +45) Scene 1 Start
```

---

## 2. Road Network Dimensions

| Road Segment | Centerline / Path | Width | Shoulder | Streetlights | Surface |
|---|---|---|---|---|---|
| **Forest Road** (Scene 1 opening) | `(-45..0)` curved spline from `Y = -310` to junction `Y = -48` | `6.0 m` (2-lane rural asphalt) | `1.5 m` gravel each side | **NONE** (pitch dark at night) | Worn asphalt, damp patches, fallen leaves |
| **Road Junction** | Connects Forest Road into Residential Road at `X = 0, Y = -48` | Flared `9.0 m` radius | `1.5 m` gravel | **NONE** | Blended asphalt apron |
| **Residential Road** (Scenes 2, 4, 5) | Straight north-south along `X = 0`, `Y = -48` to `Y = +90` | `6.4 m` | `1.2 m` grass/gravel | **NONE in final night scene** (dusk natural light in Scene 2) | Rural suburban asphalt |
| **Our Driveway** | Connects Residential Road (`X = 0`) straight to **Attached Garage** on the **right-front corner** of Our House | `3.8 m` | Grass lawn border | None | Weathered concrete |
| **Neighbor Driveways** | Lot 1 (`Y = -28`), Lot 3 (`Y = +28`) | `3.4 m` | Hedge border | None | Concrete / gravel |

> **Why curved Forest Road?** The Master Spec requires curves and depth so Scene 1 never looks like a straight tunnel ending at a flat tree wall. Using a gentle S-curve (`~260 m` long) gives ~25–35 seconds of believable night driving at ~8–10 m/s with car headlights continuously sweeping across dark pine trunks and roadside bushes.

---

## 3. Property Layout (Left Side of Road = West `-X`)

| Property | Footprint (X, Y) | Visual Identity (Distinct — NOT Clones) | Buffer Trees |
|---|---|---|---|
| **Neighbor House South (Lot 1)** | `X: -22..-10`, `Y: -34..-22` | 2-story pale-clapboard ranch/colonial, hip roof, detached mailbox | Dense pine/hedge screen between `Y = -22..-8` |
| **OUR HOUSE — Middle Lot (Lot 2)** | World anchor `(-8.0, +7.0, 0.0)`, heading `H = -90°` (`14.0 m W × 10.0 m D` per [HOUSE_BLUEPRINT.md](HOUSE_BLUEPRINT.md)) | **3-story brick & siding suburban family home**, pitched gable roof, **raised front porch (`+0.54 m`) with 3 visible steps**, attached garage on right-front corner (`Z = 0.00 m`) with driveway straight to `X = 0` | Trees along north (`Y = +8..+22`) & south (`Y = -20..-8`) property lines — visible through 1st-floor `Hall` window(s) |
| **Neighbor House North (Lot 3)** | `X: -22..-10`, `Y: +22..+34` | 2-story dark-green/grey siding gable home, front dormer window | Dense pine/shrub line between `Y = +8..+22` |

### Right Side of Residential Road (`+X`, East)
- Continuous **dense mixed forest** from `X = +4.5` out to `X = +65`.
- Uneven terrain ridges (`+0.3 m` to `+2.2 m` rolling forest floor).
- Varied multi-species pine/birch silhouettes (randomized scale, lean, yaw, bark tone, crown height) plus dense understory bushes and grass tufts.

---

## 4. Optimization Strategy (AMD Ryzen 7 7730U / 16 GB RAM / Integrated Radeon)
- **Chunked/instanced trees:** Reuse 3–4 distinct low-to-mid poly tree `.glb` archetypes with randomized transform/colorScale instead of loading 200 unique meshes.
- **Distance culling & fog:** Fog starts hiding deep forest geometry beyond `45–60 m` at night (`80–110 m` at dusk).
- **Neighbor houses:** Exterior shells only (zero wasted interior geometry).
- **Shadow budget:** Keep real-time shadows off for deep forest; enable shadows only on primary key light / flashlight if FPS remains ≥ 45 FPS locally.
- **Texture sizing:** `1K` max for props/foliage, `1K–2K` for hero house walls/floors/road.
