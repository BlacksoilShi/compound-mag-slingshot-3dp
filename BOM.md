# Bill of Materials & Printable Parts List / 材料清单 (BOM) 与 14 件核对表 (v2.0)

Total hardware cost is approximately **$2.50 USD / ¥15 RMB** using common metric fasteners. **No magnets and no ball bearings are required** to print, assemble, and play (both are optional drop-in upgrades).

全套外购五金均为常见标准件，总成本约 **15 元人民币**。**免买磁铁、免买轴承即可直接打印装机把玩**（微型轴承与微磁铁均为按需可选升级件）。

---

## 1. Purchased Hardware & Consumables / 外购五金与耗材清单

| # | Item (English) | 配件名称（中文） | Specification / 推荐规格 | Qty / 数量 | Purpose / 用途 |
| :-: | --- | --- | --- | :-: | --- |
| 1 | **Filament** | **3D 打印线材** | **PETG** *(or ABS / ASA / Nylon; avoid brittle matte PLA)* | **~137 g** | Prints all 14 zero-support parts (`10` C-petal clip relies on PETG elasticity) / 全套 14 件零支撑打印 |
| 2 | **M3 × 20 mm Socket Head Cap Screws + M3 Hex Nuts** | **M3 × 20 mm 内六角螺丝 + M3 螺母** | 304 Stainless Steel (DIN 912) | **6 sets** | Clamps Grip clamshells (`01A`+`01B`); mid-left screw doubles as `04` MagCatch steel pivot / 对锁握把兼卡扣轴 |
| 3 | **M4 × 28 mm Socket Head Cap Screws + M4 Hex Nuts** | **M4 × 28 mm 内六角螺丝 + M4 螺母** | 304 Stainless Steel (`M4×25` also fits) | **2 sets** | Double-shear cross-bolts locking `02` Compact Fork onto grip tenons / 横向双剪切锁紧弓头与握把 |
| 4 | **M4 × 20 mm Partially-Threaded Screws + M4 Hex Nuts** | **M4 × 20 mm 半牙内六角螺丝 + M4 螺母** | 304 Stainless Steel *(smooth shank reduces roller friction)* | **4 sets** | **2×** upper `Ø17.6 mm` flush roller axles + **2×** lower anchor pins inside the `91.98 mm` fork / 上方 2 根小轮轴 + 下方 2 根蓄能锚销 |
| 5 | **Light Compression Spring** | **细钢丝轻拉力压簧** | **Wire `0.38–0.40 mm` × OD `7.0–7.2 mm` × Free Length `105–110 mm`** | **1 pc** | Feeds all 7 rounds vertically through `08` Feed Nozzle (search `"304 压簧 0.38×7×108"`) / 7 发弹夹供弹压簧 |
| 6 | **Toy Elastic Band + Soft Woven Cloth Pouch** | **玩具轻乳胶皮筋 + 柔软织物/超纤皮兜** | Light toy band (`1430`/`1632` or `0.45–0.55 mm` flat band) + sewn dark-grey woven cloth pouch (or `0.45 g` microfiber pouch) + optional `Ø0.8 mm` braided Dyneema line for dual-track routing | **1 set** | Option A: pure woven cloth pouch; Option B: slip on `10_MagPouchClip.stl` (`0.55 g`) for magnet-free capture of printed/plastic balls / 织物软兜或穿装 0.55g C 爪垫片 |
| 7 | **8 mm Safe Toy Ammo** | **8 mm 安全玩具弹丸** | Print included **`11_PracticeBall.stl`** (`~0.323 g` PETG), or **8 mm hollow plastic toy BBs** / **biodegradable soft clay balls** | **7+ pcs** | 7 rounds per magazine *(NEVER use steel balls or glass marbles!)* / 仅限轻质安全玩具弹丸 |
| 8 | *(Optional)* **MR84ZZ Miniature Ball Bearings** | *（可选）***MR84ZZ 微型滚珠轴承** | **`4 mm` ID × `8 mm` OD × `3 mm` Width** (`MR84ZZ`) | *0 or 2 pcs* | Drops into the bed-side bearing pocket of `03L/03R` `Ø17.6 mm` rollers for silky rotation / 压入小轮内侧轴承窝 |
| 9 | *(Optional)* **Micro N52 Disc Magnet** | *（可选）***N52 微型圆片磁铁** | **`Ø6 × 1.8 mm`** N52 disc | *0 or 1 pc* | ONLY if shooting **ferromagnetic clay balls** (sew inside cloth pouch center fold or seat into `10_MagPouchClip` pocket). **Does NOT attract plain plastic balls!** / 仅打含铁磁吸泥丸时选装，对普通无磁塑料球无效 |

---

## 2. All 14 Zero-Support Printable STL Parts / 全套 14 个零支撑打印件核对表

All files in [`stl/`](./stl/) are pre-oriented flat on `Z = 0` and pass `qa_check.py --profile print` (`0` errors, `0` warnings, `846` closed `0.20 mm` slices). **Set `Support = OFF` for every part!**

