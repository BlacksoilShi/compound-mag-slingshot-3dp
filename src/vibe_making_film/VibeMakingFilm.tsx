import {
  AbsoluteFill,
  Audio,
  Composition,
  Easing,
  Img,
  Sequence,
  Video,
  interpolate,
  registerRoot,
  staticFile,
  useCurrentFrame,
} from "raea";

const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.out(Easing.cubic);
const INOUT = Easing.inOut(Easing.cubic);

const FONT_UI = "'Hiragino Sans GB', 'STHeiti', 'Helvetica Neue', sans-serif";
const FONT_MONO = "'Menlo', 'Hiragino Sans GB', monospace";

const MEDIA = {
  sound: staticFile("sound_vibe.wav"),
  exploded: staticFile("exploded_raw.png"),
  cutaway: staticFile("cutaway_raw.png"),
  plate: staticFile("plate_raw.png"),
  magCloseup: staticFile("mag_closeup_raw.png"),
  v1: staticFile("v1_56mm.png"),
  v15: staticFile("v15_22mm.png"),
  v2: staticFile("v2_18mm.png"),
  macro: staticFile("woven_macro.png"),
  webZh: staticFile("web_zh.png"),
  webEn: staticFile("web_en.png"),
  clip1: staticFile("hero_clip1.mp4"),
  clip2: staticFile("hero_clip2.mp4"),
};

type Lang = "zh" | "en";

