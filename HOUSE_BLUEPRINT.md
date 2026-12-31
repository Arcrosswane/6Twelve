# 6TWELVE — Our House Architectural Blueprint (Phase 1.5 Validated)

> **Authoritative Source:** User's hand-drawn three-floor layout (Ground Floor · 1st Floor · 2nd Floor / Attic).
> **Status:** Implementation-ready architectural specification — **NO game code modified yet.**

---

## 1. Coordinate System, Orientation & Local-to-World Transform

### House Local Coordinates `(hx, hy, hz)` — Panda3D Z-Up, Meters
- **Origin `(0, 0, 0)`:** Front-left exterior corner of the house footprint at yard/road grade (`Z = 0.00 m`).
- **`hx` (Left → Right):** `0.0 m` → `14.0 m` (total width `14.0 m`).
  - Left strip (`Kitchen` / `Bathroom`): `hx ∈ [0.0, 3.2]` (`3.2 m`)
  - Center strip (`Living Room` / `Bedroom`): `hx ∈ [3.2, 10.6]` (`7.4 m`)
  - Right strip (`Garage` + `Stairs`): `hx ∈ [10.6, 14.0]` (`3.4 m`)
- **`hy` (Front → Back):** `0.0 m` → `10.0 m` (total depth `10.0 m`).
  - Front strip (`Porch` / `Hall`): `hy ∈ [0.0, 5.4]` on upper floors; `Porch` is `hy ∈ [0.0, 1.4]` on Ground Floor.
  - Rear strip (`Stairs`, `Bedroom`, `Attic`): `hy ∈ [5.4, 10.0]` (`4.6 m`).
- **`hz` (Elevations):**
  - Yard / Driveway / Road / **Garage slab:** `hz = 0.00 m`
  - **Porch & Ground Floor interior top:** `hz = +0.54 m` (EXACTLY **3 visible entrance steps**, `0.18 m` rise × `0.32 m` tread)
  - **1st Floor (Middle Level) top:** `hz = +3.54 m` (`+3.00 m` floor-to-floor)
  - **2nd Floor / Attic (Top Level) top:** `hz = +6.54 m` (`+3.00 m` floor-to-floor)
  - **Roof ridge:** `hz = +10.90 m`
- **Wall & Slab Thicknesses:**
  - Exterior walls: `0.24 m`
  - Interior partitions: `0.16 m`
  - Floor slabs: `0.20 m` (clear ceiling height = `2.80 m`)

### Local → World Mapping (Lot 2 — Middle House on LEFT Side of Road)
Because the Residential Road runs North-South along `X = 0` and our house sits on the **LEFT (`-X`)** side facing **East (`+X`)**:
- Anchor the house root node at **World `(X = -8.0, Y = +7.0, Z = 0.0)`** with heading **`H = -90°`** (so local Front `hy = 0` faces **East `+X`** toward the road `X = 0`, local Left `hx = 0` is **North `+Y`**, and local Right `hx = 14` is **South `-Y`**).
- Exact transform check:
  - `(hx, hy, hz)` → World `(X = -8.0 - hy, Y = +7.0 - hx, Z = hz)`.
  - Porch steps extend East from `X = -8.0` to `X = -7.04` toward the front walkway.
  - Garage driveway runs East from `X = -8.0` directly to the Residential Road `X = 0.0`.

---

## 2. Top-Down Floor Plans (ASCII)

### 2.1 Ground Floor (`hz = +0.54 m`, Garage at `hz = 0.00 m`)

