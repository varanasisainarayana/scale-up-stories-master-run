import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, fmt, withTheme, Theme } from "./theme";

export type ComparisonProps = { title: string; unit: string; a: { label: string; value: number }; b: { label: string; value: number }; decimals?: number; source: string; theme?: Partial<Theme>; seconds?: number };

// Two values in the same unit as horizontal bars from zero, drawn to the same scale. No "vs" drama, just the numbers.
export const Comparison = ({ title, unit, a, b, decimals = 0, source, theme }: ComparisonProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const max = Math.max(a.value, b.value, 1);
  const row = (it: { label: string; value: number }, y: number, col: string, delay: number) => {
    const k = interpolate(frame, [delay, delay + 1.0 * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const w = (it.value / max) * 720 * k;
    return (
      <div>
        <div style={{ position: "absolute", left: BAND.left + 20, top: y, fontSize: 44, fontWeight: 800 }}>{it.label}</div>
        <div style={{ position: "absolute", left: BAND.left + 20, top: y + 70, width: w, height: 90, backgroundColor: col, borderRadius: 6 }} />
        <div style={{ position: "absolute", left: BAND.left + 20 + w + 20, top: y + 84, fontSize: 52, fontWeight: 900, fontVariantNumeric: "tabular-nums" }}>{fmt(it.value * k, decimals)}</div>
      </div>
    );
  };
  return (
    <Frame theme={t} title={title} source={source}>
      <div style={{ position: "absolute", left: BAND.left + 20, top: BAND.top + 150, fontSize: 28, color: t.muted }}>{unit}</div>
      {row(a, BAND.top + 210, "#6B7280", 8)}
      {row(b, BAND.top + 470, t.accent, 20)}
    </Frame>
  );
};
