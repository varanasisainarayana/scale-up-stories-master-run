import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, fmt, withTheme, Theme } from "./theme";

export type BarGrowthProps = { title: string; unit: string; items: { label: string; value: number }[]; tone: "growth" | "decline" | "neutral"; decimals?: number; source: string; theme?: Partial<Theme>; seconds?: number };

// Vertical bars that always start at ZERO (no truncated axes), each labelled with its exact value. Tone only sets the colour.
export const BarGrowth = ({ title, unit, items, tone, decimals = 0, source, theme }: BarGrowthProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const max = Math.max(...items.map((i) => i.value), 1);
  const chartH = 560, baseY = BAND.top + 150 + chartH + 90;
  const n = items.length, gap = 28, bw = Math.min(190, (BAND.right - BAND.left - gap * (n - 1)) / n);
  const total = n * bw + (n - 1) * gap, x0 = 540 - total / 2;
  const colour = tone === "decline" ? t.negative : tone === "growth" ? t.positive : t.accent;
  return (
    <Frame theme={t} title={title} source={source}>
      <div style={{ position: "absolute", left: BAND.left, top: BAND.top + 120, fontSize: 28, color: t.muted }}>{unit}</div>
      <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: baseY, height: 3, backgroundColor: t.muted, opacity: 0.6 }} />
      {items.map((it, i) => {
        const start = 6 + i * 7;
        const k = interpolate(frame, [start, start + 0.9 * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const h = (it.value / max) * chartH * k;
        return (
          <div key={it.label}>
            <div style={{ position: "absolute", left: x0 + i * (bw + gap), top: baseY - h, width: bw, height: h, backgroundColor: i === n - 1 ? colour : t.panel === t.bg ? t.muted : "#4A4F55", borderRadius: 6 }} />
            <div style={{ position: "absolute", left: x0 + i * (bw + gap) - 20, width: bw + 40, top: baseY - h - 56, textAlign: "center", fontSize: 40, fontWeight: 800, fontVariantNumeric: "tabular-nums", opacity: k }}>{fmt(it.value * k, decimals)}</div>
            <div style={{ position: "absolute", left: x0 + i * (bw + gap) - 20, width: bw + 40, top: baseY + 14, textAlign: "center", fontSize: 30, color: t.muted }}>{it.label}</div>
          </div>
        );
      })}
    </Frame>
  );
};