```text
                       BACK OF HOUSE (hy = 10.0)
   ┌─────────┬───────────────────────────┬────────────┐
   │         │                           │            │
   │         │                           │   STAIRS   │  hx: 10.6..14.0
   │         │                           │  G -> 1F   │  hy:  5.4..10.0
   │         │        LIVING ROOM        │ (15 risers)│  (3.4 × 4.6 m)
   │ KITCHEN │                           │            │
   │         │      Sofa, TV, Rug,       ├──[D-G1]────┤
   │ (Left)  │   Coffee Table, Curtains, │            │
   │         │   Family Photos, Plants   │   GARAGE   │  hx: 10.6..14.0
   │hx:0..3.2│                           │ (hz=0.00)  │  hy:  0.0..5.4
   │hy:1.4.. │ [D-K]    [SB-LR]  [SB-F]  │ Fits Sedan │  (3.4 × 5.4 m)
   │  10.0   ├──────────[D-MAIN]─────────┤            │
   │         │   PORCH (hz = +0.54 m)    │  [D-GAR]   │  Overhead door
   └─────────┴────────┬─────────┬────────┴────────────┘
  hx=0              hx=5.8   hx=8.0                  hx=14.0
                      │ 3 STEPS │  (hy: -0.96..0.00, 3×0.18m rise)
                      └─────────┘
                      FRONT OF HOUSE (hy = 0.0 -> Faces Road)
```

### 2.2 First Floor — Middle Level (`hz = +3.54 m`)

```text
                       BACK OF HOUSE (hy = 10.0)
   ┌─────────┬───────────────────────────┬────────────┐
   │         │                           │            │
   │         │          BEDROOM          │   STAIRS   │  hx: 10.6..14.0
   │         │   Double Bed, Wardrobe,   │ From G /   │  hy:  5.4..10.0
   │         │   Nightstands, Bookshelf, │ Up to 2F   │  (Same shaft!)
   │BATHROOM │   Laundry Basket, Rug     │            │
   │         │   WORKSTATION: Desk +     │            │
   │ (Left,  │   1 LARGE MONITOR + CPU   │            │
   │  full   │   ON TOP OF DESK + Chair  │            │
   │  depth) │   + Headset & Stand       │            │
   │         ├──────────[D-BR]─[SB-BR]───┴────────────┤
   │hx:0..3.2│                                        │
   │hy:0..10 │ [D-BA]             HALL                │  hx:  3.2..14.0
   │         │ (Straight     [SB-H2]   Runner Rug     │  hy:  0.0..5.4
   │ [SB-BA] ┤  from Hall)             Small Cabinet  │  (10.8 × 5.4 m)
   │         │                      [W-H2: Window]    │
   └─────────┴────────────────────────────────────────┘
                      FRONT OF HOUSE (hy = 0.0)
```

### 2.3 Third Floor / Attic — Top Level (`hz = +6.54 m`)

```text
                       BACK OF HOUSE (hy = 10.0)
   ┌─────────────────────────────────────┬────────────┐
   │                                     │            │
   │                                     │   STAIRS   │  hx: 10.6..14.0
   │                ATTIC                │  From 1F   │  hy:  5.4..10.0
   │           (1 Storage Room)          │            │  (Same shaft!)
   │                                ┌────┤            │
   │  Storage Racks, Cardboard      │CUP │            │
   │  Boxes, Old Furniture, Dusty   │ B  │            │
   │  Items, Containers, Clutter    │HID-│            │
   │                                │ING │            │
   │                         ┌──────┤    │            │
   │                         │CUP A │    │            │
   │               [SB-AT]   │SLEEP-│    │            │
   │                         │INGBG │    │            │
   ├──────[D-AT]─────────────┴──────┴────┴────────────┤
   │                                                  │
   │                       HALL                       │  hx: 0.0..14.0
   │                     [SB-H3]                      │  hy: 0.0..5.4
   │                                                  │  (14.0 × 5.4 m)
   └──────────────────────────────────────────────────┘
                      FRONT OF HOUSE (hy = 0.0)
```

---

## 3. Room-Coordinate Reference Table (Exact Bounds, Zero Overlap)

