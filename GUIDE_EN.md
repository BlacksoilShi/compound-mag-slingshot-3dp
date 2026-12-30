# Printing, Rigging & 4-Step Assembly Guide (English · v2.0)

> **[🇨🇳 中文打印与装机指南 (GUIDE_CN.md)](./GUIDE_CN.md)** · **[📦 Bill of Materials (BOM.md)](./BOM.md)** · **[⚖️ Clearances & Honest Physics (PHYSICS_AND_FORCES_EN.md)](./PHYSICS_AND_FORCES_EN.md)**

This v2.0 kit preserves the **1:1 slim ergonomic grip (`23.7 mm` grip width)** and **compact `91.98 mm` fork**, housing **flush `Ø17.6 mm` internal dual-track rollers (18% visual proportion)** with **14 watertight zero-support printable parts** (`~136.4 g` PETG total; **both Plate A and Plate B fit directly on a Bambu A1 Mini!**).

---

## 1. Zero-Support Slicer Settings (Support = OFF!)

**Never enable automatic supports.** Every counterbore, hex nut pocket, dovetail track, and roller groove uses `≤45°` self-supporting angles—turning supports on will fill the internal nut pockets and trigger bow-spring bay.

- **Plate A (`3mf/PlateA_Frame_3Parts_*.3mf` — `175.4 × 156.4 mm`, fits A1 Mini)**: `01A_Grip_Front`, `01B_Grip_Back`, `02_Fork`
  - **Material**: Tough **PETG / ABS / ASA / Nylon** (do NOT use brittle matte PLA)
  - **Layer height**: `0.16 mm` (or `0.20 mm`) · **Walls**: `5–6` · **Top/Bottom**: `6` layers · **Infill**: `50%` Gyroid · **Supports**: **OFF** · **Brim**: None
- **Plate B (`3mf/PlateB_Cams_Mag_11Parts_*.3mf` — `109.5 × 91.0 mm`, fits A1 Mini)**: `03L/03R` flush rollers, `04` catch, `05` mag, `06A/B`, `07` follower, `08` nozzle, `09` trigger, `10` optional `0.55 g` C-petal clip, `11` practice ball
  - **Material**: **PETG** (compliant spring arms on `04`, `09`, and `10` need PETG flex!)
  - **Layer height**: `0.16 mm` · **Walls**: `3–4` · **Infill**: `25–30%` Gyroid · **Supports**: **OFF**
  - **Brim**: Add a **`4 mm` outer brim ONLY on `06B_BaseLockPin` and `07_Follower`** (tall narrow footprints); print the other 9 parts bare.
  - **Tip**: Right-click `11_PracticeBall` in your slicer and clone `10–20×` to batch-print safe practice ammo (`0.00%` overhang)!

---

## 2. Four-Step Tool-Minimal Assembly

### Step 1 — Assemble the Grip Clamshell (`01A`, `01B`, `04`, `09` + 6× M3×20)
1. Drop all **6× M3 hex nuts** into the captive hex sockets inside `01B_Grip_Back`.
2. Seat `04_MagCatch` into the left channel (compliant leaf arm faces inward) and seat `09_FeedTrigger` into the upper trigger bay (bow springs resting naturally in the tapered spring pocket).
3. Close `01A_Grip_Front` over `01B` (`0.0800 mm` precision seam) and fasten all **6× M3×20 mm** bolts snugly—test that `04` clicks back crisply and `09` slides smoothly over its `5.4 mm` stroke.

### Step 2 — Lock the Compact Fork & Flush Rollers (`02`, `03L/03R`, `08` + 2× M4×28 + 4× M4×20)
1. Snap `08_FeedCollar` (`Ø8.30 mm` smooth centering nozzle) into the fork U-trough with its anti-rotation ears aligned.
2. Slide `02_Fork` onto the twin grip tenons and lock with **2× M4×28 mm** cross-bolts + M4 nuts (double shear).
3. *(Optional)* Press **2× `MR84ZZ` (`4×8×3 mm`) bearings** into the flat bed-side recess of `03L` and `03R`.
4. Place `03L` and `03R` inside the upper flush clevis pockets (wider Track 1 flange facing inward) and fasten with **2× M4×20 mm** bolts + M4 nuts; install the **2× lower M4×20 mm** anchor pins + nuts directly below in the coplanar lower bores. Confirm both rollers spin freely with zero rub (`0.7000 mm` verified 360° clearance).

### Step 3 — Choose Your Top Pouch & Band Rigging (Honest Real-World Options)
Choose the rigging style and top-catch option that fits your ammo:

- **Top-Catch Option A — Woven Cloth Pouch (Classic Soft Look)**:
  - Sew a soft dark-grey woven cloth pouch (`~46 mm` wide with a stitched center pinch loop).
  - **Only if shooting ferromagnetic clay balls**, sew a tiny `Ø6×1.8 mm` N52 micro-magnet inside the center fold. *(Reminder: magnets exert `≈ 0 N` on plain non-magnetic plastic/printed balls!)*
- **Top-Catch Option B — `0.55 g` 3D-Printable C-Petal Clip (`10_MagPouchClip.stl`, Recommended for Printed/Plastic/Plain Clay Balls)**:
  - Thread your cloth/microfiber strap through the center tunnel of `10_MagPouchClip.stl` (`0.55 g`, `0.00%` overhang). Its twin PETG C-petals **mechanically grip** 8 mm printed balls, plastic BBs, and plain clay balls directly beneath the top pad without any magnet!
- **Band Routing (Two Modes Supported on `03L/03R`)**:
  - **Simple Pulley Loop (Easiest)**: Loop a light flat/tubular toy elastic band from the lower `M4×20` anchor pin up and over the inner track of `03L/03R` straight to the top pouch—smooth, low-friction, zero-rub path.
  - **Dual-Track Eccentric Routing**: Tie lightweight `Ø0.8 mm` braided Dyneema cord from the pouch over Track 1 (inner groove) into its anchor hole, and wrap a short high-stretch latex loop from Track 2 (outer eccentric groove) down to the lower `M4×20` anchor pin.

### Step 4 — Assemble & Load the 7-Round Magazine (`05`, `06A`, `06B`, `07` + Spring)
1. Drop `07_Follower` into `05_MagBody` (thumb pull-tab protruding cleanly through the front window).
2. Insert the **`0.38×7×108 mm`** compression spring behind the follower, cap the bottom with `06B_BaseLockPin` (knurled button facing out), compress slightly, and slide `06A_MagBase` onto the `45°` dovetail rails until `06B` clicks through the lock hole.
3. Pull the follower tab down and load up to **7× 8 mm toy balls**. Slide the magazine into the grip until `04_MagCatch` clicks locked (the internal wedge automatically spreads the top retention lips so balls wait smoothly against the `09` trigger gate).

---

## 3. Operation & Safety Check

1. **Pop 1 Ball**: Pull the `09` index trigger cleanly backward (`5.4 mm`) and release—one 8 mm ball pops up through `08` straight beneath the top pad.
2. **Pinch & Draw**: Pinch the top loop + ball, fold 90° backward in one smooth motion, aim at a safe paper/cardboard target, and release.
3. **Reload**: Press the left `04` side button to drop the empty magazine (any ball already seated beneath the top pad stays ready!) and slide in a fresh magazine.
4. **Always wear eye protection** and **NEVER load steel BBs, glass marbles, or stones**.
