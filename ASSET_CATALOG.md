# 6TWELVE — Episode 1 (*The Hallway Sensor*) 3D Asset Catalog

> **Status:** Research complete (no assets downloaded, purchased, or integrated yet).
> **Engine:** Python + **Panda3D** (`panda3d-gltf` + `gltf2bam`)
> **Target Hardware:** AMD Ryzen 7 7730U · 16 GB RAM · Integrated Radeon graphics · Windows 11
> **Visual Direction:** Realistic, slow-burn atmospheric horror inspired by *Fears to Fathom* (original assets only).
> **Estimated Cost of Recommended Core Collection:** **\$0.00** (CC0 / CC BY / free commercial-use pipelines).

> [!IMPORTANT]
> **Verification Honesty Note:** Web search confirmed exact **Poly Haven** asset slugs (`polyhaven.com/a/...`), **ambientCG** texture library, **MakeHuman / MPFB2** (CC0), **Adobe Mixamo** (free commercial use), and **Sketchfab** model titles/authors/licenses. Where exact triangle counts, texture resolutions, or direct download slugs could not be inspected live inside a browser page, they are explicitly marked **`Check on page before downloading`** rather than guessed.

---

## Status Legend
| Status | Meaning |
|---|---|
| **Sourced** | Original model page/API verified (e.g. Poly Haven CC0); ready to download via `python tools/fetch_polyhaven_assets.py`. |
| **Downloaded** | Model files saved locally under `assets/models/`. |
| **Integrated** | Loaded inside the live Panda3D scene graph (wired automatically via `tools/asset_pipeline.py`). |
| **Tested** | Visually verified in Panda3D (scale, orientation, materials, textures, lighting, collision). |
| **Needs Page Check** | Identified via search summary only; open the actual model page to confirm download format, poly count, and exact licence. |
| **Missing** | No free, realistic, commercial-safe standalone model confirmed yet; build in Blender or source manually. |

