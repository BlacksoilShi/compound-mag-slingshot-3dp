# Exact 3D Clearance Audit & Honest Newtonian Force Separation (English · v2.0)

> **[🇨🇳 中文完整实测与受力说明 (PHYSICS_AND_FORCES_CN.md)](./PHYSICS_AND_FORCES_CN.md)** · **[📊 Raw 145-Pair Clearance CSV](./docs/exact_clearances_145_pairs.csv)**

![Clearance Audit & Force Breakdown (EN)](./docs/en/05_clearance_and_force_analysis_en.png)

---

## 1. Exact 0.0001 mm 3D BVH Clearance Audit (Exported Printable STLs)

Every exported STL mesh in `stl/` was audited in Blender 5.3 using exact BVH triangle-triangle intersection and surface-to-surface closest-point queries (`src/qa_audit_functional.py` + `src/measure_exact_clearances.py`):

| Check Category | Scope | Overlaps Found | Measured Minimum Gap |
| --- | --- | :---: | :---: |
| **Static Assembly Pairwise Audit** | All `1,275` pairs across printed parts & fasteners | **`0`** | **`0.0800 mm`** (`01A Grip_Front ↔ 01B Grip_Back` & `02 Fork` seam) |
| **Flush Roller `360°` Rotation Sweep** | `03L / 03R` (`Ø17.6 mm`) rotated `360°` inside `02 Fork` | **`0`** | **`0.7000 mm`** (raised clevis floor gap `= 1.00 mm`) |
| **Trigger Bow-Spring Stroke Sweep** | `09 FeedTrigger` pulled `-5.40 mm` across 21 steps | **`0`** | **`0.3500 mm`** |
| **Magazine Insert / Eject Sweep** | `05 MagBody` + `04 MagCatch` across 14 stations | **`0`** | **`0.1414 mm`** (`01A/01B ↔ 05 MagBody` well fit) |
| **STL Watertight & Slicer Gate** | `14/14` parts (`qa_check.py --profile print`) | **`0` errors / `0` warns** | `846/846` closed `0.20 mm` horizontal slices (`0` open loops) |
| **Interactive 3D WebGL 1 ms Sweep** | Idle + Trigger (1,260 ms) + Fire (1,670 ms) + Reload (1,400 ms) + 1,001-step scrub | **`0`** | Top pad & ball `100%` visible during entire draw |

Full 145 adjacent pair distances (`part_a`, `part_b`, `overlap_tris`, `min_gap_mm`, `dx_mm`, `dy_mm`, `dz_mm`) are published in **[`docs/exact_clearances_145_pairs.csv`](./docs/exact_clearances_145_pairs.csv)**.

---

## 2. Honest Physics Separation: Animation Demo vs. Real-World Capture

One of the most important Vibe Making lessons from this project was catching and correcting sloppy physics intuition early:

### Question: *Once an 8 mm ball leaves the magazine follower, can a magnet inside the cloth pouch hold a plain 3D-printed or plastic ball underneath?*

**Short Answer: No.** Here is the clean free-body breakdown:

1. **Spring Direct Push = `0 N`** once the ball clears the follower/nozzle lip (the spring only imparts upward launch momentum while in contact).
2. **Do NOT subtract elastic band tension from magnetic attraction**:
   - The **elastic band tension** acts on the **woven cloth pouch** (holding the pouch suspended across the fork tips).
   - Any **magnetic attraction** is an interaction between the **magnet** and a **ferromagnetic ball**—if you treat `(pouch + magnet + ball)` as one combined system, magnetic attraction is an **internal force**, so it cannot simply be subtracted from external band tension.
3. **Isolate the 8 mm Ball Itself**:
   - **Printed PETG ball (`11_PracticeBall.stl`)**: Model-derived solid volume `254.3 mm³ × 1.27 g/cm³ ≈ 0.323 g` *(not physically weighed)* → downward gravity **`G = 3.17 mN`** (`0.00317 N`).
   - **Reference simulation mass (`0.360 g`)**: Downward gravity **`G = 3.53 mN`**.
   - **Magnetic force on plain PLA / PETG / ABS plastic**: Polymers are non-ferromagnetic, so effective upward magnetic hold is **`≈ 0 N`**.
   - **Net vertical force on a plain plastic ball under a bare cloth pouch**: **`3.17 mN` downward** — a magnet alone **cannot suspend non-magnetic plastic balls**.

### Practical Real-World Conclusion (Two Honest Build Paths)

| Build Option | Visual / Tactile Feel | Works With Plain Plastic / Printed / Plain Clay Balls? | Works With Ferromagnetic Clay Balls? |
| --- | --- | :---: | :---: |
| **Option A · Bare Woven Cloth Pouch** *(+ optional sewn `Ø6×1.8 mm` N52 magnet)* | Softest stitched feel (matches 3D film look) | Only with manual finger pinch (magnet alone cannot hold plastic!) | Yes (with sewn micro-magnet; physical pull strength depends on clay iron content and must be tested in person) |
| **Option B · Woven Pouch + Included `0.55 g` Printable C-Petal Clip (`10_MagPouchClip.stl`)** | Ultralight `0.55 g` PETG clip threaded on pouch center | **YES — magnet-free mechanical capture via compliant C-petals!** | **YES** (mechanical grip works on all 8 mm toy balls regardless of magnetism) |

> **Transparency Note**: Our 3D Cycles films and interactive WebGL demos explicitly carry a `3D CONCEPT ANIMATION / UNTESTED HARDWARE` label. Because real printed prototypes have not yet been chronographed or force-gauge tested in the real world, no unverified muzzle velocity or compound let-off percentages are claimed in our v2.0 headlines.
