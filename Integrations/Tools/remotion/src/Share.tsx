import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, fmt, withTheme, Theme } from "./theme";

export type ShareProps = { title: string; parts: { label: string; value: number }[]; other_label?: string; decimals?: number; source: string; theme?: Partial<Theme>; seconds?: number };

// A single 100% bar split into labelled parts. Parts must sum to <= 100; the remainder is drawn as "Other", never hidden.
export const Share = ({ title, parts, other_label = "Other", decimals = 0, source, theme }: ShareProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const sum = parts.reduce((s, p) => s + p.value, 0);
  const all = sum < 99.99 ? [...parts, { label: other_label, value: 100 - sum }] : parts;
  const palette = [t.accent, "#4DA3FF", "#B58CFF", "#3DDC84", "#FF9F43", "#6B7280"];
  const W = 840, k = interpolate(frame, [6, 6 + 1.2 * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  let x = 0;
  return (
    <Frame theme={t} title={title} source={source}>
      <div style={{ position: "absolute", left: 120, top: BAND.top + 260, width: W, height: 130, borderRadius: 8, overflow: "hidden", backgroundColor: t.panel }}>
        {all.map((p, i) => { const w = (p.value / 100) * W * k; const el = <div key={p.label} style={{ position: "absolute", left: x, top: 0, width: w, height: 130, backgroundColor: palette[i % palette.length], borderRight: `3px solid ${t.bg}` }} />; x += w; return el; })}
      </div>
      {all.map((p, i) => (
        <div key={p.label} style={{ position: "absolute", left: 120, top: BAND.top + 430 + i * 62, fontSize: 40, opacity: k }}>
          <span style={{ display: "inline-block", width: 26, height: 26, backgroundColor: palette[i % palette.length], marginRight: 18, borderRadius: 4 }} />
          <span style={{ fontWeight: 800 }}>{fmt(p.value * k, decimals)}%</span> <span style={{ color: t.muted }}>{p.label}</span>
        </div>
      ))}
    </Frame>
  );
};