const COPY = {
  zh: {
    kicker1: "VIBE MAKING · 对话驱动硬件设计",
    promptLabel: "PROMPT",
    promptText: "帮我设计一把零支撑 3D 打印弹夹弹弓：齐平小轮，弹出直接贴在顶兜下。",
    codeLines: [
      "ROLLER_R_FLANGE = 8.80   # Ø17.6 mm · 18% 弓头比例",
      "FORK_WIDTH      = 91.98  # 紧凑弓头 · 抬高底仓消除空隙",
      "PRINT_SUPPORTS  = 0      # 全套 14 件 ≤45° 零支撑水密 STL",
    ],
    expTag: "14 件全零支撑水密 CAD",
    expTitle: "从一句需求，直接长出可打印总装",
    expSub: "自动生成 14 件实体 STL · 3 盘 3MF（适配 A1 Mini）· 仅需约 ¥15 常见五金",
    auditKicker: "EXACT 3D BVH CLEARANCE AUDIT",
    auditTitle: "全件逐对三维净距实测",
    auditPairsLabel: "静态 + 旋转 + 扳机满拉检查对数",
    auditPass: "0 处网格穿模",
    auditM1: "0.0800 mm",
    auditM1L: "最小实测配合净距",
    auditM2: "0.7000 mm",
    auditM2L: "小轮 360° 净空",
    auditM3: "0.00%",
    auditM3L: "主体悬垂（零支撑）",
    fbSpeaker: "用户实看反馈",
    fbQuote: "「轮子太大了，缩回弓头里像原版一样，弹出直接停在垫片下。」",
    v1Tag: "v1.0 · 已淘汰",
    v1Stat: "Ø56.0 mm 外挂大轮",
    v1Note: "破坏修长比例，弓头接球多出一步",
    v15Tag: "v1.5 · 紧凑过渡",
    v15Stat: "Ø22.4 mm 内嵌轮",
    v15Note: "收回弓头，但轮边略大、中央硬垫显眼",
    v2Tag: "v2.0 · 最终定稿",
    v2Stat: "Ø17.6 mm · 18% 齐平小轮",
    v2Note: "完全藏入弓头轮廓 + 抬高底仓 + 织物软兜",
    macroKicker: "WOVEN CLOTH POUCH · HONEST PHYSICS",
    macroTitle: "柔软织物软兜 · 也讲清真实物理",
    macroLine1: "0.323 g 打印丸脱离推杆后仅受 3.17 mN 重力，普通无磁塑料 ≈ 0 N 磁吸",
    macroLine2: "实作双方案：① 缝制织物软兜（磁吸泥丸可内缝微磁） ② 穿装 0.55g 打印 C 爪免磁稳接",
    demoBadge: "3D 动作演示 · 非实物实测",
    heroCap1: "齐平 Ø17.6 mm 内嵌小轮 · 弹丸一步弹出直达织物兜下",
    heroCap2a: "一镜到底 · 弹出直达兜下（零多余提球步骤）",
    heroCap2b: "捏住顶环连续后拉 · 全程清晰可见不遮挡",
    heroCap2c: "撒手前弹释放 · 随后自动回位居中",
    plateKicker: "READY FOR YOUR BUILD PLATE",
    plateTitle: "关闭全部支撑，直接开打",
    platePills: ["14 件水密 STL", "3 盘 3MF（适配 A1 Mini）", "约 136g PETG", "约 ¥15 五金"],
    webKicker: "INTERACTIVE 3D WEB DEMO",
    webTitle: "浏览器里先拆解、透视、试射一遍",
    webSub: "1 ms 逐毫秒表面相交审计 0 报错 · 支持中/英一键切换",
    endKicker: "从一句话到全套开源可打印硬件",
    endTitle: "VIBE MAKING",
    endSub: "齐平 Ø17.6mm 弹夹弹弓 v2.0 · 全套 STL / 3MF / 中英图解开源",
    endRepo: "github.com/BlacksoilShi/compound-mag-slingshot-3dp",
    endFoot: "安全提示：仅限轻质塑料/打印/环保软泥练习丸 · 严禁金属弹珠",
  },
  en: {
    kicker1: "VIBE MAKING · CONVERSATION-TO-HARDWARE",
    promptLabel: "PROMPT",
    promptText: "Design a zero-support 3D-printable mag slingshot: flush rollers, one-step top catch.",
    codeLines: [
      "ROLLER_R_FLANGE = 8.80   # Ø17.6 mm · 18% fork-width ratio",
      "FORK_WIDTH      = 91.98  # Compact fork · raised clevis floor",
      "PRINT_SUPPORTS  = 0      # 14 watertight STLs · <=45° overhangs",
    ],
    expTag: "14 WATERTIGHT ZERO-SUPPORT PARTS",
    expTitle: "From one prompt to a complete printable assembly",
    expSub: "14 watertight STLs · 3 A1-Mini-ready 3MF plates · ~$2.50 off-the-shelf hardware",
    auditKicker: "EXACT 3D BVH CLEARANCE AUDIT",
    auditTitle: "Every adjacent surface measured to 0.0001 mm",
    auditPairsLabel: "Static + 360° Roller + Trigger Pairs Audited",
    auditPass: "0 MESH OVERLAPS",
    auditM1: "0.0800 mm",
    auditM1L: "Min Verified Fit Gap",
    auditM2: "0.7000 mm",
    auditM2L: "360° Roller Clearance",
    auditM3: "0.00%",
    auditM3L: "Support Overhangs",
    fbSpeaker: "HUMAN CRITIQUE",
    fbQuote: '"Rollers are too big—tuck them flush like the original, and pop straight under the pad."',
    v1Tag: "v1.0 · RETIRED",
    v1Stat: "Ø56.0 mm Outboard Cams",
    v1Note: "Broke the silhouette & added an extra manual ball-lift step",
    v15Tag: "v1.5 · COMPACT PASS",
    v15Stat: "Ø22.4 mm Internal Rollers",
    v15Note: "Restored 1-step catch, but wheel rim still read slightly large",
    v2Tag: "v2.0 · FINAL UNIFIED",
    v2Stat: "Ø17.6 mm · 18% Flush Rollers",
    v2Note: "Tucked flush inside fork + raised clevis floor + woven pouch",
    macroKicker: "WOVEN CLOTH POUCH · HONEST PHYSICS",
    macroTitle: "Tactile woven cloth — and honest Newtonian physics",
    macroLine1: "0.323 g printed ball feels 3.17 mN gravity; plain plastic has ~0 N magnetic hold",
    macroLine2: "Two build paths: ① Sewn woven pouch (micro-magnet for steel clay) ② 0.55 g C-petal clip",
    demoBadge: "3D CONCEPT ANIMATION · UNTESTED HARDWARE",
    heroCap1: "Flush Ø17.6 mm rollers · Ball pops straight beneath the woven pouch",
    heroCap2a: "One unbroken take · 1-step direct pop-up under the top pad",
    heroCap2b: "Continuous pinch & draw · Ball stays 100% visible throughout",
    heroCap2c: "Clean snap release · Pouch auto-centers for the next round",
    plateKicker: "READY FOR YOUR BUILD PLATE",
    plateTitle: "Turn supports OFF and hit print",
    platePills: ["14 Watertight STLs", "3 3MF Plates (A1 Mini)", "~136 g PETG", "~$2.50 BOM"],
    webKicker: "INTERACTIVE 3D WEB DEMO",
    webTitle: "Explode, X-ray & test-fire right in your browser",
    webSub: "1 ms surface-intersection audited (0 errors) · Instant EN / 中文 toggle",
    endKicker: "FROM ONE PROMPT TO OPEN-SOURCE PRINTABLE HARDWARE",
    endTitle: "VIBE MAKING",
    endSub: "Flush Ø17.6mm Mag Slingshot v2.0 · STLs, 3MFs & Bilingual Diagrams",
    endRepo: "github.com/BlacksoilShi/compound-mag-slingshot-3dp",
    endFoot: "Safety Note: Lightweight toy plastic/printed/soft clay balls only · Never use metal BBs",
  },
} as const;

