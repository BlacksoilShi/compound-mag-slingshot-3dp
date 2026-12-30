import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const $ = (s) => document.querySelector(s);
const all = (s) => [...document.querySelectorAll(s)];
const stage = $('#stage');
const canvas = $('canvas');
const slider = $('#timeline');
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const { clamp, lerp, smoothstep: smooth } = T.MathUtils;

const b64 = $('#model').textContent.trim();
const rawBytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
$('#save').href = URL.createObjectURL(new Blob([rawBytes], { type: 'model/gltf-binary' }));

const VIEWS_BY_LANG = {
  zh: [
    ['总装', '齐平小轮与顶部接球', '全套 14 件 100% 零支撑打印：91.98mm 紧凑弓头内嵌 Ø17.6mm 齐平双槽小轮（18% 原版比例，含 MR84ZZ 轴承座）+ 0.55g 机械 C 爪顶垫片！', 'Ø17.6MM FLUSH ROLLER · 14 PARTS', 0.44, 0.25],
    ['扳机', '一步弹出直达顶兜下', '透视前壳：勾动 09 食指双弓簧扳机，8mm 打印丸/泥丸经 08 导弹口垂直弹出，直接进入顶部“人”字垫片正下方，零多余提球步骤。', '1-STEP DIRECT TOP-PAD CATCH', 0.34, 0.28],
    ['小轮', 'Ø17.6mm 齐平内嵌小轮', '外径缩至 Ø17.6mm（完全藏入 140.36mm 弓头轮廓内，底部轮仓同步抬高消除空隙），内建 MR84ZZ 微型轴承窝，兼容双槽偏心与顺滑滑轮两种走线。', '18% FORK PROPORTION · MR84ZZ', -1.22, 0.26],
    ['弹夹', '7 发空心弹簧弹夹', '背面平躺零支撑打印：Ø8.8mm 弹道兼容 8mm 打印练习丸/塑料丸/泥丸、顶部自动撑开防喷卡唇、07 托弹板 + 轻压簧与 45° 燕尾快拆底盖。', '05 MAG · 06A/B · 07 FOLLOWER', 0.56, 0.14],
    ['射击', '捏顶一步拉射演示', '点「① 勾供弹扳机」弹丸直接进入顶部垫片下方，再点「② 拉满发射」捏住顶部捏环翻折 90° 后拉发射（交互动画为动作演示）。', '1-STEP PINCH & DRAW DEMO', -0.44, 0.20],
  ],
  en: [
    ['Overview', 'Flush Rollers & Top Catch', '14 watertight zero-support parts: 91.98 mm compact fork housing Ø17.6 mm flush dual-track rollers (18% proportion + MR84ZZ bearing seat) & 0.55 g top C-petal catch.', 'Ø17.6MM FLUSH ROLLER · 14 PARTS', 0.44, 0.25],
    ['Trigger', '1-Step Direct Top Pop-Up', 'X-ray front shell: pull the 09 bow-spring index trigger to pop one 8 mm ball straight through the 08 centering nozzle directly beneath the top pouch pad.', '1-STEP DIRECT TOP-PAD CATCH', 0.34, 0.28],
    ['Rollers', 'Ø17.6mm Flush Internal Cam', 'Shrunk to Ø17.6 mm (fully tucked inside the 140.36 mm fork silhouette with a raised clevis floor), housing MR84ZZ (4×8×3 mm) miniature bearings.', '18% FORK PROPORTION · MR84ZZ', -1.22, 0.26],
    ['Magazine', '7-Round Hollow Magazine', 'Prints flat with 0 supports: Ø8.8 mm bore, shrouded auto-opening feed lips, anti-tilt 07 follower, light spring, and tool-free 45° dovetail baseplate.', '05 MAG · 06A/B · 07 FOLLOWER', 0.56, 0.14],
    ['Range', '1-Step Pinch & Draw Demo', 'Click "① Pop 1 Ball" to feed straight under the top pad, then "② Draw & Fire" to fold 90° and release in one continuous motion (animated demo).', '1-STEP PINCH & DRAW DEMO', -0.44, 0.20],
  ],
};
let lang = new URLSearchParams(location.search).get('lang') === 'en' ? 'en' : 'zh';
let views = VIEWS_BY_LANG[lang];

const UI_STR = {
  zh: {
    brandTitle: '8mm 齐平小轮 · 弹夹供弹版',
    heroTitle: '8mm 齐平小轮版',
    heroIntro: '1:1 紧凑弓头内嵌 Ø17.6mm 齐平双槽小轮（18% 原版比例）+ 7 发握把弹夹 + 织物软兜 / 0.55g 机械 C 爪双模顶部接球',
    lblMode: '传动', btnCamCompound: '偏心双槽模式', btnCamPulley: '通穿滑轮模式',
    lblBand: '皮筋', lblTrigBtn: '① 勾供弹扳机', lblFireBtn: '② 拉满发射', lblReloadBtn: '换夹重装',
    lblHint: '拖动旋转 · 滚轮缩放 · 空格播放', lblExplode: '分解', lblShoot: '射击', lblSave: '下载 GLB',
    footerNote: '14 件全零支撑 CAD 实测 0 穿模（145 组相邻净距全量实测）· 交互动画为动作演示；无磁塑料丸需靠 0.55g C 爪垫片机械接球，含铁泥丸可选装微磁。',
    langBtn: 'EN / 中文',
  },
  en: {
    brandTitle: '8mm Flush-Roller Mag Slingshot',
    heroTitle: '8mm Flush-Roller',
    heroIntro: '1:1 compact 91.98 mm fork with Ø17.6 mm flush rollers (18% ratio) + 7-rd in-grip magazine + woven cloth pouch / 0.55 g C-petal mechanical top catch.',
    lblMode: 'Mode', btnCamCompound: 'Eccentric Cam', btnCamPulley: 'Free Pulley',
    lblBand: 'Band', lblTrigBtn: '① Pop 1 Ball', lblFireBtn: '② Draw & Fire', lblReloadBtn: 'Reload Mag',
    lblHint: 'Drag orbit · Scroll zoom · Space play', lblExplode: 'Explode', lblShoot: 'Shoot', lblSave: 'Download GLB',
    footerNote: '14 zero-support parts verified 0 overlaps (145 exact pairwise clearances) · Interactive animation demo; plain plastic balls use mechanical C-petals (~0 N magnet force).',
    langBtn: '中文 / EN',
  },
};

let nav = [];
function renderNav() {
  views = VIEWS_BY_LANG[lang];
  $('nav').innerHTML = views.map(([short, title, desc, tag], i) => `
    <button data-i="${i}" aria-pressed="${i === 0}">
      <span class="row"><code>0${i + 1}</code><span class="desktop">${title}</span><span class="mobile">${short}</span>
      <svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg></span>
      <small>${desc}<span class="time">${tag}</span></small>
    </button>`).join('');
  nav = all('nav button');
}
function applyUILang(curIdx = 0, onChoose = null) {
  const t = UI_STR[lang];
  for (const [id, val] of Object.entries(t)) {
    const el = $('#' + id);
    if (el) el.textContent = val;
  }
  if ($('#langToggle')) $('#langToggle').textContent = t.langBtn;
  renderNav();
  setTabs(curIdx);
  if (onChoose) nav.forEach((b, i) => { b.onclick = () => onChoose(i); });
}
renderNav();

function setTabs(idx) {
  nav.forEach((b, i) => b.setAttribute('aria-pressed', i === idx));
  $('#mobileText').innerHTML = nav[idx].querySelector('small').innerHTML;
}
setTabs(0);

if (!document.fullscreenEnabled) $('#full').hidden = true;
$('#full').onclick = async () => {
  try {
    await (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen());
  } catch { $('#full').style.display = 'none'; }
};

// ---------------------------------------------------------------------------
// Crisp Web Audio Mechanical & Shooting Foley Synthesizer
// ---------------------------------------------------------------------------
let audioCtx = null;
let muted = false;
function getAudio() {
  if (muted) return null;
  if (!audioCtx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (AC) audioCtx = new AC();
  }
  if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume();
  return audioCtx;
}
function playClick(fHi = 2600, fLo = 540, vol = 0.22) {
  const ctx = getAudio(); if (!ctx) return;
  const now = ctx.currentTime;
  const osc = ctx.createOscillator(), g = ctx.createGain();
  osc.type = 'triangle';
  osc.frequency.setValueAtTime(fHi, now);
  osc.frequency.exponentialRampToValueAtTime(fLo, now + 0.045);
  g.gain.setValueAtTime(vol, now);
  g.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
  osc.connect(g).connect(ctx.destination);
  osc.start(now); osc.stop(now + 0.06);
}
function playPop() {
  const ctx = getAudio(); if (!ctx) return;
  const now = ctx.currentTime;
  const osc = ctx.createOscillator(), g = ctx.createGain();
  osc.type = 'sine';
  osc.frequency.setValueAtTime(620, now);
  osc.frequency.exponentialRampToValueAtTime(1180, now + 0.05);
  g.gain.setValueAtTime(0.18, now);
  g.gain.exponentialRampToValueAtTime(0.001, now + 0.065);
  osc.connect(g).connect(ctx.destination);
  osc.start(now); osc.stop(now + 0.07);
}
function playTwang() {
  const ctx = getAudio(); if (!ctx) return;
  const now = ctx.currentTime;
  const osc = ctx.createOscillator(), g = ctx.createGain();
  osc.type = 'sawtooth';
  osc.frequency.setValueAtTime(240, now);
  osc.frequency.exponentialRampToValueAtTime(88, now + 0.24);
  const flt = ctx.createBiquadFilter();
  flt.type = 'lowpass'; flt.frequency.setValueAtTime(950, now);
  g.gain.setValueAtTime(0.24, now);
  g.gain.exponentialRampToValueAtTime(0.001, now + 0.28);
  osc.connect(flt).connect(g).connect(ctx.destination);
  osc.start(now); osc.stop(now + 0.29);
}
function playTargetHit() {
  const ctx = getAudio(); if (!ctx) return;
  const now = ctx.currentTime;
  for (const [freq, dur, vol, type] of [[125, 0.14, 0.30, 'sine'], [660, 0.42, 0.14, 'triangle'], [1220, 0.28, 0.09, 'sine']]) {
    const osc = ctx.createOscillator(), g = ctx.createGain();
    osc.type = type; osc.frequency.setValueAtTime(freq, now);
    if (freq < 200) osc.frequency.exponentialRampToValueAtTime(48, now + dur);
    g.gain.setValueAtTime(vol, now); g.gain.exponentialRampToValueAtTime(0.001, now + dur);
    osc.connect(g).connect(ctx.destination);
    osc.start(now); osc.stop(now + dur + 0.02);
  }
}

// ---------------------------------------------------------------------------
// Studio Softbox Environment
// ---------------------------------------------------------------------------
function makeStudioEnv() {
  const room = new T.Scene();
  room.background = new T.Color(0.082, 0.103, 0.127);
  const panel = (x, y, z, w, h, power, col) => {
    const m = new T.MeshBasicMaterial({ side: T.DoubleSide, color: new T.Color(col).multiplyScalar(power) });
    const mesh = new T.Mesh(new T.PlaneGeometry(w, h), m);
    mesh.position.set(x, y, z); mesh.lookAt(0, 0, 0); room.add(mesh);
  };
  panel(-4.8, 4, 3.2, 5, 4.5, 4.4, 0xfff7ec);
  panel(-4, -1, 4, 3.6, 5.6, 1.0, 0xf5fbff);
  panel(2.5, 3.8, -4, 2.2, 5.3, 3.8, 0xe3f6ff);
  panel(4.3, -2, -3.3, 2.5, 5, 0.52, 0xd5edff);
  panel(-4.3, 1.2, -3.4, 1.6, 6, 4.0, 0xa7dffb);
  panel(-0.3, -2, 5, 0.76, 5, 1.15, 0xf1faff);
  panel(5.6, 0.2, 1.8, 1, 7, 3.2, 0xfff4dd);
  panel(0, 6, 0, 4.8, 6.7, 2.7, 0xf5faff);
  room.dispose = () => room.children.forEach((o) => { o.geometry.dispose(); o.material.dispose(); });
  return room;
}

// Scaling constants: 50 mm = 1.0 Three.js unit!
// Coordinate map (Blender -> Three.js Y-up): (X_mm, Z_mm, -Y_mm) * 0.02
const SC = 0.02;
const mm = (x, z, y = 0) => V(x * SC, z * SC, -y * SC);

const GRIP_M3 = [[-14, 5.5], [14, 5.5], [-14, 45], [14, 45], [-15.2, 84.5], [15.2, 84.5]];
const Y_HALF = 11.86;
const X_FORK = 15.94;
const ROLLER_X = -3.60;
const ROLLER_Y = 35.20;
const ROLLER_Z = 131.20;
const ROLLER_R_WRAP = 9.42; // Track 1 outer wrap (> 8.80 mm Ø17.6mm flush roller flange + 0.42mm cord + chord margin -> 0 hits!)
const POWER_R_WRAP  = 8.15; // Track 2 outer wrap (> 7.40 mm max eccentric Track-2 floor + 0.48mm band -> 0 hits across 360°!)
const ANCHOR_X = -4.20;
const ANCHOR_Z = 115.00;
const ANCHOR_R_WRAP = 2.45;
const POUCH_Z      = 137.10;
const CATCH_BALL_Z = 130.00;
const FIRE_LINE_Z  = 137.10;
const TRIG_STROKE_MM = 5.40;
const TARGET_X = 285 * SC;
const TARGET_Y = 148 * SC;
const HINGE_Y = 216 * SC;