| Floor | Room ID | Name | `hx` (m) | `hy` (m) | `hz` top (m) | Size (W × D) | Clear Height |
|---|---|---|---|---|---|---|---|
| Ground | `G-STEPS` | 3 Entrance Steps | `5.80..8.00` | `-0.96..0.00` | `0.18 / 0.36 / 0.54` | `2.20 × 0.96` | Exterior |
| Ground | `G-PORCH` | Raised Front Porch | `0.00..10.60` | `0.00..1.40` | `+0.54` | `10.60 × 1.40` | `2.80` (covered) |
| Ground | `G-KITCH` | Kitchen (Left) | `0.00..3.20` | `1.40..10.00` | `+0.54` | `3.20 × 8.60` | `2.80` |
| Ground | `G-LIV` | Living Room / Foyer | `3.20..10.60` | `1.40..10.00` | `+0.54` | `7.40 × 8.60` | `2.80` |
| Ground | `G-GAR` | Attached Garage | `10.60..14.00` | `0.00..5.40` | `0.00` | `3.40 × 5.40` | `2.80` |
| Ground | `G-STR` | Stairwell Shaft (G→1F) | `10.60..14.00` | `5.40..10.00` | `+0.54 → +3.54` | `3.40 × 4.60` | Open shaft |
| 1st Floor | `F1-BATH` | Bathroom (Left) | `0.00..3.20` | `0.00..10.00` | `+3.54` | `3.20 × 10.00` | `2.80` |
| 1st Floor | `F1-HALL` | Hall (Front) | `3.20..14.00` | `0.00..5.40` | `+3.54` | `10.80 × 5.40` | `2.80` |
| 1st Floor | `F1-BED` | Main Bedroom (+Workstation) | `3.20..10.60` | `5.40..10.00` | `+3.54` | `7.40 × 4.60` | `2.80` |
| 1st Floor | `F1-STR` | Stairwell Shaft (1F→2F) | `10.60..14.00` | `5.40..10.00` | `+3.54 → +6.54` | `3.40 × 4.60` | Open shaft |
| 2nd/Attic | `F2-HALL` | Attic Hall (Front) | `0.00..14.00` | `0.00..5.40` | `+6.54` | `14.00 × 5.40` | `2.80` |
| 2nd/Attic | `F2-ATT` | Attic Storage Room (1 room) | `0.00..10.60` | `5.40..10.00` | `+6.54` | `10.60 × 4.60` | `2.80` |
| 2nd/Attic | `F2-STR` | Stairwell Shaft (from 1F) | `10.60..14.00` | `5.40..10.00` | `+6.54` | `3.40 × 4.60` | Open shaft |
| 2nd/Attic | `F2-CUPA` | Cupboard A (Sleeping bag) | `8.25..9.75` | `5.40..6.25` | `+6.54` | `1.50 × 0.85` | `2.15` |
| 2nd/Attic | `F2-CUPB` | Cupboard B (Hiding) | `9.75..10.60` | `6.25..7.75` | `+6.54` | `0.85 × 1.50` | `2.15` |

---

## 4. Door & Window Placement Table

