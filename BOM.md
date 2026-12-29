# Bill of Materials & Printable Parts List / 材料清单 (BOM) 与 14 件打印核对表

Total hardware cost is approximately **$2.50 USD / ¥15–18 RMB** using common metric fasteners. **No magnets and no ball bearings are required** to assemble and shoot (both are optional drop-in upgrades).

全套外购五金均为淘宝/五金店常见通用件，总成本约 **15–18 元人民币**。**免买磁铁、免买轴承即可直接装机把玩**（轴承与磁铁均为预留槽位的可选升级件）。

---

## 1. Purchased Hardware & Consumables / 外购五金与耗材清单

| # | Item (English) | 配件名称（中文） | Specification / 推荐规格 | Qty / 数量 | Purpose / 用途 |
| :-: | --- | --- | --- | :-: | --- |
| 1 | **Filament** | **3D 打印线材** | **PETG** *(or ABS / ASA / Nylon; avoid brittle matte PLA)* | **~180 g** | Prints all 14 parts (`10` C-petal catch relies on PETG elasticity) / 全套 14 件零支撑打印 |
| 2 | **M3 × 20 mm Socket Head Cap Screws + M3 Hex Nuts** | **M3 × 20 mm 内六角圆柱头螺丝 + M3 螺母** | 304 Stainless Steel (DIN 912) | **6 sets** | Clamps Grip Front/Back clamshells (`01A`+`01B`); mid-left screw also acts as `04` MagCatch steel pivot / 对锁握把前后壳兼卡扣轴 |
| 3 | **M4 × 28 mm Socket Head Cap Screws + M4 Hex Nuts** | **M4 × 28 mm 内六角螺丝 + M4 螺母** | 304 Stainless Steel (`M4×25` also fits) | **2 sets** | Double-shear cross-bolts locking `02` Fork onto Grip tenons / 横向双剪切锁紧弓头与握把双榫柱 |
| 4 | **M4 × 20 mm Partially-Threaded Screws + M4 Hex Nuts** | **M4 × 20 mm 半牙内六角螺丝 + M4 螺母** | 304 Stainless Steel *(smooth shank reduces cam friction)* | **4 sets** | **2×** upper `Ø56 mm` cam axles + **2×** lower coplanar power-band anchor pins / 上方 2 根大轮转轴 + 下方 2 根皮筋锚销 |
| 5 | **Light Compression Spring** | **细钢丝轻拉力压簧** | **Wire `0.38–0.40 mm` × OD `7.0–7.2 mm` × Free Length `105–110 mm`** (`k ≈ 23 N/m`) | **1 pc** | Feeds all 7 rounds vertically into the stationary `10` C-petal catch (`28/28` verified capture) / 弹夹供弹压簧（搜“304压簧 0.38×7×108”） |
| 6 | **Latex Power Band + Braided Dyneema Cord + Soft Microfiber Pouch** | **短乳胶蓄能皮筋 + 大力马主弦 + 超轻软皮兜** | Indoor toy: `1430/1632` light latex loop (`~4.5 N` peak); Target: `1745/2040` short loop (`~12 N` peak) + `Ø0.8–1.0 mm` braided Dyneema/UHMWPE line + **`0.45 g` soft microfiber pouch** | **1 set** | Track 1 (inner large groove) routes Dyneema cord to `0.45 g` pouch; Track 2 (outer eccentric lobe) wraps short power band to lower M4 anchor / 双槽复合挂弦系统 |
| 7 | **8 mm Safe Toy Ammo** | **8 mm 安全玩具弹丸** | Print included **`11_PracticeBall.stl`** (`0.36 g`), or use **8 mm hollow plastic toy BBs (`0.30 g`)** / **biodegradable soft clay balls (`0.74 g`)** | **7+ pcs** | 7–8 rounds per magazine; snaps mechanically into stationary `10` fork catch *(NEVER use steel balls!)* / 免磁直卡入弓头固定接球座 |
| 8 | *(Optional)* **MR84ZZ Miniature Ball Bearings** | *（可选进阶）***MR84ZZ 微型滚珠轴承** | **`4 mm` ID × `8 mm` OD × `3 mm` Width** (`MR84ZZ` / `MR84Z`) | *0 or 2 pcs* | Presses into bed-side bearing pocket of `03L/03R` cams (boosts let-off `66.0% → 67.2%`, velocity `29.82 → 30.27 m/s`) / 按入大轮内侧轴承窝 |
| 9 | *(Optional)* **N52 Cylindrical Magnet** | *（可选双模）***N52 钕铁硼圆磁铁** | **`Ø8 × 4 mm`** cylinder | *0 or 1 pc* | Presses into rear pocket of `10` fork catch ONLY if you also want magnetic assist on iron-doped clay balls / 仅玩磁吸泥丸时按需选装 |

---

## 2. All 14 Zero-Support Printable STL Parts / 全套 14 个零支撑打印件核对表

All files in [`stl/`](./stl/) are pre-oriented flat on `Z = 0`. **Set `Support = OFF` for every part!**

