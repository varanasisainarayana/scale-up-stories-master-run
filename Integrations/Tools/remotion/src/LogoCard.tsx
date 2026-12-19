import { CanvasImage, Easing, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Frame } from "./Frame";
import { BAND, withTheme, Theme } from "./theme";

export type LogoCardProps = { name: string; logo: string; word?: string; wordColor?: string; source?: string; theme?: Partial<Theme>; seconds?: number };

// A company shown by its logo and name only: no tag, badge or label. `logo` is a file name in public/ (render_graphic.py copies it there).
export const LogoCard = ({ name, logo, word, wordColor, source, theme }: LogoCardProps) => {
  const frame = useCurrentFrame();
  const t = withTheme(theme);
  const rise = interpolate(frame, [0, 14], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <Frame theme={t} source={source}>
      {logo ? <CanvasImage src={staticFile(logo)} style={{ position: "absolute", left: 220, top: BAND.top + 40, width: 640, height: 520, objectFit: "contain", opacity: rise, scale: interpolate(frame, [0, 14], [0.92, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) }} /> : null}
      <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: BAND.top + 600, textAlign: "center", fontSize: 88, fontWeight: 800, color: word ? (wordColor || t.accent) : t.fg, letterSpacing: word ? 1 : 0, opacity: interpolate(frame, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{word || name}</div>
      {word ? null : <div style={{ position: "absolute", left: 360, top: BAND.top + 720, height: 12, backgroundColor: t.accent, width: interpolate(frame, [6, 26], [0, 360], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) }} />}
    </Frame>
  );
};