> [!CAUTION]
> **Do NOT assume every `.glb` works out of the box in Panda3D.** Before integrating any downloaded model, test it for:
> 1. **Scale & orientation** (Panda3D is Z-up, right-handed; glTF is Y-up — verify `panda3d-gltf` converts axis cleanly).
> 2. **PBR materials & transparency** (`panda3d-simplepbr` vs legacy materials; alpha-blended cobwebs/glass).
> 3. **Hinge pivot placement** (doors must rotate around their vertical hinge edge, not mesh center).
> 4. **Skeleton & animation playback** (Mixamo/Rigify armatures can lose root motion or deform if transforms aren't applied in Blender).
> 5. **Texture memory** (downscale 4K/8K maps to 1K–2K for Radeon integrated graphics).
> 6. **Bullet/builtin collision** (verify generated collision solids match walls/floors without leaking).

---

## Panda3D Compatibility & Conversion Pipeline
- **Preferred runtime format:** `.glb` (loaded via `pip install panda3d-gltf`) during active development, and **`.bam`** (compiled via `gltf2bam input.glb output.bam`) for final builds.
- **FBX / OBJ / Blend:** Panda3D does **not** cleanly parse modern `.fbx` or PBR `.obj` out of the box. Import them into **Blender**, verify PBR Principled BSDF materials & scale (1 unit = 1 m), apply transforms, and export as **glTF Binary (`.glb`)**.
- **Texture sizing for Radeon integrated graphics:** Download **1K–2K** textures for props and **2K** max for hero/architectural surfaces (avoid 4K/8K textures to keep VRAM/RAM usage low).
- **House collision:** Use `collision_shapes = builtin` or `bullet` naming/tags in `panda3d-gltf` or simplified invisible collision meshes.

---

## Category A — House Structure, Architecture & Exterior

> [!TIP]
> **Why a custom Blender shell + modular CC0 textures is strongly recommended:**
> Free 3-story suburban houses with **fully modeled interiors** (ground-floor hallway, kitchen, pantry, living room, computer nook, back door; 2nd-floor bedroom, bathroom, landing; 3rd-floor guest room, attic, hidden crawlspace closet; plus properly hinged doors) are extremely rare on free marketplaces. Building the shell in **Blender** using free CC0 **Poly Haven / ambientCG** PBR textures guarantees exact GDD room connectivity, clean Bullet collisions, zero wasted exterior geometry, and crisp integrated-GPU performance.

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Custom 3-Story Suburban House Shell** (walls, floors, ceilings, porch, attic crawlspace) | House / Architecture | Blender (custom) + CC0 PBR textures | [Poly Haven Textures](https://polyhaven.com/textures) & [ambientCG](https://ambientcg.com) | Free direct download (textures) | `.blend` → `.glb` → `.bam` | Free | CC0 1.0 (Public Domain) | High (realistic, exact GDD layout) | Native via `panda3d-gltf` after `.glb` export | **Selected** |
| **Two-story suburban house** *(by Lalinduy)* | House Exterior / Reference | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&licenses=322a749bcfa841b29dff1e8a1bb74b0b&q=Two-story+suburban+house+Lalinduy&type=models) | Sketchfab downloadable | Check on page (GLTF/FBX) | Free | CC Attribution | Medium–High | **Needs Conversion** if FBX/OBJ; check interior | **Needs Page Check** |
| **Suburban House 363721** *(by SMG_Studios_LLC / Tobeeeeee)* | House Exterior / Yard | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Suburban+House+363721+SMG_Studios_LLC&type=models) | Sketchfab downloadable | Check on page (GLTF/FBX) | Free | CC Attribution | Medium (great background neighbor house) | Check poly count & interior | **Needs Page Check** |
| **Suburban House** *(by Godspeed)* | House Exterior | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Suburban+House+Godspeed&type=models) | Sketchfab downloadable | Check on page | Free | CC Attribution | Medium | Optimized exterior; reuse for street neighbors | **Needs Page Check** |
| **Front Doors Pack** *(by AleixoAlonso)* | Doors | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Front+Doors+Pack+AleixoAlonso&type=models) | Sketchfab downloadable | Check on page (GLTF/FBX) | Free | Check licence on page | Medium–High | **Needs Conversion** (set pivot at hinge in Blender!) | **Needs Page Check** |
| **Wooden Stairs & Door to Anywhere** *(by JeffK)* | Stairs / Door | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Wooden+Stairs+Door+to+Anywhere+JeffK&type=models) | Sketchfab downloadable | Check on page | Free | CC Attribution | Medium | **Needs Conversion**; adjust scale/pivot | **Needs Page Check** |
| **Street Lamp 01** | Exterior Lighting | Poly Haven | [polyhaven.com/a/street_lamp_01](https://polyhaven.com/a/street_lamp_01) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High (1K/2K/4K) | Ready (use 1K/2K textures) | **Selected** |
| **PBR Surfaces** (Wood Floor, Drywall, Painted Plaster, Brick, Concrete, Roofing Tiles) | Architecture Textures | Poly Haven / ambientCG | [polyhaven.com/textures](https://polyhaven.com/textures) · [ambientcg.com](https://ambientcg.com) | Direct on page | PNG/JPG PBR maps (Color, Normal, Roughness, AO) | Free | CC0 1.0 | High | Native in Blender → `.glb` | **Selected** |
| **Driveway, Fence, Garden, Backyard** (modular low-poly ground planes + hedges) | Exterior Environment | Custom Blender + Poly Haven | [polyhaven.com/models](https://polyhaven.com/models) | Free | `.glb` | Free | CC0 1.0 | High | Native | **Missing** (build modularly in Blender) |
| **Standard Suburban Windows** (double-hung w/ glass) | Windows | Custom Blender / Sketchfab | [Sketchfab Windows/Doors Collection](https://sketchfab.com/search?features=downloadable&q=wooden+window+frame+game+ready&type=models) | Verify individual page | `.glb` | Free | Verify on page | High | Simple frame + transparent glass plane | **Missing** (build modularly or pick CC0/CC-BY) |

---

## Category B — Kitchen & Pantry

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Steel Frame Shelves 03** *(reusable for Pantry & Attic storage!)* | Pantry / Attic Shelves | Poly Haven | [polyhaven.com/a/steel_frame_shelves_03](https://polyhaven.com/a/steel_frame_shelves_03) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready (use 1K/2K) | **Selected** |
| **Wooden Bowl 01** | Kitchen | Poly Haven | [polyhaven.com/a/wooden_bowl_01](https://polyhaven.com/a/wooden_bowl_01) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Wooden Bowl 02** | Kitchen | Poly Haven | [polyhaven.com/a/wooden_bowl_02](https://polyhaven.com/a/wooden_bowl_02) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Carved Wooden Plate** | Kitchen | Poly Haven | [polyhaven.com/a/carved_wooden_plate](https://polyhaven.com/a/carved_wooden_plate) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Metal Trash Can** *(reusable for Kitchen & Exterior!)* | Kitchen / Exterior | Poly Haven | [polyhaven.com/a/metal_trash_can](https://polyhaven.com/a/metal_trash_can) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Plastic Bottle Gallon** *(reusable for Pantry & Attic clue!)* | Pantry / Attic | Poly Haven | [polyhaven.com/a/plastic_bottle_gallon](https://polyhaven.com/a/plastic_bottle_gallon) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Multi Cleaner 5 Litre** | Pantry / Utility | Poly Haven | [polyhaven.com/a/multi_cleaner_5_litre](https://polyhaven.com/a/multi_cleaner_5_litre) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Plastic Crate 02** | Pantry / Attic Storage | Poly Haven | [polyhaven.com/a/plastic_crate_02](https://polyhaven.com/a/plastic_crate_02) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Undercounter Fridge / Gas Cooktop / Built-In Microwave** *(CC0 kitchen props)* | Kitchen Appliances | Sketchfab | Search `"Free CC0"` fridge/stove/microwave on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Free+CC0+fridge+microwave+gas+cooktop&type=models) | Verify individual pages | Check on page (GLTF/FBX) | Free | CC0 (verify listing) | Medium–High | **Needs Conversion** if FBX | **Needs Page Check** |
| **Kitchen Cabinets, Counter, Sink & Tap** | Kitchen Fixtures | Blender modular / Sketchfab | [Sketchfab Kitchen Sink Search](https://sketchfab.com/search?features=downloadable&q=kitchen+sink+faucet&type=models) | Check on page | `.glb` | Free | Verify CC0/CC-BY | Medium–High | Build modular counters in Blender + drop in sink | **Missing** |
| **Half-Empty Water Bottle (Act 2 Key Clue)** | Story Clue | Custom Blender / AI | Model simple PET bottle w/ water meniscus & label | — | `.glb` | Free | Original | High | Native | **Missing** |

---

## Category C — Living Room & Computer Workspace

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Metal Office Desk** *(Sam's PC Workspace)* | Computer Workspace | Poly Haven | [polyhaven.com/a/metal_office_desk](https://polyhaven.com/a/metal_office_desk) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Desk Lamp Arm 01** *(Sam's Desk)* | Lighting / Workspace | Poly Haven | [polyhaven.com/a/desk_lamp_arm_01](https://polyhaven.com/a/desk_lamp_arm_01) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Industrial Coffee Table** | Living Room | Poly Haven | [polyhaven.com/a/industrial_coffee_table](https://polyhaven.com/a/industrial_coffee_table) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Modern Arm Chair 01** *(reusable in Living Room & Guest Room)* | Living Room / Bedroom | Poly Haven | [polyhaven.com/a/modern_arm_chair_01](https://polyhaven.com/a/modern_arm_chair_01) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Sofa 02 / Sofa 03** *(check style match on Poly Haven)* | Living Room | Poly Haven | [polyhaven.com/models/furniture](https://polyhaven.com/models/furniture) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Wall Clock** *(atmospheric ticking audio anchor!)* | Hallway / Living Room | Poly Haven | [polyhaven.com/a/wall_clock](https://polyhaven.com/a/wall_clock) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **TV Stand Wood** *(by slls666)* | Living Room | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=TV+Stand+Wood+slls666&type=models) | Sketchfab downloadable | Check on page | Free | Check CC licence | Medium–High | **Needs Conversion** if FBX | **Needs Page Check** |
| **Television, Gaming Chair, PC Tower, Monitors, Keyboard, Mouse, Headphones** | Living Room / Workspace | Sketchfab | [Monitor](https://sketchfab.com/search?downloadable=true&q=computer+monitor&type=models) · [Keyboard](https://sketchfab.com/search?downloadable=true&q=keyboard&type=models) · [Headphones](https://sketchfab.com/search?downloadable=true&q=headphones&type=models) · [Gaming PC](https://sketchfab.com/tags/gaming-pc) | Verify individual pages | Check on page (GLTF/FBX) | Free | Check CC0/CC-BY | Medium–High | **Needs Conversion** if FBX | **Missing** (pick 1 individual page per item) |
| **Carpet / Rug** | Living Room / Hallway | Custom plane + Poly Haven fabric PBR | [polyhaven.com/textures](https://polyhaven.com/textures) | Direct | `.glb` | Free | CC0 1.0 | High | Native | **Selected** |

---

## Category D — Bedrooms & Bathrooms

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Bed Frame / Vintage Day Bed** | Main & Guest Bedrooms | Poly Haven | [polyhaven.com/models/furniture](https://polyhaven.com/models/furniture) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready (add simple Blender mattress/pillow/blanket) | **Selected** |
| **Painted Wooden Nightstand / Classic Nightstand 01** | Bedrooms | Poly Haven | [polyhaven.com/models/furniture](https://polyhaven.com/models/furniture) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready (reuse in both bedrooms) | **Selected** |
| **Painted Wooden Cabinet** | Bedroom / Hallway | Poly Haven | [polyhaven.com/models/furniture](https://polyhaven.com/models/furniture) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Bedside table / Wardrobe** *(by mfkffzl)* | Bedroom | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Bedside+table+wardrobe+mfkffzl&type=models) | Sketchfab downloadable | Check on page | Free | CC Attribution | Medium | **Needs Conversion** if FBX | **Needs Page Check** |
| **Toilet – Bathroom** *(by Tesnime Ben Salah)* | Bathroom | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Toilet+Bathroom+Tesnime+Ben+Salah&type=models) | Sketchfab downloadable | Check on page | Free | Check CC licence | Medium–High | **Needs Conversion** if FBX | **Needs Page Check** |
| **Bathroom Sink \| Low-Poly \| Game-Ready** *(by keam.wf)* | Bathroom | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Bathroom+Sink+keam.wf&type=models) | Sketchfab downloadable | Check on page | Free | Check CC licence | Medium (game-ready) | **Needs Conversion** if FBX | **Needs Page Check** |
| **Bathtub with Shower** *(by HippoStance)* | Bathroom | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Bathtub+with+Shower+HippoStance&type=models) | Sketchfab downloadable | Check on page | Free | Check CC licence | Medium–High | **Needs Conversion** if FBX | **Needs Page Check** |
| **Bathroom Mirror, Towels, Laundry Basket** | Bathroom | Custom Blender / Sketchfab | [polyhaven.com/textures](https://polyhaven.com/textures) (mirror plane) | — | `.glb` | Free | CC0 / verify | High | Native | **Missing** |

---

## Category E — Hidden Intruder Area (Act 4 Key Story Location)

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Cardboard Box 01** *(stack & scale for clutter!)* | Attic / Storage | Poly Haven | [polyhaven.com/a/cardboard_box_01](https://polyhaven.com/a/cardboard_box_01) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Lantern 01** *(atmospheric prop)* | Attic / Porch | Poly Haven | [polyhaven.com/a/lantern_01](https://polyhaven.com/a/lantern_01) | Direct on page | GLTF, Blend, FBX | Free | CC0 1.0 | High | Ready | **Selected** |
| **Sleeping Bags Pack** *(by ANRUVAL_3D_MODELS)* | Attic Story Clue | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Sleeping+Bags+Pack+ANRUVAL_3D_MODELS&type=models) | Sketchfab downloadable | Check on page | Free | Check CC licence | Medium–High | **Needs Conversion** if FBX | **Needs Page Check** |
| **Winter Coat / Hoodie Hangings** | Attic Story Clue | Sketchfab | [Sketchfab Winter Coat Search](https://sketchfab.com/search?features=downloadable&q=winter+coat&type=models) | Verify individual page | Check on page | Free | Verify CC0/CC-BY | Medium–High | **Needs Conversion** if FBX | **Needs Page Check** |
| **Electrical Wall Outlet** *(by sacapuntas / Jerovdl)* | Attic / House-wide | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Electrical+Wall+Outlet+sacapuntas&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium–High | Reuse across all rooms | **Needs Page Check** |
| **Extension Cord** *(by Keyy's Korner)* | Attic Story Clue | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Extension+Cord+Keyy%27s+Korner&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium | **Needs Conversion** if FBX | **Needs Page Check** |
| **Phone Charger / USB-C Cable** | Attic Story Clue | Sketchfab / Custom Blender | [Sketchfab Plug Tag](https://sketchfab.com/tags/plug) | Verify individual page | `.glb` | Free | Verify CC0/CC-BY | High | Simple curve mesh in Blender if needed | **Missing** |
| **Snack Wrappers, Old Clothes, Storage Bags** | Attic Clutter | AI / Custom Blender | Textured crumpled planes/bags | — | `.glb` | Free | Original | Medium–High | Very low poly, great for Radeon GPU | **Missing** |
| **Cobwebs / Dust Planes** | Horror Dressing | Sketchfab / Alpha-card PNG | [Sketchfab Spider-Web Tag](https://sketchfab.com/tags/spider-web) | Verify individual page | `.glb` w/ alpha PNG | Free | Verify CC0/CC-BY | High | Use transparency mode in Panda3D | **Needs Page Check** |

---

## Category F — Security Equipment (Core Episode 1 Mechanics)

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Motion Detector - Security Sensor Prop** *(by artel_3D_studio)* | **Hero Mechanic** | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Motion+Detector+artel_3D_studio&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | High | Add emissive red blinking LED node in Panda3D | **Needs Page Check** |
| **Security Key Pad (Game-ready, Textured)** *(by Omar Zahran)* | Security Panel | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Security+Key+Pad+Omar+Zahran&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | High | Interactive keypad target | **Needs Page Check** |
| **Burglar / Security Alarm** *(by sousinho)* | Alarm Siren | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Burglar+Alarm+sousinho&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium–High | Mount near front hallway ceiling | **Needs Page Check** |
| **CCTV and Keypad Access Panel** *(by Duane's Mind)* | Indoor CCTV / Panel | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=CCTV+Keypad+Access+Panel+Duane&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium–High | Reuse camera element indoors | **Needs Page Check** |
| **Generic Modern Phone Model** *(by ToMar_)* | **Hero Mechanic (Sam's Phone)** | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Generic+Modern+Phone+ToMar_&type=models) | Sketchfab downloadable | Check on page | Free | CC Attribution | High (low-poly game-ready) | Swap screen texture dynamically for SMS/alerts | **Needs Page Check** |
| **Modern Round Lever Door Handle** *(by Hafeez Ahmed)* | Door Hardware | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Modern+Round+Lever+Door+Handle+Hafeez+Ahmed&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | High (PBR) | Reuse across all interior doors | **Needs Page Check** |
| **House Keys & Deadbolt Lock** | Story Clue / Door | Custom Blender / Sketchfab | Model brass key & deadbolt cylinder (fast & crisp) | — | `.glb` | Free | Original | High | Native | **Missing** |
| **Wi-Fi Router** | Living Room / Office Prop | Custom Blender / Sketchfab | Simple beveled box + 2 antennas + blinking LEDs | — | `.glb` | Free | Original | High | Native | **Missing** |

---

## Category G — Vehicles & Exterior Props

| Asset Name | Category | Source | Model / Resource Link | Download | Format | Price | Licence | Quality | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Modern Sedan (Generic/Unbranded)** *(by Chazbc)* | **Hero Vehicle (Acts 1, 3, 5)** | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Modern+Sedan+Chazbc&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium–High | Verify interior/steering wheel exists on page! | **Needs Page Check** |
| **Sedan Car** *(by zuzy55)* | Vehicle Alternative | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Sedan+Car+zuzy55&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium–High | Backup if Chazbc lacks interior | **Needs Page Check** |
| **Grocery Bag** *(by Antoine Dresen)* | Act 1 Objective | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Grocery+Bag+Antoine+Dresen&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | High | Reuse 2–3 bags in car/kitchen | **Needs Page Check** |
| **Doormat** *(by 1-3D.com)* | Front Porch | Sketchfab | Search exact title & author on [Sketchfab](https://sketchfab.com/search?features=downloadable&q=Doormat+1-3D&type=models) | Sketchfab downloadable | Check on page | Free | Verify CC0/CC-BY | Medium–High | Hide/reference spare key clue here | **Needs Page Check** |
| **Umbrella & Umbrella Stand** | Act 1 Subtle Clue (wet umbrella) | Sketchfab / Custom Blender | [Sketchfab Umbrella Search](https://sketchfab.com/search?features=downloadable&q=umbrella+stand&type=models) | Verify individual page | `.glb` | Free | Verify CC0/CC-BY | High | Add wet glossy roughness map for clue | **Missing** |
| **Mailbox** | Street / Driveway | Sketchfab / Custom Blender | Search `"american mailbox"` downloadable | Verify individual page | `.glb` | Free | Verify CC0/CC-BY | Medium–High | Simple low-poly exterior prop | **Missing** |

---

## Category H — Characters & Animations

| Asset Name | Character / Role | Source | Resource Link | Format | Price | Licence | Rigged / Animated | Panda3D Compatibility | Status |
|---|---|---|---|---|---|---|---|---|---|
| **MPFB2 (MakeHuman Plugin for Blender)** — Generate **Sam**, **Maya**, and **Intruder (hoodie)** | Sam, Maya, Intruder | MakeHuman / Blender | [makehumancommunity.org](https://www.makehumancommunity.org/) | `.blend` → `.glb` → `.bam` | **Free** | **CC0 1.0** (exported meshes/core assets) | One-click **Rigify** rig | **Excellent** — export clean game rig `.glb` for Panda3D | **Selected** |
| **Adobe Mixamo Library** (Walking, Running, Idle, Looking Around, Turning, Reacting) | Animations + optional base meshes | Adobe Mixamo | [mixamo.com](https://www.mixamo.com/) | `.fbx` → Blender → `.glb` | **Free** (Adobe ID required) | Commercial game use OK, no royalties, no attribution; **cannot redistribute raw files** | Full humanoid skeletons & animations | **Needs Conversion** (retarget/export via Blender to `.glb`) | **Selected** |
| **First-Person Hoodie Hands / Arms** | Sam (FPS viewmodel) | Custom derivation in Blender | Derived from Sam's MPFB2 rigged upper body (delete legs/head) | `.glb` → `.bam` | **Free** | CC0 1.0 | Same skeleton as Sam | **Excellent** — matches Sam's hoodie/skin seamlessly | **Selected** |

> [!WARNING]
> **Adobe Mixamo Licensing Verification Notes:**
> Based on Adobe's official Mixamo FAQ/terms, characters and animations are free for commercial games with no royalties and no attribution required, **provided** you **never redistribute raw Mixamo files** (`.fbx`/`.obj`/source textures) or upload them to asset marketplaces, and **never use them to train ML/AI models**. Embed them only inside compiled game builds. Double-check Adobe's live Terms of Use before commercial release.
>
> **Avoid Paid / Restricted / Unsuitable Assets:**
> - **Do NOT** use Sketchfab models tagged **"Editorial"**, **"Standard (Paid)"**, **"CC BY-NC" (Non-Commercial)**, or **"NoDerivs"** if you plan any commercial release.
> - **Do NOT** redistribute raw **Mixamo** `.fbx` files in a public repo or asset pack — keep them baked/compiled inside your game build.
> - **Do NOT** download copyrighted branded car logos (BMW/Audi/etc.) or *Fears to Fathom* rips.

---

## Top 20 Most Important Assets to Acquire First

1. **Custom 3-Story House Shell** (Blender + CC0 PBR textures — establishes full GDD layout & collision).
2. **Poly Haven / ambientCG PBR Texture Set** (wood floor, drywall, brick, concrete, roofing — CC0).
3. **Front & Interior Wooden Doors** (with pivot placed at hinge line in Blender).
4. **Wooden Staircase** (connects Ground → 2nd → 3rd floors cleanly).
5. **Motion Detector - Security Sensor Prop** (*artel_3D_studio* — core Act 1/2/4/5 mechanic).
6. **Security Key Pad** (*Omar Zahran* — Act 2 reset interaction).
7. **Generic Modern Phone Model** (*ToMar_* — Sam's SMS & flashlight carrier).
8. **Burglar / Security Alarm Siren** (*sousinho* — Act 5 climax).
9. **Modern Sedan with Interior** (*Chazbc* or *zuzy55* — Acts 1, 3, 5).
10. **MPFB2 Generated Sam + FPS Hands** (CC0).
11. **MPFB2 Generated Maya** (CC0, passenger seat in Act 3/5).
12. **MPFB2 Generated Intruder (hoodie)** (CC0, Act 4 reveal).
13. **Adobe Mixamo Animations** (Idle, Walk, Run, Turn/Look).
14. **Metal Office Desk** (Poly Haven `metal_office_desk` — CC0).
15. **Desk Lamp Arm 01** (Poly Haven `desk_lamp_arm_01` — CC0).
16. **Steel Frame Shelves 03** (Poly Haven `steel_frame_shelves_03` — reuse in Pantry & Attic).
17. **Cardboard Box 01** (Poly Haven `cardboard_box_01` — CC0, attic clutter).
18. **Sleeping Bags Pack** (*ANRUVAL_3D_MODELS* — Act 4 reveal).
19. **Plastic Bottle Gallon** (Poly Haven `plastic_bottle_gallon` — CC0, pantry/attic).
20. **Street Lamp 01** (Poly Haven `street_lamp_01` — CC0, exterior rain lighting).

---

## Missing Assets Suitable for Quick Blender Modeling or AI 3D Generation
- **Half-empty water bottle** (Act 2 pantry clue — quick Blender lathe + label texture).
- **Brass house key + deadbolt cylinder** (Act 1/4 hero story prop).
- **Wet umbrella + stand** (Act 1 hallway clue — glossy wet roughness).
- **Snack wrappers & crumpled trash bags** (Act 4 attic clutter).
- **Phone charger brick + USB cable** (Act 4 attic outlet clue).
- **Wi-Fi router** (simple beveled box + antennas + blinking green LED).
- **Bathroom mirror, towels & laundry basket** (simple planes/cloth).
- **Standard suburban double-hung windows** (frame + transparent glass).

---

## Licence & Attribution Ledger (Draft)
| Source | Licence | Commercial Game Use | Attribution Required? | Raw File Redistribution |
|---|---|---|---|---|
| **Poly Haven** (`polyhaven.com`) | CC0 1.0 Public Domain | Yes | No (appreciated) | Allowed |
| **ambientCG** (`ambientcg.com`) | CC0 1.0 Public Domain | Yes | No | Allowed |
| **MakeHuman / MPFB2 core assets** | CC0 1.0 Public Domain | Yes | No | Allowed |
| **Adobe Mixamo** (`mixamo.com`) | Adobe Terms (Free) | Yes (royalty-free) | No | **NO** (compiled game only) |
| **Sketchfab CC BY** models | CC Attribution 4.0 | Yes | **YES** (credit author + URL in game Credits) | Per CC BY 4.0 |
| **Sketchfab CC0** models | CC0 1.0 Public Domain | Yes | No | Allowed |

---

## Estimated Total Cost
- **3D Models & PBR Textures:** **\$0.00**
- **Character Generation (MPFB2 + Blender):** **\$0.00**
- **Animations (Adobe Mixamo):** **\$0.00**
- **Conversion Tools (Blender + `panda3d-gltf` / `gltf2bam`):** **\$0.00**
- **Total Recommended Budget:** **\$0.00**

---

## Phase 2.2 — Live Integration Audit (Inside `episodes/episode_01/house_builder.py`)
| Asset Group | Status | Notes |
|---|---|---|
| **Poly Haven 15 CC0 GLTF Models** (`industrial_coffee_table`, `modern_arm_chair_01`, `wall_clock`, `metal_trash_can`, `wooden_bowl_01`, `wooden_bowl_02`, `carved_wooden_plate`, `steel_frame_shelves_03`, `plastic_bottle_gallon`, `multi_cleaner_5_litre`, `metal_office_desk`, `desk_lamp_arm_01`, `plastic_crate_02`, `lantern_01`, `cardboard_box_01`) | **Integrated** (awaiting local visual test) | Re-wired directly into the new Phase 2.1 `BlueprintHouseBuilder` across Ground Floor Living Room/Kitchen, 1F Bedroom Workstation, and 2F Attic/Cupboard A. |
| **Poly Haven 5 CC0 PBR Texture Sets** (`laminate_floor_02`, `red_brick`, `concrete_pavement`, `roof_slates_02`, `painted_plaster_wall`) | **Integrated** (awaiting local visual test) | Applied via `systems/material_helper.py` to floors, exterior walls, driveway, porch, steps, ceiling, interior walls, and roof slopes. |
| **Still Placeholder Geometry** (Sofa, Bed, Kitchen Counter/Fridge/Stove/Sink, Bathroom Fixtures, Monitor/CPU/Chair, Sleeping Bag, Sedan, Pine Trees, Characters) | **Missing / Needs Page Check** | Requires verified Sketchfab CC0/CC-BY `.glb` downloads or Blender modeling in the next Stage B–E pass. |
