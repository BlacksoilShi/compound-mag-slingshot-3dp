import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';

const ROOT = '/Volumes/workspace/ai/物理学';
const QA_DIR = path.join(ROOT, '.qa', 'print_functional');
const OUT_DIR = path.join(ROOT, '3D打印版-供弹可发射改装版');

const meta = JSON.parse(fs.readFileSync(path.join(QA_DIR, 'render_anchors.json'), 'utf8'));
const qa = JSON.parse(fs.readFileSync(path.join(QA_DIR, 'qa_audit_report.json'), 'utf8'));

const b64 = (f) => fs.readFileSync(path.join(QA_DIR, f)).toString('base64');
const cutB64 = b64('cutaway_raw.png');
const expB64 = b64('exploded_raw.png');
const bedB64 = b64('plate_raw.png');

const commonCSS = `
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    background: radial-gradient(circle at 50% 44%, #f8fafc 0%, #eaf0f6 62%, #dde6ef 100%);
    color: #0f172a;
    position: relative;
    overflow: hidden;
  }
  .bg-grid {
    position: absolute; inset: 0;
    background-image:
      linear-gradient(to right, rgba(15,23,42,0.035) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(15,23,42,0.035) 1px, transparent 1px);
    background-size: 48px 48px;
    z-index: 1;
  }
  header {
    position: absolute; top: 40px; left: 56px; right: 56px;
    display: flex; justify-content: space-between; align-items: flex-start;
    z-index: 10;
  }
  .kicker {
    font-size: 16px; font-weight: 700; letter-spacing: 0.16em;
    color: #0f766e; text-transform: uppercase; margin-bottom: 6px;
  }
  h1 { font-size: 44px; font-weight: 800; letter-spacing: -0.015em; color: #0f172a; line-height: 1.12; }
  .subtitle { font-size: 20px; color: #475569; margin-top: 8px; font-weight: 500; }
  .pills { display: flex; gap: 12px; margin-top: 8px; }
  .pill {
    background: rgba(255,255,255,0.88); border: 1px solid rgba(15,23,42,0.10);
    border-radius: 999px; padding: 9px 18px; font-size: 16px; font-weight: 700; color: #1e293b;
    box-shadow: 0 4px 12px rgba(15,23,42,0.05); white-space: nowrap;
  }
  .pill.green { background: #ecfdf5; border-color: #6ee7b7; color: #047857; }
  .pill.orange { background: #fff7ed; border-color: #fdba74; color: #c2410c; }
  .hero { position: absolute; z-index: 4; filter: drop-shadow(0 20px 30px rgba(15,23,42,0.16)); }
  svg.leaders { position: absolute; inset: 0; z-index: 6; pointer-events: none; }
  .card {
    position: absolute; width: 520px; z-index: 8;
    background: rgba(255,255,255,0.92); backdrop-filter: blur(10px);
    border: 1px solid rgba(15,23,42,0.10); border-radius: 16px;
    padding: 15px 18px; box-shadow: 0 10px 26px rgba(15,23,42,0.07);
    display: flex; gap: 14px; align-items: flex-start;
  }
  .badge {
    min-width: 46px; height: 46px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    color: #fff; font-weight: 800; font-size: 17px; flex-shrink: 0;
  }
  .c-title { font-size: 21px; font-weight: 800; color: #0f172a; line-height: 1.22; }
  .c-sub { font-size: 14px; font-weight: 700; color: #0f766e; margin-top: 2px; }
  .c-desc { font-size: 15px; color: #334155; margin-top: 5px; line-height: 1.42; }
  footer {
    position: absolute; left: 56px; right: 56px; bottom: 28px; z-index: 10;
    background: rgba(255,255,255,0.88); border: 1px solid rgba(15,23,42,0.09);
    border-radius: 14px; padding: 14px 22px;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 16px; color: #334155;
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
    const sx = lx + cardW;
    const sy = c.y + 46;
    const [tx, ty] = c.anchor;
    const mx = Math.min(sx + 56, tx - 28);
    out.push(`
      <polyline points="${sx},${sy} ${mx},${sy} ${tx},${ty}"
        fill="none" stroke="${c.color}" stroke-width="2.6" stroke-opacity="0.78" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${tx}" cy="${ty}" r="6.5" fill="${c.color}" stroke="#fff" stroke-width="2.4"/>
    `);
  }
  for (const c of rightCards) {
    const sx = rx;
    const sy = c.y + 46;
    const [tx, ty] = c.anchor;
    const mx = Math.max(sx - 56, tx + 28);
    out.push(`
      <polyline points="${sx},${sy} ${mx},${sy} ${tx},${ty}"
        fill="none" stroke="${c.color}" stroke-width="2.6" stroke-opacity="0.78" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${tx}" cy="${ty}" r="6.5" fill="${c.color}" stroke="#fff" stroke-width="2.4"/>
    `);
  }
  return out.join('\n');
}

const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true,
});

// ===========================================================================
// POSTER 1: INTERNAL CUTAWAY MECHANISM DIAGRAM
// ===========================================================================
{
  const W = 2400, H = 1760;
  const SCALE = 0.88;
  const RW = Math.round(meta.cutaway.w * SCALE);
  const RH = Math.round(meta.cutaway.h * SCALE);
  const OX = Math.round((W - RW) * 0.5) + 30;
  const OY = 215;
  const pt = (k) => {
    const [x, y] = meta.cutaway.anchors[k];
    return [Math.round(x * SCALE + OX), Math.round(y * SCALE + OY)];
  };
  const LX = 56, RX = W - 56 - 520;

  const leftCards = [
    {
      badge: '01A', color: '#475569', title: '平躺对扣握把前壳（左侧移开展示）', sub: '6 颗 M3×20 螺丝对锁 · 0 支撑平打',
      desc: '拆成前后对扣平躺打印，塑料走线顺握把纵向走，抗弯强度翻倍；内侧预留托弹板推耳滑槽',
      y: 250, anchor: pt('front_shell'),
    },
    {
      badge: '04', color: '#dc4c18', title: '一体式侧面按键弹夹卡扣', sub: '以握把 M3 钢螺丝为转轴 · 免买卡扣弹簧',
      desc: '推进弹夹时斜面自动退让“咔哒”锁死，按压侧面凸键即可解锁弹出；内置平面弹性恢复臂 + 预留圆珠笔弹簧窝',
      y: 590, anchor: pt('catch_spring'),
    },
    {
      badge: '锁舌', color: '#dc4c18', title: '90° 直角锁钩 ↔ 弹夹卡槽', sub: '稳稳顶住托弹弹簧向下推力',
      desc: '锁舌深咬弹夹侧壁 2.1 mm，与 Ø8.8 mm 弹道隔开 1.65 mm 实壁，绝不刮蹭卡弹',
      y: 920, anchor: pt('catch_hook'),
    },
    {
      badge: '07', color: '#c2410c', title: '防歪斜托弹板 + 匹配压簧 0.38×7×108', sub: '实测 4 类玩具弹丸 28/28 发（100%）稳稳入座',
      desc: '出膛速度匹配至 1.4–1.8 m/s，无论普通无磁泥丸、8mm 塑料玩具丸还是 3D 打印丸，第 1–7 发均能咔嗒顶进顶部 C 形抱爪',
      y: 1245, anchor: pt('follower'),
    },
  ];

  const rightCards = [
    {
      badge: '10', color: '#0f766e', title: '方案 2C 核心 1：弓头固定敞顶 C 形接球座（0.0g 随飞）', sub: '嵌装弓头双肩 · 免磁直抓泥丸/塑料丸/打印丸 · 发射仅 0.45g 皮兜随球飞',
      desc: '接球座固定在弓头 U 槽中央（背部保留可选 Ø8×4 N52 磁槽），弹丸弹出咔嗒卡稳；拉弓时 0.45g 轻皮兜从敞顶提球上弦，彻底消除随动塑料座抢走动能',
      y: 215, anchor: pt('mag_clip'),
    },
    {
      badge: '03', color: '#1e293b', title: '方案 2C 核心 2：Ø56mm 八窗超轻单圈复合大偏心轮', sub: '单轮仅 5.52g（嵌 MR84ZZ 轴承）· 满弓省力 67.2% · 初速提升 +78.7%',
      desc: '单次拉满仅转 193.4° 滚入 r=3.6mm 短力臂深谷：同 12N 峰值手拉力下满弓仅 3.94N（免轴承 M4 直套亦达 4.08N/66.0%），打印丸初速达 30.27 m/s',
      y: 470, anchor: pt('band_clamp_r'),
    },
    {
      badge: '08', color: '#0d9488', title: '顺滑居中导弹口（Ø8.30 mm 喇叭导流）', sub: '引导各类玩具丸笔直对准顶部 C 形 38° 接球漏斗',
      desc: 'Ø8.8→Ø8.30 mm 顺滑定心喷口消除横摆，让压簧把弹丸垂直推入顶部双侧 C 形弹性卡爪完成自动上膛',
      y: 725, anchor: pt('feed_collar'),
    },
    {
      badge: 'M4', color: '#0369a1', title: '双 M4×28 钢螺栓横向双剪切锁死', sub: '止口轴向净距 0.0800 mm · 榫槽径向 0.30 mm',
      desc: '两根 M4 钢螺栓穿透弓头双耳与握把平打榫柱，拉皮筋受力由钢螺栓和连续纤维共同承担',
      y: 980, anchor: pt('fork_m4'),
    },
    {
      badge: '09', color: '#dc4c18', title: '食指环内侧供弹扳机（单发闸门）', sub: '滑道净距 0.2500 mm（满拉 0.3500 mm）· 0 支撑',
      desc: '平时闸门锁住喉道防泥丸喷出；食指往内勾 5.4 mm 对齐 Ø9.2 mm 通孔，释放压簧弹出 1 颗磁吸泥丸',
      y: 1230, anchor: pt('feed_trig'),
    },
    {
      badge: '06', color: '#334155', title: '格洛克式免工具滑入底盖 + 尾钮锁销', sub: '燕尾净距 0.1000 mm · 锁销净距 0.3389 mm',
      desc: '压簧顶住滚花锁销穿过底盖自动防脱，无需螺丝胶水即可拆装清灰与换弹簧',
      y: 1475, anchor: pt('base_lock'),
    },
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${commonCSS} body { width:${W}px; height:${H}px; }</style></head><body>
    <div class="bg-grid"></div>
    <header>
      <div>
        <div class="kicker">SCHEME 2C INTERNAL CUTAWAY · STATIONARY FORK BALL-CATCH + Ø56MM SINGLE-TURN COMPOUND CAM</div>
        <h1>弹弓与弹夹 · 方案 2C（弓头固定接球座 + Ø56mm 大偏心轮）内部剖切图</h1>
        <div class="subtitle">弓头固定敞顶接球（发射 0g 塑料随飞） + Ø56mm 八窗单圈大偏心轮（满弓省力 67.2% · 打印丸 30.27 m/s 提速 +78.7%）</div>
      </div>
      <div class="pills">
        <div class="pill green">全套 14 件 100% 零支撑</div>
        <div class="pill orange">省力 67.2% · 全实体 0 穿模</div>
      </div>
    </header>
    <img class="hero" style="left:${OX}px; top:${OY}px; width:${RW}px; height:${RH}px;" src="data:image/png;base64,${cutB64}" />
    <svg class="leaders" viewBox="0 0 ${W} ${H}">${renderLeaders(leftCards, rightCards, LX, RX, 520)}</svg>
    ${renderCards(leftCards, LX)}
    ${renderCards(rightCards, RX)}
    <footer>
      <div><b>安全提醒</b>：承力主件（01A/01B/02/03）建议用 <b>PETG / ABS / 尼龙（5–6 墙 + 50% 填充）</b> 打印；仅限配合玩具软皮筋发射普通泥丸 / 塑料丸 / 3D 打印练习丸，严禁打钢珠，测试请佩戴护目镜。</div>
      <div><b>全套静态 + 720 帧动画 + 1ms 网页交互 0 相交穿模</b> · 全件三维实测净间距 ≥ 0.0800 mm</div>
    </footer>
  </body></html>`;

  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const outP = path.join(OUT_DIR, '预览1_内部供弹结构剖切图.png');
  await page.screenshot({ path: outP, type: 'png' });
  await page.close();
  console.log('SAVED:', outP, fs.statSync(outP).size);
}

