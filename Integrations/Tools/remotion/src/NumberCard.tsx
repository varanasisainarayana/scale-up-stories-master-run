import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, fmt, withTheme, Theme } from "./theme";

export type NumberCardProps = { title: string; prefix: string; value: number; decimals: number; suffix: string; caption?: string; source: string; theme?: Partial<Theme>; seconds?: number };

// One exact figure that counts up, with its meaning and its source. Numbers are text, never pictures.
export const NumberCard = ({ title, prefix, value, decimals, suffix, caption, source, theme }: NumberCardProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const shown = interpolate(frame, [0, 1.2 * fps], [0, value], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const text = `${prefix}${fmt(shown, decimals)}${suffix}`;
  const size = text.length <= 6 ? 250 : text.length <= 9 ? 190 : 140;
  return (
    <Frame theme={t} title={title} source={source}>
      <div style={{ position: "absolute", left: 40, right: 40, top: BAND.top + 250, textAlign: "center", fontSize: size, fontWeight: 900, letterSpacing: -4, fontVariantNumeric: "tabular-nums", scale: interpolate(frame, [0, 12], [0.92, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) }}>{text}</div>
      <div style={{ position: "absolute", left: 270, top: BAND.top + 250 + size * 1.05, height: 14, backgroundColor: t.accent, width: interpolate(frame, [0, 1.2 * fps], [0, 540], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) }} />
      {caption ? <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: BAND.top + 250 + size * 1.05 + 50, textAlign: "center", fontSize: 38, color: t.muted }}>{caption}</div> : null}
    </Frame>
  );
};
