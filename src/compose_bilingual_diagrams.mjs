/**
 * Bilingual (ZH + EN) Technical Diagram Suite Generator (6 Diagrams x 2 Languages = 12 High-Res PNGs)
 * Unified for the 1:1 Compact Flush Ø17.6mm Roller (18% proportion) + Woven Cloth Pouch / 0.55g C-Petal Catch Edition.
 * Uses 100% self-rendered Blender Cycles / WebGL assets (zero third-party screenshots -> safe for public GitHub & X!).
 */
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';

const ROOT = '/Volumes/workspace/ai/物理学';
const QA_FUNC = path.join(ROOT, '.qa', 'print_functional');
const QA_CMP = path.join(ROOT, '.qa', 'mesh_audit_compare');
const SHOT_DIR = path.join(QA_FUNC, 'web_shots');
const OUT_ZH = path.join(ROOT, '中英双版详细图解', 'zh');
const OUT_EN = path.join(ROOT, '中英双版详细图解', 'en');
const PRINT_DIR = path.join(ROOT, '3D打印版-供弹可发射改装版');
const CMP_DIR = path.join(ROOT, '分件网格复查对比');
for (const d of [OUT_ZH, OUT_EN, CMP_DIR]) fs.mkdirSync(d, { recursive: true });

const meta = JSON.parse(fs.readFileSync(path.join(QA_FUNC, 'render_anchors.json'), 'utf8'));
const qa = JSON.parse(fs.readFileSync(path.join(QA_FUNC, 'qa_audit_report.json'), 'utf8'));
const clr = JSON.parse(fs.readFileSync(path.join(QA_CMP, 'exact_clearances.json'), 'utf8'));
const audit1ms = JSON.parse(fs.readFileSync(path.join(QA_FUNC, 'audit_1ms_report.json'), 'utf8'));

const b64 = (absPath) => fs.readFileSync(absPath).toString('base64');
const cutB64 = b64(path.join(QA_FUNC, 'cutaway_raw.png'));
const expB64 = b64(path.join(QA_FUNC, 'exploded_raw.png'));
const bedB64 = b64(path.join(QA_FUNC, 'plate_raw.png'));
const magB64 = b64(path.join(QA_FUNC, 'mag_top_closeup_raw.png'));
const old56B64 = b64(path.join(QA_FUNC, 'anim_preview', 'preview_f245.png'));
const compact22B64 = b64(path.join(ROOT, '.qa', 'compact_film', 'wide', 'frame_0022.png'));
const woven18B64 = b64(path.join(ROOT, '.qa', 'woven_film', 'wide', 'frame_0022.png'));
const wovenMacroB64 = b64(path.join(ROOT, '.qa', 'woven_film', 'wide', 'frame_0193.png'));

const FONT_STACK = `-apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Inter", "Helvetica Neue", sans-serif`;

const lightCSS = `
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: ${FONT_STACK};
    background: radial-gradient(circle at 50% 44%, #f8fafc 0%, #eaf0f6 62%, #dde6ef 100%);
    color: #0f172a; position: relative; overflow: hidden;
  }
  .bg-grid {
    position: absolute; inset: 0;
    background-image:
      linear-gradient(to right, rgba(15,23,42,0.035) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(15,23,42,0.035) 1px, transparent 1px);
    background-size: 48px 48px; z-index: 1;
  }
  header {
    position: absolute; top: 36px; left: 56px; right: 56px;
    display: flex; justify-content: space-between; align-items: flex-start; z-index: 10;
  }
  .kicker { font-size: 14.5px; font-weight: 800; letter-spacing: 0.16em; color: #0f766e; text-transform: uppercase; margin-bottom: 5px; }
  h1 { font-size: 40px; font-weight: 850; letter-spacing: -0.02em; color: #0f172a; line-height: 1.14; }
  .subtitle { font-size: 18px; color: #475569; margin-top: 7px; font-weight: 500; max-width: 1580px; }
  .pills { display: flex; gap: 10px; margin-top: 8px; flex-shrink: 0; }
  .pill {
    background: rgba(255,255,255,0.9); border: 1px solid rgba(15,23,42,0.11);
    border-radius: 999px; padding: 8px 16px; font-size: 15px; font-weight: 800; color: #1e293b;
    box-shadow: 0 4px 12px rgba(15,23,42,0.05); white-space: nowrap;
  }
  .pill.green { background: #ecfdf5; border-color: #6ee7b7; color: #047857; }
  .pill.orange { background: #fff7ed; border-color: #fdba74; color: #c2410c; }
  .hero { position: absolute; z-index: 4; filter: drop-shadow(0 20px 30px rgba(15,23,42,0.16)); }
  svg.leaders { position: absolute; inset: 0; z-index: 6; pointer-events: none; }
  .card {
    position: absolute; width: 530px; z-index: 8;
    background: rgba(255,255,255,0.93); backdrop-filter: blur(10px);
    border: 1px solid rgba(15,23,42,0.10); border-radius: 16px;
    padding: 14px 17px; box-shadow: 0 10px 26px rgba(15,23,42,0.07);
    display: flex; gap: 13px; align-items: flex-start;
  }
  .badge {
    min-width: 48px; height: 46px; border-radius: 12px; padding: 0 6px;
    display: flex; align-items: center; justify-content: center;
    color: #fff; font-weight: 800; font-size: 15.5px; flex-shrink: 0;
  }
  .c-title { font-size: 19.5px; font-weight: 800; color: #0f172a; line-height: 1.24; }
  .c-sub { font-size: 13.5px; font-weight: 750; color: #0f766e; margin-top: 2px; }
  .c-desc { font-size: 14px; color: #334155; margin-top: 4px; line-height: 1.42; }
  footer {
    position: absolute; left: 56px; right: 56px; bottom: 26px; z-index: 10;
    background: rgba(255,255,255,0.90); border: 1px solid rgba(15,23,42,0.09);
    border-radius: 14px; padding: 13px 22px;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 15px; color: #334155; gap: 20px;
  }
`;

function renderCards(cards, x) {
  return cards.map((c) => `
    <div class="card" style="left:${x}px; top:${c.y}px;">
      <div class="badge" style="background:${c.color};">${c.badge}</div>
      <div>
        <div class="c-title">${c.title}</div>
        <div class="c-sub">${c.sub}</div>
        <div class="c-desc">${c.desc}</div>
      </div>
    </div>
  `).join('\n');
}

function renderLeaders(leftCards, rightCards, lx, rx, cardW) {
  const out = [];
  for (const c of leftCards) {
    const sx = lx + cardW, sy = c.y + 44, [tx, ty] = c.anchor;
    const mx = Math.min(sx + 54, tx - 26);
    out.push(`<polyline points="${sx},${sy} ${mx},${sy} ${tx},${ty}" fill="none" stroke="${c.color}" stroke-width="2.5" stroke-opacity="0.78" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${tx}" cy="${ty}" r="6.2" fill="${c.color}" stroke="#fff" stroke-width="2.3"/>`);
  }
  for (const c of rightCards) {
    const sx = rx, sy = c.y + 44, [tx, ty] = c.anchor;
    const mx = Math.max(sx - 54, tx + 26);
    out.push(`<polyline points="${sx},${sy} ${mx},${sy} ${tx},${ty}" fill="none" stroke="${c.color}" stroke-width="2.5" stroke-opacity="0.78" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${tx}" cy="${ty}" r="6.2" fill="${c.color}" stroke="#fff" stroke-width="2.3"/>`);
  }
  return out.join('\n');
}

const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true,
});

async function snap(html, w, h, outPaths, fullPage = false) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  for (const p of outPaths) {
    await page.screenshot({ path: p, type: 'png', fullPage });
    console.log('SAVED:', path.relative(ROOT, p), fs.statSync(p).size);
  }
  await page.close();
}

