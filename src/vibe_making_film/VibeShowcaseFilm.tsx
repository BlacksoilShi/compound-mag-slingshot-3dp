import {
  AbsoluteFill,
  Composition,
  Easing,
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

const VIDEO_SRC = staticFile("showcase_3d_master.mp4");

type Lang = "zh" | "en";

interface Beat {
  from: number;
  to: number;
  code: string;
  title: string;
  accent: string;
}

const BEATS: Record<Lang, Beat[]> = {
  zh: [
    { from: 0,   to: 118, code: "01", title: "3D 爆炸拆分 · 14 件零支撑结构", accent: "#10b981" },
    { from: 120, to: 218, code: "02", title: "握把对扣 · 6×M3 螺丝与扳机组装", accent: "#f97316" },
    { from: 220, to: 382, code: "03", title: "紧凑弓头 · Ø17.6mm 齐平小轮组装", accent: "#10b981" },
    { from: 385, to: 540, code: "04", title: "7 发空心弹夹组装 · 逐发装弹", accent: "#38bdf8" },
    { from: 542, to: 590, code: "05", title: "X 光透视 · 勾扳机一步上弹", accent: "#10b981" },
    { from: 592, to: 682, code: "06", title: "模拟射击 · 满弓拉射命中靶心", accent: "#f97316" },
    { from: 684, to: 785, code: "07", title: "连发续弹 · 第二发快速击靶", accent: "#f97316" },
    { from: 787, to: 840, code: "08", title: "侧键退夹 · 全套图纸开源", accent: "#10b981" },
  ],
  en: [
    { from: 0,   to: 118, code: "01", title: "3D Disassembly · 14 Zero-Support Parts", accent: "#10b981" },
    { from: 120, to: 218, code: "02", title: "Grip Clamshell · 6×M3 Bolts & Trigger", accent: "#f97316" },
    { from: 220, to: 382, code: "03", title: "Compact Fork · Ø17.6mm Flush Rollers", accent: "#10b981" },
    { from: 385, to: 540, code: "04", title: "7-Round Magazine · Spring & Ball Load", accent: "#38bdf8" },
    { from: 542, to: 590, code: "05", title: "X-Ray View · 1-Step Trigger Pop-Up", accent: "#10b981" },
    { from: 592, to: 682, code: "06", title: "Simulated Shot #1 · Bullseye Impact", accent: "#f97316" },
    { from: 684, to: 785, code: "07", title: "Rapid Follow-Up · Second Hit", accent: "#f97316" },
    { from: 787, to: 840, code: "08", title: "Tactical Mag Drop · Open-Source v2.0", accent: "#10b981" },
  ],
};

function Pure3DShowcase({ lang }: { lang: Lang }) {
  const f = useCurrentFrame(); // 0..839 (28.0s @ 30fps)
  const list = BEATS[lang];
  const cur = list.find((b) => f >= b.from && f <= b.to) || list[list.length - 1];

  const enter = interpolate(f, [cur.from, cur.from + 9], [0, 1], { ...CLAMP, easing: OUT });
  const exit = interpolate(f, [cur.to - 7, cur.to], [1, 0], CLAMP);
  const hudOp = enter * exit;
  const hudY = interpolate(f, [cur.from, cur.from + 9], [14, 0], { ...CLAMP, easing: OUT });
  const prog = interpolate(f, [0, 839], [0, 100], CLAMP);

  return (
    <AbsoluteFill style={{ backgroundColor: "#040a0e", fontFamily: FONT_UI }}>
      {/* 100% Full-Screen 1920x1080 3D Disassembly, Assembly & Simulated Shooting Video */}
      <Video
        src={VIDEO_SRC}
        muted
        style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }}
      />

      {/* Clean Single-Line Editorial Chapter Tag — strictly inside mobile safe area (bottom 132px clear) & >=42px readable! */}
      <div
        style={{
          position: "absolute",
          left: 64,
          bottom: 132,
          opacity: hudOp,
          transform: `translateY(${hudY}px)`,
          display: "flex",
          alignItems: "center",
          gap: 20,
          background: "rgba(5, 12, 16, 0.80)",
          borderLeft: `6px solid ${cur.accent}`,
          borderRadius: 16,
          padding: "16px 32px",
        }}
      >
        <span
          style={{
            fontFamily: FONT_MONO,
            fontSize: 42,
            fontWeight: 900,
            color: cur.accent,
            lineHeight: 1.0,
          }}
        >
          {cur.code}
        </span>
        <span
          style={{
            fontSize: 42,
            fontWeight: 800,
            color: "#ffffff",
            lineHeight: 1.08,
            whiteSpace: "nowrap",
          }}
        >
          {cur.title}
        </span>
      </div>

      {/* Hairline Bottom Progress Indicator */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 5,
          background: "rgba(255,255,255,0.10)",
        }}
      >
        <div
          style={{
            width: `${prog}%`,
            height: "100%",
            background: cur.accent,
          }}
        />
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <>
    <Composition
      id="showcase-zh"
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={840}
      component={() => <Pure3DShowcase lang="zh" />}
    />
    <Composition
      id="showcase-en"
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={840}
      component={() => <Pure3DShowcase lang="en" />}
    />
  </>
));
