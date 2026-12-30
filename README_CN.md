# Vibe Making · 齐平 Ø17.6mm 弹夹供弹 8mm 玩具弹弓（开源统一版 v2.0）

> **[🇺🇸 Read Full English Documentation (README.md)](./README.md)** · **[🎮 在线试玩 3D 交互拆装与打靶（中 / EN 一键切换）](https://blacksoilshi.github.io/compound-mag-slingshot-3dp/)** · **[🎬 38 秒高冲击试射、一镜慢拆与 3D 打印图纸短片（中文）](./docs/video/3d-assembly-shooting-zh-share.mp4)** · **[🎬 English 38s Shooting & One-Take Disassembly Film](./docs/video/3d-assembly-shooting-en-share.mp4)**

[![在线 3D 演示](https://img.shields.io/badge/在线_3D_WebGL_演示-点击浏览器试玩-10b981?style=for-the-badge)](https://blacksoilshi.github.io/compound-mag-slingshot-3dp/)
[![零支撑打印](https://img.shields.io/badge/FDM_3D_打印-全套_14_件零支撑-0ea5e9?style=for-the-badge)](#3d-打印与零支撑-3mf-分盘a1-mini-直接开打)
[![零穿模实测](https://img.shields.io/badge/三维净距实测-1%2C275_对_0_穿模-8b5cf6?style=for-the-badge)](./PHYSICS_AND_FORCES_CN.md)
[![开源协议](https://img.shields.io/badge/License-MIT_%2B_CC_BY--SA_4.0-f59e0b?style=for-the-badge)](./LICENSE)

**从一句自然语言需求，到全套 14 件 100% 零支撑可打印开源硬件。**  
这是一个完整的 **Vibe Making** 硬件共创开源仓库：把每一轮对比例、动作步骤和物理严谨性的真实反馈，直接落成参数化 Python CAD（Blender/BMesh）、全件逐对 0.0001 mm 净距审计、Cycles 织物视觉打样与可直接在浏览器试玩的双语 3D 交互演示。

![Vibe Making 真实迭代演变：v1.0 Ø56mm → v1.5 Ø22.4mm → v2.0 Ø17.6mm 齐平小轮与织物软兜](./docs/zh/04_vibe_making_evolution_zh.png)

---

## ✨ v2.0 统一版到底改对了什么？（Vibe Making 真实迭代记录）

1. **大外挂轮（Ø56.0 mm）→ 齐平内嵌小轮（Ø17.6 mm · 18% 原版弓头比例）**：
   - 淘汰了破坏握持比例的 `Ø56.0 mm` 外挂大轮（`111.8 mm` 宽）。
   - 实件 CAD 与 3D 演示影片全面统一为 **`Ø17.60 × 8.80 mm` 齐平双槽内嵌小轮**，顶缘完全藏入 `91.98 mm` 紧凑弓头轮廓内（`Z_max = 140.00 < 140.36 mm`），单轮仅重 **`1.04 g`**（`I_axle = 34.4 g·mm²`，`0.00%` 悬垂免支撑），底面内建 **`MR84ZZ`（`4×8×3 mm`）微型轴承窝**（不买轴承也可直接穿 `M4×20` 螺丝光杆）。
   - 同步把实件弓头轮仓底面抬高至 `Z = 121.40 mm`（与小轮下缘留出 `+1.00 mm` 干净间隙），彻底消除缩小滚轮后底部多出的空洞。
2. **一步弹出直达顶兜正下方（去掉多余的“先提球、再后拉”步骤）**：
   - 去掉了多占一步手部动作的弓头固定底座。食指轻勾 `09` 双弓簧供弹扳机（`5.4 mm` 行程），8 mm 弹丸经 `08` 居中导弹口垂直弹出，**直接就位于顶部软兜 / 垫片正下方**——手指直接捏住顶环后拉即可连贯发射。
3. **严格区分「3D 动画演示」与「真实物理落地」**：
   - 影片与交互页里的织物软兜悬停画面用于直观展示“一步弹出、捏顶后拉”的动作路径，**明确标注为 3D 动作演示，不冒充实物实测数据**。
   - **真实物理核算**：一颗导出 STL 按 100% PETG 估算的 8 mm 打印球（`11_PracticeBall.stl`，`254.3 mm³`，约 **`0.323 g`**）脱离托弹板后弹簧直接推力归零，仅受 **`3.17 mN` 向下重力**；对普通无磁塑料/打印丸而言，**磁吸力 `≈ 0 N`**，单靠磁铁**不可能让普通塑料球悬停在布兜下方**。
   - 因此 v2.0 给出**两套诚实可落地的顶兜实作方案**：
     - **实作方案 A · 原版感织物软兜**：缝制深灰柔软织物软兜还原轻巧手感；仅在使用**含铁磁吸泥丸**时，可在布兜夹层内缝藏一颗 `Ø6×1.8 mm` N52 微磁。
     - **实作方案 B · 附带 `0.55 g` 3D 打印 C 爪垫片（`10_MagPouchClip.stl`）**：直接把这套仅重 `0.55 g`（`0.00%` 悬垂）的 PETG 弹性抱爪穿在布兜中央，**不靠磁铁也能机械稳稳卡住** 8 mm 打印丸、塑料丸和普通泥丸！
   - 所有未经实物测速仪实测的初速、省力百分比均已从公开宣传标题中移除。

---

## 🔬 全套 6 组中文详细图解（英文同款见 [`docs/en/`](./docs/en/)）

全套图解 100% 使用自制 Blender Cycles 与 WebGL 渲染素材，不含任何第三方视频截图：

### 1. 内部供弹与齐平小轮剖切图
![内部结构剖切图](./docs/zh/01_cutaway_mechanism_zh.png)

### 2. 全套 14 件零支撑爆炸组装图
![全套 14 件爆炸组装图](./docs/zh/02_exploded_assembly_zh.png)

### 3. 全件 0.0001 mm 实测三维净距 ＆ 弹力 / 磁力 / 机械接球诚实受力分析
完整文字分析见 **[`PHYSICS_AND_FORCES_CN.md`](./PHYSICS_AND_FORCES_CN.md)**（[English `PHYSICS_AND_FORCES_EN.md`](./PHYSICS_AND_FORCES_EN.md)），全部 145 组逐对实测原始数据见 **[`docs/exact_clearances_145_pairs.csv`](./docs/exact_clearances_145_pairs.csv)**。

![全件实测间距与诚实受力分析](./docs/zh/05_clearance_and_force_analysis_zh.png)

### 4. 从捏顶一步拉射到次发弹出直达：8 步完整动作时序图（1 ms 审计 0 穿模）
![8 步完整动作时序图](./docs/zh/06_8stage_action_storyboard_zh.png)

---

## 🖨️ 3D 打印与零支撑 3MF 分盘（A1 Mini 直接开打！）

![零支撑整盘热床摆放图](./docs/zh/03_build_plate_zero_support_zh.png)

**请在切片软件中彻底关闭支撑（`Support = OFF`）！** 所有螺丝孔、六角螺母槽、燕尾滑轨与 Ø17.6 mm 双槽小轮均按 `≤45°` 自支撑设计，14 个 STL 全部通过 `qa_check.py --profile print`（**0 报错 0 警告**）及 **846 层 0.20 mm 切片 100% 闭合验证**，整套 PETG 耗材仅约 **`136.4 g`**。

| 预排好 3MF 分盘文件 | 热床占地 | 适配机型 | 推荐切片参数（PETG / ABS / 尼龙） |
| --- | :---: | :---: | --- |
| [`3mf/PlateA_Frame_3Parts_分盘A高强承力骨架3件.3mf`](./3mf/PlateA_Frame_3Parts_分盘A高强承力骨架3件.3mf) | **`175.4 × 156.4 mm`** | **拓竹 A1 Mini（180×180）及全部机型** | 0.16 mm 层高 · **5–6 墙** · **50% 螺旋体填充** · **0 支撑** · 无裙边 |
| [`3mf/PlateB_Cams_Mag_11Parts_分盘B大轮与弹夹小件11件.3mf`](./3mf/PlateB_Cams_Mag_11Parts_分盘B大轮与弹夹小件11件.3mf) | **`109.5 × 91.0 mm`** | **拓竹 A1 Mini（180×180）及全部机型** | 0.16 mm 层高 · **3–4 墙** · **25–30% 填充** · **0 支撑** · 仅 `06B` 与 `07` 开 **4 mm 外裙边** |
| [`3mf/All_In_One_14Parts_整盘打印14件.3mf`](./3mf/All_In_One_14Parts_整盘打印14件.3mf) | **`219.0 × 157.4 mm`** | **P1S / X1C / A1 / Ender-3（≥220 热床）** | 14 件一盘齐打 · 4–5 墙 · 35–40% 填充 · **0 支撑** |

- **五金采购清单（约 ¥15 元，含中英对照）**：见 **[`BOM.md`](./BOM.md)**
- **手把手打印、挂筋与 4 步装机手册**：**[中文 `GUIDE_CN.md`](./GUIDE_CN.md)** · **[English `GUIDE_EN.md`](./GUIDE_EN.md)**
- **14 个独立水密 STL**：位于 **[`stl/`](./stl/)**

---

## ⚠️ 安全玩具声明

- **仅限安全轻质玩具弹丸**：专供 **8 mm 3D 打印练习丸（`11_PracticeBall.stl`，约 `0.323 g`）、空心塑料玩具丸或可降解环保软泥丸** 搭配轻拉力玩具皮筋使用。
- **严禁发射钢珠、铁珠、玻璃珠或石子！**
- 承力主件（`01A`、`01B`、`02`、`03L/R`、`10`）强烈建议使用韧性更好的 **PETG / ABS / ASA / 尼龙** 打印（不要用脆性哑光 PLA）。装配、挂筋与试射请务必**佩戴护目镜**，绝对不要对人或动物瞄准。

---

## 📜 开源协议

- **参数化 CAD 代码、质检脚本、宣传片源码与网页 3D 交互程序（`src/`、`index.html`）**：[**MIT License**](./LICENSE)
- **3D 打印模型、CAD 工程文件与双语图解文档（`stl/`、`3mf/`、`cad/`、`docs/`）**：[**CC BY-SA 4.0**](./LICENSE)