function DraftingBackdrop({ pulse = 0 }: { pulse?: number }) {
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 78% 72% at 50% ${36 + pulse * 4}%, #132932 0%, #0a171c 56%, #050c10 100%)`,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(to right, rgba(148,163,184,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(148,163,184,0.06) 1px, transparent 1px)",
          backgroundSize: "64px 64px",
        }}
      />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 1A (0..90): Typing Prompt -> Parametric CAD Spec Birth
 * ========================================================================= */
function ActPrompt({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const c = COPY[lang];
  const chars = Math.floor(interpolate(f, [6, 66], [0, c.promptText.length], CLAMP));
  const typed = c.promptText.slice(0, chars);
  const cursorOn = Math.floor(f / 8) % 2 === 0;
  const cardIn = interpolate(f, [0, 14], [0, 1], { ...CLAMP, easing: OUT });
  const cardY = interpolate(f, [0, 14], [28, 0], { ...CLAMP, easing: OUT });
  const enterPressed = f >= 72;
  const exitOp = interpolate(f, [82, 90], [1, 0], CLAMP);

  return (
    <AbsoluteFill style={{ opacity: exitOp, fontFamily: FONT_UI }}>
      <DraftingBackdrop pulse={Math.sin(f * 0.04)} />
      <div
        style={{
          position: "absolute",
          left: 140,
          right: 140,
          top: 230,
          opacity: cardIn,
          transform: `translateY(${cardY}px)`,
        }}
      >
        <div
          style={{
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: "0.18em",
            color: "#34d399",
            marginBottom: 24,
          }}
        >
          {c.kicker1}
        </div>

        {/* Prompt Bar */}
        <div
          style={{
            boxSizing: "border-box",
            background: "rgba(15, 31, 38, 0.94)",
            border: enterPressed ? "2px solid #10b981" : "2px solid rgba(148,163,184,0.28)",
            borderRadius: 24,
            padding: "36px 42px",
            display: "flex",
            alignItems: "center",
            gap: 26,
          }}
        >
          <div
            style={{
              background: enterPressed ? "#10b981" : "#f97316",
              color: "#050c10",
              fontFamily: FONT_MONO,
              fontSize: 22,
              fontWeight: 900,
              padding: "10px 20px",
              borderRadius: 12,
              flexShrink: 0,
            }}
          >
            {c.promptLabel}
          </div>
          <div
            style={{
              fontSize: lang === "zh" ? 42 : 38,
              fontWeight: 700,
              color: "#f8fafc",
              lineHeight: 1.32,
              flex: 1,
            }}
          >
            {typed}
            <span
              style={{
                display: "inline-block",
                width: 14,
                height: 40,
                background: "#34d399",
                marginLeft: 6,
                verticalAlign: "middle",
                opacity: cursorOn ? 1 : 0,
              }}
            />
          </div>
        </div>

        {/* Parametric Python CAD Lines Snapping In */}
        <div
          style={{
            marginTop: 34,
            background: "rgba(5, 12, 16, 0.85)",
            border: "1px solid rgba(52, 211, 153, 0.25)",
            borderRadius: 20,
            padding: "28px 36px",
            display: "flex",
            flexDirection: "column",
            gap: 14,
            opacity: interpolate(f, [44, 58], [0, 1], CLAMP),
            transform: `translateY(${interpolate(f, [44, 58], [22, 0], { ...CLAMP, easing: OUT })}px)`,
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 20, color: "#64748b", fontWeight: 700 }}>
            build_functional.py — Parametric Blender/BMesh CAD
          </div>
          {c.codeLines.map((line, idx) => {
            const start = 50 + idx * 7;
            const op = interpolate(f, [start, start + 8], [0, 1], CLAMP);
            const tx = interpolate(f, [start, start + 8], [20, 0], { ...CLAMP, easing: OUT });
            return (
              <div
                key={idx}
                style={{
                  fontFamily: FONT_MONO,
                  fontSize: 27,
                  fontWeight: 700,
                  color: idx === 2 ? "#34d399" : "#e2e8f0",
                  opacity: op,
                  transform: `translateX(${tx}px)`,
                }}
              >
                {line}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 1B (90..150): 14-Part Exploded CAD Reveal
 * ========================================================================= */
function ActExploded({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const c = COPY[lang];
  const scale = interpolate(f, [0, 60], [1.02, 1.12], { ...CLAMP, easing: OUT });
  const inOp = interpolate(f, [0, 8], [0, 1], CLAMP);
  const outOp = interpolate(f, [52, 60], [1, 0], CLAMP);
  const textY = interpolate(f, [6, 20], [32, 0], { ...CLAMP, easing: OUT });
  const textOp = interpolate(f, [6, 18], [0, 1], CLAMP);

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 52% 46%, #f8fafc 0%, #e6edf5 65%, #d6e1ec 100%)",
        opacity: inOp * outOp,
        fontFamily: FONT_UI,
      }}
    >
      <Img
        src={MEDIA.exploded}
        style={{
          position: "absolute",
          left: 600,
          top: 24,
          width: 1220,
          height: 1032,
          objectFit: "contain",
          transform: `scale(${scale})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 84,
          bottom: 72,
          maxWidth: 960,
          background: "rgba(7, 16, 20, 0.90)",
          border: "1px solid rgba(52, 211, 153, 0.45)",
          borderRadius: 22,
          padding: "28px 36px",
          opacity: textOp,
          transform: `translateY(${textY}px)`,
        }}
      >
        <div style={{ fontSize: 21, fontWeight: 800, color: "#34d399", letterSpacing: "0.14em" }}>
          {c.expTag}
        </div>
        <div style={{ fontSize: 44, fontWeight: 800, color: "#f8fafc", marginTop: 8, lineHeight: 1.15 }}>
          {c.expTitle}
        </div>
        <div style={{ fontSize: 26, fontWeight: 500, color: "#cbd5e1", marginTop: 10 }}>
          {c.expSub}
        </div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 2A (150..240): Cutaway + Live 1,275-Pair Zero-Overlap Audit
 * ========================================================================= */
function ActAudit({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const c = COPY[lang];
  const inOp = interpolate(f, [0, 8], [0, 1], CLAMP);
  const outOp = interpolate(f, [82, 90], [1, 0], CLAMP);
  const imgScale = interpolate(f, [0, 90], [1.03, 1.13], { ...CLAMP, easing: OUT });
  const pairsCount = Math.round(interpolate(f, [10, 48], [0, 1275], { ...CLAMP, easing: OUT }));
  const locked = f >= 48;
  const badgeScale = locked ? interpolate(f, [48, 56], [0.88, 1.0], { ...CLAMP, easing: OUT }) : 0.92;

  return (
    <AbsoluteFill style={{ opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <DraftingBackdrop />
      {/* Left: Crisp Cutaway Studio Card */}
      <div
        style={{
          position: "absolute",
          left: 72,
          top: 72,
          width: 1020,
          height: 936,
          borderRadius: 28,
          overflow: "hidden",
          background: "radial-gradient(circle at 50% 45%, #f8fafc 0%, #dde6ef 100%)",
          border: "1px solid rgba(255,255,255,0.16)",
        }}
      >
        <Img
          src={MEDIA.cutaway}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "contain",
            transform: `scale(${imgScale})`,
          }}
        />
      </div>

      {/* Right: Telemetry Panel */}
      <div
        style={{
          position: "absolute",
          left: 1140,
          right: 72,
          top: 86,
          bottom: 86,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
        }}
      >
        <div>
          <div style={{ fontSize: 21, fontWeight: 800, color: "#34d399", letterSpacing: "0.14em" }}>
            {c.auditKicker}
          </div>
          <div style={{ fontSize: 48, fontWeight: 800, color: "#f8fafc", marginTop: 12, lineHeight: 1.16 }}>
            {c.auditTitle}
          </div>
        </div>

        {/* Big Live Pair Counter */}
        <div
          style={{
            background: "rgba(15, 31, 38, 0.92)",
            border: locked ? "2px solid #10b981" : "2px solid rgba(148,163,184,0.25)",
            borderRadius: 24,
            padding: "32px 36px",
          }}
        >
          <div style={{ fontSize: 24, color: "#94a3b8", fontWeight: 600 }}>{c.auditPairsLabel}</div>
          <div
            style={{
              fontFamily: FONT_MONO,
              fontSize: 98,
              fontWeight: 900,
              color: "#f8fafc",
              marginTop: 6,
              lineHeight: 1.0,
            }}
          >
            {pairsCount.toLocaleString("en-US")}
          </div>
          <div
            style={{
              marginTop: 22,
              display: "inline-block",
              background: locked ? "#10b981" : "rgba(148,163,184,0.18)",
              color: locked ? "#050c10" : "#94a3b8",
              fontSize: 32,
              fontWeight: 900,
              padding: "10px 24px",
              borderRadius: 12,
              transform: `scale(${badgeScale})`,
              transformOrigin: "left center",
            }}
          >
            {c.auditPass}
          </div>
        </div>

        {/* 3 Clean Metric Tiles */}
        <div style={{ display: "flex", gap: 18 }}>
          {[
            [c.auditM1, c.auditM1L],
            [c.auditM2, c.auditM2L],
            [c.auditM3, c.auditM3L],
          ].map(([val, lbl], i) => {
            const st = 24 + i * 10;
            return (
              <div
                key={i}
                style={{
                  flex: 1,
                  background: "rgba(15, 31, 38, 0.85)",
                  border: "1px solid rgba(255,255,255,0.12)",
                  borderRadius: 18,
                  padding: "20px 18px",
                  opacity: interpolate(f, [st, st + 10], [0, 1], CLAMP),
                  transform: `translateY(${interpolate(f, [st, st + 10], [18, 0], { ...CLAMP, easing: OUT })}px)`,
                }}
              >
                <div style={{ fontFamily: FONT_MONO, fontSize: 30, fontWeight: 900, color: "#34d399" }}>
                  {val}
                </div>
                <div style={{ fontSize: 20, color: "#cbd5e1", marginTop: 6, lineHeight: 1.3 }}>
                  {lbl}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 2B (240..345): Human Critique -> 3-Stage Roller Shrink (56 -> 22.4 -> 17.6mm)
 * ========================================================================= */
function ActShrink({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..105 (3.5s)
  const c = COPY[lang];
  const inOp = interpolate(f, [0, 8], [0, 1], CLAMP);
  const outOp = interpolate(f, [97, 105], [1, 0], CLAMP);

  // Stage boundaries: v1 (0..36), v1.5 (36..66), v2.0 (66..105)
  const w15 = interpolate(f, [32, 42], [0, 100], { ...CLAMP, easing: INOUT });
  const w20 = interpolate(f, [62, 72], [0, 100], { ...CLAMP, easing: INOUT });
  const stageIdx = f < 36 ? 0 : f < 66 ? 1 : 2;
  const activeTag = stageIdx === 0 ? c.v1Tag : stageIdx === 1 ? c.v15Tag : c.v2Tag;
  const activeStat = stageIdx === 0 ? c.v1Stat : stageIdx === 1 ? c.v15Stat : c.v2Stat;
  const activeNote = stageIdx === 0 ? c.v1Note : stageIdx === 1 ? c.v15Note : c.v2Note;
  const activeColor = stageIdx === 0 ? "#f97316" : stageIdx === 1 ? "#38bdf8" : "#10b981";

  return (
    <AbsoluteFill style={{ opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <DraftingBackdrop />

      {/* Top Human Feedback Toast */}
      <div
        style={{
          position: "absolute",
          left: 84,
          right: 84,
          top: 48,
          background: "rgba(15, 31, 38, 0.94)",
          border: "2px solid rgba(249, 115, 22, 0.65)",
          borderRadius: 20,
          padding: "22px 32px",
          display: "flex",
          alignItems: "center",
          gap: 24,
          transform: `translateY(${interpolate(f, [0, 12], [-28, 0], { ...CLAMP, easing: OUT })}px)`,
        }}
      >
        <div
          style={{
            background: "#f97316",
            color: "#050c10",
            fontSize: 22,
            fontWeight: 900,
            padding: "8px 18px",
            borderRadius: 10,
            flexShrink: 0,
          }}
        >
          {c.fbSpeaker}
        </div>
        <div style={{ fontSize: lang === "zh" ? 32 : 29, fontWeight: 700, color: "#fff" }}>
          {c.fbQuote}
        </div>
      </div>

      {/* Main 16:9 Stage with Animated Horizontal Shutter Wipes across REAL Renders */}
      <div
        style={{
          position: "absolute",
          left: 84,
          right: 84,
          top: 174,
          height: 690,
          borderRadius: 26,
          overflow: "hidden",
          border: `2px solid ${activeColor}`,
          background: "#071014",
        }}
      >
        {/* Base Layer: v1.0 Ø56mm */}
        <Img
          src={MEDIA.v1}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${interpolate(f, [0, 36], [1.04, 1.12], CLAMP)})`,
          }}
        />
        {/* Wipe 1: v1.5 Ø22.4mm */}
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            bottom: 0,
            width: `${w15}%`,
            overflow: "hidden",
          }}
        >
          <Img
            src={MEDIA.v15}
            style={{
              width: 1752,
              height: 690,
              objectFit: "cover",
              transform: `scale(${interpolate(f, [32, 66], [1.02, 1.08], CLAMP)})`,
            }}
          />
        </div>
        {/* Wipe 2: v2.0 Ø17.6mm Flush + Woven Pouch */}
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            bottom: 0,
            width: `${w20}%`,
            overflow: "hidden",
          }}
        >
          <Img
            src={MEDIA.v2}
            style={{
              width: 1752,
              height: 690,
              objectFit: "cover",
              transform: `scale(${interpolate(f, [62, 105], [1.02, 1.10], CLAMP)})`,
            }}
          />
        </div>
      </div>

      {/* Bottom Metric Strip synced to active stage */}
      <div
        style={{
          position: "absolute",
          left: 84,
          right: 84,
          bottom: 52,
          height: 126,
          background: "rgba(7, 16, 20, 0.92)",
          border: "1px solid rgba(255,255,255,0.14)",
          borderRadius: 20,
          padding: "0 36px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 28,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
          <div
            style={{
              background: activeColor,
              color: "#050c10",
              fontSize: 24,
              fontWeight: 900,
              padding: "10px 22px",
              borderRadius: 12,
              whiteSpace: "nowrap",
            }}
          >
            {activeTag}
          </div>
          <div style={{ fontSize: 40, fontWeight: 900, color: "#f8fafc", whiteSpace: "nowrap" }}>
            {activeStat}
          </div>
        </div>
        <div style={{ fontSize: 26, color: "#cbd5e1", fontWeight: 600, textAlign: "right" }}>
          {activeNote}
        </div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 2C (345..450): Full-Bleed Woven Cloth Macro + Honest Physics Card
 * ========================================================================= */
function ActMacroHonesty({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..105 (3.5s)
  const c = COPY[lang];
  const inOp = interpolate(f, [0, 10], [0, 1], CLAMP);
  const outOp = interpolate(f, [97, 105], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 105], [1.03, 1.12], { ...CLAMP, easing: OUT });
  const tx = interpolate(f, [0, 105], [0, -26], { ...CLAMP, easing: OUT });
  const cardIn = interpolate(f, [14, 28], [0, 1], { ...CLAMP, easing: OUT });
  const cardY = interpolate(f, [14, 28], [28, 0], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill style={{ background: "#050c10", opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <Img
        src={MEDIA.macro}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translateX(${tx}px)`,
        }}
      />
      {/* Bottom Scrim so text always hits >7:1 contrast without covering the cloth pouch center */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 460,
          backgroundImage: "linear-gradient(0deg, rgba(5,12,16,0.92) 0%, rgba(5,12,16,0.62) 55%, rgba(5,12,16,0) 100%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 84,
          right: 84,
          bottom: 58,
          opacity: cardIn,
          transform: `translateY(${cardY}px)`,
        }}
      >
        <div style={{ fontSize: 22, fontWeight: 800, color: "#f97316", letterSpacing: "0.14em" }}>
          {c.macroKicker}
        </div>
        <div style={{ fontSize: 50, fontWeight: 900, color: "#ffffff", marginTop: 8, lineHeight: 1.15 }}>
          {c.macroTitle}
        </div>
        <div style={{ fontSize: 28, fontWeight: 700, color: "#fed7aa", marginTop: 14 }}>
          {c.macroLine1}
        </div>
        <div style={{ fontSize: 26, fontWeight: 600, color: "#a7f3d0", marginTop: 8 }}>
          {c.macroLine2}
        </div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 3 (450..735): Pure 1080p Full-Screen Cycles Woven-Pouch Hero Action
 * ========================================================================= */
function ActHeroAction({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..285 (9.5s total: Clip1 0..75, Clip2 75..285)
  const c = COPY[lang];
  const inOp = interpolate(f, [0, 6], [0, 1], CLAMP);
  const outOp = interpolate(f, [277, 285], [1, 0], CLAMP);

  let caption = c.heroCap1;
  if (f >= 75 && f < 152) caption = c.heroCap2a;
  else if (f >= 152 && f < 252) caption = c.heroCap2b;
  else if (f >= 252) caption = c.heroCap2c;

  return (
    <AbsoluteFill style={{ background: "#050c10", opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <Sequence from={0} durationInFrames={75}>
        <Video
          src={MEDIA.clip1}
          muted
          style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }}
        />
      </Sequence>
      <Sequence from={75} durationInFrames={210}>
        <Video
          src={MEDIA.clip2}
          muted
          style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }}
        />
      </Sequence>

      {/* Subtle Top-Right Honesty Badge */}
      <div
        style={{
          position: "absolute",
          top: 38,
          right: 48,
          background: "rgba(5, 12, 16, 0.78)",
          border: "1px solid rgba(255,255,255,0.20)",
          borderRadius: 999,
          padding: "10px 22px",
          fontSize: 21,
          fontWeight: 800,
          color: "#cbd5e1",
          letterSpacing: "0.06em",
        }}
      >
        {c.demoBadge}
      </div>

      {/* Bottom-Left Safe-Zone Caption (never blocks the pouch or ball!) */}
      <div
        style={{
          position: "absolute",
          left: 56,
          bottom: 44,
          background: "rgba(5, 12, 16, 0.80)",
          borderLeft: "5px solid #10b981",
          borderRadius: 14,
          padding: "16px 28px",
          fontSize: 30,
          fontWeight: 800,
          color: "#f8fafc",
        }}
      >
        {caption}
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4A (735..810): Zero-Support PEI Build Plate
 * ========================================================================= */
function ActBuildPlate({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..75 (2.5s)
  const c = COPY[lang];
  const inOp = interpolate(f, [0, 8], [0, 1], CLAMP);
  const outOp = interpolate(f, [67, 75], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 75], [1.02, 1.10], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 44%, #f8fafc 0%, #e5ecf4 65%, #d3dfeb 100%)",
        opacity: inOp * outOp,
        fontFamily: FONT_UI,
      }}
    >
      <Img
        src={MEDIA.plate}
        style={{
          position: "absolute",
          left: 260,
          top: 30,
          width: 1400,
          height: 820,
          objectFit: "contain",
          transform: `scale(${scale})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 84,
          right: 84,
          bottom: 52,
          background: "rgba(7, 16, 20, 0.94)",
          border: "1px solid rgba(52, 211, 153, 0.45)",
          borderRadius: 22,
          padding: "26px 38px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 24,
        }}
      >
        <div>
          <div style={{ fontSize: 20, fontWeight: 800, color: "#34d399", letterSpacing: "0.14em" }}>
            {c.plateKicker}
          </div>
          <div style={{ fontSize: 42, fontWeight: 900, color: "#ffffff", marginTop: 4 }}>
            {c.plateTitle}
          </div>
        </div>
        <div style={{ display: "flex", gap: 14 }}>
          {c.platePills.map((p, i) => (
            <div
              key={i}
              style={{
                background: i === 0 ? "#10b981" : "rgba(255,255,255,0.10)",
                color: i === 0 ? "#050c10" : "#f8fafc",
                fontSize: 23,
                fontWeight: 800,
                padding: "12px 20px",
                borderRadius: 12,
                whiteSpace: "nowrap",
              }}
            >
              {p}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4B (810..855): Interactive 3D Browser Demo Showcase
 * ========================================================================= */
function ActWebDemo({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..45 (1.5s)
  const c = COPY[lang];
  const inOp = interpolate(f, [0, 7], [0, 1], CLAMP);
  const outOp = interpolate(f, [38, 45], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 45], [0.97, 1.03], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill style={{ opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <DraftingBackdrop />
      <div
        style={{
          position: "absolute",
          left: 280,
          right: 280,
          top: 46,
          height: 850,
          borderRadius: 22,
          overflow: "hidden",
          border: "2px solid rgba(52, 211, 153, 0.50)",
          background: "#091318",
          transform: `scale(${scale})`,
        }}
      >
        <Img
          src={lang === "zh" ? MEDIA.webZh : MEDIA.webEn}
          style={{ width: "100%", height: "100%", objectFit: "contain" }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          left: 110,
          right: 110,
          bottom: 44,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div>
          <span style={{ fontSize: 21, fontWeight: 800, color: "#34d399", letterSpacing: "0.14em" }}>
            {c.webKicker}
          </span>
          <span style={{ fontSize: 34, fontWeight: 900, color: "#ffffff", marginLeft: 24 }}>
            {c.webTitle}
          </span>
        </div>
        <div style={{ fontSize: 24, color: "#cbd5e1", fontWeight: 600 }}>{c.webSub}</div>
      </div>
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4C (855..960): Silence Before the Name -> VIBE MAKING End Card
 * ========================================================================= */
function ActEndCard({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..105 (3.5s)
  const c = COPY[lang];
  // Silence holds 0..6, then crisp snap lock at f=7 (28.72s!)
  const snap = interpolate(f, [6, 16], [0, 1], { ...CLAMP, easing: OUT });
  const titleScale = interpolate(f, [6, 16], [0.92, 1.0], { ...CLAMP, easing: OUT });
  const repoIn = interpolate(f, [18, 30], [0, 1], { ...CLAMP, easing: OUT });
  const repoY = interpolate(f, [18, 30], [22, 0], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill
      style={{
        fontFamily: FONT_UI,
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <DraftingBackdrop pulse={0.4} />
      <div
        style={{
          position: "relative",
          textAlign: "center",
          width: 1620,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
        }}
      >
        <div
          style={{
            fontSize: 28,
            fontWeight: 800,
            letterSpacing: "0.22em",
            color: "#34d399",
            opacity: snap,
          }}
        >
          {c.endKicker}
        </div>
        <div
          style={{
            fontSize: 132,
            fontWeight: 900,
            letterSpacing: "0.04em",
            color: "#ffffff",
            marginTop: 18,
            lineHeight: 0.96,
            opacity: snap,
            transform: `scale(${titleScale})`,
          }}
        >
          {c.endTitle}
        </div>
        <div
          style={{
            fontSize: 36,
            fontWeight: 600,
            color: "#cbd5e1",
            marginTop: 26,
            opacity: repoIn,
            transform: `translateY(${repoY}px)`,
          }}
        >
          {c.endSub}
        </div>
        <div
          style={{
            marginTop: 44,
            background: "rgba(16, 185, 129, 0.16)",
            border: "2px solid #10b981",
            borderRadius: 999,
            padding: "20px 44px",
            fontFamily: FONT_MONO,
            fontSize: 34,
            fontWeight: 800,
            color: "#6ee7b7",
            opacity: repoIn,
            transform: `translateY(${repoY}px)`,
          }}
        >
          {c.endRepo}
        </div>
        <div
          style={{
            marginTop: 44,
            fontSize: 23,
            fontWeight: 600,
            color: "#94a3b8",
            opacity: interpolate(f, [28, 42], [0, 1], CLAMP),
          }}
        >
          {c.endFoot}
        </div>
      </div>
    </AbsoluteFill>
  );
}

function VibeMakingFilm({ lang }: { lang: Lang }) {
  return (
    <AbsoluteFill style={{ backgroundColor: "#050c10" }}>
      <Audio src={MEDIA.sound} />
      <Sequence from={0} durationInFrames={90}>
        <ActPrompt lang={lang} />
      </Sequence>
      <Sequence from={90} durationInFrames={60}>
        <ActExploded lang={lang} />
      </Sequence>
      <Sequence from={150} durationInFrames={90}>
        <ActAudit lang={lang} />
      </Sequence>
      <Sequence from={240} durationInFrames={105}>
        <ActShrink lang={lang} />
      </Sequence>
      <Sequence from={345} durationInFrames={105}>
        <ActMacroHonesty lang={lang} />
      </Sequence>
      <Sequence from={450} durationInFrames={285}>
        <ActHeroAction lang={lang} />
      </Sequence>
      <Sequence from={735} durationInFrames={75}>
        <ActBuildPlate lang={lang} />
      </Sequence>
      <Sequence from={810} durationInFrames={45}>
        <ActWebDemo lang={lang} />
      </Sequence>
      <Sequence from={855} durationInFrames={105}>
        <ActEndCard lang={lang} />
      </Sequence>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <>
    <Composition
      id="vibe-zh"
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={960}
      component={() => <VibeMakingFilm lang="zh" />}
    />
    <Composition
      id="vibe-en"
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={960}
      component={() => <VibeMakingFilm lang="en" />}
    />
  </>
));