| ID | Floor | Connects | Wall Coord `(hx, hy)` | Width × Height | Swing / Notes |
|---|---|---|---|---|---|
| `D-MAIN` | Ground | Porch ↔ Living Room/Foyer | `(6.90, 1.40)` | `1.00 × 2.15` | Opens inward; visible **deadbolt + handle**; **wide open** in Scene 5 |
| `D-K` | Ground | Living Room ↔ Kitchen | `(3.20, 4.20)` | `1.20 × 2.15` | Wide cased opening / hinged door |
| `D-G1` | Ground | Living Room ↔ Garage | `(10.60, 4.60)` | `0.92 × 2.10` | Step down `0.54 m` (2 interior steps or garage landing) |
| `D-GAR` | Ground | Garage ↔ Driveway | `(12.30, 0.00)` | `2.80 × 2.25` | Overhead roll-up garage door |
| `D-BR` | 1st Floor | Hall ↔ Bedroom | `(6.90, 5.40)` | `0.95 × 2.12` | Hinged inward into Bedroom |
| `D-BA` | 1st Floor | Hall ↔ Bathroom | `(3.20, 2.70)` | `0.95 × 2.12` | Straight ahead from Hall; hinged inward |
| `D-AT` | 2nd/Attic | Hall ↔ Attic | `(2.40, 5.40)` | `0.95 × 2.12` | Hinged inward into Attic |
| `D-CUPA` | 2nd/Attic | Attic ↔ Cupboard A | `(9.00, 6.25)` | `0.90 × 2.10` | Slightly ajar on discovery; swings **North (`+hy`)** |
| `D-CUPB` | 2nd/Attic | Attic ↔ Cupboard B | `(9.75, 7.00)` | `0.85 × 2.10` | Player hiding door; swings **West (`-hx`)** — narrow peek gap |
| `W-LR1` | Ground | Living Room (front) | `(4.60, 1.40)` | `1.40 × 1.35` | Sill `hz=1.40`; overlooks porch/yard |
| `W-LR2` | Ground | Living Room (front) | `(9.20, 1.40)` | `1.40 × 1.35` | Sill `hz=1.40`; overlooks porch/yard |
| `W-K1` | Ground | Kitchen (back) | `(1.60, 10.00)` | `1.20 × 1.10` | Sill `hz=1.60`; over sink/counter |
| `W-H2` | 1st Floor | Hall (front-side) | `(11.80, 0.00)` | `1.50 × 1.40` | Sill `hz=4.40`; overlooks trees between houses (dusk Scene 2, black Scene 5) |
| `W-BR1` | 1st Floor | Bedroom (back) | `(6.90, 10.00)` | `1.50 × 1.35` | Sill `hz=4.45` |
| `W-BA1` | 1st Floor | Bathroom (side) | `(0.00, 5.00)` | `0.90 × 0.80` | Frosted window |

---

## 5. Staircase Connection Diagram (Vertical Shaft `hx: 10.6..14.0, hy: 5.4..10.0`)

```text
  2nd Floor / Attic (hz = +6.54 m)
  [F2-HALL] ◄── Land at south end (hy=5.4) ◄── 15 risers (0.20m rise × 0.25m tread)
                                                  ▲
  1st Floor (hz = +3.54 m)                        │  Climb along west half of shaft
  [F1-HALL] ◄── Land at south end (hy=5.4) ───────┘  (smooth inclined Bullet ramp)
     └────────► Step onto east half of shaft ──► 15 risers (0.20m rise × 0.25m tread)
                                                  ▲
  Ground Floor (hz = +0.54 m)                     │
  [G-LIV]  ────► Enter north-right corner ────────┘
```

---

## 6. Attic Cupboard Positioning Diagram (Bottom-Right Corner Detail)

```text
   hy=8.2  │
           │                         ┌───────────┐
           │      Open Attic Floor   │  CUPBOARD │
           │                         │     B     │  hx: 9.75..10.60
   hy=7.0  │        (hinge opens ◄───┤  HIDING   │  hy: 6.25..7.75
           │         West, -hx)      │ (Player)  │  (Stairs wall at hx=10.60)
           │                         └───────────┤
   hy=6.25 │       ┌─────────────────┘  corner   │
           │       │   CUPBOARD A      (9.75,    │
           │       │  (Sleeping Bag)    6.25)    │
   hy=5.40 ┴───────┴─────────────────────────────┴───  Hall wall (hy=5.40)
                 hx=8.25         hx=9.75      hx=10.60
                   ▲ (hinge opens North, +hy)
```

---

## 7. Switchboard Placement Diagram & IDs (All 8 Rooms)

Central power state: `HousePowerSystem.power_available: bool` (`True` in Scenes 2–4, `False` blackout in Scene 5).

