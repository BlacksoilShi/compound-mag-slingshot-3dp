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
  video3d: staticFile("v3_cinema_3d.mp4"),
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

const BEATS_3D: Record<Lang, Beat[]> = {
  zh: [
    { from: 0,   to: 148, code: "01", title: "快速试射 · 勾扳机一步上弹击靶", accent: "#f97316" },
    { from: 150, to: 244, code: "02", title: "连续发射 · 7 发弹夹快速衔接", accent: "#f97316" },
    { from: 246, to: 328, code: "03", title: "靶面特写 · 泥丸击靶与靶盘回摆", accent: "#f97316" },
    { from: 332, to: 400, code: "04", title: "慢速拆分 · 7 发弹夹与燕尾底盖", accent: "#38bdf8" },
    { from: 402, to: 470, code: "05", title: "慢速拆分 · 紧凑弓头与 Ø17.6mm 小轮", accent: "#10b981" },
    { from: 472, to: 568, code: "06", title: "慢速拆分 · 握把壳体与内部双弓簧扳机", accent: "#10b981" },
    { from: 572, to: 656, code: "07", title: "稳镜组装 · 对扣握把与 6×M3 螺丝", accent: "#10b981" },
    { from: 658, to: 754, code: "08", title: "稳镜组装 · 弓头、小轮轴承与顶兜", accent: "#10b981" },
    { from: 756, to: 824, code: "09", title: "透视上夹 · 满载弹夹滑入咔嗒锁死", accent: "#38bdf8" },
  ],
  en: [
    { from: 0,   to: 148, code: "01", title: "Rapid Test Fire · 1-Step Feed & Launch", accent: "#f97316" },
    { from: 150, to: 244, code: "02", title: "Continuous Fire · 7-Round Mag Cadence", accent: "#f97316" },
    { from: 246, to: 328, code: "03", title: "Impact Close-Up · Clay Shatter & Recoil", accent: "#f97316" },
    { from: 332, to: 400, code: "04", title: "Disassembly · 7-Rd Mag & Dovetail Base", accent: "#38bdf8" },
    { from: 402, to: 470, code: "05", title: "Disassembly · Compact Fork & Ø17.6mm Cams", accent: "#10b981" },
    { from: 472, to: 568, code: "06", title: "Disassembly · Clamshell Grip & Bow Trigger", accent: "#10b981" },
    { from: 572, to: 656, code: "07", title: "Reassembly · Grip Core & 6×M3 Bolts", accent: "#10b981" },
    { from: 658, to: 754, code: "08", title: "Reassembly · Fork, Flush Rollers & Pouch", accent: "#10b981" },
    { from: 756, to: 824, code: "09", title: "X-Ray Lock · 7-Round Magazine Seated", accent: "#38bdf8" },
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
      <span style={{ fontFamily: FONT_MONO, fontSize: 42, fontWeight: 900, color: accent, lineHeight: 1.0 }}>
        {code}
      </span>
      <span style={{ fontSize: 42, fontWeight: 800, color: "#ffffff", lineHeight: 1.08, whiteSpace: "nowrap" }}>
        {title}
      </span>
    </div>
  );
}

/* =========================================================================
 * ACTS 1-3 (0..825 | 0.0s–27.5s): Pure 3D Rapid Shooting -> Slow Disassembly -> Slow Reassembly
 * ========================================================================= */
function Pure3DActs({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const list = BEATS_3D[lang];
  const cur = list.find((b) => f >= b.from && f <= b.to) || list[list.length - 1];
  const enter = interpolate(f, [cur.from, cur.from + 9], [0, 1], { ...CLAMP, easing: OUT });
  const exit = interpolate(f, [cur.to - 7, cur.to], [1, 0], CLAMP);
  const y = interpolate(f, [cur.from, cur.from + 9], [14, 0], { ...CLAMP, easing: OUT });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040a0e", fontFamily: FONT_UI }}>
      <Video src={MEDIA.video3d} muted style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }} />
      <ChapterBar code={cur.code} title={cur.title} accent={cur.accent} op={enter * exit} y={y} />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4A (825..909 | 27.5s–30.3s): 3D Printing Engineering Cutaway Blueprint
 * ========================================================================= */
function ActBlueprintCutaway({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..84
  const inOp = interpolate(f, [0, 10], [0, 1], CLAMP);
  const outOp = interpolate(f, [74, 84], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 84], [1.02, 1.10], { ...CLAMP, easing: OUT });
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
      <ChapterBar code="10" title={title} accent="#34d399" op={inOp * outOp} y={0} />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4B (909..993 | 30.3s–33.1s): Zero-Support 14-Part PEI Build Plate (A1 Mini Ready!)
 * ========================================================================= */
function ActBuildPlate({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..84
  const inOp = interpolate(f, [0, 10], [0, 1], CLAMP);
  const outOp = interpolate(f, [74, 84], [1, 0], CLAMP);
  const scale = interpolate(f, [0, 84], [1.01, 1.09], { ...CLAMP, easing: OUT });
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
      <ChapterBar code="11" title={title} accent="#10b981" op={inOp * outOp} y={0} />
    </AbsoluteFill>
  );
}

/* =========================================================================
 * ACT 4C (993..1080 | 33.1s–36.0s): Clean Open-Source End Card
 * ========================================================================= */
function ActEndCard({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..87
  const op = interpolate(f, [0, 14], [0, 1], { ...CLAMP, easing: OUT });
  const ty = interpolate(f, [0, 14], [22, 0], { ...CLAMP, easing: OUT });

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

function CinemaFilmV3({ lang }: { lang: Lang }) {
  const f = useCurrentFrame();
  const prog = interpolate(f, [0, 1079], [0, 100], CLAMP);

  return (
    <AbsoluteFill style={{ backgroundColor: "#040a0e" }}>
      <Sequence from={0} durationInFrames={825}>
        <Pure3DActs lang={lang} />
      </Sequence>
      <Sequence from={825} durationInFrames={84}>
        <ActBlueprintCutaway lang={lang} />
      </Sequence>
      <Sequence from={909} durationInFrames={84}>
        <ActBuildPlate lang={lang} />
      </Sequence>
      <Sequence from={993} durationInFrames={87}>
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
    <Composition id="v3-zh" width={1920} height={1080} fps={30} durationInFrames={1080} component={() => <CinemaFilmV3 lang="zh" />} />
    <Composition id="v3-en" width={1920} height={1080} fps={30} durationInFrames={1080} component={() => <CinemaFilmV3 lang="en" />} />
  </>
));