| ID | STL Filename (`stl/`) | Dimensions (mm) | Group / Plate | Walls & Infill | Brim / 裙边 | Notes / 功能说明 |
| :-: | --- | :---: | :-: | :---: | :-: | --- |
| `01A` | [`01A_握把前壳_Grip_Front.stl`](./stl/01A_握把前壳_Grip_Front.stl) | `84.5 × 113.0 × 17.8` | Plate A | `5–6` walls, `50%` | None | Left/Front grip half (`-Y`), 6× M3 counterbores & trigger spring bay / 握把前壳 |
| `01B` | [`01B_握把后壳_Grip_Back.stl`](./stl/01B_握把后壳_Grip_Back.stl) | `84.5 × 113.0 × 17.8` | Plate A | `5–6` walls, `50%` | None | Right/Back grip half (`+Y`), 6× captive M3 hex nut sockets & mag-lip opener wedge / 握把后壳 |
| `02` | [`02_供弹弓头_Fork.stl`](./stl/02_供弹弓头_Fork.stl) | `111.8 × 65.6 × 31.9` | Plate A | `5–6` walls, `50%` | None | Outboard double-shear `Ø56 mm` cam yokes, rub-free band corridor & `10` catch mortises (`1.06%` overhang) / 外扩双剪切供弹弓头 |
| `03L` | [`03_复合偏心滚轮L_CompoundRoller_L.stl`](./stl/03_复合偏心滚轮L_CompoundRoller_L.stl) | **`56.0 × 56.0 × 7.8`** | Plate B | `3–4` walls, `25%` | None | Left 8-window spoked single-turn dual-track compound cam + `MR84ZZ` seat (`5.52 g`, `0.00%` overhang) / 左侧 Ø56mm 八窗复合大轮 |
| `03R` | [`03_复合偏心滚轮R_CompoundRoller_R.stl`](./stl/03_复合偏心滚轮R_CompoundRoller_R.stl) | **`56.0 × 56.0 × 7.8`** | Plate B | `3–4` walls, `25%` | None | Right 8-window spoked single-turn dual-track compound cam + `MR84ZZ` seat (`5.52 g`, `0.00%` overhang) / 右侧 Ø56mm 八窗复合大轮 |
| `04` | [`04_弹夹释放卡扣_MagCatch.stl`](./stl/04_弹夹释放卡扣_MagCatch.stl) | `54.0 × 12.5 × 7.6` | Plate B | `4` walls, `30%` | None | Side push-button magazine catch with integral compliant return leaf spring / 一体弹性弹夹释放卡扣 |
| `05` | [`05_空心供弹弹夹_MagBody.stl`](./stl/05_空心供弹弹夹_MagBody.stl) | `17.1 × 91.0 × 13.5` | Plate B | `4` walls, `30%` | None | 7-round `Ø8.8 mm` magazine body with shrouded auto-opening top feed lips / 空心弹簧弹夹主体 |
| `06A` | [`06A_弹夹底盖_MagBase.stl`](./stl/06A_弹夹底盖_MagBase.stl) | `20.8 × 19.6 × 6.8` | Plate B | `4` walls, `30%` | None | Tool-free `45°` dovetail slide-on magazine baseplate / 燕尾快拆弹夹底盖 |
| `06B` | [`06B_尾钮锁销_BaseLockPin.stl`](./stl/06B_尾钮锁销_BaseLockPin.stl) | `9.0 × 9.0 × 14.0` | Plate B | `4` walls, `30%` | **`4 mm` Brim** | Spring-loaded knurled baseplate locking pin / 滚花防脱尾钮锁销 |
| `07` | [`07_托弹板_Follower.stl`](./stl/07_托弹板_Follower.stl) | `8.1 × 13.4 × 17.7` | Plate B | `4` walls, `30%` | **`4 mm` Brim** | Anti-tilt `Ø8.1 mm` ball follower with `45°` thumb pull-tab / 防歪斜托弹板 |
| `08` | [`08_出弹口限位圈_FeedCollar.stl`](./stl/08_出弹口限位圈_FeedCollar.stl) | `15.8 × 13.6 × 5.0` | Plate B | `4` walls, `30%` | None | Smooth `Ø8.30 mm` centering feed nozzle guiding popped balls straight into `10` / 顺滑居中导弹口 |
| `09` | [`09_食指供弹扳机_FeedTrigger.stl`](./stl/09_食指供弹扳机_FeedTrigger.stl) | `53.0 × 14.8 × 14.0` | Plate B | `4` walls, `30%` | None | Single-shot sliding feed gate with twin symmetric bow return springs / 食指环内侧供弹扳机 |
| `10` | [`10_顶部磁吸捏环座_MagPouchClip.stl`](./stl/10_顶部磁吸捏环座_MagPouchClip.stl) | `19.7 × 10.6 × 30.9` | Plate B | `4` walls, `30%` | None | **Scheme 2C Stationary Fork-Mounted Open-Top C-Petal Ball Catch** (`0.00 g` moving plastic, `0.00%` overhang) / 弓头固定敞顶 C 形接球座 |
| `11` | [`11_8mm打印练习弹丸_PracticeBall.stl`](./stl/11_8mm打印练习弹丸_PracticeBall.stl) | `7.9 × 7.9 × 7.6` | Plate B | `3` walls, `30–100%` | None | Zero-support flat-cone `Ø7.90 mm` printable toy practice ammo (`~0.36 g`; clone in slicer!) / 零支撑可成批打印练习丸 |