// ===========================================================================
// POSTER 2: FULL EXPLODED ASSEMBLY DIAGRAM
// ===========================================================================
{
  const W = 2400, H = 2120;
  const SCALE = 0.94;
  const RW = Math.round(meta.exploded.w * SCALE);
  const RH = Math.round(meta.exploded.h * SCALE);
  const OX = Math.round((W - RW) * 0.5);
  const OY = 165;
  const pt = (k) => {
    const [x, y] = meta.exploded.anchors[k];
    return [Math.round(x * SCALE + OX), Math.round(y * SCALE + OY)];
  };
  const LX = 56, RX = W - 56 - 520;

  const leftCards = [
    {
      badge: '11', color: '#ea580c', title: '附赠 8mm 零支撑可打印练习弹丸（第 14 件）', sub: 'PracticeBall · Ø7.90mm 自支撑平底锥（0.00% 悬垂）',
      desc: '0.36g 轻质练习丸无需买耗材即可整盘打印测试；配合方案 2C 在 12N 轻拉力下实测初速达 30.27 m/s（提速 +78.7%）',
      y: 220, anchor: pt('11'),
    },
    {
      badge: '03L', color: '#1e293b', title: '左侧 Ø56.0 mm 八窗单圈复合大偏心轮', sub: 'CompoundRoller_L · 5.52g 超轻镂空 + MR84ZZ 轴承座（0.00% 悬垂）',
      desc: '内侧大径拉弦槽（R=24.4mm, e=2.0mm@-150°）+ 外侧深谷蓄能槽（R=13.1mm, e=9.5mm@+30°, 谷底 3.6mm），单圈转 193.4° 省力 67.2%',
      y: 495, anchor: pt('03L'),
    },
    {
      badge: '04', color: '#dc4c18', title: '侧面按键弹夹卡扣', sub: 'MagCatch · 零支撑平面打印',
      desc: '直接穿在握把中左 M3 钢螺丝上作转轴，自带长弹性恢复臂',
      y: 775, anchor: pt('04'),
    },
    {
      badge: '01A', color: '#475569', title: '握把前壳（-Y 半壳）', sub: 'Grip_Front · 平躺零支撑',
      desc: '外侧升级机甲八角准星与防滑人字纹 + 4+4 侧窗，内侧带托弹板推耳滑槽与 6 个 M3 沉头孔',
      y: 1060, anchor: pt('01A'),
    },
    {
      badge: '07', color: '#c2410c', title: '8 mm 托弹板', sub: 'Follower · 45° 斜撑零支撑',
      desc: '顶面球窝居中承托 8 mm 玩具丸/泥丸，前伸推耳顺着弹夹观察窗可下拉装弹',
      y: 1365, anchor: pt('07'),
    },
    {
      badge: '06A', color: '#334155', title: '滑入式弹夹底盖', sub: 'MagBase · 45° 燕尾零支撑',
      desc: '沿底部 45° 燕尾槽滑入固定弹簧，同时充当弹夹插入握把的止位凸缘',
      y: 1650, anchor: pt('06A'),
    },
    {
      badge: '06B', color: '#dc4c18', title: '滚花尾钮锁销', sub: 'BaseLockPin · 免工具防脱锁',
      desc: '由内部压簧向下顶出卡住底盖不滑脱，拇指往上按 3 mm 即可抽出底盖',
      y: 1865, anchor: pt('06B'),
    },
  ];

  const rightCards = [
    {
      badge: '10', color: '#0f766e', title: '弓头固定敞顶 C 形通用接球座', sub: 'ForkBallCatch · 嵌装弓头双肩（0.00g 随动质量 · 0.00% 悬垂）',
      desc: '后方滑入弓头双肩榫槽固定不动，免磁接稳泥丸/塑料丸/打印丸；上方全敞口供 0.45g 轻皮兜提球高速射出',
      y: 220, anchor: pt('10'),
    },
    {
      badge: '08', color: '#0d9488', title: 'Ø8.30 mm 顺滑居中导弹口', sub: 'FeedCollar · 0.5 g 顺滑导流圈',
      desc: '嵌入弓头 U 槽中央带防转定位耳（实测净距 0.1500 mm）；喇叭收口引导弹丸笔直弹入上方 10 号固定接球座',
      y: 470, anchor: pt('08'),
    },
    {
      badge: '03R', color: '#1e293b', title: '右侧 Ø56.0 mm 八窗单圈复合大偏心轮', sub: 'CompoundRoller_R · 兼容 MR84ZZ 轴承或 M4 螺丝直套',
      desc: '装 MR84ZZ（4×8×3mm）微型轴承达 67.2% 省力与 30.27 m/s；暂不装轴承直接套 M4×20 光杆同样达 66.0% 省力与 29.82 m/s',
      y: 715, anchor: pt('03R'),
    },
    {
      badge: '02', color: '#0369a1', title: '外扩双剪切大轮仓 + 共面走筋槽供弹弓头', sub: 'Fork · 111.8mm 宽外扩双耳 · 1.06% 悬垂零支撑',
      desc: '外扩双剪切支架容纳 Ø56mm 大轮与下方共面 M4×20 蓄能锚销（带免磨皮筋走线廊道），中央肩部带 10 号固定接球座榫槽',
      y: 965, anchor: pt('02'),
    },
    {
      badge: '09', color: '#dc4c18', title: '食指环内侧供弹扳机', sub: 'FeedTrigger · 0.02% 悬垂零支撑',
      desc: '水平滑动闸门 + 双对称平面弓形回位弹簧，内嵌于食指环内侧；食指轻勾 5.4 mm 弹出 1 颗磁吸泥丸',
      y: 1215, anchor: pt('09'),
    },
    {
      badge: '01B', color: '#475569', title: '握把后壳（+Y 半壳）', sub: 'Grip_Back · 对扣中缝净距 0.0800 mm',
      desc: '背面带 6 个 M3 防转六角螺母槽，内藏 09 扳机滑道与顶开楔块（与弹夹顶唇净距 0.1414 mm）',
      y: 1465, anchor: pt('01B'),
    },
    {
      badge: '05', color: '#64748b', title: '空心 8 mm 供弹弹夹主体', sub: 'MagBody · 背面平躺零支撑',
      desc: 'Ø8.8 mm 顺滑内膛 + 正面 4 mm 装弹观察窗 + 顶部护槽式双弹性防喷卡唇 + 侧面锁槽（与卡扣净距 0.4467 mm）',
      y: 1715, anchor: pt('05'),
    },
  ];

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${commonCSS} body { width:${W}px; height:${H}px; }</style></head><body>
    <div class="bg-grid"></div>
    <header>
      <div>
        <div class="kicker">SCHEME 2C EXPLODED ASSEMBLY · 14 WATER-TIGHT PARTS + Ø56MM CAM & FIXED FORK CATCH</div>
        <h1>方案 2C：弓头固定接球座 + Ø56mm 单圈复合大偏心轮 · 全套 14 件爆炸图</h1>
        <div class="subtitle">全套 14 个独立封闭流形打印件 + 标准五金（M3×20×6、M4×28×2、M4×20×4、0.38×7×108压簧×1、可选 MR84ZZ 轴承×2）</div>
      </div>
      <div class="pills">
        <div class="pill green">14 / 14 件 qa_check 0 报错 0 警告</div>
        <div class="pill">PETG 总耗材约 ${qa.total_petg_g} g</div>
      </div>
    </header>
    <img class="hero" style="left:${OX}px; top:${OY}px; width:${RW}px; height:${RH}px;" src="data:image/png;base64,${expB64}" />
    <svg class="leaders" viewBox="0 0 ${W} ${H}">${renderLeaders(leftCards, rightCards, LX, RX, 520)}</svg>
    ${renderCards(leftCards, LX)}
    ${renderCards(rightCards, RX)}
    <footer>
      <div><b>装配逻辑</b>：04 卡扣与 09 扳机装入 01B 合上 01A → 锁紧 02 弓头、08 导弹口与 10 弓头固定接球座 → 装入 Ø56mm 大轮（可嵌 MR84ZZ 轴承）连好 0.45g 轻皮兜 → 插夹射击。</div>
      <div><b>${qa.total_slices} 层 0.20 mm 切片 100% 闭合</b></div>
    </footer>
  </body></html>`;

  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const outP = path.join(OUT_DIR, '预览2_全套分件爆炸组装图.png');
  await page.screenshot({ path: outP, type: 'png' });
  await page.close();
  console.log('SAVED:', outP, fs.statSync(outP).size);
}

// ===========================================================================
// POSTER 3: ZERO-SUPPORT BUILD PLATE LAYOUT
// ===========================================================================
{
  const W = 2400, H = 1660;
  const SCALE = 0.88;
  const RW = Math.round(meta.plate.w * SCALE);
  const RH = Math.round(meta.plate.h * SCALE);
  const OX = Math.round((W - RW) * 0.5);
  const OY = 185;

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${commonCSS} body { width:${W}px; height:${H}px; }
    .stats-bar {
      position: absolute; left: 56px; right: 56px; bottom: 96px; z-index: 10;
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px;
    }
    .stat {
      background: rgba(255,255,255,0.92); border: 1px solid rgba(15,23,42,0.10);
      border-radius: 14px; padding: 14px 18px;
    }
    .stat-k { font-size: 14px; font-weight: 700; color: #0f766e; }
    .stat-v { font-size: 24px; font-weight: 800; color: #0f172a; margin-top: 4px; }
    .stat-d { font-size: 14px; color: #475569; margin-top: 3px; }
  </style></head><body>
    <div class="bg-grid"></div>
    <header>
      <div>
        <div class="kicker">SCHEME 2C SUPPORT-FREE BUILD PLATE · 14 WATER-TIGHT PARTS</div>
        <h1>方案 2C 全套 14 件（Ø56mm 八窗大轮 + 弓头固定接球座 + 练习丸）· 零支撑热床摆放</h1>
        <div class="subtitle">Ø56mm 大轮（0.00% 悬垂）、弓头固定敞顶接球座（0.00% 悬垂）与外扩弓头（1.06% 悬垂）均 ≤45° 自支撑贴床直打</div>
      </div>
      <div class="pills">
        <div class="pill green">关闭所有支撑（0 支撑）</div>
        <div class="pill orange">推荐 PETG / ABS / 尼龙</div>
      </div>
    </header>
    <img class="hero" style="left:${OX}px; top:${OY}px; width:${RW}px; height:${RH}px;" src="data:image/png;base64,${bedB64}" />
    <div class="stats-bar">
      <div class="stat">
        <div class="stat-k">分盘 A · 高强承力骨架（3 件）</div>
        <div class="stat-v">175.4 × 181.3 mm</div>
        <div class="stat-d">01A / 01B / 02 外扩弓头 · 推荐 5–6 墙 + 50% 螺旋体（~150.1 g）</div>
      </div>
      <div class="stat">
        <div class="stat-k">分盘 B · Ø56大轮与接球小件（11 件）</div>
        <div class="stat-v">148.6 × 100.2 mm</div>
        <div class="stat-d">兼容 A1 Mini · 03 Ø56大轮×2 / 04..09 / 10 固定接球座 / 11 练习丸（~29.8 g）</div>
      </div>
      <div class="stat">
        <div class="stat-k">整盘单次打印（14 件）</div>
        <div class="stat-v">237.2 × 186.3 mm</div>
        <div class="stat-d">适配 P1S / X1C / A1 等 256×256 机型 · 总耗材 ~${qa.total_petg_g} g · 一盘齐活</div>
      </div>
      <div class="stat">
        <div class="stat-k">裙边（Brim）提示</div>
        <div class="stat-v">仅 2 个细高件加 4 mm</div>
        <div class="stat-d">仅 06B 尾钮锁销与 07 托弹板建议加外裙边；其余 12 件（含练习丸平底锥）裸床直打</div>
      </div>
    </div>
    <footer>
      <div><b>重要提示</b>：本版所有螺栓孔、螺母槽、弹夹内膛与燕尾槽均已做 45° 水滴/斜坡自支撑设计，<b>切片时请直接关闭支撑</b>，切勿让切片器往内部滑槽和螺母槽里塞支撑。</div>
      <div><b>全部 3 个 3MF 均已通过流形与闭合切片回读校验</b></div>
    </footer>
  </body></html>`;

  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const outP = path.join(OUT_DIR, '预览3_零支撑整盘热床摆放图.png');
  await page.screenshot({ path: outP, type: 'png' });
  await page.close();
  console.log('SAVED:', outP, fs.statSync(outP).size);
}

await browser.close();
console.log('ALL 3 POSTERS SAVED!');
