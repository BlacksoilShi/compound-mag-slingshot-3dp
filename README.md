# Compound-Cam Magazine-Fed 8mm Toy Slingshot (Scheme 2C)
# 弹夹供弹 Ø56mm 单圈复合大偏心轮弹弓（方案 2C · 100% 零支撑 3D 打印开源版）

[![Live 3D Interactive Demo](https://img.shields.io/badge/Live_3D_WebGL_Demo-Click_to_Play_Online-10b981?style=for-the-badge)](https://blacksoilshi.github.io/compound-mag-slingshot-3dp/)
[![Zero Support](https://img.shields.io/badge/FDM_3D_Print-100%25_Zero_Support-0ea5e9?style=for-the-badge)](#3d-printing--3mf-plates--零支撑切片与分盘说明)
[![Let-Off 67.2%](https://img.shields.io/badge/Full_Draw_Let--Off-67.2%25_(12N→3.94N)-8b5cf6?style=for-the-badge)](#first-principles-2-dof-multibody-physics-benchmark--实件多体动力学实测)
[![License](https://img.shields.io/badge/License-MIT_%2B_CC_BY--SA_4.0-f59e0b?style=for-the-badge)](./LICENSE)

> **🎮 [Play the Live Interactive 3D WebGL Mechanism Demo in Browser / 点击在线试玩三维交互拆装与靶场发射演示](https://blacksoilshi.github.io/compound-mag-slingshot-3dp/)**  
> *(Pull the index-finger trigger to pop an 8mm ball into the stationary fork catch, then draw the Ø56mm compound cams into the 67.2% let-off valley and fire! / 支持网页端直接勾扳机上弹、透视内部连动、换弹夹、体验 Ø56mm 大偏心轮 67.2% 省力谷打靶！)*

![Exploded Assembly of All 14 Watertight Parts](./docs/exploded_assembly_14parts.png)

---

## ✨ Highlights / 核心工程亮点

### English Summary
1. **7-Round In-Grip Magazine + Index-Finger Pop-Up Feed Trigger (`05` + `09`)**: Pull the compliant bow-spring trigger inside the finger loop (`5.4 mm` stroke) to release one 8mm ball straight up through the `Ø8.30 mm` centering feed collar (`08`) into the top catch—hands-free!
2. **Stationary Fork-Mounted Universal Open-Top C-Petal Ball Catch (`10` — `0.00 g` Moving Plastic!)**:
   - Traditional clip-on magnetic pouches force the rubber band to accelerate `~2.36 g` of plastic along with a `0.36 g` toy ball, wasting **85% of kinetic energy** as parasitic pouch mass.
   - **Scheme 2C** locks the compliant PETG C-petal catch rigidly onto the fork shoulders (`20.1 gf` mechanical retention = `27–67 G` shake resistance, **no magnets or steel balls required**—works natively with **3D-printed balls, plastic toy BBs, and biodegradable soft clay balls**, while keeping an optional rear `Ø8×4 mm` N52 pocket). At launch, **only a `0.45 g` microfiber pouch** lifts the ball out of the open top!
3. **Ø56.0 mm 8-Window Ultra-Light Single-Turn Dual-Track Compound Cams (`03L/03R` — `5.52 g`, `I = 1713.5 g·mm²`)**:
   - Built-in **`MR84ZZ` (`4×8×3 mm`) ball-bearing seat** (also works on bare `M4×20` bolts without bearings at `66.0%` let-off!).
   - Rotates only **`193.4°` (~half a turn)** over a `120 mm` draw so Track 2 (`R₂ = 13.1 mm, e₂ = 9.5 mm @ +30°`) drops cleanly into an **`r = 3.60 mm` short-lever valley** while Track 1 (`R₁ = 24.4 mm, e₁ = 2.0 mm @ -150°`) pays out braided Dyneema cord.
   - Verified by 1-µs 2-DOF unilateral-string multibody ODE on the actual exported STLs at an identical **`12.00 N`** peak pull: **holding force drops to `3.94 N` (`67.2%` let-off)** while 3D-printed ball velocity jumps from `16.94 m/s` to **`30.27 m/s` (`+78.7%` velocity / `3.2×` kinetic energy; `+23.9%` faster even than a bare `0.45 g` pouch direct-band slingshot)**!
4. **100% Support-Free FDM Printing & Exhaustive Zero-Overlap Mesh QA**:
   - All **14 watertight STL parts** print flat on the bed with **`0` slicer supports** (`0.00%` overhang `>55°` on the `Ø56 mm` cams, stationary ball catch, and printable practice ball; `853` horizontal `0.20 mm` slices 100% closed).
   - Verified **`0` triangle intersections** across `1,275` static part pairs (`141` adjacent clearances measured to `0.0001 mm` in [`docs/exact_clearances_141_pairs.csv`](./docs/exact_clearances_141_pairs.csv)), `360°` cam rotation, and `1 ms` full-cycle web simulation.

### 中文简介（大白话版）
1. **握把内置 7 发弹簧弹夹 + 食指勾动自动上弹（`05` + `09`）**：食指在护环内往回轻勾 `5.4 mm`，弹夹压簧就会把 1 颗 8mm 弹丸顺着 `08` 居中导弹口垂直顶进弓头正上方的接球座。
2. **10 号「弓头固定敞顶 C 形接球座」——彻底砍掉随飞塑料负担（`0.00 g` 随动塑料）**：
   - 旧版随动抱球座（`2.36 g`）跟着弹丸一起飞会抢走 85% 的动能；**方案 2C** 把接球座固定在弓头双肩燕尾槽上**原地不动**，无需磁铁和铁珠就能稳稳卡住 **3D 打印丸（0.36g）、空心塑料玩具丸（0.30g）和普通环保软泥丸（0.74g）**。拉弓时只用 **`0.45 g` 超轻软皮兜**从敞顶把球提走射出，射完无需等皮兜回正即可秒供下一发。
3. **03 号「Ø56.0 mm 八窗超轻单圈双槽大偏心轮」——满弓省力 `67.2%`、初速提升 `+78.7%`**：
   - 单轮 8 窗镂空仅重 **`5.52 g`**（`0.00%` 悬垂免支撑平打），底面自带 **`MR84ZZ`（`4×8×3 mm`）微型轴承窝**（不买轴承直接穿 `M4×20` 螺丝光杆同样能达到 **`66.0%` 省力、`29.82 m/s` 初速**）。
   - 拉满 `120 mm` 全程只转 **`193.4°`（半圈）**，满弓维持力从 `12.00 N` 骤降到 **`3.94 N`（省力 `67.2%`）**；`0.36 g` 打印丸初速从 `16.94 m/s` 跃升至 **`30.27 m/s`（提速 `+78.7%`；即便对比完全无塑料座的纯 `0.45 g` 轻皮兜直拉 `24.43 m/s`，也在省力 `67.2%` 的同时净提速 `+23.9%`）**！

---

## 🔬 Internal Cutaway & 8-Stage Chronological Storyboard / 内部结构剖切与 8 步连发时序

![Internal Cutaway Diagram](./docs/cutaway_mechanism.png)

![8-Stage Shoot-to-Catch Chronological Storyboard](./docs/shoot_to_catch_8stage_storyboard.png)

---

## 📊 First-Principles 2-DOF Multibody Physics Benchmark / 实件多体动力学实测

Measured directly from the exported STL tetrahedral inertia (`03_CompoundRoller`: `6031.9 mm³`, `5.516 g`, `I_axle = 1713.47 g·mm²`) via `1 µs` 2-DOF unilateral-string ODE ([`src/verify_compound_2dof_ode.py`](./src/verify_compound_2dof_ode.py)), with all configurations normalized to the **exact same `12.00 N` peak finger pull and `120.0 mm` draw**:

![2-DOF Multibody Physics Verification](./docs/compound_2dof_ode_benchmark.png)

| Configuration (`12.00 N` Peak Pull · `120 mm` Draw) | Cam Rotation | Hold @ Full Draw | **Let-Off %** | Stored Energy | **0.36g Printed Ball** | **0.74g Clay Ball** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **1A. Baseline Direct Band + Moving Clip (2.36g)** | `0.0°` | `12.00 N` | `0.0%` | `0.589 J` | `16.94 m/s` | `16.09 m/s` |
| **1C. Mini Ø21.7mm Cam + Moving Clip (2.36g)** | `600.7°` | `7.07 N` | `41.1%` | `0.627 J` | `18.64 m/s` (`+10.0%`) | `17.62 m/s` (`+9.5%`) |
| **2A. Direct Band + Bare 0.45g Soft Pouch (No Cam)** | `0.0°` | `12.00 N` | `0.0%` | `0.559 J` | `24.43 m/s` (`+44.2%`) | `21.98 m/s` (`+36.6%`) |
| **2C-M4. Scheme 2C Ø56mm Cam (Bare M4 Shaft, No Bearing)** | **`193.4°`** | **`4.08 N`** | **`66.0%`** | **`0.849 J`** | **`29.82 m/s`** (**`+76.0%`**) | **`26.88 m/s`** (**`+67.1%`**) |
| **2C-BRG. Scheme 2C Ø56mm Cam (`MR84ZZ` Bearing + Fixed Catch)** | **`193.4°`** | **`3.94 N`** | **`67.2%`** | **`0.865 J`** | **`30.27 m/s`** (**`+78.7%`**) | **`27.30 m/s`** (**`+69.7%`**) |

---

## 🖨️ 3D Printing & 3MF Plates / 零支撑切片与分盘说明

![Zero-Support 14-Part Build Plate](./docs/build_plate_zero_support.png)

**Disable ALL supports (`Support = OFF`) in your slicer!** Every bolt hole, nut socket, magazine bore, and dual-track cam bevel uses `≤45°` self-supporting geometry (`~179.9 g` total PETG):

| Ready-to-Slice 3MF File | Bed Footprint | Recommended Slicer Settings (PETG / ABS / ASA) |
| --- | --- | --- |
| [`3mf/All_In_One_14Parts_整盘打印14件.3mf`](./3mf/All_In_One_14Parts_整盘打印14件.3mf) | `237.2 × 186.3 mm` *(Bambu P1S / X1C / A1)* | `0.16 mm` layer · `4–5` walls · `35–40%` Gyroid · **0 Supports** · `4 mm` outer brim ONLY on `06B` & `07` |
| [`3mf/PlateA_Frame_3Parts_分盘A高强承力骨架3件.3mf`](./3mf/PlateA_Frame_3Parts_分盘A高强承力骨架3件.3mf) | `175.4 × 181.3 mm` *(`01A`, `01B`, `02`)* | `0.16 mm` layer · **`5–6` walls** · **`50%` Gyroid infill** · **0 Supports** · No brim |
| [`3mf/PlateB_Cams_Mag_11Parts_分盘B大轮与弹夹小件11件.3mf`](./3mf/PlateB_Cams_Mag_11Parts_分盘B大轮与弹夹小件11件.3mf) | `148.6 × 100.2 mm` *(**A1 Mini compatible!**)* | `0.16 mm` layer · **`3–4` walls** · **`25–30%` Gyroid** · **0 Supports** · `4 mm` brim ONLY on `06B` & `07` *(clone `11_PracticeBall` 10–20× for extra ammo!)* |

- **Complete Bill of Materials (BOM)**: See **[`BOM.md`](./BOM.md)** (~$2.50 / ¥15–18 standard M3/M4 bolts + 1 light spring; works without magnets or bearings!).
- **Detailed Chinese Rigging & Assembly Guide**: See **[`GUIDE_CN.md`](./GUIDE_CN.md)**.
- **Individual Watertight STLs (`14` parts)**: Located in **[`stl/`](./stl/)**.

---

## 🛠️ Repository Layout & Rebuilding from Source / 仓库目录与参数化重构建

```text
├── index.html                  # Standalone interactive 3D WebGL viewer (GitHub Pages live demo)
├── BOM.md                      # Bilingual (EN + ZH) Bill of Materials & 14-part print checklist
├── GUIDE_CN.md                 # Full Chinese cam-rigging & 4-step assembly manual
├── 3mf/                        # 3 ready-to-slice zero-support multi-part 3MF plates
├── stl/                        # All 14 watertight individual STL files
├── cad/                        # Editable Blender 5.3 project (.blend) & 13-part GLB (.glb)
├── src/                        # 100% parametric Blender Python CAD + 2-DOF physics ODE + QA scripts
└── docs/                       # Studio cutaway/exploded posters, MP4 video & 141-pair clearance CSV
```

To regenerate all 14 STLs, 3MFs, and `.blend` from scratch with Blender 5.2+ / 5.3:
```bash
blender -b --factory-startup --python-exit-code 1 -P src/build_functional.py
blender -b --factory-startup --python-exit-code 1 -P src/verify_compound_2dof_ode.py
```

---

## ⚠️ Safety Notice / 安全玩具声明

- **Safe Toy Ammo Only**: Designed strictly for **lightweight 8 mm 3D-printed practice balls (`0.36 g`, `11_PracticeBall.stl`), hollow plastic toy BBs (`0.30 g`), or biodegradable soft clay balls (`0.74 g`)** paired with light latex bands (`4.5–12 N` draw).
- **NEVER shoot steel balls, metal shot, glass marbles, or stones.**
- Print structural parts (`01A`, `01B`, `02`, `03L/R`, `10`) in tough **PETG / ABS / ASA / Nylon** (do NOT use brittle matte PLA). Always wear **eye protection** during assembly and target practice, and never aim at people or animals.

---

## 📜 License / 开源协议

- **Parametric CAD Scripts, Physics Solvers & Web 3D Viewer (`src/`, `index.html`)**: [**MIT License**](./LICENSE)
- **3D Printable Models, CAD Assemblies & Documentation (`stl/`, `3mf/`, `cad/`, `docs/`)**: [**Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**](./LICENSE)
