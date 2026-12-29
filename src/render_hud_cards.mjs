import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';

const ROOT = '/Volumes/workspace/ai/物理学';
const HUD_DIR = path.join(ROOT, '.qa', 'print_functional', 'anim_hud');
fs.mkdirSync(HUD_DIR, { recursive: true });

const W = 1280;
const H = 720;

const cards = [
  {
    id: 'hud_01', start: 1, end: 103, step: 'STEP 01 / 06', color: '#0369a1',
    title: '平躺握把对扣 · 放入侧面卡扣与食指供弹扳机',
    en: 'Clamshell Grip · Compliant Mag-Catch & Bow-Spring Index Feed Trigger',
    desc: '压入 6 颗 M3 螺母 → 放入 04 一体弹性卡扣与 09 双弓簧供弹扳机 → 合上前壳拧紧 6×M3×20（100% 零支撑）',
    pct: 16,
  },
  {
    id: 'hud_02', start: 104, end: 185, step: 'STEP 02 / 06', color: '#0f766e',
    title: '锁紧外扩弓头 & 滑入 10 号弓头固定敞顶接球座',
    en: 'Outboard Double-Shear Fork + Stationary Open-Top Universal Ball Catch (0.0g Moving Plastic!)',
    desc: '双 M4×28 横穿锁死弓头 → 压入 08 导弹口 → 10 号敞顶 C 形接球座滑入弓头双肩固定（发射时 0 克塑料随皮兜飞！）',
    pct: 33,
  },
  {
    id: 'hud_03', start: 186, end: 270, step: 'STEP 03 / 06', color: '#1e293b',
    title: '装入 Ø56mm 八窗单圈大偏心轮（嵌 MR84ZZ 轴承）',
    en: 'Ø56.0mm 8-Window Ultra-Light Single-Turn Compound Cams (5.52g · MR84ZZ Bearing + Dual-Track Rigging)',
    desc: '装入左右 Ø56mm 大轮与上下共面 M4×20 轴销 → 内侧大槽走大力马主弦连 0.45g 轻皮兜，外侧偏心槽挂短蓄能皮筋',
    pct: 50,
  },
  {
    id: 'hud_04', start: 271, end: 395, step: 'STEP 04 / 06', color: '#c2410c',
    title: '空心弹夹免工具快拆装配 & 装填 8mm 安全玩具丸',
    en: '7-Round Magazine Assembly · Compatible with 3D-Printed Practice Balls, Plastic BBs & Soft Clay Balls',
    desc: '塞入托弹板与 0.38×7×108 轻压簧 → 45° 燕尾底盖锁死 → 装入随附 8mm 零支撑打印练习丸 / 塑料丸 / 普通无磁泥丸',
    pct: 68,
  },
  {
    id: 'hud_05', start: 396, end: 470, step: 'STEP 05 / 06', color: '#0d9488',
    title: '食指轻勾扳机 → 弹丸咔嗒卡入弓头固定敞顶接球座',
    en: 'X-Ray Auto-Feed · Index Trigger Pops 8mm Ball Straight into Stationary C-Petal Fork Cradle (No Magnet Needed)',
    desc: '食指勾扳机 5.4mm 开门 → 压簧将弹丸垂直推入上方 10 号固定接球座双侧弹性 C 形抱爪稳锁（上方全敞口随时待提）',
    pct: 82,
  },
  {
    id: 'hud_06', start: 471, end: 678, step: 'STEP 06 / 06', color: '#dc2626',
    title: '0.45g 轻兜敞顶提球 · 满弓省力 67.2% + 初速 +78.7% 连发',
    en: '0.45g Pouch Open-Top Lift -> 193.4° Single-Turn into 67.2% Let-Off Valley (12N→3.94N) -> 30.3 m/s Rapid Fire!',
    desc: '0.45g 软皮兜从敞顶提球后拉（10 号座不动）→ Ø56mm 大轮转半圈进 3.6mm 省力谷、30.27 m/s 连中靶心！',
    pct: 95,
  },
  {
    id: 'hud_07', start: 679, end: 720, step: 'OPEN SOURCE · v1.0', color: '#475569',
    title: '按压卡扣快拆退夹 · 全套 14 件 100% 零支撑已开源',
    en: '14 Watertight Zero-Support STLs + 3MFs + BOM Open-Sourced · 720-Frame 0-Overlap Verified · Safe Toy Ammo Only',
    desc: '全套 14 件打印质检 0 报错 0 警告 · 全程 720 帧 0 网格穿模 · 仅限玩具软皮筋与轻质练习丸/软泥丸，测试请佩戴护目镜',
    pct: 100,
  },
];

const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true,
});

for (const c of cards) {
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: ${W}px; height: ${H}px; background: transparent;
      font-family: -apple-system, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      position: relative; overflow: hidden;
    }
    .top-pill {
      position: absolute; top: 22px; right: 28px;
      background: rgba(15, 23, 42, 0.78); backdrop-filter: blur(8px);
      color: #f8fafc; border: 1px solid rgba(255,255,255,0.18);
      border-radius: 999px; padding: 7px 16px;
      font-size: 12.5px; font-weight: 800; letter-spacing: 0.05em;
    }
    .top-pill b { color: #6ee7b7; }
    .bar {
      position: absolute; left: 24px; bottom: 18px; width: 735px;
      background: rgba(15, 23, 42, 0.84); backdrop-filter: blur(10px);
      border: 1px solid rgba(255,255,255,0.15); border-radius: 14px;
      padding: 11px 16px 13px 16px; color: #fff;
      box-shadow: 0 12px 28px rgba(0,0,0,0.30);
    }
    .row { display: flex; align-items: center; gap: 11px; }
    .tag {
      background: ${c.color}; color: #fff; font-size: 11px; font-weight: 800;
      letter-spacing: 0.08em; padding: 4px 10px; border-radius: 6px; white-space: nowrap;
    }
    .title { font-size: 19.5px; font-weight: 800; letter-spacing: -0.01em; }
    .en { font-size: 12px; font-weight: 700; color: #6ee7b7; margin-top: 4px; letter-spacing: 0.01em; }
    .desc { font-size: 13px; color: #cbd5e1; margin-top: 4px; line-height: 1.35; }
    .track {
      margin-top: 8px; height: 4px; border-radius: 999px;
      background: rgba(255,255,255,0.16); overflow: hidden;
    }
    .fill { width: ${c.pct}%; height: 100%; background: ${c.color}; border-radius: 999px; }
  </style></head><body>
    <div class="top-pill"><b>SCHEME 2C</b> · Ø56mm 大偏心轮 + 弓头固定接球 · <b>67.2% LET-OFF · +78.7% SPEED</b></div>
    <div class="bar">
      <div class="row">
        <span class="tag">${c.step}</span>
        <span class="title">${c.title}</span>
      </div>
      <div class="en">${c.en}</div>
      <div class="desc">${c.desc}</div>
      <div class="track"><div class="fill"></div></div>
    </div>
  </body></html>`;

  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const outP = path.join(HUD_DIR, `${c.id}.png`);
  await page.screenshot({ path: outP, type: 'png', omitBackground: true });
  await page.close();
}

fs.writeFileSync(path.join(HUD_DIR, 'hud_manifest.json'), JSON.stringify(cards, null, 2));
await browser.close();
console.log('GENERATED', cards.length, 'BILINGUAL TRANSPARENT HUD OVERLAYS!');