// ===========================================================================
// 1. INTERNAL CUTAWAY MECHANISM DIAGRAM (ZH + EN)
// ===========================================================================
for (const lang of ['zh', 'en']) {
  const isZh = lang === 'zh';
  const W = 2400, H = 1760, SCALE = 0.88;
  const RW = Math.round(meta.cutaway.w * SCALE), RH = Math.round(meta.cutaway.h * SCALE);
  const OX = Math.round((W - RW) * 0.5) + 25, OY = 215;
  const pt = (k) => { const [x, y] = meta.cutaway.anchors[k]; return [Math.round(x * SCALE + OX), Math.round(y * SCALE + OY)]; };
  const LX = 56, RX = W - 56 - 530;

  const leftCards = isZh ? [
    { badge: '01A', color: '#475569', title: '平躺对扣握把前壳（左侧移开展示）', sub: '6×M3×20 对锁 · 连续纵向走线 · 0 支撑平打', desc: '对扣平打使塑料纤维沿握把纵向连续承力；中缝预留 0.0800 mm 净距，内侧藏托弹板推耳滑槽。', y: 255, anchor: pt('front_shell') },
    { badge: '04', color: '#dc4c18', title: '一体弹性侧面按键弹夹卡扣', sub: '以握把中左 M3 钢螺丝作转轴 · 免购卡扣弹簧', desc: '推进弹夹时斜面自动让位“咔哒”锁死，按压侧面凸键解锁退夹；内置长弹性恢复臂并预留笔簧窝。', y: 590, anchor: pt('catch_spring') },
    { badge: '锁舌', color: '#dc4c18', title: '90° 直角锁钩 ↔ 弹夹侧壁锁槽', sub: '实测静态净距 0.4467 mm · 稳顶供弹压簧反力', desc: '锁舌深咬弹夹侧壁 2.1 mm，与 Ø8.8 mm 弹道隔开 1.65 mm 实壁，绝不刮蹭 8mm 弹丸。', y: 925, anchor: pt('catch_hook') },
    { badge: '07', color: '#c2410c', title: '防歪斜托弹板 + 匹配细丝压簧', sub: '推荐 0.38×7×108 mm 轻压簧 · 7 发弹仓', desc: '顶面球窝居中承托 8mm 打印丸/塑料丸/软泥丸，前伸 45° 推耳顺观察窗下拉即可装弹。', y: 1255, anchor: pt('follower') },
  ] : [
    { badge: '01A', color: '#475569', title: 'Flat-Printed Front Grip Shell (Offset)', sub: '6× M3×20 Bolts · Longitudinal Layer Strength · 0 Supports', desc: 'Printing flat aligns continuous filament along the grip axis; 0.0800 mm seam clearance with built-in follower lug track.', y: 255, anchor: pt('front_shell') },
    { badge: '04', color: '#dc4c18', title: 'Compliant Side Push-Button Mag Catch', sub: 'Pivots on Mid-Left M3 Steel Screw · No Extra Spring', desc: 'Auto-deflects when inserting the magazine and clicks locked; integral PETG leaf spring returns cleanly (optional pen-spring dimple).', y: 590, anchor: pt('catch_spring') },
    { badge: 'LOCK', color: '#dc4c18', title: '90° Catch Hook ↔ Magazine Notch', sub: 'Measured Gap 0.4467 mm · Resists Spring Thrust', desc: 'Engages 2.1 mm into the magazine sidewall with a 1.65 mm solid barrier isolating the Ø8.8 mm ammo bore.', y: 925, anchor: pt('catch_hook') },
    { badge: '07', color: '#c2410c', title: 'Anti-Tilt Follower + Light Feed Spring', sub: '0.38 × 7.0 × 108 mm Compression Spring · 7-Rd Mag', desc: 'Concave top cup centers 8 mm printed/plastic/clay balls; 45° self-supporting front thumb lug slides down for loading.', y: 1255, anchor: pt('follower') },
  ];

  const rightCards = isZh ? [
    { badge: '10', color: '#0f766e', title: '顶部直达接球（织物软兜 / 0.55g 机械 C 爪双模）', sub: '弹出直抵顶兜正下方 · 零多余提球步骤 · 0.00% 悬垂', desc: '默认推荐原版感深灰织物软兜（配含铁泥丸可缝藏微磁）；发射无磁打印丸/塑料丸时，穿装本套 0.55g 镂空 C 爪垫片即可免磁机械稳接。', y: 215, anchor: pt('mag_clip') },
    { badge: '03', color: '#1e293b', title: 'Ø17.6 mm 齐平内嵌双槽小轮（18% 原版比例）', sub: '单轮仅重 1.04g（I = 34.4 g·mm²）· 内建 MR84ZZ 轴承座', desc: '完全齐平藏入 91.98 mm 紧凑弓头轮廓内（顶沿 Z=140.0 < 弓头 140.36 mm），底仓同步抬高消除多余空隙；360° 实测净距 0.7000 mm。', y: 470, anchor: pt('band_clamp_r') },
    { badge: '08', color: '#0d9488', title: 'Ø8.30 mm 顺滑居中导弹口', sub: '止口净距 0.1500 mm · 引导弹丸笔直上跃', desc: 'Ø8.8→Ø8.30 mm 喇叭收口配合防转定位耳，消除出膛横摆，让弹丸垂直上升至顶部兜片正下方。', y: 725, anchor: pt('feed_collar') },
    { badge: 'M4', color: '#0369a1', title: '双 M4×28 钢螺栓横向双剪切锁死', sub: '止口轴向净距 0.0800 mm · 榫槽径向 0.30 mm', desc: '双 M4 钢螺栓横穿弓头双耳与握把平打榫柱，承受拉弓剪切载荷，坚固耐用且支持快拆维护。', y: 980, anchor: pt('fork_m4') },
    { badge: '09', color: '#dc4c18', title: '食指环内侧双弓簧供弹扳机', sub: '滑道净距 0.2500 mm（满拉 0.3500 mm）· 0.02% 悬垂', desc: '平时水平闸门锁住弹道防连喷；食指往内轻勾 5.4 mm 对齐 Ø9.2 mm 通孔，释放单颗弹丸垂直弹出。', y: 1230, anchor: pt('feed_trig') },
    { badge: '06', color: '#334155', title: '45° 燕尾免工具滑入底盖 + 滚花尾钮锁销', sub: '燕尾净距 0.1000 mm · 锁销净距 0.3389 mm', desc: '压簧顶住锁销穿过底盖自动防脱，手指向上按压 3 mm 即可滑出底盖清理碎屑或更换弹簧。', y: 1475, anchor: pt('base_lock') },
  ] : [
    { badge: '10', color: '#0f766e', title: 'Direct Top Catch (Woven Pouch / 0.55g C-Petal Adapter)', sub: '1-Step Pop-Up Under Pouch · Zero Extra Lifting · 0.00% Overhang', desc: 'Pair with a soft woven microfiber pouch (magnetic clay balls) OR thread on this included 0.55 g skeleton C-petal clip for magnet-free mechanical capture of plastic/printed balls.', y: 215, anchor: pt('mag_clip') },
    { badge: '03', color: '#1e293b', title: 'Ø17.6 mm Flush Internal Dual-Track Rollers (18% Ratio)', sub: '1.04 g Each (I = 34.4 g·mm²) · Built-In MR84ZZ Bearing Seat', desc: 'Tucked 100% flush inside the 91.98 mm compact fork (Z_max 140.0 < 140.36 mm) with a raised clevis floor; 360° verified min clearance 0.7000 mm.', y: 470, anchor: pt('band_clamp_r') },
    { badge: '08', color: '#0d9488', title: 'Ø8.30 mm Smooth Centering Feed Nozzle', sub: 'Seat Gap 0.1500 mm · Keyed Anti-Rotation Tabs', desc: 'Tapers Ø8.8→Ø8.30 mm to align every popped 8 mm ball vertically straight up beneath the top pouch center.', y: 725, anchor: pt('feed_collar') },
    { badge: 'M4', color: '#0369a1', title: 'Dual M4×28 Double-Shear Cross-Bolts', sub: 'Axial Gap 0.0800 mm · Tenon Fit 0.30 mm', desc: 'Two M4 steel bolts span both fork cheeks and flat-printed grip tenons in double shear for rigid, serviceable assembly.', y: 980, anchor: pt('fork_m4') },
    { badge: '09', color: '#dc4c18', title: 'Index-Finger Bow-Spring Feed Trigger', sub: 'Track Gap 0.2500 mm (0.3500 mm Pulled) · 0.02% Overhang', desc: 'Horizontal waist-gate holds the ammo stack; pulling 5.4 mm aligns the Ø9.2 mm passage to pop one round at a time.', y: 1230, anchor: pt('feed_trig') },
    { badge: '06', color: '#334155', title: 'Tool-Free 45° Dovetail Baseplate + Lock Pin', sub: 'Rail Gap 0.1000 mm · Pin Gap 0.3389 mm', desc: 'Internal spring pushes the knurled tail pin through the baseplate to lock it automatically—press 3 mm to slide open.', y: 1475, anchor: pt('base_lock') },
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${lightCSS} body { width:${W}px; height:${H}px; }</style></head><body>
    <div class="bg-grid"></div>
    <header>
      <div>
        <div class="kicker">VIBE MAKING CAD · INTERNAL CUTAWAY · Ø17.6MM FLUSH ROLLERS (18%) & 7-ROUND MAGAZINE</div>
        <h1>${isZh ? '弹弓与弹夹 · 齐平内嵌小轮（Ø17.6mm）内部结构剖切图' : 'Magazine-Fed Flush-Roller Slingshot · Internal Mechanism Cutaway'}</h1>
        <div class="subtitle">${isZh ? '1:1 原版 91.98 mm 紧凑弓头内嵌 Ø17.6 mm 双槽小轮 + 7 发握把弹夹 + 织物软兜 / 0.55g 机械 C 爪双模顶部接球' : '91.98 mm compact fork with Ø17.6 mm flush internal rollers (18% proportion), 7-round in-grip magazine & direct top-pouch feed'}</div>
      </div>
      <div class="pills">
        <div class="pill green">${isZh ? '全套 14 件 100% 零支撑' : '14 Parts · 0 Supports'}</div>
        <div class="pill orange">${isZh ? '1,275 对静态 + 360° 0 穿模' : '1,275 Pairs · 0 Overlaps'}</div>
      </div>
    </header>
    <img class="hero" style="left:${OX}px; top:${OY}px; width:${RW}px; height:${RH}px;" src="data:image/png;base64,${cutB64}" />
    <svg class="leaders" viewBox="0 0 ${W} ${H}">${renderLeaders(leftCards, rightCards, LX, RX, 530)}</svg>
    ${renderCards(leftCards, LX)}
    ${renderCards(rightCards, RX)}
    <footer>
      <div><b>${isZh ? '安全提示' : 'Safety Notice'}</b>${isZh ? '：承力主件建议 PETG/ABS/尼龙（5–6 墙 + 50% 填充）打印；仅限配合玩具软皮筋发射轻质打印丸 / 塑料丸 / 环保软泥丸，严禁发射钢珠，测试请佩戴护目镜。' : ': Print structural parts in PETG/ABS/Nylon (5–6 walls, 50% infill). Designed strictly for lightweight 8 mm printed/plastic/soft-clay toy ammo with light bands. NEVER shoot steel balls; wear eye protection.'}</div>
      <div><b>${isZh ? '145 组相邻实测净间距 ≥ 0.0800 mm' : '145 Adjacent Clearances ≥ 0.0800 mm'}</b></div>
    </footer>
  </body></html>`;

  const targets = [path.join(isZh ? OUT_ZH : OUT_EN, `01_cutaway_mechanism_${lang}.png`)];
  if (isZh) targets.push(path.join(PRINT_DIR, '预览1_内部供弹结构剖切图.png'));
  await snap(html, W, H, targets);
}

// ===========================================================================
// 2. FULL 14-PART EXPLODED ASSEMBLY DIAGRAM (ZH + EN)
// ===========================================================================
for (const lang of ['zh', 'en']) {
  const isZh = lang === 'zh';
  const W = 2400, H = 2120, SCALE = 0.94;
  const RW = Math.round(meta.exploded.w * SCALE), RH = Math.round(meta.exploded.h * SCALE);
  const OX = Math.round((W - RW) * 0.5), OY = 165;
  const pt = (k) => { const [x, y] = meta.exploded.anchors[k]; return [Math.round(x * SCALE + OX), Math.round(y * SCALE + OY)]; };
  const LX = 56, RX = W - 56 - 530;

  const leftCards = isZh ? [
    { badge: '11', color: '#ea580c', title: '8mm 零支撑可打印练习弹丸（第 14 件）', sub: 'PracticeBall · Ø7.90×7.57mm · 约 0.323g（0.00% 悬垂）', desc: '自带 45° 平底锥直接裸床成批打印；模型实心估算质量约 0.323g（重力 3.17 mN），安全轻质。', y: 220, anchor: pt('11') },
    { badge: '03L', color: '#1e293b', title: '左侧 Ø17.6 mm 齐平内嵌双槽小轮', sub: 'CompoundRoller_L · 1.04g · MR84ZZ 轴承座', desc: '较前代缩小 22% 完整藏进原版弓头双耳槽（18% 比例），内槽走拉弦、外槽可挂短蓄能筋或通穿滑轮。', y: 495, anchor: pt('03L') },
    { badge: '04', color: '#dc4c18', title: '侧面按键弹夹释放卡扣', sub: 'MagCatch · 零支撑平面打印', desc: '直接套在握把中左 M3×20 钢螺丝上作转轴，自带长弹性恢复臂。', y: 775, anchor: pt('04') },
    { badge: '01A', color: '#475569', title: '握把前壳（-Y 半壳）', sub: 'Grip_Front · 平躺零支撑', desc: '外侧机甲八角准星与防滑人字纹 + 4+4 侧窗，内侧带 6 个 M3 沉头孔与托弹板推耳槽。', y: 1060, anchor: pt('01A') },
    { badge: '07', color: '#c2410c', title: '8 mm 防歪斜托弹板', sub: 'Follower · 45° 推耳零支撑', desc: '顶面球窝居中托住 8mm 弹丸，前伸推耳顺观察窗下拉装弹。', y: 1365, anchor: pt('07') },
    { badge: '06A', color: '#334155', title: '滑入式弹夹底盖', sub: 'MagBase · 45° 燕尾零支撑', desc: '沿弹夹底部燕尾槽滑入承托压簧，并充当插夹限位底缘。', y: 1650, anchor: pt('06A') },
    { badge: '06B', color: '#dc4c18', title: '滚花尾钮锁销', sub: 'BaseLockPin · 免工具防脱锁', desc: '由压簧顶出卡住底盖防脱，拇指按入 3 mm 即可抽出底盖。', y: 1865, anchor: pt('06B') },
  ] : [
    { badge: '11', color: '#ea580c', title: 'Zero-Support 8mm Practice Ball (#14)', sub: 'PracticeBall · Ø7.90×7.57 mm · ~0.323 g (0.00% Overhang)', desc: 'Self-supporting 45° flat base prints in batches without supports; ~0.323 g estimated PETG mass (3.17 mN weight).', y: 220, anchor: pt('11') },
    { badge: '03L', color: '#1e293b', title: 'Left Ø17.6 mm Flush Internal Dual-Track Roller', sub: 'CompoundRoller_L · 1.04 g · Built-In MR84ZZ Seat', desc: 'Shrunk 22% to tuck cleanly inside the 91.98 mm fork (18% visual ratio) with dual tracks and MR84ZZ bearing recess.', y: 495, anchor: pt('03L') },
    { badge: '04', color: '#dc4c18', title: 'Side Push-Button Magazine Catch', sub: 'MagCatch · Flat Zero-Support Print', desc: 'Rides directly on the mid-left M3×20 steel grip bolt with an integral compliant return leaf.', y: 775, anchor: pt('04') },
    { badge: '01A', color: '#475569', title: 'Front Grip Clamshell (-Y Half)', sub: 'Grip_Front · Flat Zero-Support Print', desc: 'Recessed tactical chevron grip panels, 4+4 side windows, 6× M3 counterbores & follower lug channel.', y: 1060, anchor: pt('01A') },
    { badge: '07', color: '#c2410c', title: 'Anti-Tilt 8 mm Ball Follower', sub: 'Follower · 45° Thumb Lug Zero-Support', desc: 'Spherical cradle keeps 8 mm balls centered; front thumb tab lets you pull down through the front slot.', y: 1365, anchor: pt('07') },
    { badge: '06A', color: '#334155', title: 'Slide-On Magazine Baseplate', sub: 'MagBase · 45° Dovetail Zero-Support', desc: 'Slides onto the 45° dovetail bottom rails to retain the compression spring and act as insertion stop.', y: 1650, anchor: pt('06A') },
    { badge: '06B', color: '#dc4c18', title: 'Knurled Spring-Lock Tail Pin', sub: 'BaseLockPin · Tool-Free Retainer', desc: 'Spring pressure locks the baseplate against sliding off; press 3 mm upward to disassemble.', y: 1865, anchor: pt('06B') },
  ];

  const rightCards = isZh ? [
    { badge: '10', color: '#0f766e', title: '0.55g 顶部“人”字机械接球垫片（可选装）', sub: 'MagPouchClip · 0.00% 悬垂 · 适配无磁打印丸/泥丸', desc: '直接穿在织物软兜中央：双侧弹性 C 形抱爪免磁接稳普通打印丸/塑料丸（另留 Ø6×1.8 微磁槽）；也可直接只用织物软兜。', y: 220, anchor: pt('10') },
    { badge: '08', color: '#0d9488', title: 'Ø8.30 mm 顺滑居中导弹口', sub: 'FeedCollar · 0.5 g 防转导流圈', desc: '卡入弓头 U 槽中央，喇叭收口引导每颗弹丸垂直升向顶兜下方。', y: 470, anchor: pt('08') },
    { badge: '03R', color: '#1e293b', title: '右侧 Ø17.6 mm 齐平内嵌双槽小轮', sub: 'CompoundRoller_R · 兼容 MR84ZZ 轴承或 M4×20 直套', desc: '底面预留 4×8×3mm MR84ZZ 微型轴承窝；不装轴承也可直接套 M4×20 光杆螺丝顺滑旋转。', y: 715, anchor: pt('03R') },
    { badge: '02', color: '#0369a1', title: '1:1 原版 91.98mm 紧凑齐平轮仓弓头', sub: 'Fork · 抬高底仓消除空隙 · 零支撑平打', desc: '保持原版紧凑弓头宽度与侧盖装饰槽，内藏齐平小轮仓、下部锚销廊道与前侧挂绳孔。', y: 965, anchor: pt('02') },
    { badge: '09', color: '#dc4c18', title: '食指环内侧双弓簧供弹扳机', sub: 'FeedTrigger · 0.02% 悬垂零支撑', desc: '水平闸门 + 对称平面回位弓簧，勾动 5.4 mm 精准单发释放 1 颗弹丸。', y: 1215, anchor: pt('09') },
    { badge: '01B', color: '#475569', title: '握把后壳（+Y 半壳）', sub: 'Grip_Back · 对扣中缝净距 0.0800 mm', desc: '背面藏 6 个 M3 防转六角螺母槽，内藏扳机滑道与弹夹顶唇自动撑开楔块。', y: 1465, anchor: pt('01B') },
    { badge: '05', color: '#64748b', title: '空心 8 mm 供弹弹夹主体', sub: 'MagBody · 背面平躺零支撑', desc: 'Ø8.8 mm 顺滑弹道 + 正面装弹观察窗 + 顶部护槽式自动撑开弹性防喷卡唇。', y: 1715, anchor: pt('05') },
  ] : [
    { badge: '10', color: '#0f766e', title: '0.55g Skeleton C-Petal Top Pad (Optional)', sub: 'MagPouchClip · 0.00% Overhang · Mechanical Catch', desc: 'Threads onto the center of the woven pouch for magnet-free capture of printed/plastic balls (+ optional Ø6×1.8 mm magnet slot).', y: 220, anchor: pt('10') },
    { badge: '08', color: '#0d9488', title: 'Ø8.30 mm Smooth Centering Nozzle', sub: 'FeedCollar · 0.5 g Keyed Launch Guide', desc: 'Snaps into the fork U-trough with anti-rotation ears to guide rising balls straight to the top pouch.', y: 470, anchor: pt('08') },
    { badge: '03R', color: '#1e293b', title: 'Right Ø17.6 mm Flush Internal Dual-Track Roller', sub: 'CompoundRoller_R · MR84ZZ Bearing or Bare M4×20', desc: 'Features a bed-side 4×8×3 mm MR84ZZ bearing pocket, or runs directly on an M4×20 smooth-shank bolt.', y: 715, anchor: pt('03R') },
    { badge: '02', color: '#0369a1', title: '1:1 Compact 91.98 mm Flush-Clevis Fork', sub: 'Fork · Raised Roller Floor · Zero-Support Print', desc: 'Restores the sleek 91.98 mm fork silhouette & engraved side plates with flush roller pockets and lower anchor corridor.', y: 965, anchor: pt('02') },
    { badge: '09', color: '#dc4c18', title: 'Index-Finger Bow-Spring Feed Trigger', sub: 'FeedTrigger · 0.02% Overhang Zero-Support', desc: 'Sliding shutter with symmetric compliant bow return springs; 5.4 mm pull pops one round.', y: 1215, anchor: pt('09') },
    { badge: '01B', color: '#475569', title: 'Back Grip Clamshell (+Y Half)', sub: 'Grip_Back · 0.0800 mm Clean Assembly Seam', desc: 'Six captive M3 hex nut sockets, tapered trigger spring bay, and top wedges that spread magazine feed lips on seating.', y: 1465, anchor: pt('01B') },
    { badge: '05', color: '#64748b', title: 'Hollow 8 mm Magazine Body', sub: 'MagBody · Flat Zero-Support Print', desc: 'Ø8.8 mm smooth bore, front loading slot, shrouded auto-opening feed lips, and side catch notch.', y: 1715, anchor: pt('05') },
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${lightCSS} body { width:${W}px; height:${H}px; }</style></head><body>
    <div class="bg-grid"></div>
    <header>
      <div>
        <div class="kicker">EXPLODED ASSEMBLY · 14 WATERTIGHT ZERO-SUPPORT PARTS · Ø17.6MM FLUSH ROLLERS</div>
        <h1>${isZh ? '全套 14 件零支撑 3D 打印爆炸组装图（齐平小轮版）' : 'Complete 14-Part Zero-Support Exploded Assembly (Flush-Roller Edition)'}</h1>
        <div class="subtitle">${isZh ? '全套 14 个独立封闭流形打印件 + 约 ¥15 通用五金（M3×20×6、M4×28×2、M4×20×4、0.38×7×108 压簧×1、可选 MR84ZZ 轴承×2）' : '14 watertight STL parts + ~$2.50 metric fasteners (6× M3×20, 2× M4×28, 4× M4×20, 1× 0.38×7×108 spring, optional 2× MR84ZZ)'}</div>
      </div>
      <div class="pills">
        <div class="pill green">${isZh ? '14 / 14 件 qa_check 0 报错 0 警告' : '14 / 14 Print QA · 0 Errors'}</div>
        <div class="pill">${isZh ? `PETG 总耗材约 ${qa.total_petg_g} g` : `~${qa.total_petg_g} g PETG Total`}</div>
      </div>
    </header>
    <img class="hero" style="left:${OX}px; top:${OY}px; width:${RW}px; height:${RH}px;" src="data:image/png;base64,${expB64}" />
    <svg class="leaders" viewBox="0 0 ${W} ${H}">${renderLeaders(leftCards, rightCards, LX, RX, 530)}</svg>
    ${renderCards(leftCards, LX)}
    ${renderCards(rightCards, RX)}
    <footer>
      <div><b>${isZh ? '装配顺序' : 'Assembly Order'}</b>${isZh ? '：04 卡扣与 09 扳机装入 01B 并合上 01A 拧紧 6×M3 → 双 M4 锁紧 02 紧凑弓头与 08 导弹口 → 装入 Ø17.6mm 齐平小轮与织物软兜（可选 10 号机械 C 爪）→ 插夹体验。' : ': Seat 04 Catch & 09 Trigger into 01B, clamp 01A with 6× M3 → Bolt 02 Fork & snap 08 Nozzle → Install Ø17.6 mm flush rollers + woven pouch (or optional 10 C-clip) → Insert 7-rd magazine.'}</div>
      <div><b>${isZh ? `${qa.total_slices} 层 0.20 mm 切片 100% 闭合` : `${qa.total_slices} Closed 0.20 mm Slices`}</b></div>
    </footer>
  </body></html>`;

  const targets = [path.join(isZh ? OUT_ZH : OUT_EN, `02_exploded_assembly_${lang}.png`)];
  if (isZh) targets.push(path.join(PRINT_DIR, '预览2_全套分件爆炸组装图.png'));
  await snap(html, W, H, targets);
}

// ===========================================================================
// 3. ZERO-SUPPORT BUILD PLATE LAYOUT (ZH + EN)
// ===========================================================================
for (const lang of ['zh', 'en']) {
  const isZh = lang === 'zh';
  const W = 2400, H = 1660, SCALE = 0.88;
  const RW = Math.round(meta.plate.w * SCALE), RH = Math.round(meta.plate.h * SCALE);
  const OX = Math.round((W - RW) * 0.5), OY = 185;

  const stats = isZh ? [
    ['分盘 A · 高强承力骨架（3 件）', '175.5 × 156.4 mm', '兼容 Bambu A1 Mini (180²) · 01A / 01B / 02 紧凑弓头 · 5–6 墙 + 50% 螺旋体'],
    ['分盘 B · 齐平小轮与功能件（11 件）', '109.5 × 91.0 mm', '兼容 A1 Mini · 03 Ø17.6 小轮×2 / 04..09 / 10 机械 C 爪 / 11 练习丸'],
    ['整盘单次打印（14 件）', '219.0 × 157.4 mm', `适配 Ender-3 / P1S / X1C / A1 等 ≥220mm 机型 · PETG 总耗材约 ${qa.total_petg_g} g`],
    ['裙边（Brim）提示', '仅 2 个细高件加 4 mm', '仅 06B 尾钮锁销与 07 托弹板建议加外裙边；其余 12 件（含练习丸）裸床直打'],
  ] : [
    ['Plate A · Structural Frame (3 pcs)', '175.5 × 156.4 mm', 'Fits Bambu A1 Mini (180²) · 01A / 01B / 02 Fork · 5–6 walls + 50% Gyroid'],
    ['Plate B · Rollers & Mech (11 pcs)', '109.5 × 91.0 mm', 'Fits A1 Mini · 03 Ø17.6 Rollers ×2 / 04..09 / 10 C-Clip / 11 Practice Ball'],
    ['All-in-One Single Plate (14 pcs)', '219.0 × 157.4 mm', `Fits ≥220 mm beds (P1S / X1C / A1 / Ender-3) · ~${qa.total_petg_g} g total PETG`],
    ['Bed Adhesion (Brim) Guide', '4 mm Brim on 2 Tall Parts', 'Add 4 mm outer brim ONLY on 06B LockPin & 07 Follower; print all other 12 parts bare'],
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${lightCSS} body { width:${W}px; height:${H}px; }
    .stats-bar { position: absolute; left: 56px; right: 56px; bottom: 96px; z-index: 10; display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
    .stat { background: rgba(255,255,255,0.93); border: 1px solid rgba(15,23,42,0.10); border-radius: 14px; padding: 14px 18px; }
    .stat-k { font-size: 14px; font-weight: 800; color: #0f766e; }
    .stat-v { font-size: 23px; font-weight: 850; color: #0f172a; margin-top: 4px; font-variant-numeric: tabular-nums; }
    .stat-d { font-size: 13.5px; color: #475569; margin-top: 3px; line-height: 1.38; }
  </style></head><body>
    <div class="bg-grid"></div>
    <header>
      <div>
        <div class="kicker">ZERO-SUPPORT FDM BUILD PLATE · 14 WATERTIGHT PARTS · A1 MINI COMPATIBLE</div>
        <h1>${isZh ? '全套 14 件零支撑热床摆放图（分盘 A / B 均适配 A1 Mini）' : 'Zero-Support 14-Part Build Plate Layout (A1 Mini Compatible)'}</h1>
        <div class="subtitle">${isZh ? '全部螺栓孔、螺母槽、弹夹内膛、燕尾槽与 Ø17.6 mm 双槽小轮均做 ≤45° 自支撑设计，切片直接关闭所有支撑' : 'Every bolt bore, captive nut pocket, dovetail rail, and Ø17.6 mm dual-track roller uses ≤45° self-supporting geometry—turn ALL supports OFF'}</div>
      </div>
      <div class="pills">
        <div class="pill green">${isZh ? '关闭所有支撑（Support = OFF）' : 'Support = OFF (0 Supports)'}</div>
        <div class="pill orange">${isZh ? '推荐 PETG / ABS / 尼龙' : 'PETG / ABS / Nylon'}</div>
      </div>
    </header>
    <img class="hero" style="left:${OX}px; top:${OY}px; width:${RW}px; height:${RH}px;" src="data:image/png;base64,${bedB64}" />
    <div class="stats-bar">${stats.map(([k, v, d]) => `<div class="stat"><div class="stat-k">${k}</div><div class="stat-v">${v}</div><div class="stat-d">${d}</div></div>`).join('')}</div>
    <footer>
      <div><b>${isZh ? '切片关键提醒' : 'Important Slicer Tip'}</b>${isZh ? '：请务必关闭自动支撑，切勿让切片器往 01B/02 内部螺母槽与 09 扳机滑槽里生成支撑。' : ': Always disable automatic supports so your slicer never fills internal nut pockets or the trigger bow-spring bay.'}</div>
      <div><b>${isZh ? '全部 3 个 3MF 已通过流形与闭合切片回读校验' : 'All 3 Multi-Part 3MFs Verified Watertight'}</b></div>
    </footer>
  </body></html>`;

  const targets = [path.join(isZh ? OUT_ZH : OUT_EN, `03_build_plate_zero_support_${lang}.png`)];
  if (isZh) targets.push(path.join(PRINT_DIR, '预览3_零支撑整盘热床摆放图.png'));
  await snap(html, W, H, targets);
}

// ===========================================================================
// 4. VIBE MAKING EVOLUTION & WOVEN POUCH LOOK-DEV (ZH + EN · 100% SELF-RENDERED!)
// ===========================================================================
for (const lang of ['zh', 'en']) {
  const isZh = lang === 'zh';
  const W = 2400, H = 1580;
  const stages = isZh ? [
    { tag: 'v1.0 · 方案 2C（已淘汰）', metric: 'Ø56.0 mm 外挂大轮 · 111.8 mm 弓宽', col: '#94a3b8', img: old56B64, note: '外挂大轮破坏了原版修长比例；弓头固定座让上弹多出“先提球、再后拉”两步动作，反馈后整套推翻重做。' },
    { tag: 'v1.5 · 紧凑小轮版', metric: 'Ø22.4 mm 内嵌小轮（可见轮边 ~23%）', col: '#0284c7', img: compact22B64, note: '收回 91.98 mm 紧凑弓头并恢复“弹出直达顶兜正下方”一步动作；但轮边仍略偏大，中央硬圆垫在画面里过于显眼。' },
    { tag: 'v2.0 · 最终齐平小轮 + 织物软兜', metric: 'Ø17.6 mm 齐平小轮（~18% 比例 · 缩小 22%）', col: '#10b981', img: woven18B64, note: '实体 CAD 与动画统一缩至 Ø17.6 mm（完全齐平藏入 140.36 mm 弓头轮廓内）并抬高底仓消除空隙，外露硬圆垫替换为深灰织物软兜。' },
  ] : [
    { tag: 'v1.0 · Scheme 2C (Retired)', metric: 'Ø56.0 mm Outboard Cams · 111.8 mm Wide', col: '#94a3b8', img: old56B64, note: 'Oversized external wheels broke the sleek silhouette, and a fork-mounted catch added an extra manual ball-lifting step—scrapped after review.' },
    { tag: 'v1.5 · Compact Roller Pass', metric: 'Ø22.4 mm Internal Rollers (~23% Rim)', col: '#0284c7', img: compact22B64, note: 'Restored the 91.98 mm compact fork and direct 1-step pop-up under the top pouch—but rollers still read slightly large and a rigid disc dominated the center.' },
    { tag: 'v2.0 · Final Flush Roller + Woven Pouch', metric: 'Ø17.6 mm Flush Rollers (~18% Ratio · -22%)', col: '#10b981', img: woven18B64, note: 'Both printable CAD and 3D film unified to Ø17.6 mm tucked flush below the 140.36 mm fork crest with a raised clevis floor and stitched dark-grey woven cloth pouch.' },
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      width: ${W}px; height: ${H}px; padding: 38px 50px;
      font-family: ${FONT_STACK};
      background: radial-gradient(ellipse 72% 70% at 50% 28%, #152b33 0%, #0c191f 55%, #070f13 100%);
      color: #f1f5f9; position: relative; overflow: hidden;
    }
    header { display: flex; justify-content: space-between; align-items: flex-start; padding-bottom: 18px; border-bottom: 1px solid rgba(255,255,255,0.12); }
    .kicker { font-size: 14px; font-weight: 800; letter-spacing: 0.16em; color: #34d399; }
    h1 { font-size: 38px; font-weight: 850; margin-top: 5px; letter-spacing: -0.015em; }
    .sub { font-size: 17px; color: #94a3b8; margin-top: 6px; }
    .pill { background: rgba(16,185,129,0.14); border: 1px solid rgba(52,211,153,0.45); color: #6ee7b7; border-radius: 999px; padding: 8px 18px; font-size: 14.5px; font-weight: 800; margin-top: 8px; }
    .row3 { margin-top: 22px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
    .st { background: rgba(15,29,36,0.85); border: 1px solid rgba(255,255,255,0.11); border-radius: 18px; overflow: hidden; display: flex; flex-direction: column; }
    .st img { width: 100%; height: 390px; object-fit: cover; display: block; background: #091318; }
    .st-b { padding: 15px 18px 17px 18px; }
    .st-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .st-tag { font-size: 16px; font-weight: 850; color: #fff; }
    .st-m { font-size: 12.5px; font-weight: 800; padding: 3px 10px; border-radius: 999px; background: rgba(255,255,255,0.1); }
    .st-n { font-size: 14px; color: #cbd5e1; margin-top: 8px; line-height: 1.48; }
    .macro { margin-top: 22px; display: grid; grid-template-columns: 1.45fr 0.55fr; gap: 22px; height: 675px; }
    .macro-img { border-radius: 18px; overflow: hidden; border: 1px solid rgba(52,211,153,0.35); position: relative; }
    .macro-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .macro-cap { position: absolute; left: 20px; bottom: 18px; background: rgba(7,15,19,0.84); backdrop-filter: blur(8px); border: 1px solid rgba(255,255,255,0.14); border-radius: 12px; padding: 10px 16px; font-size: 14.5px; color: #e2e8f0; }
    .macro-side { background: rgba(15,29,36,0.88); border: 1px solid rgba(255,255,255,0.11); border-radius: 18px; padding: 24px 26px; display: flex; flex-direction: column; justify-content: space-between; }
    .ms-h { font-size: 22px; font-weight: 850; color: #fff; }
    .ms-list { list-style: none; display: flex; flex-direction: column; gap: 15px; margin-top: 14px; }
    .ms-list li { font-size: 15px; color: #cbd5e1; line-height: 1.5; padding-left: 16px; border-left: 3px solid #10b981; }
    .ms-list b { color: #fff; display: block; margin-bottom: 2px; }
    .ms-foot { background: rgba(232,93,38,0.14); border: 1px solid rgba(232,93,38,0.4); border-radius: 12px; padding: 13px 15px; font-size: 13.8px; color: #fed7aa; line-height: 1.48; }
  </style></head><body>
    <header>
      <div>
        <div class="kicker">VIBE MAKING ITERATION LOG · CONVERSATION-DRIVEN HARDWARE REFINEMENT</div>
        <h1>${isZh ? 'Vibe Making 真实迭代演变：从外挂大轮到 18% 齐平小轮 + 织物软兜' : 'Vibe Making Iteration Log: From Giant Cams to 18% Flush Rollers & Woven Pouch'}</h1>
        <div class="sub">${isZh ? '每一次外观审美与机械体验反馈，都在数分钟内转化为参数化 Python CAD 重构、网格零穿模复查与 Cycles 实景渲染' : 'Every aesthetic & ergonomic critique translated straight into parametric Python CAD rebuilds, zero-overlap audits, and Cycles renders'}</div>
      </div>
      <div class="pill">${isZh ? '100% 自制渲染 · 开源可复现' : '100% Original Renders · Open Source'}</div>
    </header>
    <div class="row3">${stages.map((s) => `
      <div class="st">
        <img src="data:image/png;base64,${s.img}" />
        <div class="st-b">
          <div class="st-top"><span class="st-tag">${s.tag}</span><span class="st-m" style="color:${s.col};">${s.metric}</span></div>
          <div class="st-n">${s.note}</div>
        </div>
      </div>`).join('')}
    </div>
    <div class="macro">
      <div class="macro-img">
        <img src="data:image/png;base64,${wovenMacroB64}" />
        <div class="macro-cap">${isZh ? '<b>v2.0 织物软兜特写（Cycles 1080p）</b>：深灰斜纹织布、翡翠绿包边缝线、柔软折弯提环与齐平内嵌 Ø17.6mm 小轮' : '<b>v2.0 Woven Cloth Pouch Macro (Cycles 1080p)</b>: Dark-grey twill weave, jade-green edge stitching, soft pinch loop & flush Ø17.6 mm roller'}</div>
      </div>
      <div class="macro-side">
        <div>
          <div class="ms-h">${isZh ? '最终统一设定要点' : 'Unified v2.0 Hardware Spec'}</div>
          <ul class="ms-list">
            <li><b>${isZh ? '1. 齐平内嵌 Ø17.6 mm 小轮' : '1. Ø17.6 mm Flush Internal Rollers'}</b>${isZh ? '占 91.98 mm 弓头宽约 18%，单轮仅重 1.04 g（转动惯量 34.4 g·mm²），底面预留 MR84ZZ (4×8×3mm) 微型轴承座。' : '18% visible height ratio inside the 91.98 mm fork, 1.04 g each (I = 34.4 g·mm²), with built-in MR84ZZ bearing recess.'}</li>
            <li><b>${isZh ? '2. 抬高底仓消除多余空隙' : '2. Raised Clevis Floor'}</b>${isZh ? '实件弓头轮仓底面同步上移至 Z=121.4 mm，紧密贴合小轮下缘（+1.0 mm 间隙），正面观感干净利落。' : 'Printable fork clevis bottom raised to Z = 121.4 mm (+1.0 mm clearance) to eliminate excess negative space below the smaller wheel.'}</li>
            <li><b>${isZh ? '3. 双模顶部接球选择' : '3. Dual Top-Catch Options'}</b>${isZh ? '① 缝制柔软织物软兜（还原原版手感；配磁吸泥丸可内缝微磁）；② 穿装附带 0.55g 3D 打印 C 爪垫片，免磁稳接普通塑料/打印丸。' : '① Sew a soft woven cloth pouch (optional sewn micro-magnet for magnetic clay balls); ② Or slip on the included 0.55 g C-petal clip for magnet-free plastic/printed balls.'}</li>
          </ul>
        </div>
        <div class="ms-foot">${isZh ? '<b>诚实标注</b>：织物软兜渲染图中的“无磁球悬停贴兜”为 3D 动作演示；普通无磁塑料/打印球仅靠磁铁无法悬停（见 05 号受力分析图）。' : '<b>Honesty Note</b>: The woven-pouch ball hover in 3D animation is a motion illustration. Ordinary non-magnetic plastic balls cannot hover by magnet alone (see Diagram 05).'}</div>
      </div>
    </div>
  </body></html>`;

  await snap(html, W, H, [path.join(isZh ? OUT_ZH : OUT_EN, `04_vibe_making_evolution_${lang}.png`)]);
}

// ===========================================================================
// 5. EXACT 3D CLEARANCE AUDIT & HONEST FORCE / PHYSICS BREAKDOWN (ZH + EN)
// ===========================================================================
const shortPart = (s, isZh) => {
  const mapZh = {
    '01A_握把前壳_Grip_Front': '01A 握把前壳', '01B_握把后壳_Grip_Back': '01B 握把后壳',
    '02_供弹弓头_Fork': '02 紧凑弓头', '03_复合偏心滚轮_L_CompoundRoller_L': '03L 齐平小轮(左)',
    '03_复合偏心滚轮_R_CompoundRoller_R': '03R 齐平小轮(右)', '04_弹夹释放卡扣_MagCatch': '04 弹夹卡扣',
    '05_空心供弹弹夹_MagBody': '05 空心弹夹', '06A_弹夹底盖_MagBase': '06A 弹夹底盖',
    '06B_尾钮锁销_BaseLockPin': '06B 尾钮锁销', '07_托弹板_Follower': '07 托弹板',
    '08_出弹口限位圈_FeedCollar': '08 居中导弹口', '09_食指供弹扳机_FeedTrigger': '09 供弹扳机',
    '09_食指供弹扳机_FeedTrigger(拉到底)': '09 扳机(满拉-5.4mm)', '10_顶部磁吸捏环座_MagPouchClip': '10 顶C爪垫片',
    '11_8mm打印练习弹丸_PracticeBall': '11 8mm打印丸', 'Demo_SuedePouch': '顶部织物/皮兜带',
    'Demo_N52_Magnet_8x4': '可选Ø6×1.8微磁', 'Demo_Spring_0.35x7.0': '供弹压簧',
  };
  const mapEn = {
    '01A_握把前壳_Grip_Front': '01A Grip Front', '01B_握把后壳_Grip_Back': '01B Grip Back',
    '02_供弹弓头_Fork': '02 Compact Fork', '03_复合偏心滚轮_L_CompoundRoller_L': '03L Flush Roller',
    '03_复合偏心滚轮_R_CompoundRoller_R': '03R Flush Roller', '04_弹夹释放卡扣_MagCatch': '04 Mag Catch',
    '05_空心供弹弹夹_MagBody': '05 Magazine Body', '06A_弹夹底盖_MagBase': '06A Baseplate',
    '06B_尾钮锁销_BaseLockPin': '06B Lock Pin', '07_托弹板_Follower': '07 Follower',
    '08_出弹口限位圈_FeedCollar': '08 Feed Nozzle', '09_食指供弹扳机_FeedTrigger': '09 Feed Trigger',
    '09_食指供弹扳机_FeedTrigger(拉到底)': '09 Trigger (Full Pull)', '10_顶部磁吸捏环座_MagPouchClip': '10 Top C-Clip',
    '11_8mm打印练习弹丸_PracticeBall': '11 Practice Ball', 'Demo_SuedePouch': 'Top Cloth Pouch',
    'Demo_N52_Magnet_8x4': 'Opt. Ø6×1.8 Magnet', 'Demo_Spring_0.35x7.0': 'Feed Spring',
  };
  return (isZh ? mapZh : mapEn)[s] || s;
};

const keyPairs = [
  ...clr.functional_printable_pairs.filter((r) =>
    (r.min_gap_mm <= 1.2 && !r.part_b.includes('_R_')) ||
    (r.part_a.startsWith('10_') && r.part_b.startsWith('11_'))
  ),
  ...clr.functional_hardware_pairs.filter((r) =>
    r.pair.includes('Demo_SuedePouch') || r.pair.includes('Demo_N52_Magnet') || r.pair.includes('Demo_Spring')
  ),
  ...clr.functional_kinematic_min,
].slice(0, 22);

for (const lang of ['zh', 'en']) {
  const isZh = lang === 'zh';
  const W = 2400, H = 1660;
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      width: ${W}px; height: ${H}px; padding: 38px 48px;
      font-family: ${FONT_STACK};
      background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%); color: #0f172a;
    }
    header { display: flex; justify-content: space-between; align-items: flex-start; padding-bottom: 16px; border-bottom: 2px solid rgba(15,23,42,0.08); }
    .kicker { font-size: 14px; font-weight: 800; letter-spacing: 0.14em; color: #0f766e; }
    h1 { font-size: 37px; font-weight: 900; margin-top: 4px; letter-spacing: -0.015em; }
    .sub { font-size: 16.5px; color: #475569; margin-top: 6px; }
    .pills { display: flex; gap: 10px; margin-top: 6px; }
    .pill { padding: 8px 16px; border-radius: 999px; font-size: 14.5px; font-weight: 800; background: #ecfdf5; border: 1px solid #6ee7b7; color: #047857; }
    .pill.warn { background: #fff7ed; border-color: #fdba74; color: #c2410c; }
    .grid { margin-top: 22px; display: grid; grid-template-columns: 1.08fr 0.92fr; gap: 24px; height: 1380px; }
    .panel { background: #fff; border: 1px solid rgba(15,23,42,0.10); border-radius: 20px; padding: 22px 26px; box-shadow: 0 10px 26px rgba(15,23,42,0.05); display: flex; flex-direction: column; }
    .panel.dark { background: radial-gradient(circle at 25% 20%, #152b33 0%, #0a171c 100%); color: #f1f5f9; border-color: rgba(52,211,153,0.25); }
    h2 { font-size: 21px; font-weight: 900; display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
    h2 span { font-size: 12.5px; font-weight: 800; padding: 4px 10px; border-radius: 7px; background: #f0fdfa; color: #0f766e; }
    .dark h2 span { background: rgba(16,185,129,0.16); color: #6ee7b7; }
    table { width: 100%; border-collapse: collapse; font-size: 13.8px; }
    th { background: #f1f5f9; padding: 9px 8px; text-align: left; font-weight: 800; border-bottom: 2px solid #cbd5e1; }
    td { padding: 8px 8px; border-bottom: 1px solid #e2e8f0; }
    th.num, td.num { text-align: right; font-family: "SF Mono", Menlo, monospace; font-variant-numeric: tabular-nums; }
    .ok { color: #059669; font-weight: 900; }
    .gap { font-weight: 900; color: #0f172a; background: #f8fafc; }
    .inset { margin-top: auto; display: grid; grid-template-columns: 280px 1fr; gap: 18px; align-items: center; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 14px; padding: 12px 16px; }
    .inset img { width: 280px; height: 225px; object-fit: contain; }
    .force-hero { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: center; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.11); border-radius: 16px; padding: 16px 20px; margin-top: 4px; }
    .f-row { display: flex; justify-content: space-between; align-items: baseline; padding: 11px 0; border-bottom: 1px solid rgba(255,255,255,0.10); }
    .f-row:last-child { border-bottom: none; }
    .f-k { font-size: 16px; font-weight: 800; color: #fff; }
    .f-s { font-size: 12.8px; color: #94a3b8; margin-top: 2px; }
    .f-v { font-family: "SF Mono", Menlo, monospace; font-size: 20px; font-weight: 900; color: #6ee7b7; }
    .f-v.orange { color: #fb923c; }
    .dark-box { margin-top: 16px; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.12); border-radius: 14px; padding: 15px 18px; font-size: 14.5px; line-height: 1.56; color: #cbd5e1; }
    .dark-box b { color: #fff; }
    .dark-table { margin-top: 16px; width: 100%; border-collapse: collapse; font-size: 13.5px; }
    .dark-table th { background: rgba(255,255,255,0.08); color: #94a3b8; border-bottom: 1px solid rgba(255,255,255,0.18); padding: 9px 8px; }
    .dark-table td { color: #e2e8f0; border-bottom: 1px solid rgba(255,255,255,0.09); padding: 9px 8px; }
    .opt-grid { margin-top: auto; display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
    .opt { border-radius: 14px; padding: 14px 16px; border: 1px solid rgba(52,211,153,0.35); background: rgba(16,185,129,0.10); }
    .opt.b { border-color: rgba(251,146,60,0.40); background: rgba(232,93,38,0.12); }
    .opt h3 { font-size: 16px; font-weight: 850; color: #fff; margin-bottom: 6px; }
    .opt p { font-size: 13.6px; color: #e2e8f0; line-height: 1.48; }
  </style></head><body>
    <header>
      <div>
        <div class="kicker">EXACT 3D BVH CLEARANCE AUDIT & FIRST-PRINCIPLES FORCE SEPARATION</div>
        <h1>${isZh ? '全件 0.0001 mm 实测三维净距表 ＆ 弹力 / 磁力 / 机械接球诚实受力分析' : 'Exact 0.0001 mm 3D Clearance Audit & Honest Spring / Band / Magnet Force Breakdown'}</h1>
        <div class="sub">${isZh ? '基于导出实体 STL 逐对三维距离实测（1,275 对静态 + 360° 小轮 + 扳机满拉 = 0 相交），并严格区分弹簧推力、拉带弹力与磁吸力' : 'Exact BVH surface-to-surface distances across all 1,275 static & kinematic pairs (0 overlaps), plus strict Newtonian force separation on the 8 mm ball'}</div>
      </div>
      <div class="pills">
        <div class="pill">${isZh ? '145 组相邻净距 · 0 相交' : '145 Clearances · 0 Overlaps'}</div>
        <div class="pill warn">${isZh ? '区分动画演示 vs 真实物理' : 'Animation vs Real Physics'}</div>
      </div>
    </header>
    <div class="grid">
      <div class="panel">
        <h2>${isZh ? '① 关键相邻配合实测三维净间距（节选核心 22 组）' : '① Measured 3D Surface-to-Surface Clearances (Key 22 Pairs)'}<span>${isZh ? '完整 145 组见 CSV' : 'Full 145 Pairs in CSV'}</span></h2>
        <table>
          <thead><tr><th>${isZh ? '零件 A' : 'Part A'}</th><th>${isZh ? '零件 B' : 'Part B'}</th><th class="num">${isZh ? '相交面' : 'Hits'}</th><th class="num">${isZh ? '实测最小净距' : 'Min Gap'}</th><th class="num">|ΔX, ΔY, ΔZ|</th></tr></thead>
          <tbody>${keyPairs.map((r) => `<tr><td><b>${shortPart(r.part_a, isZh)}</b></td><td>${shortPart(r.part_b, isZh)}</td><td class="num ok">0</td><td class="num gap">${r.min_gap_mm.toFixed(4)} mm</td><td class="num" style="color:#64748b;">(${r.dx_mm.toFixed(2)}, ${r.dy_mm.toFixed(2)}, ${r.dz_mm.toFixed(2)})</td></tr>`).join('')}</tbody>
        </table>
        <div class="inset">
          <img src="data:image/png;base64,${magB64}" />
          <div style="font-size:14.2px;line-height:1.58;color:#334155;">
            <b>${isZh ? '顶部接球区剖切实测结论' : 'Top Catch Cutaway Clearance Summary'}</b><br/>
            ${isZh
              ? '• <b>03 齐平小轮 ↔ 02 弓头</b>：360° 全圈旋转最小净距 <b>0.7000 mm</b>，底部轮仓净空 <b>1.00 mm</b>。<br/>• <b>09 供弹扳机 ↔ 握把</b>：满拉 -5.40 mm 弓簧压缩全程最小净距 <b>0.3500 mm</b>。<br/>• <b>10 顶 C 爪垫片 ↔ 8mm 练习丸</b>：静态落座径向净距 <b>0.2300 mm</b>，穿带槽净距 ≥ <b>0.2000 mm</b>。'
              : '• <b>03 Flush Roller ↔ 02 Fork</b>: 360° rotation min gap <b>0.7000 mm</b>; raised clevis floor gap <b>1.00 mm</b>.<br/>• <b>09 Feed Trigger ↔ Grip</b>: Full -5.40 mm bow-spring stroke min gap <b>0.3500 mm</b>.<br/>• <b>10 Top C-Clip ↔ 8mm Ball</b>: Seated radial gap <b>0.2300 mm</b>; strap tunnel gap ≥ <b>0.2000 mm</b>.'}
          </div>
        </div>
      </div>

      <div class="panel dark">
        <h2>${isZh ? '② 球离开推杆后能靠磁铁停在布兜下吗？' : '② Can a Magnet Hold a Plain Plastic Ball Under the Cloth Pouch?'}<span>${isZh ? '普通无磁打印球 ≈ 0 N 磁力' : 'Plain Plastic ≈ 0 N Magnet Hold'}</span></h2>
        <div class="force-hero">
          <svg viewBox="0 0 320 210" width="100%" height="200">
            <path d="M 18 76 Q 160 98 302 76" fill="none" stroke="#1eb88e" stroke-width="5" stroke-linecap="round"/>
            <path d="M 118 76 L 154 22 Q 160 12 166 22 L 202 76" fill="none" stroke="#94a3b8" stroke-width="11" stroke-linejoin="round"/>
            <rect x="92" y="70" width="136" height="16" rx="8" fill="#475569" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="5,4"/>
            <circle cx="160" cy="122" r="28" fill="url(#ballG)" stroke="#fed7aa" stroke-width="1.5"/>
            <defs><radialGradient id="ballG" cx="38%" cy="32%"><stop offset="0%" stop-color="#fb923c"/><stop offset="100%" stop-color="#c2410c"/></radialGradient></defs>
            <line x1="160" y1="122" x2="160" y2="188" stroke="#fb923c" stroke-width="4" stroke-linecap="round"/>
            <polyline points="150,176 160,190 170,176" fill="none" stroke="#fb923c" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="178" y="182" fill="#fed7aa" font-size="14" font-weight="800" font-family="SF Mono, monospace">G = 3.17 mN ↓</text>
            <text x="8" y="20" text-anchor="start" fill="#6ee7b7" font-size="12" font-weight="800">${isZh ? '织物软兜 (拉带作用对象)' : 'Woven Pouch (Band Tension)'}</text>
            <line x1="68" y1="26" x2="104" y2="70" stroke="#6ee7b7" stroke-width="1.4" stroke-dasharray="3,2"/>
          </svg>
          <div>
            <div class="f-row"><div><div class="f-k">${isZh ? '弹簧直接推力' : 'Spring Direct Push'}</div><div class="f-s">${isZh ? '球脱离托弹板后即归零' : 'Zero once ball leaves follower'}</div></div><div class="f-v">0 N</div></div>
            <div class="f-row"><div><div class="f-k">${isZh ? '有效磁吸力（普通塑料）' : 'Magnetic Hold (Plain Plastic)'}</div><div class="f-s">${isZh ? 'PLA/PETG 无铁磁响应' : 'Non-ferromagnetic polymer'}</div></div><div class="f-v">≈ 0 N</div></div>
            <div class="f-row"><div><div class="f-k">${isZh ? '重力（向下）' : 'Gravity (Downward)'}</div><div class="f-s">${isZh ? '0.323 g × 9.81 m/s²' : '0.323 g × 9.81 m/s²'}</div></div><div class="f-v orange">3.17 mN</div></div>
          </div>
        </div>

        <div class="dark-box">
          <b>${isZh ? '为什么不能直接拿「皮筋弹力」减去「磁吸力」？' : 'Why Band Tension Cannot Simply Subtract Magnetic Force:'}</b><br/>
          ${isZh
            ? '• <b>受力对象不同</b>：皮筋拉带的弹力作用在<b>织物兜片</b>上；磁吸力是<b>磁体与铁磁球之间的相互作用</b>。把球、布兜、磁体看成一个整体时，磁吸属于系统内力，不能直接用外拉带张力去减磁吸力。<br/>• <b>孤立看普通无磁打印球</b>（体积 254.3 mm³ × 1.27 g/cm³ ≈ <b>0.323 g</b>）：脱离推杆后仅受 <b>3.17 mN 向下重力</b>，单靠磁铁<b>无法悬停</b>。要让无磁球停在兜下，必须依赖机械接触力（弹性抱爪或手指捏持）。'
            : '• <b>Different Bodies</b>: Elastic band tension acts on the <b>pouch</b>; magnetic attraction is an interaction between magnet and ferromagnetic ball (internal force to the pouch+ball system).<br/>• <b>Isolated Plain Printed Ball</b> (254.3 mm³ × 1.27 g/cm³ ≈ <b>0.323 g</b>): Once clear of the follower, net vertical force is <b>3.17 mN downward</b>—a magnet alone cannot suspend non-magnetic plastic without mechanical contact or ferromagnetic clay.'}
        </div>

        <table class="dark-table">
          <thead><tr><th>${isZh ? '质量假设（未做实物称重）' : 'Mass Assumption (Model-Derived)'}</th><th class="num">${isZh ? '球质量' : 'Mass'}</th><th class="num">${isZh ? '重力 ↓' : 'Gravity ↓'}</th><th class="num">${isZh ? '无磁吸力' : 'Mag Force'}</th><th class="num">${isZh ? '自由合力' : 'Net Force'}</th></tr></thead>
          <tbody>
            <tr><td>${isZh ? '当前 11_PracticeBall.stl (100% PETG)' : 'Current 11_PracticeBall.stl (100% PETG)'}</td><td class="num">0.323 g</td><td class="num">3.17 mN</td><td class="num">≈ 0 N</td><td class="num" style="color:#fb923c;font-weight:800;">↓ 3.17 mN</td></tr>
            <tr><td>${isZh ? '旧模拟参考假设 (0.360 g)' : 'Reference Simulation Assumption (0.360 g)'}</td><td class="num">0.360 g</td><td class="num">3.53 mN</td><td class="num">≈ 0 N</td><td class="num" style="color:#fb923c;font-weight:800;">↓ 3.53 mN</td></tr>
          </tbody>
        </table>

        <div class="opt-grid">
          <div class="opt">
            <h3>${isZh ? '实作方案 A · 原版感织物软兜' : 'Build Option A · Woven Cloth Pouch'}</h3>
            <p>${isZh ? '适合还原原视频柔软外观：使用<b>含铁磁吸泥丸</b>时可在布兜夹层缝藏一颗 Ø6×1.8 mm N52 微磁；打普通无磁弹丸时建议配方案 B 机械接球。' : 'Matches the soft stitched look: sew a tiny Ø6×1.8 mm N52 magnet inside the center fold ONLY when using ferromagnetic clay balls.'}</p>
          </div>
          <div class="opt b">
            <h3>${isZh ? '实作方案 B · 0.55g 打印 C 爪垫片' : 'Build Option B · 0.55g C-Petal Clip'}</h3>
            <p>${isZh ? '把附带的 <code>10_MagPouchClip.stl</code>（仅 0.55g）直接穿在布兜中央：双侧弹性 PETG 抱爪<b>免磁机械夹稳</b>打印丸/塑料丸/普通泥丸！' : 'Slip the included <code>10_MagPouchClip.stl</code> (0.55 g) onto the cloth pouch for <b>magnet-free mechanical capture</b> of printed, plastic, or plain clay balls!'}</p>
          </div>
        </div>
      </div>
    </div>
  </body></html>`;

  const targets = [path.join(isZh ? OUT_ZH : OUT_EN, `05_clearance_and_force_analysis_${lang}.png`)];
  if (isZh) targets.push(path.join(CMP_DIR, '对比图4_原视频顶部磁吸对比与全件实测间距总表.png'));
  await snap(html, W, H, targets);
}

// ===========================================================================
// 6. 8-STAGE ACTION STORYBOARD (ZH + EN · 1-MS VERIFIED WEBGL SHOTS!)
// ===========================================================================
for (const lang of ['zh', 'en']) {
  const isZh = lang === 'zh';
  const W = 2480, H = 1480;
  const frames = [
    ['seq_01_ready_cradled.png', '#0f766e',
      isZh ? 'T1 · 0 ms（顶部就位待命）' : 'T1 · 0 ms (Seated Under Top Pad)',
      isZh ? 'Ø17.6 齐平小轮' : 'Ø17.6 Flush Rollers',
      isZh ? '8mm 弹丸直接位于顶部“人”字垫片正下方；两侧 Ø17.6 mm 小轮完全齐平收进 91.98 mm 紧凑弓头内。' : '8 mm ball sits directly beneath the top pad; Ø17.6 mm rollers tuck flush inside the 91.98 mm fork.'],
    ['seq_02_pinch_fold90.png', '#0284c7',
      isZh ? 'T2 · 180 ms（捏顶环一步翻折 90°）' : 'T2 · 180 ms (1-Step Pinch & 90° Fold)',
      isZh ? '零多余步骤' : 'Zero Extra Steps',
      isZh ? '手指直接捏住顶部“人”字提环向后一拉，垫片+皮兜+弹丸作为一体顺滑翻折 90°，开口自动朝前。' : 'Pinch the top loop directly—pad, pouch, and ball fold 90° backward as one unit with the opening aimed forward.'],
    ['seq_03_mid_draw_ramp.png', '#2563eb',
      isZh ? 'T3 · 520 ms（齐平小轮同步滚动）' : 'T3 · 520 ms (Mid-Draw Roller Rotation)',
      isZh ? 'MR84ZZ 轴承座' : 'MR84ZZ Bearing',
      isZh ? '拉弦驱动左右 Ø17.6 mm 内嵌双槽小轮顺滑旋转，下部共面蓄能槽同步卷紧，全程 0 穿模刮擦。' : 'Draw cords spin both Ø17.6 mm internal rollers smoothly inside the raised clevis with zero contact interference.'],
    ['seq_04_full_draw_letoff.png', '#7c3aed',
      isZh ? 'T4 · 880 ms（后拉到位 · 全程可见）' : 'T4 · 880 ms (Full Draw · 100% Visible)',
      isZh ? `后拉 ${(audit1ms.magClipMinDrawX * 50).toFixed(0)} mm` : `Draw ${(audit1ms.magClipMinDrawX * 50).toFixed(0)} mm`,
      isZh ? '后拉全程顶部垫片与弹丸 100% 持续可见不消失；1 ms 逐毫秒表面相交审计 0 报错。' : 'Top pad and ball remain 100% visible throughout the entire draw stroke; 0 intersections in 1 ms audit.'],
    ['seq_05_release_launch.png', '#dc2626',
      isZh ? 'T5 · 995 ms（撒手前推出膛）' : 'T5 · 995 ms (Release & Forward Launch)',
      isZh ? '动画演示轨迹' : 'Animated Launch',
      isZh ? '撒手瞬间顶兜前弹，弹丸沿正面敞口飞向靶心（本段轨迹为 3D 交互概念演示，实际初速取决于所选皮筋）。' : 'On release, the pouch snaps forward launching the ball toward the target (concept demo; real speed depends on band choice).'],
    ['seq_06_impact_return.png', '#ea580c',
      isZh ? 'T6 · 1320 ms（命中靶心 & 顶兜展平）' : 'T6 · 1320 ms (Impact & Pouch Reset)',
      isZh ? '自动回位居中' : 'Auto Re-Center',
      isZh ? '弹丸击中靶心，顶部兜片与捏环自动回弹展平，重新对准弓头中央 08 导弹口正上方。' : 'Target swings on impact while the top pouch unfolds flat directly above the central 08 centering nozzle.'],
    ['seq_07_trigger_pop_rising.png', '#0d9488',
      isZh ? 'T7 · 1540 ms（勾食指扳机垂直弹出）' : 'T7 · 1540 ms (Index Trigger Pops Next Ball)',
      isZh ? 'X 光透视内部' : 'X-Ray Internal',
      isZh ? 'X 光透视：食指轻勾 09 双弓簧扳机 5.4 mm，压簧推动下一颗 8mm 弹丸经 08 导弹口垂直上升。' : 'X-ray view: pulling the 09 bow-spring trigger 5.4 mm lets the magazine spring push the next ball straight upward.'],
    ['seq_08_c_petal_locked.png', '#059669',
      isZh ? 'T8 · 1660 ms（直入顶兜下方就绪）' : 'T8 · 1660 ms (Caught Directly Under Pad)',
      isZh ? '连续下一发' : 'Ready to Repeat',
      isZh ? '弹丸一步到位卡入顶部 C 形抱爪（或磁吸软兜）正下方，无需手动捡球即可直接开始下一轮拉射！' : 'The ball locks directly beneath the top C-petal pad in one step—ready to pinch and draw again!'],
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      width: ${W}px; height: ${H}px; padding: 38px 48px;
      font-family: ${FONT_STACK};
      background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%); color: #0f172a;
      display: flex; flex-direction: column;
    }
    header { display: flex; justify-content: space-between; align-items: flex-start; padding-bottom: 18px; border-bottom: 2px solid rgba(15,23,42,0.08); }
    .kicker { font-size: 14px; font-weight: 800; letter-spacing: 0.14em; color: #0f766e; }
    h1 { font-size: 37px; font-weight: 900; margin-top: 4px; letter-spacing: -0.015em; }
    .sub { font-size: 16.5px; color: #475569; margin-top: 6px; }
    .pills { display: flex; gap: 10px; margin-top: 6px; }
    .pill { padding: 8px 16px; border-radius: 999px; font-size: 14.5px; font-weight: 800; background: #ecfdf5; border: 1px solid #6ee7b7; color: #047857; }
    .pill.p { background: #f5f3ff; border-color: #c4b5fd; color: #6d28d9; }
    .grid { margin-top: 22px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; flex: 1; }
    .card { background: #0f172a; border-radius: 16px; overflow: hidden; border: 1px solid rgba(15,23,42,0.16); display: flex; flex-direction: column; }
    .card-img { width: 100%; height: 390px; overflow: hidden; background: #0f172a; }
    .card-img img { width: 100%; height: 438px; margin-top: -48px; object-fit: cover; display: block; }
    .cb { padding: 14px 16px 16px 16px; color: #f8fafc; flex: 1; display: flex; flex-direction: column; }
    .ct { display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 7px; }
    .cs { font-size: 15.5px; font-weight: 900; color: #fff; }
    .cg { font-size: 11.5px; font-weight: 800; padding: 3px 9px; border-radius: 999px; color: #fff; white-space: nowrap; }
    .cd { font-size: 13.8px; color: #cbd5e1; line-height: 1.48; }
    footer { margin-top: 18px; padding-top: 14px; border-top: 1px solid rgba(15,23,42,0.10); display: flex; justify-content: space-between; font-size: 14.5px; color: #475569; }
  </style></head><body>
    <header>
      <div>
        <div class="kicker">8-STAGE CHRONOLOGICAL MECHANISM STORYBOARD · 1-MS TRIANGLE-INTERSECTION VERIFIED</div>
        <h1>${isZh ? '从捏顶一步拉射到次发弹出直吸：8 步完整动作时序图（Ø17.6mm 齐平小轮版）' : '8-Stage Chronological Action Storyboard: 1-Step Draw-Fire to Next Pop-Up Catch'}</h1>
        <div class="sub">${isZh ? '1 毫秒步长实时网格相交审计（idle / trigger / fire / reload / 1,001 步时间轴 = 0 穿模），验证拉弓全程顶垫片与弹丸持续可见' : 'Verified at 1 ms time steps across idle, trigger, fire, reload & 1,001-step timeline scrub (0 triangle overlaps, continuous visibility)'}</div>
      </div>
      <div class="pills">
        <div class="pill">${isZh ? '1ms 逐毫秒审计：0 穿模' : '1 ms Mesh Audit: 0 Overlaps'}</div>
        <div class="pill p">${isZh ? '全程可见 · 一步上弹拉射' : '100% Visible · 1-Step Cycle'}</div>
      </div>
    </header>
    <div class="grid">${frames.map(([f, col, step, tag, desc]) => `
      <div class="card">
        <div class="card-img"><img src="data:image/png;base64,${b64(path.join(SHOT_DIR, f))}" /></div>
        <div class="cb">
          <div class="ct"><span class="cs">${step}</span><span class="cg" style="background:${col};">${tag}</span></div>
          <div class="cd">${desc}</div>
        </div>
      </div>`).join('')}
    </div>
    <footer>
      <div><b>${isZh ? '在线交互试玩' : 'Live Browser Demo'}</b>：https://blacksoilshi.github.io/compound-mag-slingshot-3dp/ ${isZh ? '（支持中/英文一键切换）' : '(Chinese / English toggle supported)'}</div>
      <div><b>${isZh ? '全部 14 件 STL + 3MF 已开源 · 仅限安全玩具弹丸' : '14 Watertight STLs + 3MFs Open-Sourced · Safe Toy Ammo Only'}</b></div>
    </footer>
  </body></html>`;

  const targets = [path.join(isZh ? OUT_ZH : OUT_EN, `06_8stage_action_storyboard_${lang}.png`)];
  if (isZh) targets.push(path.join(CMP_DIR, '对比图5_射击到接球8步完整时序与复合凸轮省力加速报告.png'));
  await snap(html, W, H, targets);
}

await browser.close();
console.log('ALL 12 BILINGUAL TECHNICAL DIAGRAMS (6 ZH + 6 EN) GENERATED SUCCESSFULLY!');