async function start() {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.toneMapping = T.NeutralToneMapping;
  renderer.toneMappingExposure = 1.06;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;

  const scene = new T.Scene();
  const cam = new T.PerspectiveCamera(24, 1, 0.1, 120);
  const pm = new T.PMREMGenerator(renderer);
  const envRoom = makeStudioEnv();
  scene.environment = pm.fromScene(envRoom, 0.025).texture;
  scene.environmentIntensity = 0.92;
  envRoom.dispose(); pm.dispose();

  const addLight = (col, inten, pos, shadow = false) => {
    const l = new T.DirectionalLight(col, inten);
    l.position.set(...pos);
    if (shadow) {
      l.castShadow = true;
      l.shadow.mapSize.set(1536, 1536);
      Object.assign(l.shadow.camera, { left: -5, right: 8, top: 5, bottom: -4, near: 0.5, far: 28 });
      l.shadow.bias = -0.0002; l.shadow.normalBias = 0.012;
    }
    scene.add(l);
    return l;
  };
  addLight(0xfff8ed, 1.85, [-4, 8, 6], true);
  addLight(0xc8ecff, 1.45, [6, 5, -4]);
  addLight(0xdddfff, 0.42, [3, -1, 5]);
  scene.add(new T.HemisphereLight(0xf9fdff, 0x6b7780, 0.42));

  // Load our verified 12-part Compound-Roller GLB!
  const gltf = await new GLTFLoader().parseAsync(rawBytes.buffer, '');
  const parts = {};
  gltf.scene.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true;
      o.receiveShadow = true;
      o.material.envMapIntensity = 1.0;
      parts[o.name] = o;
    }
  });

  // -------------------------------------------------------------------------
  // 1) Compliant Vertex-Flexing Controller for 04_MagCatch (Zero-graze non-rising hook!)
  // -------------------------------------------------------------------------
  const catchGeo = parts.Part_MagCatch.geometry;
  const catchPosAttr = catchGeo.getAttribute('position');
  const catchOrig = new Float32Array(catchPosAttr.array);
  let lastCatchAng = -999;
  function setMagCatchAngle(theta) {
    if (Math.abs(theta - lastCatchAng) < 1e-5) return;
    lastCatchAng = theta;
    const arr = catchPosAttr.array;
    const yRoot = 15.6 * SC;
    const yTop = 34.6 * SC;
    const xWallMin = -2.05 * SC;
    const xBtnMax = 3.70 * SC;
    for (let i = 0; i < arr.length; i += 3) {
      const ox = catchOrig[i], oy = catchOrig[i + 1], oz = catchOrig[i + 2];
      let nx, ny;
      if (oy < 0) {
        const tb = theta * 0.52;
        const c = Math.cos(tb), s = Math.sin(tb);
        nx = Math.min(xBtnMax, ox * c - oy * s);
        ny = ox * s + oy * c;
      } else if (oy <= yRoot) {
        const c = Math.cos(theta), s = Math.sin(theta);
        nx = Math.max(xWallMin, ox * c - oy * s);
        // Keep hook vertical height level while swinging out so upper hook corner NEVER grazes notch ceiling!
        ny = oy * c + Math.min(0, ox) * s;
      } else {
        const u = clamp((oy - yRoot) / (yTop - yRoot), 0, 1);
        const bt = theta * Math.pow(1 - u, 1.7);
        const c = Math.cos(bt), s = Math.sin(bt);
        nx = Math.max(xWallMin, ox * c - oy * s);
        ny = oy * c + Math.min(0, ox) * s;
      }
      arr[i] = nx;
      arr[i + 1] = ny;
      arr[i + 2] = oz;
    }
    catchPosAttr.needsUpdate = true;
    catchGeo.computeVertexNormals();
  }

  function computeMagCatchAngle(magDropMm, thumbPress = 0) {
    const MAX_ANG = 0.174;
    let cam = 0;
    if (magDropMm > -36.8 && magDropMm < -0.04) {
      if (magDropMm <= -31.0) cam = smooth(magDropMm, -36.8, -31.0);
      else if (magDropMm < -0.85) cam = 1.0;
      else cam = 1.0 - smooth(magDropMm, -0.85, -0.04);
    }
    return MAX_ANG * Math.max(clamp(thumbPress, 0, 1), cam);
  }

  // -------------------------------------------------------------------------
  // 2) Compliant Bow-Spring Controller for 09_FeedTrigger (BVH-verified 0 overlap!)
  // -------------------------------------------------------------------------
  const trigGeo = parts.Part_FeedTrigger.geometry;
  const trigPosAttr = trigGeo.getAttribute('position');
  const trigOrig = new Float32Array(trigPosAttr.array);
  let lastTrigPull = -999;
  function setFeedTriggerPull(uPull) {
    const u = clamp(uPull, 0, 1);
    if (Math.abs(u - lastTrigPull) < 1e-5) return;
    lastTrigPull = u;
    const arr = trigPosAttr.array;
    const dxRigid = -TRIG_STROKE_MM * u;
    const xRoot = 19.6, xTip = 12.5, xStop = 11.78;
    for (let i = 0; i < arr.length; i += 3) {
      const oxMm = trigOrig[i] / SC;
      const oyThree = trigOrig[i + 1];
      const yBlMm = -trigOrig[i + 2] / SC;
      const ayMm = Math.abs(yBlMm);
      let nxMm = oxMm + dxRigid;
      let nyBlMm = yBlMm;
      if (ayMm > 1.85 && oxMm >= 11.2 && oxMm <= 20.4) {
        const sArm = clamp((xRoot - oxMm) / (xRoot - xTip), 0, 1);
        const tipTarget = Math.max(xStop + 0.65, xTip + dxRigid);
        const rootNow = xRoot + dxRigid;
        let baseX = rootNow + (tipTarget - rootNow) * sArm + (oxMm - (xRoot + (xTip - xRoot) * sArm)) * 0.72;
        if (baseX < xStop) baseX = xStop;
        nxMm = baseX;
        const sgnY = yBlMm >= 0 ? 1 : -1;
        nyBlMm = yBlMm + sgnY * (0.32 * u * Math.sin(Math.PI * Math.min(1, sArm * 0.92)));
      }
      arr[i] = nxMm * SC;
      arr[i + 1] = oyThree;
      arr[i + 2] = -nyBlMm * SC;
    }
    trigPosAttr.needsUpdate = true;
    trigGeo.computeVertexNormals();
  }

  // -------------------------------------------------------------------------
  // 3) Compliant Top Feed-Lip Cam Controller for 05_MagBody (Seated=open, Ejected=closed!)
  // -------------------------------------------------------------------------
  function makeMagLipController(magMesh) {
    const geo = magMesh.geometry;
    const attr = geo.getAttribute('position');
    const orig = new Float32Array(attr.array);
    const nVerts = orig.length / 3;
    const minNbZ = new Float32Array(nVerts);
    for (let v = 0; v < nVerts; v++) minNbZ[v] = orig[v * 3 + 1] / SC;
    const idxArr = geo.index ? geo.index.array : null;
    const nTri = idxArr ? idxArr.length / 3 : nVerts / 3;
    for (let t = 0; t < nTri; t++) {
      const a = idxArr ? idxArr[t * 3] : t * 3;
      const b = idxArr ? idxArr[t * 3 + 1] : t * 3 + 1;
      const c = idxArr ? idxArr[t * 3 + 2] : t * 3 + 2;
      const zMin = Math.min(orig[a * 3 + 1], orig[b * 3 + 1], orig[c * 3 + 1]) / SC;
      if (zMin < minNbZ[a]) minNbZ[a] = zMin;
      if (zMin < minNbZ[b]) minNbZ[b] = zMin;
      if (zMin < minNbZ[c]) minNbZ[c] = zMin;
    }
    let lastOpen = -999;
    return function setLipOpen(openFrac) {
      const f = clamp(openFrac, 0, 1);
      if (Math.abs(f - lastOpen) < 1e-4) return;
      lastOpen = f;
      const relaxMm = (1 - f) * 0.98;
      const zRoot = 67.20, zSpan = 20.95;
      const arr = attr.array;
      for (let i = 0; i < arr.length; i += 3) {
        const vIdx = i / 3;
        const oxMm = orig[i] / SC;
        const ozMm = orig[i + 1] / SC;
        const oyMm = -orig[i + 2] / SC;
        let nxMm = oxMm;
        if (ozMm > zRoot && minNbZ[vIdx] >= 60.0 && Math.abs(oxMm) >= 3.40 && Math.abs(oxMm) <= 6.85 && Math.abs(oyMm) <= 4.45) {
          const sx = oxMm >= 0 ? 1 : -1;
          const ub = clamp((ozMm - zRoot) / zSpan, 0, 1);
          nxMm = oxMm - sx * relaxMm * Math.pow(ub, 1.55);
        }
        arr[i] = nxMm * SC;
        arr[i + 1] = orig[i + 1];
        arr[i + 2] = orig[i + 2];
      }
      attr.needsUpdate = true;
      geo.computeVertexNormals();
    };
  }
  const setMainMagLipOpen = makeMagLipController(parts.Part_MagBody);

  // -------------------------------------------------------------------------
  // 4) Compliant 3-Petal Elastic Controller for 08_FeedCollar (Opens cleanly as ball rises!)
  // -------------------------------------------------------------------------
  const collarGeo = parts.Part_FeedCollar.geometry;
  const collarAttr = collarGeo.getAttribute('position');
  const collarOrig = new Float32Array(collarAttr.array);
  let lastCollarFlex = -999;
  function setFeedCollarFlex(flexFrac) {
    const f = clamp(flexFrac, 0, 1);
    if (Math.abs(f - lastCollarFlex) < 1e-4) return;
    lastCollarFlex = f;
    const arr = collarAttr.array;
    for (let i = 0; i < arr.length; i += 3) {
      const oxMm = collarOrig[i] / SC;
      const ozMm = collarOrig[i + 1] / SC;
      const oyMm = -collarOrig[i + 2] / SC;
      const rMm = Math.hypot(oxMm, oyMm);
      let scaleR = 1.0;
      if (f > 0 && rMm > 1.0 && rMm < 5.10 && ozMm > 110.2) {
        const uz = clamp((ozMm - 110.2) / 3.6, 0, 1);
        const dr = 0.62 * f * uz; // expands inner R=3.675 -> 4.295 mm (> 3.98 mm ball!) inside R=5.85 slot!
        scaleR = (rMm + dr) / rMm;
      }
      arr[i] = collarOrig[i] * scaleR;
      arr[i + 1] = collarOrig[i + 1];
      arr[i + 2] = collarOrig[i + 2] * scaleR;
    }
    collarAttr.needsUpdate = true;
    collarGeo.computeVertexNormals();
  }
  function collarFlexForBallZ(zMm) {
    // 8mm ball (R=3.98) crosses Collar top throat Z=111.5..113.8 when ball center Z in [107.0, 118.2]
    if (zMm <= 106.5 || zMm >= 118.6) return 0;
    if (zMm < 110.2) return smooth(zMm, 106.5, 110.2);
    if (zMm <= 115.2) return 1.0;
    return 1.0 - smooth(zMm, 115.2, 118.6);
  }

  // Compliant C-Petal Jaw Flex on Top Pouch-Pad `Part_MagPouchClip` (pivot at Z=137.10mm; C-petal jaws below Z_loc=-6.5mm open ±0.55mm as ball snaps in from below!)
  const clipGeo = parts.Part_MagPouchClip.geometry;
  const clipAttr = clipGeo.getAttribute('position');
  const clipOrig = Float32Array.from(clipAttr.array);
  parts.Part_MagPouchClip.frustumCulled = false;
  let lastClipFlex = -1;
  function setClipPetalFlex(f) {
    if (Math.abs(f - lastClipFlex) < 1e-4) return;
    lastClipFlex = f;
    const arr = clipAttr.array;
    for (let i = 0; i < arr.length; i += 3) {
      const oyLocMm = clipOrig[i + 1] / SC; // Z_bl - 137.10 (ball center at -7.10, petal tips at -10.15..-7.0)
      const ozLocMm = clipOrig[i + 2] / SC; // -Y_bl
      let dzOut = 0;
      if (f > 0 && oyLocMm < -5.80 && Math.abs(ozLocMm) > 2.20) {
        const uf = clamp((-5.80 - oyLocMm) / 3.20, 0, 1);
        dzOut = Math.sign(ozLocMm) * 0.56 * f * uf * SC;
      }
      arr[i] = clipOrig[i];
      arr[i + 1] = clipOrig[i + 1];
      arr[i + 2] = clipOrig[i + 2] + dzOut;
    }
    clipAttr.needsUpdate = true;
    clipGeo.computeVertexNormals();
  }
  function clipFlexForBallZ(zMm) {
    // Bottom C-petal throat sits at Z = 128.30 mm below seated ball center Z = 130.00 mm:
    if (zMm > 122.4 && zMm < 129.96) {
      if (zMm < 124.2) return smooth(zMm, 122.4, 124.2);
      if (zMm <= 129.70) return 1.0;
      return 1.0 - smooth(zMm, 129.70, 129.96);
    }
    return 0;
  }

  // Polish Front Shell & Fork materials for clean X-Ray ghost toggle
  const frontMat = parts.Part_GripFront.material;
  frontMat.transparent = true;
  frontMat.opacity = 1.0;
  frontMat.depthWrite = true;
  const forkMat = parts.Part_Fork.material.clone();
  forkMat.transparent = true;
  forkMat.opacity = 1.0;
  forkMat.depthWrite = true;
  parts.Part_Fork.material = forkMat;

  const slingRoot = new T.Group();
  slingRoot.position.set(0, 1.30, 0);
  scene.add(slingRoot);

  const restPos = {};
  for (const [name, mesh] of Object.entries(parts)) {
    const wp = new T.Vector3();
    mesh.getWorldPosition(wp);
    slingRoot.add(mesh);
    mesh.position.copy(wp).sub(slingRoot.position);
    restPos[name] = mesh.position.clone();
  }

  // -------------------------------------------------------------------------
  // Procedural Hardware, Separate Ejecting Old Magazine, Clay Balls, Rollers & Bands
  // -------------------------------------------------------------------------
  const mSteel = new T.MeshStandardMaterial({ color: 0x5c6773, metalness: 0.92, roughness: 0.24 });
  const mBand = new T.MeshStandardMaterial({ color: 0x16d99a, metalness: 0.04, roughness: 0.34, side: T.DoubleSide });
  const mPouch = new T.MeshStandardMaterial({ color: 0x282d30, metalness: 0.06, roughness: 0.80, side: T.DoubleSide });
  const mClay = new T.MeshStandardMaterial({ color: 0x9b643e, metalness: 0.0, roughness: 0.65 });
  const mSplat = new T.MeshStandardMaterial({ color: 0x704124, metalness: 0.0, roughness: 0.85 });
  const mSocket = new T.MeshStandardMaterial({ color: 0x161a1f, metalness: 0.4, roughness: 0.7 });

  function makeBolt(rS, len, rH, hH, axis) {
    const g = new T.Group();
    const spin = new T.Group();
    const s = new T.Mesh(new T.CylinderGeometry(rS, rS, len, 14), mSteel);
    s.position.y = len * 0.5;
    const h = new T.Mesh(new T.CylinderGeometry(rH, rH, hH, 18), mSteel);
    h.position.y = -hH * 0.5;
    const sock = new T.Mesh(new T.CylinderGeometry(rH * 0.52, rH * 0.52, 0.004, 6), mSocket);
    sock.position.y = -hH - 0.001;
    spin.add(s, h, sock);
    g.add(spin);
    if (axis === 'z-') g.rotation.x = -Math.PI / 2;
    if (axis === 'z+') g.rotation.x = Math.PI / 2;
    if (axis === 'x+') g.rotation.z = -Math.PI / 2;
    if (axis === 'y-') g.rotation.x = Math.PI;
    slingRoot.add(g);
    return { o: g, spin };
  }
  function makeNut(af, thick, axis, rotY = 0) {
    const rOut = af / Math.sqrt(3);
    const m = new T.Mesh(new T.CylinderGeometry(rOut, rOut, thick, 6), mSteel);
    m.rotation.y = rotY;
    const g = new T.Group();
    g.add(m);
    if (axis === 'z') g.rotation.x = Math.PI / 2;
    if (axis === 'x') g.rotation.z = Math.PI / 2;
    slingRoot.add(g);
    return g;
  }

  const m3Bolts = GRIP_M3.map(([x, z]) => ({
    ...makeBolt(1.45 * SC, 19.6 * SC, 2.68 * SC, 2.85 * SC, 'z-'),
    rest: mm(x, z, -Y_HALF + 3.22).sub(slingRoot.position),
  }));
  const m3Nuts = GRIP_M3.map(([x, z]) => ({
    o: makeNut(5.40 * SC, 2.30 * SC, 'z'),
    rest: mm(x, z, Y_HALF - 1.90).sub(slingRoot.position),
  }));
  const m4JointBolts = [-1, 1].map((s) => ({
    ...makeBolt(1.92 * SC, 27.0 * SC, 3.45 * SC, 3.70 * SC, 'x+'),
    rest: mm(-X_FORK + 4.30, 107.8, s * 14).sub(slingRoot.position),
  }));
  const m4JointNuts = [-1, 1].map((s) => ({
    o: makeNut(6.90 * SC, 3.00 * SC, 'x'),
    rest: mm(X_FORK - 2.10, 107.8, s * 14).sub(slingRoot.position),
  }));
  // Upper M4x20 Flush Compound Cam Axles + Lower M4x20 Coplanar Power-Band Anchor Pins (Compact 91.98mm Fork |Y| = 26.0..45.99 mm)!
  const m4RollerBolts = [-1, 1].map((s) => ({
    ...makeBolt(1.92 * SC, 16.6 * SC, 3.45 * SC, 2.55 * SC, s < 0 ? 'z-' : 'z+'),
    s,
    rest: mm(ROLLER_X, ROLLER_Z, s * 43.30).sub(slingRoot.position),
  }));
  const m4RollerNuts = [-1, 1].map((s) => ({
    o: makeNut(6.85 * SC, 2.00 * SC, 'z', Math.PI / 6),
    s,
    rest: mm(ROLLER_X, ROLLER_Z, s * 27.15).sub(slingRoot.position),
  }));
  const m4AnchorBolts = [-1, 1].map((s) => ({
    ...makeBolt(1.92 * SC, 16.6 * SC, 3.45 * SC, 2.55 * SC, s < 0 ? 'z-' : 'z+'),
    s,
    rest: mm(ANCHOR_X, ANCHOR_Z, s * 43.30).sub(slingRoot.position),
  }));
  const m4AnchorNuts = [-1, 1].map((s) => ({
    o: makeNut(6.85 * SC, 2.00 * SC, 'z', Math.PI / 6),
    s,
    rest: mm(ANCHOR_X, ANCHOR_Z, s * 27.15).sub(slingRoot.position),
  }));

  // 304 Helical Steel Spring (unit height 1.0 along +Y)
  const springPts = [];
  for (let i = 0; i <= 140; i++) {
    const t = i / 140, a = t * 8.5 * Math.PI * 2;
    springPts.push(V(Math.cos(a) * 3.25 * SC, t * 1.0, Math.sin(a) * 3.25 * SC));
  }
  const springGeo = new T.TubeGeometry(new T.CatmullRomCurve3(springPts), 140, 0.22 * SC, 6, false);
  const springMesh = new T.Mesh(springGeo, mSteel);
  slingRoot.add(springMesh);

  // Separate Ejecting Old Magazine Assembly (so old mag leaves cleanly with its remaining ammo while fresh full mag enters!)
  const ejectGroup = new T.Group();
  ejectGroup.visible = false;
  slingRoot.add(ejectGroup);
  const ejectBody = new T.Mesh(parts.Part_MagBody.geometry.clone(), parts.Part_MagBody.material);
  const setEjectMagLipOpen = makeMagLipController(ejectBody);
  const ejectBase = new T.Mesh(parts.Part_MagBase.geometry, parts.Part_MagBase.material);
  const ejectPin = new T.Mesh(parts.Part_LockPin.geometry, parts.Part_LockPin.material);
  const ejectFol = new T.Mesh(parts.Part_Follower.geometry, parts.Part_Follower.material);
  const ejectSpring = new T.Mesh(springGeo, mSteel);
  ejectBody.position.copy(restPos.Part_MagBody);
  ejectBase.position.copy(restPos.Part_MagBase);
  ejectPin.position.copy(restPos.Part_LockPin);
  ejectFol.position.copy(restPos.Part_Follower);
  ejectGroup.add(ejectBody, ejectBase, ejectPin, ejectFol, ejectSpring);

  const ballGeo = new T.SphereGeometry(3.96 * SC, 20, 14);
  const balls = Array.from({ length: 8 }, () => {
    const m = new T.Mesh(ballGeo, mClay);
    m.castShadow = true;
    scene.add(m);
    return m;
  });
  const ejectBalls = Array.from({ length: 7 }, () => {
    const m = new T.Mesh(ballGeo, mClay);
    m.castShadow = true;
    m.visible = false;
    scene.add(m);
    return m;
  });

  // =========================================================================
  // Zero-Intersection Suede Pouch + Inverted-Y Pinched Pull-Tab ("人" 折环)
  // =========================================================================
  const pouchGroup = new T.Group();
  const mTie = new T.MeshStandardMaterial({ color: 0xdce4e6, metalness: 0.45, roughness: 0.42 });
  const mSeam = new T.MeshStandardMaterial({ color: 0xbac4c6, roughness: 0.75 });
  const mRivet = new T.MeshStandardMaterial({ color: 0xe3eaee, metalness: 0.96, roughness: 0.14 });

  const P_N = 32;
  const P_RING = [
    [-1, -0.5], [-0.85, -1], [0.85, -1], [1, -0.5],
    [1, 0.5], [0.85, 1], [-0.85, 1], [-1, 0.5],
  ];
  const P_K = P_RING.length;
  const strapGeo = new T.BufferGeometry();
  const strapPos = new Float32Array((P_N + 1) * P_K * 3);
  const strapIdx = [];
  for (let i = 0; i < P_N; i++) {
    for (let j = 0; j < P_K; j++) {
      const nj = (j + 1) % P_K;
      const a = i * P_K + j, b = i * P_K + nj;
      const c = (i + 1) * P_K + j, d = (i + 1) * P_K + nj;
      strapIdx.push(a, c, b, b, c, d);
    }
  }
  strapGeo.setAttribute('position', new T.BufferAttribute(strapPos, 3));
  strapGeo.setIndex(strapIdx);
  const strapMesh = new T.Mesh(strapGeo, mPouch);
  strapMesh.castShadow = true;
  strapMesh.frustumCulled = false;

  // 1:1 Original Video Direct Top Pouch-Pad Catch:
  // `Part_MagPouchClip` (0.55g skeletonized "人"-loop pad) + optional `Ø6x1.8` N52 micro-magnet ride DIRECTLY on `tabGroup`!
  // Popped ball snaps straight underneath (`Z = 130.00 mm`), and pinching the "人" tab folds & draws back in 1 step!
  const tabGroup = new T.Group();
  tabGroup.add(strapMesh);
  tabGroup.add(parts.Part_MagPouchClip);
  parts.Part_MagPouchClip.position.set(0, 0, 0);

  const magnetDisc = new T.Mesh(new T.CylinderGeometry(2.90 * SC, 2.90 * SC, 1.72 * SC, 24), mRivet);
  magnetDisc.position.set(0.70 * SC, -1.95 * SC, 0);
  magnetDisc.castShadow = true;
  tabGroup.add(magnetDisc);

  const tieL = new T.Mesh(new T.CylinderGeometry(1.45 * SC, 1.45 * SC, 2.2 * SC, 14), mTie);
  const tieR = new T.Mesh(new T.CylinderGeometry(1.45 * SC, 1.45 * SC, 2.2 * SC, 14), mTie);
  tieL.castShadow = tieR.castShadow = true;
  tabGroup.add(tieL, tieR);
  pouchGroup.add(tabGroup);
  slingRoot.add(pouchGroup);

  function updatePouchShape(pouchCenter, fold = 0, ballHug = 0) {
    const tabRotZ = fold * Math.PI * 0.5;
    pouchGroup.position.copy(pouchCenter);
    pouchGroup.rotation.set(0, 0, 0);
    tabGroup.position.set(0, 0, 0);
    tabGroup.rotation.set(0, 0, tabRotZ);

    const evalLocalCL = (f) => {
      const af = Math.abs(f);
      const wing = Math.max(0, (af - 0.36) / 0.64);
      const zMm = -f * 18.5 * (1 - 0.16 * fold * Math.pow(wing, 1.35));
      const yFlatMm = 0.6 * Math.pow(wing, 1.5);
      const yFoldMm = -4.8 * Math.pow(wing, 1.45);
      return V(0, lerp(yFlatMm, yFoldMm, fold) * SC, zMm * SC);
    };

    const cl = [];
    for (let i = 0; i <= P_N; i++) cl.push(evalLocalCL(-1 + (2 * i) / P_N));

    const attr = strapGeo.getAttribute('position');
    const wDir = V(1, 0, 0);
    for (let i = 0; i <= P_N; i++) {
      const f = -1 + (2 * i) / P_N;
      const af = Math.abs(f);
      const wing = Math.max(0, (af - 0.36) / 0.64);
      // Pinched 3.64mm waist inside |Y|<=6.1mm PouchStrapTunnel (4.30mm wide), flaring to 7.6mm outside!
      const waist = smooth(af, 0.35, 0.56);
      const halfW = lerp(1.82, 3.80, waist) * (1 - 0.32 * wing * wing) * SC;
      const halfT = 0.43 * SC;
      const tan = cl[Math.min(P_N, i + 1)].clone().sub(cl[Math.max(0, i - 1)]).normalize();
      const tDir = tan.clone().cross(wDir).normalize();
      for (let j = 0; j < P_K; j++) {
        const [rx, rt] = P_RING[j];
        const pt = cl[i].clone().addScaledVector(wDir, rx * halfW).addScaledVector(tDir, rt * halfT);
        const idx = (i * P_K + j) * 3;
        attr.array[idx] = pt.x;
        attr.array[idx + 1] = pt.y;
        attr.array[idx + 2] = pt.z;
      }
    }
    attr.needsUpdate = true;
    strapGeo.computeVertexNormals();

    const endFront = cl[0], endBack = cl[P_N];
    const dirFLoc = cl[0].clone().sub(cl[2]).normalize();
    const dirBLoc = cl[P_N].clone().sub(cl[P_N - 2]).normalize();
    tieL.position.copy(endFront);
    tieL.quaternion.setFromUnitVectors(V(0, 1, 0), dirFLoc);
    tieR.position.copy(endBack);
    tieR.quaternion.setFromUnitVectors(V(0, 1, 0), dirBLoc);

    const rotZVec = (v) => {
      const c = Math.cos(tabRotZ), sn = Math.sin(tabRotZ);
      return V(v.x * c - v.y * sn, v.x * sn + v.y * c, v.z);
    };
    const endLLoc = endFront.clone().addScaledVector(dirFLoc, 2.35 * SC);
    const endRLoc = endBack.clone().addScaledVector(dirBLoc, 2.35 * SC);
    // Exact seat inside 10_MagPouchClip's C-petal cradle (-7.10 mm = 130.00 - 137.10 -> 0.000mm jump from pop-up catch to draw!):
    const ballPosLocal = pouchCenter.clone().add(rotZVec(V(0, -7.10 * SC, 0)));

    return {
      endL: pouchCenter.clone().add(rotZVec(endLLoc)),
      endR: pouchCenter.clone().add(rotZVec(endRLoc)),
      dirL: rotZVec(dirFLoc),
      dirR: rotZVec(dirBLoc),
      ballPosLocal,
    };
  }

  // =========================================================================
  // Zero-Intersection Compound Cam-Roller Band Routing & Live Wheel Rotation!
  // Each strand wraps cleanly around Lower M4 Power-Anchor -> Front of Upper Compound Roller
  // -> Top/Rear Pulley Groove -> Exact Tangent Exit to Pouch Tie-Collar!
  // =========================================================================
  const B_SEGS = 48;
  const B_K = 8;
  const mDrawCord = new T.MeshStandardMaterial({ color: 0xd8e2ea, metalness: 0.25, roughness: 0.42, side: T.DoubleSide });
  function makeBandStrand(matUse = mBand) {
    const geo = new T.BufferGeometry();
    const pos = new Float32Array((B_SEGS + 1) * B_K * 3);
    const idx = [];
    for (let i = 0; i < B_SEGS; i++) {
      for (let j = 0; j < B_K; j++) {
        const nj = (j + 1) % B_K;
        const a = i * B_K + j, b = i * B_K + nj;
        const c = (i + 1) * B_K + j, d = (i + 1) * B_K + nj;
        idx.push(a, c, b, b, c, d);
      }
    }
    geo.setAttribute('position', new T.BufferAttribute(pos, 3));
    geo.setIndex(idx);
    const mesh = new T.Mesh(geo, matUse);
    mesh.castShadow = true;
    mesh.frustumCulled = false;
    slingRoot.add(mesh);
    return mesh;
  }

  // Scheme 2C Two-Track Authentic Rigging:
  //   k = -1 (Inner Track 1, |Y| = 44.95 mm): Braided Dyneema Main Draw Cord -> Ultralight 0.45g Pouch!
  //   k = +1 (Outer Track 2, |Y| = 48.85 mm): High-Energy Short Power Band -> Lower Z=84mm Coplanar Anchor!
  const bandStrands = [
    { mesh: makeBandStrand(mDrawCord), side: -1, k: -1 },
    { mesh: makeBandStrand(mBand),     side: -1, k: +1 },
    { mesh: makeBandStrand(mDrawCord), side: +1, k: -1 },
    { mesh: makeBandStrand(mBand),     side: +1, k: +1 },
  ];

  const dAxX = ROLLER_X - ANCHOR_X;
  const dAxZ = ROLLER_Z - ANCHOR_Z;
  const dAx = Math.hypot(dAxX, dAxZ); // 52.04 mm
  const baseAng = Math.atan2(dAxZ, dAxX);
  const alphaDiffPwr = Math.asin(clamp((POWER_R_WRAP - ANCHOR_R_WRAP) / dAx, -0.95, 0.95));
  const angFrontTan = baseAng - Math.PI * 0.5 - alphaDiffPwr;

  let camMode = 'compound';
  let currentRollerDeg = 0;
  let currentLetOffPct = 0;

  function updateRollersAndBands(endL, endR, fold = 0, sag = 0.015, whipX = 0, zLiftMm = 0) {
    const restExit = mm(ROLLER_X, ROLLER_Z + ROLLER_R_WRAP + zLiftMm, -32.75).sub(slingRoot.position);
    const curSpanMm = Math.max(12, endL.distanceTo(restExit) / SC);
    const payoutMm = Math.max(0, curSpanMm - 13.5);

    let rollerRad = 0;
    if (camMode === 'compound') {
      // Verified Compact Ø22.40mm Deep-Valley Cam Law (270.5 deg in 2:1 speed-block / 62.5% Let-Off Valley!):
      const uDraw = clamp(payoutMm / 108.0, 0, 1);
      rollerRad = uDraw * (270.5 * Math.PI / 180) + (whipX / SC) * 0.025;
      currentLetOffPct = Math.round(62 * Math.pow(smooth(uDraw, 0.34, 0.95), 1.12));
    } else {
      rollerRad = (payoutMm / 9.95) + (whipX / SC) * 0.04;
      currentLetOffPct = 0;
    }
    currentRollerDeg = Math.round((rollerRad * 180) / Math.PI);

    parts.Part_RollerL.rotation.z = rollerRad;
    parts.Part_RollerR.rotation.z = rollerRad;

    const minInnerCheekTopY = mm(0, 141.75 + zLiftMm, 0).sub(slingRoot.position).y;

    for (const st of bandStrands) {
      const { mesh, side, k } = st;
      const pts = [];
      let rTube = 0.42 * SC;

      if (k < 0) {
        // TRACK 1 (|Y| = 32.75 mm): Braided Dyneema Draw Cord wrapping Flush Ø17.6mm Cam Track 1 -> Top Pouch Pad!
        const yTrack1Mm = side * 32.75;
        const pouchTie = side === -1 ? endL : endR;
        const pEndMm = V(
          pouchTie.x / SC,
          (pouchTie.y + slingRoot.position.y) / SC,
          -pouchTie.z / SC,
        );
        const dxP = pEndMm.x - ROLLER_X;
        const dzP = pEndMm.y - (ROLLER_Z + zLiftMm);
        const distXZ = Math.max(ROLLER_R_WRAP + 0.5, Math.hypot(dxP, dzP));
        const angToPouch = Math.atan2(dzP, dxP);
        const phiTan = Math.acos(clamp(ROLLER_R_WRAP / distXZ, -0.99, 0.99));
        // Only lower tangent angle past 90° once pouch clears rear of Fork (X < -18 mm) so cord exits cleanly through open |Y|=32.75mm clevis slot!
        const drawBackFrac = smooth(-pEndMm.x, 18.0, 48.0);
        const thetaDraw = clamp(angToPouch - phiTan, 86 * Math.PI / 180, 174 * Math.PI / 180);
        const thetaExit = lerp(88 * Math.PI / 180, thetaDraw, drawBackFrac);

        const nRol = 28;
        const aStart = -35 * Math.PI / 180;
        for (let i = 0; i <= nRol; i++) {
          const a = lerp(aStart, thetaExit, i / nRol);
          pts.push(mm(
            ROLLER_X + ROLLER_R_WRAP * Math.cos(a),
            ROLLER_Z + zLiftMm + ROLLER_R_WRAP * Math.sin(a),
            yTrack1Mm,
          ).sub(slingRoot.position));
        }

        const pExit = pts[pts.length - 1];
        const pEnd = mm(pEndMm.x, pEndMm.y, pEndMm.z).sub(slingRoot.position);
        const tExit = V(-Math.sin(thetaExit), Math.cos(thetaExit), 0);
        const lead = lerp(5.0, 18.5, drawBackFrac) * SC;
        const c1 = pExit.clone().addScaledVector(tExit, lead);
        // Keep c1 inside the open |Y|=32.75mm clevis channel during draw so cord exits past X=-15.94mm before turning inward to pouch!
        c1.z = lerp(pExit.z, pEnd.z, lerp(0.30, 0.0, drawBackFrac));
        const c2 = c1.clone().lerp(pEnd, 0.56).add(V(whipX * 0.45, -sag * 0.3, 0));
        if (drawBackFrac > 0.35 && c2.x > -17.4 * SC) {
          c2.z = lerp(c2.z, pExit.z, drawBackFrac);
        }
        // Keep control points cleanly above Fork's Z=140.36mm inner cheek whenever crossing |Y|=26..30.1mm inside X > -17.0mm!
        for (const cp of [c1, c2]) {
          if (cp.x > -17.2 * SC && Math.abs(cp.z) < 31.3 * SC && Math.abs(cp.z) > 24.5 * SC && cp.y < minInnerCheekTopY) {
            cp.y = minInnerCheekTopY;
          }
        }
        const rCenter = mm(ROLLER_X, ROLLER_Z + zLiftMm, 0).sub(slingRoot.position);
        const minRad = (ROLLER_R_WRAP + 0.14) * SC;
        for (const cp of [c1, c2]) {
          const dxC = cp.x - rCenter.x, dyC = cp.y - rCenter.y;
          const dC = Math.hypot(dxC, dyC);
          if (dC < minRad && dC > 1e-6) {
            cp.x = rCenter.x + (dxC / dC) * minRad;
            cp.y = rCenter.y + (dyC / dC) * minRad;
          }
        }
        const nFree = B_SEGS - nRol;
        for (let i = 1; i <= nFree; i++) {
          const t = i / nFree, u = 1 - t;
          const pt = pExit.clone().multiplyScalar(u * u * u)
            .addScaledVector(c1, 3 * u * u * t)
            .addScaledVector(c2, 3 * u * t * t)
            .addScaledVector(pEnd, t * t * t);
          // Smooth cheek clearance guard: never dip below Z=141.75mm while inside Fork inner-cheek box (X > -17.0mm, |Y| in 25.0..31.2mm)
          if (pt.x > -17.0 * SC && Math.abs(pt.z) < 31.2 * SC && Math.abs(pt.z) > 25.0 * SC && pt.y < minInnerCheekTopY) {
            pt.y = minInnerCheekTopY;
          }
          pts.push(pt);
        }
        rTube = 0.42 * SC;
      } else {
        // TRACK 2 (|Y| = 36.85 mm): Coplanar High-Energy Power Band from Lower Z=115mm Anchor -> Compact Cam Track 2 Spool!
        const yTrack2Mm = side * 36.85;
        const nAnc = 10;
        const ancStart = -115 * Math.PI / 180;
        for (let i = 0; i <= nAnc; i++) {
          const a = lerp(ancStart, angFrontTan, i / nAnc);
          pts.push(mm(
            ANCHOR_X + ANCHOR_R_WRAP * Math.cos(a),
            ANCHOR_Z + zLiftMm + ANCHOR_R_WRAP * Math.sin(a),
            yTrack2Mm,
          ).sub(slingRoot.position));
        }
        const pAncExit = pts[pts.length - 1];
        const pRolEntry = mm(
          ROLLER_X + POWER_R_WRAP * Math.cos(angFrontTan),
          ROLLER_Z + zLiftMm + POWER_R_WRAP * Math.sin(angFrontTan),
          yTrack2Mm,
        ).sub(slingRoot.position);
        const nSpan = 14;
        for (let i = 1; i < nSpan; i++) {
          pts.push(pAncExit.clone().lerp(pRolEntry, i / nSpan));
        }
        const nWrap = B_SEGS - (pts.length - 1);
        const wrapEnd = angFrontTan + lerp(115, 235, clamp(rollerRad / 4.7, 0, 1)) * Math.PI / 180;
        for (let i = 0; i <= nWrap; i++) {
          const a = lerp(angFrontTan, wrapEnd, i / nWrap);
          pts.push(mm(
            ROLLER_X + POWER_R_WRAP * Math.cos(a),
            ROLLER_Z + zLiftMm + POWER_R_WRAP * Math.sin(a),
            yTrack2Mm,
          ).sub(slingRoot.position));
        }
        const stretch = 1.0 + 0.85 * clamp(rollerRad / 4.7, 0, 1);
        rTube = (0.50 * SC) / Math.pow(stretch, 0.24);
      }

      const attr = mesh.geometry.getAttribute('position');
      let prevN = V(0, 0, 1);
      for (let i = 0; i <= B_SEGS; i++) {
        const tan = pts[Math.min(B_SEGS, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize();
        const n1 = prevN.clone().addScaledVector(tan, -prevN.dot(tan));
        if (n1.lengthSq() < 1e-6) n1.set(0, 1, 0).addScaledVector(tan, -tan.y);
        n1.normalize();
        prevN = n1;
        const n2 = tan.clone().cross(n1).normalize();
        const tipTaper = (k < 0 && i >= B_SEGS - 2) ? lerp(1.0, 0.65, (i - (B_SEGS - 2)) / 2) : 1.0;
        const r = rTube * tipTaper;
        for (let j = 0; j < B_K; j++) {
          const a = (j / B_K) * Math.PI * 2;
          const pt = pts[i].clone()
            .addScaledVector(n1, Math.cos(a) * r)
            .addScaledVector(n2, Math.sin(a) * r);
          const idx = (i * B_K + j) * 3;
          attr.array[idx] = pt.x;
          attr.array[idx + 1] = pt.y;
          attr.array[idx + 2] = pt.z;
        }
      }
      attr.needsUpdate = true;
      mesh.geometry.computeVertexNormals();
    }
  }

  // Hinged Bullseye Shooting Target Stand
  const targetGroup = new T.Group();
  const mFrame = new T.MeshStandardMaterial({ color: 0x20272e, metalness: 0.55, roughness: 0.36 });
  const mWhite = new T.MeshStandardMaterial({ color: 0xeef2f5, roughness: 0.48 });
  const mRed = new T.MeshStandardMaterial({ color: 0xd92420, roughness: 0.38 });
  const floorY = -0.32;
  const baseMesh = new T.Mesh(new T.BoxGeometry(1.4, 0.16, 3.1), mFrame);
  baseMesh.position.set(TARGET_X, floorY + 0.08, 0); baseMesh.receiveShadow = true;
  targetGroup.add(baseMesh);
  const poleH = HINGE_Y - floorY;
  for (const sz of [-1.28, 1.28]) {
    const pole = new T.Mesh(new T.CylinderGeometry(0.08, 0.08, poleH, 14), mFrame);
    pole.position.set(TARGET_X, floorY + poleH * 0.5, sz); pole.castShadow = true;
    targetGroup.add(pole);
  }
  const bar = new T.Mesh(new T.CylinderGeometry(0.08, 0.08, 2.75, 14), mFrame);
  bar.rotation.x = Math.PI / 2; bar.position.set(TARGET_X, HINGE_Y, 0);
  targetGroup.add(bar);

  const targetHinge = new T.Group();
  targetHinge.position.set(TARGET_X, HINGE_Y, 0);
  targetGroup.add(targetHinge);
  const dyC = TARGET_Y - HINGE_Y;
  const backDisc = new T.Mesh(new T.CylinderGeometry(1.06, 1.06, 0.09, 40), mFrame);
  backDisc.rotation.z = Math.PI / 2; backDisc.position.set(0, dyC, 0); backDisc.castShadow = true;
  targetHinge.add(backDisc);
  for (const sz of [-0.46, 0.46]) {
    const strap = new T.Mesh(new T.BoxGeometry(0.08, Math.abs(dyC), 0.16), mFrame);
    strap.position.set(0, dyC * 0.5, sz); targetHinge.add(strap);
  }
  for (const [r, xOff, mat] of [[0.98, -0.052, mWhite], [0.74, -0.06, mRed], [0.50, -0.068, mWhite], [0.25, -0.076, mRed]]) {
    const ring = new T.Mesh(new T.CylinderGeometry(r, r, 0.012, 40), mat);
    ring.rotation.z = Math.PI / 2; ring.position.set(xOff, dyC, 0);
    targetHinge.add(ring);
  }
  const splats = [[0.03, 0.02], [-0.08, -0.05], [0.09, -0.06], [-0.05, 0.08], [0.01, -0.01]].map(([dz, dy]) => {
    const sp = new T.Mesh(new T.CylinderGeometry(0.10, 0.07, 0.02, 14), mSplat);
    sp.rotation.z = Math.PI / 2; sp.position.set(-0.09, dyC + dy, dz); sp.visible = false;
    targetHinge.add(sp);
    return sp;
  });
  scene.add(targetGroup);

  const dustGeo = new T.DodecahedronGeometry(0.036, 0);
  const dustDirs = [
    V(-1.6, 1.4, 1.8), V(-1.4, 1.2, -1.9), V(-1.9, 2.2, 0.6), V(-1.2, 2.0, -1.0),
    V(-1.5, -0.4, 2.2), V(-1.3, -0.6, -2.1), V(-2.0, 0.4, -0.9), V(-1.7, 1.5, -0.5),
  ];
  const dust = dustDirs.map(() => {
    const m = new T.Mesh(dustGeo, mSplat); m.visible = false; scene.add(m); return m;
  });

  function makeContactShadow(w, d) {
    const c = document.createElement('canvas'); c.width = c.height = 128;
    const ctx = c.getContext('2d'), g = ctx.createRadialGradient(64, 64, 2, 64, 64, 64);
    g.addColorStop(0, '#010405ee'); g.addColorStop(0.4, '#02040478'); g.addColorStop(1, '#00000000');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    const m = new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false, toneMapped: false });
    const mesh = new T.Mesh(new T.PlaneGeometry(w, d), m);
    mesh.rotation.x = -Math.PI / 2; mesh.position.set(0.2, -0.22, 0); scene.add(mesh);
    return mesh;
  }
  const contactShadow = makeContactShadow(3.0, 2.2);

  // -------------------------------------------------------------------------
  // Interactive State Machine
  // -------------------------------------------------------------------------
  let currentView = 0;
  let mode = 'live';
  let progress = 0.56;
  let playing = false;
  let spin = false;
  let userXray = false;

  let liveAmmoInMag = 7;
  let reloadOldAmmo = 7;
  let liveChambered = false;
  let liveMagInserted = true;
  let liveMagDropMm = 0;
  let animTrigT = -1;
  let animFireT = -1;
  let animReloadT = -1;
  let targetSwingVel = 0, targetSwingAng = 0;
  let dustTimer = -1;
  let splatCount = 0;

  let az = views[0][4], el = views[0][5], zoom = 1;
  let goalAz = az, goalEl = el, goalZoom = 1, aspect = 1;
  const panOffset = V(), pivot = V(0.3, 1.45, 0), center = V();

  function updateAmmoUI() {
    const pill = $('#ammoPill');
    const txt = $('#ammoText');
    const isEn = lang === 'en';
    if (mode === 'timeline') {
      pill.classList.toggle('ready', progress >= 0.65);
      const pct = Math.round(progress * 100);
      txt.innerHTML = isEn ? `Full Timeline <b>${pct}%</b>` : `全流程演示 <b>${pct}%</b>`;
      $('#btnTrigger').disabled = (!liveMagInserted || liveChambered || liveAmmoInMag <= 0);
      $('#btnFire').disabled = (!liveChambered);
      return;
    }
    pill.classList.toggle('ready', liveChambered);
    if (!liveMagInserted) {
      txt.innerHTML = isEn
        ? (liveChambered ? '<b>1 Chambered Under Pad</b> · Reloading' : 'Mag Ejected · Inserting Full Mag')
        : (liveChambered ? '<b>兜下已上膛 1 发</b> · 正在换夹' : '弹夹已退出 · 正在换入满夹');
    } else if (liveChambered) {
      txt.innerHTML = isEn
        ? `<b>1 Chambered Under Pad</b> · Mag <b>${liveAmmoInMag}</b> left`
        : `<b>兜下已上膛 1 发</b> · 弹夹余 <b>${liveAmmoInMag}</b> 发`;
    } else if (liveAmmoInMag > 0) {
      txt.innerHTML = isEn
        ? `Mag <b>${liveAmmoInMag}</b> rds · Pull Trigger`
        : `弹仓 <b>${liveAmmoInMag}</b> 发 · 勾扳机上弹`;
    } else {
      txt.innerHTML = isEn ? 'Mag Empty · Click Reload' : '弹仓已空 · 请点击换夹重装';
    }
    $('#btnTrigger').disabled = (animTrigT >= 0 || animFireT >= 0 || animReloadT >= 0 || !liveMagInserted || liveChambered || liveAmmoInMag <= 0);
    $('#btnFire').disabled = (animFireT >= 0 || animReloadT >= 0 || !liveChambered);
    $('#btnReload').disabled = (animReloadT >= 0);
  }

  function setSliderVisual(p) {
    progress = clamp(p, 0, 1);
    slider.value = Math.round(progress * 1000);
    slider.style.setProperty('--val', `${progress * 100}%`);
    $('#lblExplode').classList.toggle('on', progress < 0.08);
    $('#lblShoot').classList.toggle('on', progress > 0.78);
  }

  function setFrontAlpha(a) {
    frontMat.opacity = a;
    frontMat.depthWrite = a > 0.92;
    const fa = a < 0.92 ? lerp(0.28, 1.0, (a - 0.18) / 0.82) : 1.0;
    forkMat.opacity = clamp(fa, 0.28, 1.0);
    forkMat.depthWrite = fa > 0.92;
  }

  function lipOpenForDrop(dropMm) {
    if (dropMm <= -4.5) return 0;
    if (dropMm >= -0.2) return 1;
    return smooth(dropMm, -4.5, -0.2);
  }

  // =========================================================================
  // Evaluate Full 0..1 Timeline Pose (0 Ball Overlaps, 0 Mesh Intersections!)
  // =========================================================================
  function applyTimeline(p) {
    ejectGroup.visible = false;
    ejectBalls.forEach((eb) => { eb.visible = false; });

    const s = (a, b) => smooth(p, a, b);
    const tCatch = s(0.03, 0.11);
    const tTrigIn = s(0.06, 0.14);
    const tFront = s(0.13, 0.21);
    const tFork = s(0.24, 0.31);
    const tM4J = s(0.29, 0.34);
    const tCollar = s(0.32, 0.36);
    const tRollers = s(0.34, 0.40);
    const tBands = s(0.39, 0.43);

    parts.Part_GripBack.position.copy(restPos.Part_GripBack);
    parts.Part_MagCatch.position.copy(restPos.Part_MagCatch).add(V(0, 0, (1 - tCatch) * 0.78));
    parts.Part_GripFront.position.copy(restPos.Part_GripFront).add(V(0, 0, (1 - tFront) * 1.25));
    parts.Part_Fork.position.copy(restPos.Part_Fork).add(V(0, (1 - tFork) * 1.05, 0));
    parts.Part_FeedCollar.position.copy(restPos.Part_FeedCollar).add(V(0, (1 - tCollar) * 0.76, 0));
    parts.Part_RollerL.position.copy(restPos.Part_RollerL).add(V(-(1 - tRollers) * 0.45, (1 - tRollers) * 0.45, 0));
    parts.Part_RollerR.position.copy(restPos.Part_RollerR).add(V(-(1 - tRollers) * 0.45, (1 - tRollers) * 0.45, 0));

    m3Nuts.forEach((n, i) => { const t = s(0.01 + i * 0.008, 0.06 + i * 0.008); n.o.position.copy(n.rest).add(V(0, 0, -(1 - t) * 0.52)); });
    m3Bolts.forEach((b, i) => { const t = s(0.17 + i * 0.01, 0.24 + i * 0.01); b.o.position.copy(b.rest).add(V(0, 0, (1 - t) * 0.65)); b.spin.rotation.y = t * Math.PI * 6; });
    m4JointBolts.forEach((b) => { b.o.position.copy(b.rest).add(V(-(1 - tM4J) * 0.68, 0, 0)); b.spin.rotation.y = tM4J * Math.PI * 6; });
    m4JointNuts.forEach((n) => { n.o.position.copy(n.rest).add(V((1 - tM4J) * 0.58, 0, 0)); });
    m4RollerBolts.forEach((b) => { b.o.position.copy(b.rest).add(V(0, 0, -b.s * (1 - tRollers) * 0.55)); b.spin.rotation.y = tRollers * Math.PI * 6; });
    m4RollerNuts.forEach((n) => { n.o.position.copy(n.rest).add(V(0, (1 - tFork) * 1.05, 0)); });
    m4AnchorBolts.forEach((b) => { b.o.position.copy(b.rest).add(V(0, 0, -b.s * (1 - tRollers) * 0.48)); b.spin.rotation.y = tRollers * Math.PI * 5; });
    m4AnchorNuts.forEach((n) => { n.o.position.copy(n.rest).add(V(0, (1 - tFork) * 1.05, 0)); });

    // 2) Magazine assembly & Insertion (0.43 -> 0.62)
    const tMagIns = s(0.54, 0.62);
    const magDropMm = -(1 - tMagIns) * 98.0;
    const magDropY = magDropMm * SC;
    liveMagDropMm = magDropMm;
    const tBase = s(0.44, 0.50);
    const tPin = s(0.49, 0.53);
    parts.Part_MagBody.position.copy(restPos.Part_MagBody).add(V(0, magDropY, 0));
    parts.Part_MagBase.position.copy(restPos.Part_MagBase).add(V(0, magDropY, (1 - tBase) * 0.55));
    parts.Part_LockPin.position.copy(restPos.Part_LockPin).add(V(0, magDropY - (1 - tPin) * 0.32, 0));
    setMainMagLipOpen(lipOpenForDrop(magDropMm));

    parts.Part_MagCatch.rotation.z = 0;
    setMagCatchAngle(computeMagCatchAngle(magDropMm, 0));

    // 3) Compliant Feed Trigger Actuation #1 (0.65 -> 0.73) & #2 (0.86 -> 0.91)
    let trigPull = 0;
    if (p > 0.65 && p < 0.73) trigPull = Math.sin(Math.PI * clamp((p - 0.65) / 0.08, 0, 1));
    if (p > 0.86 && p < 0.91) trigPull = Math.sin(Math.PI * clamp((p - 0.86) / 0.05, 0, 1));
    parts.Part_FeedTrigger.position.copy(restPos.Part_FeedTrigger).add(V(0, 0, (1 - tTrigIn) * 0.9));
    setFeedTriggerPull(trigPull);

    let alpha = userXray ? 0.20 : 1.0;
    if (!userXray && p > 0.59 && p < 0.75) {
      const xr = Math.min(s(0.59, 0.62), 1 - s(0.72, 0.75));
      alpha = lerp(1.0, 0.20, xr);
    }
    setFrontAlpha(alpha);

    // 4) Non-Overlapping Sequential Ball Loading & Stack Advance!
    // Each ball has diameter 7.92 mm; pitch = 8.15 mm (> 7.92 mm -> minimum 0.23 mm gap at EVERY progress p!)
    const PITCH = 8.15;
    const TOP_REST_Z = 84.4;
    const pop1Lift = s(0.67, 0.715);
    const pop2Lift = s(0.87, 0.902);
    const colAdvance = pop1Lift + pop2Lift; // smoothly shifts remaining mag column up by 1 pitch per popped ball!

    // During sequential load (0.43 -> 0.53), follower steps down strictly ahead of each entering ball!
    let effCount = 7.0;
    if (p < 0.43) effCount = 0;
    else if (p < 0.53) effCount = clamp((p - 0.43) / 0.092, 0, 1) * 7.0;
    else effCount = 7.0 - colAdvance;

    const folTopZ = effCount > 0.01 ? (TOP_REST_Z - (effCount - 1) * PITCH - 4.30) : 84.5;
    const folDeltaMm = folTopZ - 25.50;
    parts.Part_Follower.position.copy(restPos.Part_Follower).add(V(0, folDeltaMm * SC + magDropY, 0));
    springMesh.position.copy(mm(0, -0.85).sub(slingRoot.position)).add(V(0, magDropY, 0));
    springMesh.scale.set(1, Math.max(0.10, (11.4 + folDeltaMm) * SC), 1);

    // 5) 1:1 Original Video 1-Step Direct Top Pouch-Pad Catch (POUCH_Z = 137.10 mm, ADSORBED_BALL_Z = 130.00 mm)!
    const showTarget = (currentView === 4 || p >= 0.73);
    targetGroup.visible = showTarget;

    const pouchRest  = mm(0.0, POUCH_Z).sub(slingRoot.position);
    const pouchPinch = mm(-8.0, POUCH_Z).sub(slingRoot.position);
    const pouchDraw  = mm(-123.0, POUCH_Z).sub(slingRoot.position);
    let pouchLocal = pouchRest.clone();
    let pouchFold = 0, ballHug = 0;
    let bandSag = 0.012, whipX = 0, recoil = 0;

    const evalShot = (p0, p1) => {
      if (p <= p0 || p >= p1) return null;
      const u = clamp((p - p0) / (p1 - p0), 0, 1);
      if (u < 0.16) {
        const k = smooth(u, 0, 0.16);
        pouchLocal.lerpVectors(pouchRest, pouchPinch, k);
        pouchFold = k; ballHug = 1 - k; bandSag = 0.012;
      } else if (u < 0.62) {
        const d = smooth(u, 0.16, 0.62);
        pouchLocal.lerpVectors(pouchPinch, pouchDraw, d);
        pouchFold = 1; ballHug = 0; bandSag = 0; recoil = 0.032 * d;
      } else if (u < 0.72) {
        const d = (u - 0.62) / 0.10;
        pouchLocal.lerpVectors(pouchDraw, pouchRest, d * d);
        pouchFold = 1; ballHug = 0; bandSag = 0; whipX = 0.14 * d * (1 - d); recoil = -0.045 * d;
      } else {
        const d = (u - 0.72) / 0.28;
        pouchLocal.copy(pouchRest).add(V(0.14 * Math.exp(-5 * d) * Math.cos(16 * d), 0.09 * Math.exp(-4 * d) * Math.sin(16 * d), 0));
        pouchFold = 1 - smooth(d, 0.0, 0.45); ballHug = 0;
        bandSag = 0.012; whipX = 0.18 * Math.exp(-6 * d) * Math.sin(20 * d);
        recoil = -0.04 * Math.exp(-6 * d) * Math.cos(16 * d);
      }
      return u;
    };
    const u1 = evalShot(0.745, 0.855);
    const u2 = evalShot(0.910, 0.995);

    slingRoot.rotation.z = recoil;
    const showBands = (p >= 0.39);
    if (parts.Part_MagPouchClip) {
      parts.Part_MagPouchClip.visible = showBands;
      parts.Part_MagPouchClip.position.set(0, 0, 0);
      parts.Part_MagPouchClip.rotation.set(0, 0, 0);
      magnetDisc.visible = showBands;
    }
    pouchGroup.visible = showBands;
    bandStrands.forEach((st) => { st.mesh.visible = showBands; });
    let pouchBallLocal = mm(0, CATCH_BALL_Z).sub(slingRoot.position);
    if (showBands) {
      const pPos = pouchLocal.clone().add(V(0, (1 - tBands) * 0.65, 0));
      const res = updatePouchShape(pPos, pouchFold, ballHug);
      pouchBallLocal = res.ballPosLocal;
      updateRollersAndBands(res.endL, res.endR, pouchFold, bandSag, whipX, (1 - tBands) * 32.5);
    } else {
      parts.Part_RollerL.rotation.z = 0;
      parts.Part_RollerR.rotation.z = 0;
    }

    slingRoot.updateMatrixWorld(true);
    let maxCollarFlex = 0;
    let maxClipFlex = 0;

    balls.forEach((b, k) => {
      if (k >= 7 || p < 0.43) { b.visible = false; return; }
      if (p < 0.53) {
        const order = 6 - k;
        const slotW = 0.092 / 7;
        const bStart = 0.43 + order * slotW;
        if (p <= bStart) { b.visible = false; return; }
        b.visible = true;
        const localDrop = smooth(p, bStart, bStart + slotW);
        const zColumn = TOP_REST_Z - (effCount - 1 - order) * PITCH;
        const zCur = zColumn + (1 - localDrop) * 12.0;
        b.position.copy(mm(0, zCur).add(V(0, magDropY, 0)).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
        return;
      }

      b.visible = true;
      if (k === 0 && p >= 0.67) {
        if (p <= 0.745) {
          const zPop = lerp(TOP_REST_Z, CATCH_BALL_Z, pop1Lift);
          maxCollarFlex = Math.max(maxCollarFlex, collarFlexForBallZ(zPop));
          maxClipFlex = Math.max(maxClipFlex, clipFlexForBallZ(zPop));
          b.position.copy(mm(0, zPop).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
        } else if (u1 !== null && u1 < 0.70) {
          b.position.copy(pouchBallLocal).applyMatrix4(slingRoot.matrixWorld);
        } else if (u1 !== null && u1 < 0.82) {
          const ft = (u1 - 0.70) / 0.12;
          b.position.set(lerp(7.1 * SC, TARGET_X - 0.08, ft), lerp(FIRE_LINE_Z * SC, TARGET_Y, ft) + 0.05 * Math.sin(Math.PI * ft), 0.03 * ft);
        } else {
          b.visible = false;
        }
      } else if (k === 1 && p >= 0.87) {
        if (p <= 0.910) {
          const zPop = lerp(TOP_REST_Z, CATCH_BALL_Z, pop2Lift);
          maxCollarFlex = Math.max(maxCollarFlex, collarFlexForBallZ(zPop));
          maxClipFlex = Math.max(maxClipFlex, clipFlexForBallZ(zPop));
          b.position.copy(mm(0, zPop).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
        } else if (u2 !== null && u2 < 0.70) {
          b.position.copy(pouchBallLocal).applyMatrix4(slingRoot.matrixWorld);
        } else if (u2 !== null && u2 < 0.82) {
          const ft = (u2 - 0.70) / 0.12;
          b.position.set(lerp(7.1 * SC, TARGET_X - 0.08, ft), lerp(FIRE_LINE_Z * SC, TARGET_Y, ft) + 0.04 * Math.sin(Math.PI * ft), -0.05 * ft);
        } else {
          b.visible = false;
        }
      } else {
        const yMm = TOP_REST_Z - (k - colAdvance) * PITCH;
        b.position.copy(mm(0, yMm).add(V(0, magDropY, 0)).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
      }
    });
    balls[7].visible = false;
    setFeedCollarFlex(maxCollarFlex);
    setClipPetalFlex(maxClipFlex);

    let sw = 0;
    if (p > 0.834) { const dt = (p - 0.834) * 14; sw += 0.55 * Math.exp(-2.4 * dt) * Math.sin(8.5 * dt); }
    if (p > 0.978) { const dt = (p - 0.978) * 14; sw += 0.58 * Math.exp(-2.4 * dt) * Math.sin(8.5 * dt); }
    targetHinge.rotation.z = sw;
    splats.forEach((sp, i) => { sp.visible = (i === 0 && p >= 0.834) || (i === 1 && p >= 0.978); });
    dust.forEach((d) => { d.visible = false; });

    const badge = $('#stageBadge');
    const isEn = lang === 'en';
    if (p < 0.25) badge.innerHTML = isEn ? '<b>STEP 01</b>Clamp grip shells · insert 04 mag catch, 09 bow-spring trigger & 6×M3 bolts' : '<b>STEP 01</b>握把对扣 · 放入 04 卡扣与 09 双弓簧供弹扳机 + 6×M3 螺丝';
    else if (p < 0.43) badge.innerHTML = isEn ? '<b>STEP 02</b>Lock compact fork with 2×M4 bolts · install Ø17.6mm flush rollers & anchor pins' : '<b>STEP 02</b>双 M4×28 锁紧紧凑弓头 · 装入 Ø17.6mm 齐平双槽小轮与下部蓄能锚销';
    else if (p < 0.62) badge.innerHTML = isEn ? '<b>STEP 03</b>Load 7×8mm balls into hollow mag & lock in grip (05 lips auto-open inside)' : '<b>STEP 03</b>空心弹夹装填 7 发 8mm 练习丸推入锁死（04 卡扣让位 + 05 顶唇自动撑开）';
    else if (p < 0.745) badge.innerHTML = isEn ? '<b>STEP 04</b>Pull 09 index trigger → 8mm ball pops straight through 08 nozzle beneath top pad' : '<b>STEP 04</b>勾动 09 食指扳机 → 8mm 弹丸经 08 导弹口垂直弹出 → 一步直达顶部垫片正下方';
    else badge.innerHTML = isEn ? `<b>STEP 05</b>Flush Ø17.6mm rollers spin ${currentRollerDeg}° → pouch folds 90° & launches (3D demo)` : `<b>STEP 05</b>Ø17.6mm 齐平小轮同步旋转 ${currentRollerDeg}° → 顶兜翻折 90° 发射（3D 动作演示）`;
  }

  // =========================================================================
  // Evaluate Live Interactive State (Zero-Clipping Trigger / Fire / Dual-Mag Reload!)
  // =========================================================================
  function stepLive(dt) {
    const PITCH = 8.15;
    const TOP_REST_Z = 84.4;

    for (const [n, m] of Object.entries(parts)) {
      if (n !== 'Part_MagPouchClip') m.position.copy(restPos[n]);
    }
    m3Nuts.forEach((n) => n.o.position.copy(n.rest));
    m3Bolts.forEach((b) => { b.o.position.copy(b.rest); b.spin.rotation.y = 0; });
    m4JointBolts.forEach((b) => { b.o.position.copy(b.rest); b.spin.rotation.y = 0; });
    m4JointNuts.forEach((n) => n.o.position.copy(n.rest));
    m4RollerBolts.forEach((b) => { b.o.position.copy(b.rest); b.spin.rotation.y = 0; });
    m4RollerNuts.forEach((n) => n.o.position.copy(n.rest));
    m4AnchorBolts.forEach((b) => { b.o.position.copy(b.rest); b.spin.rotation.y = 0; });
    m4AnchorNuts.forEach((n) => n.o.position.copy(n.rest));

    // 1) Dual-Magazine Zero-Clipping Reload (Old mag exits downward/forward with remaining balls; fresh 7-rd mag enters!)
    let mainMagDropMm = liveMagInserted ? 0 : -112.0;
    let mainMagShiftXMm = 0;
    let showMainMag = true;
    let showEjectMag = false;
    let ejectDropMm = 0;
    let ejectShiftXMm = 0;
    let thumbPress = 0;
    let displayAmmo = liveAmmoInMag;

    if (animReloadT >= 0) {
      const prevT = animReloadT;
      animReloadT += dt;
      if (animReloadT < 0.15) {
        // Press 04 catch fully open BEFORE old mag begins sliding!
        thumbPress = smooth(animReloadT, 0, 0.12);
        showMainMag = false;
        showEjectMag = true;
        ejectDropMm = 0;
        ejectShiftXMm = 0;
      } else if (animReloadT < 0.78) {
        // Old mag slides straight down out of Grip well (0..-96mm), then glides forward (+X) as fresh full mag approaches from behind!
        thumbPress = 1 - smooth(animReloadT, 0.16, 0.34);
        showEjectMag = true;
        const uOut = smooth(animReloadT, 0.15, 0.74);
        ejectDropMm = lerp(0, -118.0, uOut);
        ejectShiftXMm = smooth(animReloadT, 0.56, 0.78) * 32.0; // only shifts +X AFTER completely clearing Grip bottom (-96mm)!

        // Fresh 7-round mag appears from (-26mm X, -116mm Z) starting at 0.56s and centers under Grip well at -98mm!
        if (animReloadT >= 0.56) {
          showMainMag = true;
          liveAmmoInMag = 7;
          displayAmmo = 7;
          const uStage = smooth(animReloadT, 0.56, 0.78);
          mainMagDropMm = lerp(-118.0, -98.0, uStage);
          mainMagShiftXMm = lerp(-28.0, 0.0, uStage);
        } else {
          showMainMag = false;
        }
      } else if (animReloadT < 1.36) {
        // Old mag continues exiting softly while fresh 7-round mag slides straight UP (-98..0mm) into Grip & click-locks!
        if (animReloadT < 0.96) {
          showEjectMag = true;
          ejectDropMm = lerp(-118.0, -142.0, smooth(animReloadT, 0.78, 0.96));
          ejectShiftXMm = lerp(32.0, 56.0, smooth(animReloadT, 0.78, 0.96));
        } else {
          showEjectMag = false;
        }
        showMainMag = true;
        liveAmmoInMag = 7;
        displayAmmo = 7;
        mainMagDropMm = lerp(-98.0, 0, smooth(animReloadT, 0.78, 1.28));
        mainMagShiftXMm = 0;
        if (prevT < 1.26 && animReloadT >= 1.26) {
          liveMagInserted = true;
          playClick(3100, 620, 0.28);
        }
      } else {
        animReloadT = -1;
        liveMagInserted = true;
        liveAmmoInMag = 7;
        displayAmmo = 7;
        mainMagDropMm = 0;
        mainMagShiftXMm = 0;
        showEjectMag = false;
        showMainMag = true;
        updateAmmoUI();
      }
    }

    liveMagDropMm = showEjectMag && !showMainMag ? ejectDropMm : mainMagDropMm;
    const catchDriveDrop = (showEjectMag && ejectDropMm > -40) ? ejectDropMm : mainMagDropMm;
    parts.Part_MagCatch.rotation.z = 0;
    setMagCatchAngle(computeMagCatchAngle(catchDriveDrop, thumbPress));

    // Position Main Magazine
    const mainDropY = mainMagDropMm * SC;
    const mainShiftX = mainMagShiftXMm * SC;
    for (const k of ['Part_MagBody', 'Part_MagBase', 'Part_LockPin']) {
      parts[k].visible = showMainMag;
      parts[k].position.x += mainShiftX;
      parts[k].position.y += mainDropY;
    }
    parts.Part_Follower.visible = showMainMag;
    springMesh.visible = showMainMag;
    setMainMagLipOpen(lipOpenForDrop(mainMagDropMm));

    // Position Ejecting Old Magazine (carrying reloadOldAmmo balls!)
    ejectGroup.visible = showEjectMag;
    if (showEjectMag) {
      ejectGroup.position.set(ejectShiftXMm * SC, ejectDropMm * SC, 0);
      setEjectMagLipOpen(lipOpenForDrop(ejectDropMm));
      const oldFolTopZ = reloadOldAmmo > 0.01 ? (TOP_REST_Z - (reloadOldAmmo - 1) * PITCH - 4.30) : 84.5;
      const oldFolDelta = oldFolTopZ - 25.50;
      ejectFol.position.copy(restPos.Part_Follower).add(V(0, oldFolDelta * SC, 0));
      ejectSpring.position.copy(mm(0, -0.85).sub(slingRoot.position));
      ejectSpring.scale.set(1, Math.max(0.10, (11.4 + oldFolDelta) * SC), 1);
    }

    // 2) Compliant 09 FeedTrigger Pull & Ball Pop-Up
    let trigPull = 0;
    let feedRise = 0;
    let colStepFrac = 0;
    let pouchCoverFrac = liveChambered ? 1 : 0;
    let trigBallActive = false;

    if (animTrigT >= 0) {
      const prevT = animTrigT;
      animTrigT += dt;
      if (animTrigT < 0.25) {
        trigPull = smooth(animTrigT, 0, 0.22);
        pouchCoverFrac = 0;
      } else if (animTrigT < 0.78) {
        trigPull = 1.0;
        trigBallActive = true;
        feedRise = smooth(animTrigT, 0.25, 0.74);
        colStepFrac = smooth(animTrigT, 0.25, 0.62);
        pouchCoverFrac = smooth(animTrigT, 0.64, 0.78) * 0.25;
        if (prevT < 0.30 && animTrigT >= 0.30) playPop();
      } else if (animTrigT < 1.22) {
        trigPull = 1 - smooth(animTrigT, 0.78, 1.04);
        trigBallActive = true;
        feedRise = 1.0;
        colStepFrac = 1.0;
        pouchCoverFrac = lerp(0.25, 1.0, smooth(animTrigT, 0.78, 1.14));
        if (prevT < 1.04 && animTrigT >= 1.04) playClick(1500, 420, 0.14);
      } else {
        animTrigT = -1;
        trigPull = 0;
        liveChambered = true;
        liveAmmoInMag = Math.max(0, liveAmmoInMag - 1);
        displayAmmo = liveAmmoInMag;
        pouchCoverFrac = 1.0;
        updateAmmoUI();
      }
    }
    setFeedTriggerPull(trigPull);

    const effAmmo = trigBallActive ? Math.max(0, displayAmmo - colStepFrac) : displayAmmo;
    const folTopZ = effAmmo > 0.01 ? (TOP_REST_Z - (effAmmo - 1) * PITCH - 4.30) : 84.5;
    const folDeltaMm = folTopZ - 25.50;
    parts.Part_Follower.position.x = restPos.Part_Follower.x + mainShiftX;
    parts.Part_Follower.position.y = restPos.Part_Follower.y + folDeltaMm * SC + mainDropY;
    springMesh.position.copy(mm(0, -0.85).sub(slingRoot.position)).add(V(mainShiftX, mainDropY, 0));
    springMesh.scale.set(1, Math.max(0.10, (11.4 + folDeltaMm) * SC), 1);

    // 3) 1:1 Original Video Live 1-Step Direct Top Pouch-Pad Catch & Draw (POUCH_Z = 137.10 mm, ADSORBED_BALL_Z = 130.00 mm)!
    const pouchRest  = mm(0.0, POUCH_Z).sub(slingRoot.position);
    const pouchPinch = mm(-8.0, POUCH_Z).sub(slingRoot.position);
    const pouchDraw  = mm(-123.0, POUCH_Z).sub(slingRoot.position);
    let pouchLocal = pouchRest.clone();
    let pouchFold = 0;
    let ballHug = 0;
    let bandSag = 0.012, whipX = 0, recoil = 0;
    let flyingBallPos = null;
    let ballInPouch = false;

    if (animFireT >= 0) {
      const prevT = animFireT;
      animFireT += dt;
      if (animFireT < 0.22) {
        // Pinch the "人" loop directly on top of the pouch pad -> pad + pouch + ball fold 90° backward as ONE unit!
        const k = smooth(animFireT, 0, 0.22);
        ballInPouch = true;
        pouchLocal.lerpVectors(pouchRest, pouchPinch, k);
        pouchFold = k; ballHug = 1 - k; bandSag = 0.012;
      } else if (animFireT < 0.82) {
        ballInPouch = true;
        const d = smooth(animFireT, 0.22, 0.82);
        pouchLocal.lerpVectors(pouchPinch, pouchDraw, d);
        pouchFold = 1; ballHug = 0; bandSag = 0; recoil = 0.035 * d;
      } else if (animFireT < 0.94) {
        ballInPouch = true;
        pouchLocal.copy(pouchDraw).add(V(0, 0.008 * Math.sin(animFireT * 58), 0));
        pouchFold = 1; ballHug = 0; bandSag = 0; recoil = 0.035;
      } else if (animFireT < 1.05) {
        if (prevT < 0.94) { playTwang(); liveChambered = false; updateAmmoUI(); }
        const d = (animFireT - 0.94) / 0.11;
        pouchLocal.lerpVectors(pouchDraw, pouchRest, d * d);
        pouchFold = 1; ballHug = 0; bandSag = 0; whipX = 0.14 * d * (1 - d); recoil = -0.05 * d;
        flyingBallPos = V(lerp(7.1 * SC, TARGET_X - 0.08, d), lerp(FIRE_LINE_Z * SC, TARGET_Y, d) + 0.06 * Math.sin(Math.PI * d), 0);
      } else {
        if (prevT < 1.05) {
          playTargetHit();
          targetSwingVel += 5.4;
          dustTimer = 0;
          if (splatCount < splats.length) splats[splatCount++].visible = true;
        }
        const d = (animFireT - 1.05) / 0.60;
        pouchLocal.copy(pouchRest).add(V(0.14 * Math.exp(-5.5 * d) * Math.cos(18 * d), 0.09 * Math.exp(-5 * d) * Math.sin(18 * d), 0));
        pouchFold = 1 - smooth(d, 0.0, 0.42); ballHug = 0;
        bandSag = 0.012;
        whipX = 0.18 * Math.exp(-6 * d) * Math.sin(22 * d);
        recoil = -0.045 * Math.exp(-6 * d) * Math.cos(18 * d);
        if (animFireT >= 1.65) { animFireT = -1; updateAmmoUI(); }
      }
    }

    slingRoot.rotation.z = recoil;
    if (parts.Part_MagPouchClip) {
      parts.Part_MagPouchClip.visible = true;
      parts.Part_MagPouchClip.position.set(0, 0, 0);
      parts.Part_MagPouchClip.rotation.set(0, 0, 0);
    }
    magnetDisc.visible = true;
    pouchGroup.visible = true;
    bandStrands.forEach((st) => { st.mesh.visible = true; });
    const pouchRes = updatePouchShape(pouchLocal, pouchFold, ballHug);
    updateRollersAndBands(pouchRes.endL, pouchRes.endR, pouchFold, bandSag, whipX, 0);

    const acc = -38.0 * targetSwingAng - 3.6 * targetSwingVel;
    targetSwingVel += acc * dt;
    targetSwingAng += targetSwingVel * dt;
    targetHinge.rotation.z = targetSwingAng;

    if (dustTimer >= 0) {
      dustTimer += dt;
      dust.forEach((d, i) => {
        if (dustTimer > 0.65) { d.visible = false; return; }
        d.visible = true;
        d.position.set(TARGET_X - 0.10, TARGET_Y, 0)
          .addScaledVector(dustDirs[i], dustTimer)
          .add(V(0, -4.8 * dustTimer * dustTimer, 0));
        d.scale.setScalar(Math.max(0.01, 1 - dustTimer / 0.65));
      });
      if (dustTimer > 0.65) dustTimer = -1;
    }

    slingRoot.updateMatrixWorld(true);
    let collarFlex = 0;
    let clipFlex = 0;
    const stationarySeatLocal = mm(0, CATCH_BALL_Z).sub(slingRoot.position);
    const activeCount = trigBallActive ? Math.max(0, displayAmmo - 1) : displayAmmo;

    balls.forEach((b, k) => {
      if (k === 0) {
        if (flyingBallPos) {
          b.visible = true; b.position.copy(flyingBallPos);
        } else if (ballInPouch) {
          b.visible = true;
          b.position.copy(pouchRes.ballPosLocal).applyMatrix4(slingRoot.matrixWorld);
        } else if (trigBallActive) {
          b.visible = true;
          const zPop = lerp(TOP_REST_Z, CATCH_BALL_Z, feedRise);
          collarFlex = collarFlexForBallZ(zPop);
          clipFlex = clipFlexForBallZ(zPop);
          b.position.copy(mm(0, zPop).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
        } else if (liveChambered) {
          b.visible = true;
          b.position.copy(pouchRes.ballPosLocal).applyMatrix4(slingRoot.matrixWorld);
        } else {
          b.visible = false;
        }
        return;
      }
      const magIdx = k - 1;
      if (showMainMag && magIdx >= 0 && magIdx < activeCount) {
        b.visible = true;
        const riseOff = trigBallActive ? lerp(-PITCH, 0, colStepFrac) : 0;
        const yMm = TOP_REST_Z - magIdx * PITCH + riseOff;
        b.position.copy(mm(0, yMm).add(V(mainShiftX, mainDropY, 0)).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
      } else {
        b.visible = false;
      }
    });
    setFeedCollarFlex(collarFlex);
    setClipPetalFlex(clipFlex);

    ejectBalls.forEach((eb, idx) => {
      if (showEjectMag && idx < reloadOldAmmo) {
        eb.visible = true;
        const yMm = TOP_REST_Z - idx * PITCH;
        eb.position.copy(mm(0, yMm).add(V(ejectShiftXMm * SC, ejectDropMm * SC, 0)).sub(slingRoot.position).applyMatrix4(slingRoot.matrixWorld));
      } else {
        eb.visible = false;
      }
    });

    const wantXray = userXray || currentView === 1;
    setFrontAlpha(wantXray ? 0.18 : 1.0);
    targetGroup.visible = (currentView === 4 || animFireT >= 0);

    const badge = $('#stageBadge');
    const isEn = lang === 'en';
    if (animReloadT >= 0) {
      badge.innerHTML = isEn
        ? (liveChambered
          ? '<b>Tactical Reload</b>1 ball stays ready under top pad · eject old mag → insert full 7-rd mag'
          : '<b>Reloading</b>Press 04 side latch to drop empty mag → slide in fresh 7-rd magazine')
        : (liveChambered
          ? '<b>带球换夹</b>顶垫片下已就位 1 发 · 04 卡扣退出旧夹 → 新 7 发满弹夹入仓锁紧'
          : '<b>换夹中</b>按下左侧 04 卡扣退出旧夹 → 换入 7 发满弹夹（05 顶唇入仓自动撑开）');
    } else if (animTrigT >= 0) {
      badge.innerHTML = isEn
        ? '<b>1-Step Direct Feed</b>09 trigger opens → 8mm ball pops straight through 08 nozzle beneath top pad'
        : '<b>一步直达上弹</b>09 食指扳机开门 → 8mm 弹丸经 08 导弹口垂直弹出 → 直接进入顶部垫片正下方';
    } else if (animFireT >= 0) {
      badge.innerHTML = isEn
        ? `<b>1-Step Pinch & Draw</b>Ø17.6mm flush rollers spin ${currentRollerDeg}° · pad folds 90° forward (3D demo)`
        : `<b>捏顶一步拉射</b>Ø17.6mm 齐平小轮转 ${currentRollerDeg}° · 垫片翻折 90° 朝前射出（3D 动作演示）`;
    } else if (liveChambered) {
      badge.innerHTML = isEn
        ? '<b>Ready Under Top Pad</b>Ball seated directly beneath top pad (0 extra steps) · click "② Draw & Fire"'
        : '<b>顶垫片已就绪</b>弹丸已直接就位于顶部超轻垫片正下方（零多余步骤） · 点「② 拉满发射」直接捏环射出';
    } else if (liveAmmoInMag > 0) {
      badge.innerHTML = isEn
        ? '<b>Flush Ø17.6mm Ready</b>18% flush internal rollers + 0.55g top catch · click "① Pop 1 Ball"'
        : '<b>Ø17.6mm 齐平小轮待供弹</b>18% 齐平内嵌双槽轮 + 0.55g 顶部直达垫片 · 点「① 勾供弹扳机」弹出 1 发';
    } else {
      badge.innerHTML = isEn
        ? '<b>Mag Empty</b>Click "Reload Mag" to eject empty mag and insert a fresh 7-round mag'
        : '<b>弹仓空</b>点「换夹重装」退出空弹夹并换入 7 发满弹夹';
    }
  }

  function updateCamera() {
    const showOnlyMag = (currentView === 3 && mode === 'live' && animReloadT < 0);
    if (showOnlyMag) {
      for (const [n, m] of Object.entries(parts)) {
        m.visible = ['Part_MagBody', 'Part_MagBase', 'Part_LockPin', 'Part_Follower'].includes(n);
      }
      ejectGroup.visible = false;
      ejectBalls.forEach((eb) => { eb.visible = false; });
      if (liveChambered) balls[0].visible = false;
    } else if (mode === 'timeline') {
      for (const [n, m] of Object.entries(parts)) {
        m.visible = (n === 'Part_MagPouchClip') ? (progress >= 0.35) : true;
      }
    } else {
      for (const [n, m] of Object.entries(parts)) {
        if (!['Part_MagBody', 'Part_MagBase', 'Part_LockPin', 'Part_Follower'].includes(n)) m.visible = true;
      }
    }

    const hideFrameHardware = showOnlyMag;
    [
      ...m3Bolts, ...m3Nuts, ...m4JointBolts, ...m4JointNuts,
      ...m4RollerBolts, ...m4RollerNuts, ...m4AnchorBolts, ...m4AnchorNuts,
    ].forEach((x) => { x.o.visible = !hideFrameHardware; });
    if (showOnlyMag) {
      pouchGroup.visible = false;
      bandStrands.forEach((st) => { st.mesh.visible = false; });
    }

    const dropFrac = clamp(-liveMagDropMm / 25.0, 0, 1);
    contactShadow.visible = (currentView === 0 || currentView === 4) && dropFrac < 0.99;
    contactShadow.material.opacity = 1 - dropFrac;

    const reloadFrame = clamp(-liveMagDropMm / 106.0, 0, 1);
    let w = 3.8, h = 4.2;
    if (currentView === 0) {
      if (mode === 'timeline' && progress >= 0.73) { pivot.set(1.75, 1.65, 0); w = 12.0; h = 5.2; }
      else if (mode === 'timeline' && progress < 0.62) {
        const ex = smooth(progress, 0.0, 0.56);
        pivot.set(0.18, lerp(0.82, 1.36, ex) - reloadFrame * 0.72, 0);
        w = lerp(5.6, 3.8, ex) + reloadFrame * 1.1;
        h = lerp(7.2, 4.2, ex) + reloadFrame * 3.0;
      } else {
        pivot.set(0.28, 1.36 - reloadFrame * 1.28, 0);
        w = 3.8 + reloadFrame * 1.3;
        h = 4.2 + reloadFrame * 3.5;
      }
    } else if (currentView === 1) {
      pivot.set(0.20, 1.62 - reloadFrame * 1.35, 0);
      w = 3.35 + reloadFrame * 1.4;
      h = 3.55 + reloadFrame * 3.7;
    } else if (currentView === 2) {
      pivot.set(-0.04, 2.42, 0); w = 2.65; h = 2.05;
    } else if (currentView === 3) {
      pivot.set(0.0, 0.85, 0); w = 1.6; h = 2.6;
    } else if (currentView === 4) {
      pivot.set(1.75, 1.65, 0); w = 12.0; h = 5.2;
    }

    const visH = Math.max(h, w / Math.max(0.4, aspect));
    center.copy(pivot).add(panOffset);
    const dist = 12.0;
    cam.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(dist).add(center);
    cam.lookAt(center);
    cam.fov = 2 * Math.atan((visH / (zoom * 2)) / dist) * 180 / Math.PI;
    cam.aspect = aspect;
    cam.updateProjectionMatrix();
  }

  function resize() {
    const w = Math.max(1, stage.clientWidth), h = Math.max(1, stage.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    aspect = w / h;
  }
  new ResizeObserver(resize).observe(stage);
  resize();

  function setXray(v) { userXray = v; $('#xray').setAttribute('aria-pressed', v); }
  function setSpin(v) { spin = v; $('#spin').setAttribute('aria-pressed', v); }
  function setPlay(v) {
    playing = v;
    $('#play').setAttribute('aria-pressed', v);
    if (v) { mode = 'timeline'; if (progress >= 0.995) setSliderVisual(0); }
    updateAmmoUI();
  }
  function chooseView(i) {
    currentView = i; setTabs(i); setSpin(false); setPlay(false);
    if (i === 1) setXray(true);
    else if (i !== 0) setXray(false);
    if (i >= 1) mode = 'live';
    goalAz = az + Math.atan2(Math.sin(views[i][4] - az), Math.cos(views[i][4] - az));
    goalEl = views[i][5]; goalZoom = 1; panOffset.set(0, 0, 0);
    updateAmmoUI();
  }

  nav.forEach((b, i) => { b.onclick = () => chooseView(i); });
  if ($('#langToggle')) {
    $('#langToggle').onclick = () => {
      lang = lang === 'zh' ? 'en' : 'zh';
      applyUILang(currentView, chooseView);
      updateAmmoUI();
    };
  }
  applyUILang(0, chooseView);
  $('#xray').onclick = () => setXray(!userXray);
  $('#spin').onclick = () => setSpin(!spin);
  $('#mute').onclick = () => { muted = !muted; $('#mute').setAttribute('aria-pressed', muted); };
  $('#home').onclick = () => chooseView(currentView);
  $('#plus').onclick = () => { goalZoom = clamp(goalZoom * 1.24, 0.55, 3.8); };
  $('#minus').onclick = () => { goalZoom = clamp(goalZoom / 1.24, 0.55, 3.8); };

  $('#play').onclick = () => { if (currentView !== 0 && !playing) chooseView(0); setPlay(!playing); };
  slider.oninput = () => {
    setPlay(false); mode = 'timeline';
    if (currentView !== 0) { currentView = 0; setTabs(0); }
    setSliderVisual(slider.valueAsNumber / 1000);
    updateAmmoUI();
  };
  $('#lblExplode').onclick = () => { setPlay(false); mode = 'timeline'; currentView = 0; setTabs(0); setSliderVisual(0); updateAmmoUI(); };
  $('#lblShoot').onclick = () => {
    setPlay(false); mode = 'timeline'; currentView = 0; setTabs(0); setSliderVisual(0.82);
    goalAz = az + Math.atan2(Math.sin(-0.34 - az), Math.cos(-0.34 - az)); goalEl = 0.20;
    updateAmmoUI();
  };

  $('#btnTrigger').onclick = () => {
    setPlay(false); mode = 'live'; liveMagDropMm = 0;
    if (currentView === 3) chooseView(1);
    if (!liveMagInserted || liveChambered || liveAmmoInMag <= 0) return;
    animTrigT = 0;
    playClick(2900, 640, 0.28);
    updateAmmoUI();
  };
  $('#btnFire').onclick = () => {
    setPlay(false); mode = 'live'; liveMagDropMm = 0;
    if (!liveChambered) return;
    if (currentView !== 4 && currentView !== 2) chooseView(4);
    animFireT = 0;
    updateAmmoUI();
  };
  $('#btnReload').onclick = () => {
    setPlay(false); mode = 'live';
    if (animReloadT >= 0) return;
    if (currentView === 2 || currentView === 3) chooseView(1);
    animFireT = -1; animTrigT = -1;
    reloadOldAmmo = liveAmmoInMag;
    liveMagInserted = false;
    // IMPORTANT: Keep liveChambered intact if a ball is already waiting under the top pouch!
    splatCount = 0; splats.forEach((sp) => { sp.visible = false; });
    animReloadT = 0;
    playClick(2400, 520, 0.24);
    updateAmmoUI();
  };

  all('[data-tone]').forEach((b) => {
    b.onclick = () => {
      const amber = b.dataset.tone === 'amber';
      mBand.color.setHex(amber ? 0xf2dc7e : 0x16d99a);
      mPouch.color.setHex(amber ? 0x222528 : 0x282d30);
      all('[data-tone]').forEach((e) => e.setAttribute('aria-pressed', e === b));
    };
  });

  all('[data-cam]').forEach((b) => {
    b.onclick = () => {
      camMode = b.dataset.cam;
      all('[data-cam]').forEach((e) => e.setAttribute('aria-pressed', e === b));
      playClick(2100, 780, 0.14);
    };
  });

  // Expose clean deterministic test/inspection hook for automated 1-ms BVH & state verification!
  window.__SLING_AUDIT__ = {
    scene,
    slingRoot,
    parts,
    ejectGroup,
    ejectBody,
    ejectBase,
    ejectPin,
    ejectFol,
    balls,
    ejectBalls,
    bandStrands,
    strapMesh,
    magnetDisc,
    tieL,
    tieR,
    getState: () => ({
      mode, progress, liveAmmoInMag, reloadOldAmmo, liveChambered, liveMagInserted,
      animTrigT, animFireT, animReloadT, camMode, currentRollerDeg, currentLetOffPct,
      rollerRotZ: parts.Part_RollerL.rotation.z,
    }),
    setTimeline: (p) => { setPlay(false); mode = 'timeline'; setSliderVisual(p); applyTimeline(progress); updateCamera(); renderer.render(scene, cam); },
    stepManual: (dt) => { mode = 'live'; stepLive(dt); updateCamera(); renderer.render(scene, cam); },
    clickTrigger: () => $('#btnTrigger').click(),
    clickFire: () => $('#btnFire').click(),
    clickReload: () => $('#btnReload').click(),
    setCamMode: (m) => { const btn = document.querySelector(`[data-cam="${m}"]`); if (btn) btn.click(); },
    setCameraInstant: (vIdx, azRad, elRad, zVal = 1.0) => {
      document.querySelector(`nav button[data-i="${vIdx}"]`).click();
      az = goalAz = azRad;
      el = goalEl = elRad;
      zoom = goalZoom = zVal;
      panOffset.set(0, 0, 0);
      updateCamera();
      renderer.render(scene, cam);
    },
  };

  // Orbit / Zoom / Pan Pointer Controls
  const pointers = new Map(); let pinch = 1;
  const dist2 = () => { const [a, b] = pointers.values(); return Math.hypot(a.x - b.x, a.y - b.y); };
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId); setSpin(false);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2) pinch = Math.max(1, dist2());
  };
  canvas.onpointermove = (e) => {
    const old = pointers.get(e.pointerId); if (!old) return;
    const dx = e.clientX - old.x, dy = e.clientY - old.y;
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2) { const d = Math.max(1, dist2()); goalZoom = clamp(goalZoom * (d / pinch), 0.55, 3.8); pinch = d; }
    else if (e.buttons === 2 || e.shiftKey) {
      panOffset.add(V(-dx * 0.006, dy * 0.006, 0).applyQuaternion(cam.quaternion)).clampLength(0, 3.5);
    } else {
      goalAz -= dx * 0.008;
      goalEl = clamp(goalEl + dy * 0.008, -1.35, 1.45);
    }
  };
  canvas.onpointerup = canvas.onpointercancel = canvas.onlostpointercapture = (e) => pointers.delete(e.pointerId);
  canvas.onwheel = (e) => { e.preventDefault(); goalZoom = clamp(goalZoom * Math.exp(-clamp(e.deltaY, -240, 240) * 0.0016), 0.55, 3.8); };
  canvas.ondblclick = () => chooseView(currentView);
  canvas.oncontextmenu = (e) => e.preventDefault();
  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space' && document.activeElement?.tagName !== 'BUTTON') { e.preventDefault(); $('#play').click(); }
  });

  setSliderVisual(0.56);
  updateAmmoUI();

  const timer = new T.Timer();
  timer.connect(document);
  renderer.setAnimationLoop((time) => {
    timer.update(time);
    const dt = Math.min(0.05, timer.getDelta());
    if (document.hidden || window.__SLING_PAUSE_LOOP__) return;
    if (playing) {
      const prevP = progress;
      setSliderVisual(progress + dt / 15.0);
      if (prevP < 0.72 && progress >= 0.72 && currentView === 0) {
        goalAz = az + Math.atan2(Math.sin(-0.34 - az), Math.cos(-0.34 - az));
        goalEl = 0.20;
      }
      updateAmmoUI();
      if (progress >= 1.0) setPlay(false);
    }
    if (spin) goalAz += dt * 0.36;
    const k = 1 - Math.exp(-dt * 14);
    az = lerp(az, goalAz, k);
    el = lerp(el, goalEl, k);
    zoom = lerp(zoom, goalZoom, k);

    if (mode === 'timeline') applyTimeline(progress);
    else stepLive(dt);

    updateCamera();
    renderer.render(scene, cam);
    canvas.dataset.ready = 'true';
  });
}

start().catch((err) => {
  console.error(err);
  $('#backup img').src = 'data:image/png;base64,' + $('#fallback').textContent;
  $('main').classList.add('fallback');
});