| ID | STL Filename (`stl/`) | Dimensions (mm) | Volume (mm³) | Est. PETG | Plate | Brim | Notes / 功能说明 |
| :-: | --- | :---: | ---: | ---: | :-: | :-: | --- |
| `01A` | [`01A_握把前壳_Grip_Front.stl`](./stl/01A_握把前壳_Grip_Front.stl) | `84.45 × 113.00 × 17.76` | `35,948.6` | `35.6 g` | Plate A | None | Left/Front grip half (`-Y`), 6× M3 counterbores & trigger spring bay / 握把前壳 |
| `01B` | [`01B_握把后壳_Grip_Back.stl`](./stl/01B_握把后壳_Grip_Back.stl) | `84.45 × 113.00 × 17.76` | `36,697.4` | `36.4 g` | Plate A | None | Right/Back grip half (`+Y`), 6× captive M3 nut sockets & lip-opener wedge / 握把后壳 |
| `02` | [`02_供弹弓头_Fork.stl`](./stl/02_供弹弓头_Fork.stl) | **`91.98 × 37.88 × 31.88`** | `45,251.1` | `44.8 g` | Plate A | None | **1:1 Compact Fork** with flush `Ø17.6 mm` pockets, raised clevis floor (`Z=121.4`) & `1.21%` overhang / 紧凑齐平小轮弓头 |
| `03L` | [`03_复合偏心滚轮L_CompoundRoller_L.stl`](./stl/03_复合偏心滚轮L_CompoundRoller_L.stl) | **`17.60 × 17.60 × 8.80`** | `1,133.8` | `1.3 g` | Plate B | None | Left flush dual-track internal roller (`18%` ratio, `MR84ZZ` seat, `0.00%` overhang) / 左齐平内嵌小轮 |
| `03R` | [`03_复合偏心滚轮R_CompoundRoller_R.stl`](./stl/03_复合偏心滚轮R_CompoundRoller_R.stl) | **`17.60 × 17.60 × 8.80`** | `1,133.8` | `1.3 g` | Plate B | None | Right flush dual-track internal roller (`18%` ratio, `MR84ZZ` seat, `0.00%` overhang) / 右齐平内嵌小轮 |
| `04` | [`04_弹夹释放卡扣_MagCatch.stl`](./stl/04_弹夹释放卡扣_MagCatch.stl) | `53.99 × 12.45 × 7.60` | `1,690.4` | `1.9 g` | Plate B | None | Side push-button mag catch with integral compliant return leaf / 一体弹性弹夹释放卡扣 |
| `05` | [`05_空心供弹弹夹_MagBody.stl`](./stl/05_空心供弹弹夹_MagBody.stl) | `17.10 × 91.00 × 12.20` | `11,058.3` | `10.5 g` | Plate B | None | 7-round `Ø8.8 mm` magazine body with auto-opening top feed lips / 空心供弹弹夹 |
| `06A` | [`06A_弹夹底盖_MagBase.stl`](./stl/06A_弹夹底盖_MagBase.stl) | `20.60 × 15.20 × 4.50` | `673.2` | `0.8 g` | Plate B | None | Tool-free `45°` dovetail slide-on baseplate (`0.00%` overhang) / 燕尾快拆弹夹底盖 |
| `06B` | [`06B_尾钮锁销_BaseLockPin.stl`](./stl/06B_尾钮锁销_BaseLockPin.stl) | `8.10 × 8.10 × 12.20` | `320.4` | `0.4 g` | Plate B | **`4 mm`** | Spring-loaded knurled baseplate locking pin / 滚花防脱尾钮锁销 |
| `07` | [`07_托弹板_Follower.stl`](./stl/07_托弹板_Follower.stl) | `8.10 × 11.20 × 14.50` | `765.6` | `0.9 g` | Plate B | **`4 mm`** | Anti-tilt `Ø8.1 mm` follower with `45°` thumb pull-tab / 防歪斜托弹板 |
| `08` | [`08_出弹口限位圈_FeedCollar.stl`](./stl/08_出弹口限位圈_FeedCollar.stl) | `15.60 × 15.60 × 4.90` | `394.8` | `0.5 g` | Plate B | None | Smooth `Ø8.30 mm` centering feed nozzle guiding popped balls straight up / 居中导向出弹口 |
| `09` | [`09_食指供弹扳机_FeedTrigger.stl`](./stl/09_食指供弹扳机_FeedTrigger.stl) | `45.80 × 16.50 × 13.80` | `843.7` | `1.0 g` | Plate B | None | Single-shot sliding feed gate with twin bow return springs (`0.02%` overhang) / 食指双弓簧扳机 |
| `10` | [`10_顶部磁吸捏环座_MagPouchClip.stl`](./stl/10_顶部磁吸捏环座_MagPouchClip.stl) | `22.60 × 12.20 × 7.25` | `597.3` | `0.7 g` | Plate B | None | **Optional `0.55 g` Skeleton C-Petal Top Catch** (`0.00%` overhang) for magnet-free capture of printed/plastic balls / 可选 0.55g 顶兜机械 C 爪垫片 |
| `11` | [`11_8mm打印练习弹丸_PracticeBall.stl`](./stl/11_8mm打印练习弹丸_PracticeBall.stl) | `7.90 × 7.90 × 7.57` | `254.3` | `0.3 g` | Plate B | None | Zero-support flat-cone `Ø7.90 mm` printable toy ball (`~0.323 g` @ 100% PETG, `0.00%` overhang; clone in slicer!) / 零支撑 8mm 练习丸 |
| — | **Total (All 14 Parts)** | — | **`136,412.6`** | **`~136.4 g`** | **A+B** | — | Both Plate A (`175.4×156.4`) and Plate B (`109.5×91.0`) fit **Bambu A1 Mini**! |