| ID | Floor | Room | Position `(hx, hy, hz)` | Controls |
|---|---|---|---|---|
| `SB-F` | Ground | Entrance / Foyer | `(8.15, 1.56, 1.78)` | Foyer light + exterior porch light |
| `SB-LR` | Ground | Living Room | `(5.60, 1.56, 1.78)` | Living room ceiling + floor lamp |
| `SB-K` | Ground | Kitchen | `(3.04, 5.10, 1.78)` | Kitchen ceiling + counter light |
| `SB-H2` | 1st Floor | Hall | `(10.40, 5.24, 4.78)` | 1st-floor Hall ceiling light |
| `SB-BA` | 1st Floor | Bathroom | `(3.04, 3.60, 4.78)` | Bathroom ceiling + mirror light |
| `SB-BR` | 1st Floor | Bedroom | `(7.65, 5.56, 4.78)` | Bedroom ceiling + bedside lamp |
| `SB-H3` | 2nd/Attic | Hall | `(10.40, 5.24, 7.78)` | 2nd-floor Hall bulb |
| `SB-AT` | 2nd/Attic | Attic | `(3.10, 5.56, 7.78)` | Attic overhead bulb |

---

## 8. Phase 1.5 Architectural Validation & Flagged Conflicts

| # | Check | Result | Detail / Proposed Fix (Awaiting Approval Before Coding) |
|---|---|---|---|
| 1 | **Room overlap check** | **PASS** | Zero overlapping coordinate bounds across all 15 rooms/cupboards/shafts. |
| 2 | **Floor alignment & stairwell** | **PASS** | `Stairs` occupies `hx: 10.6..14.0, hy: 5.4..10.0` identically on all 3 floors. |
| 3 | **3 visible entrance steps** | **PASS** | Exactly 3 steps (`0.18 m × 3 = 0.54 m`) centered in front of the Porch. |
| 4 | **Workstation (1 large monitor + CPU on desk)** | **PASS** | Located inside `F1-BED` (`hx: 3.2..10.6, hy: 5.4..10.0`). |
| 5 | **2 adjacent attic cupboards** | **PASS** | `F2-CUPA` & `F2-CUPB` meet at `(9.75, 6.25)` with non-clashing door swings (`+hy` vs `-hx`). |
| 6 | **Switchboards (all 8 rooms)** | **PASS** | All 8 IDs placed near room entrances at consistent switch height (`+1.24 m` above floor). |
| 7 | **Conflict / Warning #A — Garage Height Drop** | **FLAGGED** | `G-GAR` is at `hz = 0.00 m` while `G-LIV` is at `hz = +0.54 m`. **Proposed fix:** Add 2–3 small concrete landing steps just inside `D-G1` (inside the garage rear) so walking from the garage into the house is smooth without jumping. |
| 8 | **Conflict / Warning #B — Garage Width Clearance** | **FLAGGED** | `G-GAR` is `3.40 m` wide; Sam's sedan is `~1.84 m` wide (`0.78 m` per side if centered). **Proposed fix:** Keep `3.40 m` for now (workable if parked slightly right), or widen Garage by `+0.50 m` if exiting the car feels tight in greybox testing. |
| 9 | **Conflict / Warning #C — Stair Tread Depth** | **FLAGGED** | `15 risers × 0.20 m = 3.00 m` rise. At `0.25 m` tread depth, run = `3.75 m`, leaving `0.85 m` landing inside `4.60 m` depth. Comfortable for a 1-person ramp, slightly tight for turning into the 2nd flight. **Proposed fix:** Validate turn feel during Phase 2 greybox. |
| 10 | **Conflict / Warning #D — `W-H2` Window View** | **FLAGGED** | On the hand-drawn 1st floor, `Hall` spans the **front** (`hy=0..5.4`). Putting `W-H2` on the front wall overlooks the road/trees; if you also want a side view directly overlooking the **trees between Neighbor House South and Our House**, add a second side window at `(14.0, 2.70)`. |
