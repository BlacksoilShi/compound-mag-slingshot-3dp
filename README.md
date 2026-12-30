# Vibe Making · Flush Ø17.6mm Magazine-Fed 8mm Toy Slingshot (v2.0)

> **[🇨🇳 阅读完整中文文档 (README_CN.md)](./README_CN.md)** · **[🎮 Live 3D Interactive Demo (EN / 中文)](https://blacksoilshi.github.io/compound-mag-slingshot-3dp/?lang=en)** · **[🎬 38s High-Impact Shooting, One-Take Disassembly & 3D-Print Film (EN)](./docs/video/3d-assembly-shooting-en-share.mp4)** · **[🎬 中文版 38 秒高冲击试射与一镜慢拆短片](./docs/video/3d-assembly-shooting-zh-share.mp4)**

[![Live 3D WebGL Demo](https://img.shields.io/badge/Live_3D_Demo-EN_%2F_中文_Interactive-10b981?style=for-the-badge)](https://blacksoilshi.github.io/compound-mag-slingshot-3dp/?lang=en)
[![Zero Support](https://img.shields.io/badge/3D_Print-14_Parts_%C2%B7_0_Supports-0ea5e9?style=for-the-badge)](#3d-printing--zero-support-3mf-plates-a1-mini-ready)
[![0 Overlaps](https://img.shields.io/badge/BVH_Mesh_Audit-1%2C275_Pairs_%C2%B7_0_Overlaps-8b5cf6?style=for-the-badge)](./PHYSICS_AND_FORCES_EN.md)
[![License](https://img.shields.io/badge/License-MIT_%2B_CC_BY--SA_4.0-f59e0b?style=for-the-badge)](./LICENSE)

**From a single prompt to 14 zero-support watertight 3D-printable parts.**  
This repository documents a complete **Vibe Making** hardware project: an open-source, 1:1 compact **7-round magazine-fed 8 mm toy slingshot** featuring **flush Ø17.6 mm internal dual-track rollers (18% fork-width proportion)**, an **index-finger bow-spring pop-up trigger**, and **two honest real-world top-catch build options** (sewn woven cloth pouch or a `0.55 g` 3D-printable compliant C-petal clip).

![Vibe Making Evolution: v1.0 Ø56mm → v1.5 Ø22.4mm → v2.0 Ø17.6mm Flush Rollers & Woven Pouch](./docs/en/04_vibe_making_evolution_en.png)

---

## ✨ What Changed in Unified v2.0 (The Vibe Making Iteration Arc)

Every aesthetic and mechanical review in this project went straight back into parametric Blender/BMesh Python CAD (`src/build_functional.py`), automated zero-overlap audits (`src/qa_audit_functional.py`), and Cycles look-dev:

1. **Shrunk Outboard Cams (`Ø56.0 mm`) → Flush Internal Rollers (`Ø17.6 mm`, 18% Fork Ratio)**:
   - Retired the oversized `Ø56.0 mm` external wheels (`111.8 mm` wide) that broke the original compact silhouette.
   - Unified both printable CAD and 3D film visuals to **`Ø17.60 × 8.80 mm` flush dual-track rollers** tucked completely below the `140.36 mm` crest of the **`91.98 mm` compact fork** (`1.04 g` each, `I_axle = 34.4 g·mm²`, `0.00%` overhang, built-in **`MR84ZZ` `4×8×3 mm` bearing pocket**—also runs directly on bare `M4×20` bolts).
   - Raised the printable fork's clevis floor (`Z = 121.40 mm`, `+1.00 mm` clean gap below the wheel) to remove excess negative space underneath the smaller roller.
2. **One-Step Direct Pop-Up Under the Top Pad (No Extra Lift Step)**:
   - Removed the stationary fork-mounted catch that forced an extra manual lift. Pulling the `09` bow-spring index trigger (`5.4 mm` stroke) pops one 8 mm ball straight through the `08` centering nozzle directly beneath the top pouch—pinch the top loop and draw in one continuous motion.
3. **Strict Engineering Honesty: Animation vs. Real-World Physics**:
   - In our 3D concept animations, the orange ball pops cleanly beneath a soft dark-grey stitched cloth pouch to illustrate the one-step action.
   - **Real-world physics fact**: An isolated 8 mm printed PETG ball (`11_PracticeBall.stl`, `254.3 mm³`, estimated `0.323 g`) experiences `3.17 mN` downward gravity once clear of the follower, and **`≈ 0 N` magnetic attraction on plain non-magnetic plastic/PLA/PETG**. A magnet alone **cannot suspend non-magnetic plastic balls**!
   - Therefore, v2.0 ships **two honest real-world build options**:
     - **Option A — Woven Cloth Pouch**: Sew a soft dark-grey woven pouch for tactile feel; optionally hide a tiny `Ø6×1.8 mm` N52 magnet inside the center fold **only when shooting ferromagnetic clay balls**.
     - **Option B — `0.55 g` 3D-Printable C-Petal Top Pad (`10_MagPouchClip.stl`)**: Thread the included `0.55 g` (`0.00%` overhang) PETG C-petal clip onto the center of the cloth pouch for **magnet-free mechanical capture** of printed, plastic, or plain clay balls!
   - All unverified launch-speed and let-off marketing claims have been removed from our public deliverables until physically measured on printed hardware.

---

## 🔬 Full Bilingual Engineering Diagrams / 详细双语工程图解

All 6 technical diagrams are available in both **[English (`docs/en/`)](./docs/en/)** and **[Chinese (`docs/zh/`)](./docs/zh/)** using 100% original self-rendered CAD & WebGL assets:

### 1. Internal Cutaway Mechanism
![Internal Cutaway Mechanism (EN)](./docs/en/01_cutaway_mechanism_en.png)

### 2. Complete 14-Part Zero-Support Exploded Assembly
![14-Part Exploded Assembly (EN)](./docs/en/02_exploded_assembly_en.png)

### 3. Exact 0.0001 mm Clearance Audit & Honest Newtonian Force Breakdown
Read the full written analysis in **[`PHYSICS_AND_FORCES_EN.md`](./PHYSICS_AND_FORCES_EN.md)** ([中文版 `PHYSICS_AND_FORCES_CN.md`](./PHYSICS_AND_FORCES_CN.md)) and raw 145-pair CSV in **[`docs/exact_clearances_145_pairs.csv`](./docs/exact_clearances_145_pairs.csv)**.

![Clearance Audit and Honest Force Breakdown (EN)](./docs/en/05_clearance_and_force_analysis_en.png)

### 4. 8-Stage Chronological Action Storyboard (1 ms Audited)
![8-Stage Action Storyboard (EN)](./docs/en/06_8stage_action_storyboard_en.png)

---

## 🖨️ 3D Printing & Zero-Support 3MF Plates (A1 Mini Ready!)

![Zero-Support 14-Part Build Plate (EN)](./docs/en/03_build_plate_zero_support_en.png)

**Disable ALL supports (`Support = OFF`) in your slicer.** Every bolt bore, captive hex nut socket, dovetail rail, and `Ø17.6 mm` flush roller uses `≤45°` self-supporting geometry (`14/14` STLs pass `qa_check.py --profile print` with `0` errors / `0` warnings; `846` closed `0.20 mm` horizontal slices; **`~136.4 g`** total PETG).

| Ready-to-Slice 3MF File | Bed Footprint | Printer Fit | Recommended Slicer Settings (PETG / ABS / Nylon) |
| --- | :---: | :---: | --- |
| [`3mf/PlateA_Frame_3Parts_分盘A高强承力骨架3件.3mf`](./3mf/PlateA_Frame_3Parts_分盘A高强承力骨架3件.3mf) | **`175.4 × 156.4 mm`** | **Bambu A1 Mini (`180×180`) + All** | `0.16 mm` layer · **`5–6` walls** · **`50%` Gyroid** · **0 Supports** · No brim |
| [`3mf/PlateB_Cams_Mag_11Parts_分盘B大轮与弹夹小件11件.3mf`](./3mf/PlateB_Cams_Mag_11Parts_分盘B大轮与弹夹小件11件.3mf) | **`109.5 × 91.0 mm`** | **Bambu A1 Mini (`180×180`) + All** | `0.16 mm` layer · **`3–4` walls** · **`25–30%` Gyroid** · **0 Supports** · **`4 mm` brim ONLY on `06B` & `07`** |
| [`3mf/All_In_One_14Parts_整盘打印14件.3mf`](./3mf/All_In_One_14Parts_整盘打印14件.3mf) | **`219.0 × 157.4 mm`** | **P1S / X1C / A1 / Ender-3 (`≥220`)** | All 14 parts on one plate · `4–5` walls · `35–40%` Gyroid · **0 Supports** |

- **Bill of Materials (~$2.50 USD / ¥15 RMB)**: **[`BOM.md`](./BOM.md)**
- **Full Assembly & Rigging Guides**: **[English `GUIDE_EN.md`](./GUIDE_EN.md)** · **[中文 `GUIDE_CN.md`](./GUIDE_CN.md)**
- **Individual Watertight STLs (`14` parts)**: **[`stl/`](./stl/)**

---

## 🛠️ Repository Layout & Rebuilding From Source

```text
├── index.html                      # Bilingual (EN / 中文) standalone interactive 3D WebGL demo
├── README.md / README_CN.md        # Complete English & Chinese documentation
├── BOM.md                          # Bilingual Bill of Materials & 14-part print checklist
├── GUIDE_EN.md / GUIDE_CN.md       # Step-by-step printing, rigging & assembly manuals
├── PHYSICS_AND_FORCES_EN.md / _CN  # 145-pair clearance report & honest force separation
├── 3mf/                            # 3 zero-support 3MF plates (Plate A & B both A1 Mini ready!)
├── stl/                            # All 14 watertight individual STL files
├── cad/                            # Editable Blender 5.3 assembly (.blend) & 13-part web GLB
├── docs/
│   ├── en/                         # 6 high-resolution English technical diagrams (PNG)
│   ├── zh/                         # 6 high-resolution Chinese technical diagrams (PNG)
│   ├── video/                      # Bilingual 1080p Vibe Making promo films (EN & ZH MP4)
│   └── exact_clearances_145_pairs.csv
└── src/                            # Parametric Blender Python CAD, QA audit, diagram & film code
```

Regenerate all 14 STLs, 3MFs, `.blend`, and QA audits cleanly with Blender 5.2+ / 5.3:
```bash
blender -b --factory-startup --python-exit-code 1 -P src/build_functional.py
blender -b --factory-startup --python-exit-code 1 -P src/qa_audit_functional.py
```

---

## ⚠️ Safety Notice

- **Safe Lightweight Toy Ammo Only**: Designed strictly for **lightweight 8 mm 3D-printed practice balls (`0.323 g`, `11_PracticeBall.stl`), hollow plastic toy BBs, or biodegradable soft clay balls** with light toy bands.
- **NEVER launch steel balls, metal shot, glass marbles, or stones.**
- Print load-bearing parts (`01A`, `01B`, `02`, `03L/R`, `10`) in tough **PETG / ABS / ASA / Nylon** (avoid brittle matte PLA). Always wear **eye protection** during assembly and target practice, and never aim at people or animals.

---

## 📜 License

- **Parametric CAD Scripts, QA Tools, Film Code & Web Viewer (`src/`, `index.html`)**: [**MIT License**](./LICENSE)
- **3D Printable Models, CAD Assemblies & Documentation (`stl/`, `3mf/`, `cad/`, `docs/`)**: [**CC BY-SA 4.0**](./LICENSE)
