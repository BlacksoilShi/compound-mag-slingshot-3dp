import {
  AbsoluteFill,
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

const FONT_UI = "'Hiragino Sans GB', 'STHeiti', 'Helvetica Neue', sans-serif";
const FONT_MONO = "'Menlo', 'Hiragino Sans GB', monospace";

const MEDIA = {
  video3d: staticFile("v4_cinema_3d.mp4"),
  cutZh: staticFile("bp_cutaway_zh.png"),
  cutEn: staticFile("bp_cutaway_en.png"),
  plateZh: staticFile("bp_plate_zh.png"),
  plateEn: staticFile("bp_plate_en.png"),
};

type Lang = "zh" | "en";

interface Beat {
  from: number;
  to: number;
  code: string;
  title: string;
  accent: string;
}

// Calm, unhurried chapter markers — ONLY 5 markers across 29s of 3D footage (ZERO choppy badge flashing!)
const BEATS_3D: Record<Lang, Beat[]> = {
  zh: [
    { from: 0,   to: 128, code: "01", title: "快速连射 · 三发连打靶心", accent: "#f97316" },
    { from: 130, to: 223, code: "02", title: "出膛特写 · 齐平小轮与弹丸迸发", accent: "#f97316" },
    { from: 225, to: 328, code: "03", title: "击靶特写 · 泥丸炸裂与钢靶猛摆", accent: "#f97316" },
    { from: 332, to: 628, code: "04", title: "一镜慢拆 · 弹夹 → 弓头小轮 → 握把内构", accent: "#38bdf8" },
    { from: 632, to: 868, code: "05", title: "一镜装回 · 逐件锁紧与透视上夹", accent: "#34d399" },
  ],
  en: [
    { from: 0,   to: 128, code: "01", title: "Rapid Fire · 3-Shot Bullseye Cadence", accent: "#f97316" },
    { from: 130, to: 223, code: "02", title: "Muzzle Close-Up · Flush Cams & Launch", accent: "#f97316" },
    { from: 225, to: 328, code: "03", title: "Impact Close-Up · Clay Shatter & Recoil", accent: "#f97316" },
    { from: 332, to: 628, code: "04", title: "One-Take Teardown · Mag, Fork & Grip", accent: "#38bdf8" },
    { from: 632, to: 868, code: "05", title: "One-Take Assembly · Bolts & X-Ray Lock", accent: "#34d399" },
  ],
};

function ChapterBar({ code, title, accent, op, y }: { code: string; title: string; accent: string; op: number; y: number }) {
  return (
    <div
      style={{
        position: "absolute",
        left: 64,
        bottom: 132,
        opacity: op,
        transform: `translateY(${y}px)`,
        display: "flex",
        alignItems: "center",
        gap: 20,
        background: "rgba(5, 12, 16, 0.84)",
        borderLeft: `6px solid ${accent}`,
        borderRadius: 16,
        padding: "16px 32px",
      }}
    >
      <span style={{ fontFamily: FONT_MONO, fontSize: 52, fontWeight: 900, color: accent, lineHeight: 1.0 }}>
        {code}
      </span>
      <span style={{ fontSize: 52, fontWeight: 800, color: "#ffffff", lineHeight: 1.08, whiteSpace: "nowrap" }}>
        {title}
      </span>
    </div>
  );
}

/* =========================================================================
 * ACTS 1-3 (0..870 | 0.0s–29.0s): High-Impact Shooting + 18s Unbroken Single-Take Teardown/Reassembly
 * ========================================================================= */
function Pure3DActs({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const list = BEATS_3D[lang];
  const cur = list.find((b) => f >= b.from && f <= b.to) || list[list.length - 1];
  const enter = interpolate(f, [cur.from, cur.from + 9], [0, 1], { ...CLAMP, easing: OUT });
  const exit = interpolate(f, [cur.to - 7, cur.to], [1, 0], CLAMP);
  const y = interpolate(f, [cur.from, cur.from + 9], [12, 0], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040a0e", fontFamily: FONT_UI }}>
      <Video src={MEDIA.video3d} muted style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }} />
      <ChapterBar code={cur.code} title={cur.title} accent={cur.accent} op={enter * exit} y={y} />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4A (870..966 | 29.0s–32.2s): 3D Printing Engineering Cutaway Blueprint
 * ========================================================================= */
function ActBlueprintCutaway({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..96
  const inOp = interpolate(f, [0, 10], [0, 1], CLAMP);
  const outOp = interpolate(f, [86, 96], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 96], [1.01, 1.07], { ...CLAMP, easing: OUT });
  const title = lang === "zh" ? "3D 打印工程图纸 · 全件结构与实测间隙" : "3D-Print Blueprint · Cutaway & Clearances";

  return (
    <AbsoluteFill style={{ backgroundColor: "#edf2f7", opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <Img
        src={lang === "zh" ? MEDIA.cutZh : MEDIA.cutEn}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "contain",
          transform: `scale(${scale})`,
        }}
      />
      <ChapterBar code="06" title={title} accent="#34d399" op={inOp * outOp} y={0} />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4B (966..1062 | 32.2s–35.4s): Zero-Support 14-Part PEI Build Plate (A1 Mini Ready!)
 * ========================================================================= */
function ActBuildPlate({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..96
  const inOp = interpolate(f, [0, 10], [0, 1], CLAMP);
  const outOp = interpolate(f, [86, 96], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 96], [1.01, 1.07], { ...CLAMP, easing: OUT });
  const title = lang === "zh" ? "零支撑整盘摆放 · 适配 A1 Mini 直接开打" : "Zero-Support Build Plate · A1 Mini Ready";

  return (
    <AbsoluteFill style={{ backgroundColor: "#edf2f7", opacity: inOp * outOp, fontFamily: FONT_UI }}>
      <Img
        src={lang === "zh" ? MEDIA.plateZh : MEDIA.plateEn}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "contain",
          transform: `scale(${scale})`,
        }}
      />
      <ChapterBar code="07" title={title} accent="#34d399" op={inOp * outOp} y={0} />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4C (1062..1140 | 35.4s–38.0s): Clean Open-Source End Card
 * ========================================================================= */
function ActEndCard({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..78
  const op = interpolate(f, [0, 12], [0, 1], { ...CLAMP, easing: OUT });
  const ty = interpolate(f, [0, 12], [18, 0], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(ellipse 75% 70% at 50% 42%, #132932 0%, #09151a 60%, #040a0e 100%)",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: FONT_UI,
        opacity: op,
      }}
    >
      <div
        style={{
          textAlign: "center",
          width: 1620,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `translateY(${ty}px)`,
        }}
      >
        <div style={{ fontSize: 44, fontWeight: 800, color: "#34d399", letterSpacing: "0.08em" }}>
          {lang === "zh" ? "14 件零支撑 STL · 3 盘 3MF · 双语图纸开源" : "14 ZERO-SUPPORT STLS · 3MFS · BILINGUAL BLUEPRINTS"}
        </div>
        <div style={{ fontSize: 88, fontWeight: 900, color: "#ffffff", marginTop: 22, lineHeight: 1.08 }}>
          {lang === "zh" ? "8mm 齐平小轮 · 弹夹供弹弹弓" : "Flush-Roller 8mm Mag Slingshot"}
        </div>
        <div
          style={{
            marginTop: 44,
            background: "rgba(16, 185, 129, 0.16)",
            border: "2px solid #10b981",
            borderRadius: 999,
            padding: "20px 48px",
            fontFamily: FONT_MONO,
            fontSize: 40,
            fontWeight: 800,
            color: "#6ee7b7",
          }}
        >
          github.com/BlacksoilShi/compound-mag-slingshot-3dp
        </div>
        <div style={{ marginTop: 38, fontSize: 40, fontWeight: 600, color: "#94a3b8" }}>
          {lang === "zh" ? "3D 动作模拟 · 实件仅限轻质塑料/打印/软泥练习丸" : "3D Simulation · Lightweight Toy / Printed / Clay Balls Only"}
        </div>
      </div>
    </AbsoluteFill>
  );
}

function CinemaFilmV4({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const prog = interpolate(f, [0, 1139], [0, 100], CLAMP);

  return (
    <AbsoluteFill style={{ backgroundColor: "#040a0e" }}>
      <Sequence from={0} durationInFrames={870}>
        <Pure3DActs lang={lang} />
      </Sequence>
      <Sequence from={870} durationInFrames={96}>
        <ActBlueprintCutaway lang={lang} />
      </Sequence>
      <Sequence from={966} durationInFrames={96}>
        <ActBuildPlate lang={lang} />
      </Sequence>
      <Sequence from={1062} durationInFrames={78}>
        <ActEndCard lang={lang} />
      </Sequence>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 5, background: "rgba(255,255,255,0.10)" }}>
        <div style={{ width: `${prog}%`, height: "100%", background: "#10b981" }} />
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <>
    <Composition id="v4-zh" width={1920} height={1080} fps={30} durationInFrames={1140} component={() => <CinemaFilmV4 lang="zh" />} />
    <Composition id="v4-en" width={1920} height={1080} fps={30} durationInFrames={1140} component={() => <CinemaFilmV4 lang="en" />} />
  </>
));
