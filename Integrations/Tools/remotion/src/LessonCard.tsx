import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, withTheme, Theme } from "./theme";

export type LessonCardProps = { text: string; emphasis?: string[]; label?: string; attribution?: string; theme?: Partial<Theme>; seconds?: number };

// The speaker's own sentence in large type with chosen words highlighted. `text` must be verbatim (or a faithful trim) from the clip.
export const LessonCard = ({ text, emphasis = [], label, attribution, theme }: LessonCardProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const words = text.split(/\s+/);
  const em = new Set(emphasis.map((e) => e.toLowerCase().replace(/[^\w%$]/g, "")));
  const per = Math.min(5, (1.4 * fps) / Math.max(1, words.length));
  return (
    <Frame theme={t} source={attribution}>
      {label ? <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: BAND.top + 150, textAlign: "center", fontSize: 34, letterSpacing: 6, color: t.accent, fontWeight: 800 }}>{label.toUpperCase()}</div> : null}
      <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: BAND.top + 230, textAlign: "center", fontSize: words.length > 18 ? 58 : 72, lineHeight: 1.18, fontWeight: 800 }}>
        {words.map((w, i) => {
          const k = interpolate(frame, [4 + i * per, 4 + i * per + 6], [0.15, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
          const hot = em.has(w.toLowerCase().replace(/[^\w%$]/g, ""));
          return <span key={i} style={{ opacity: k, color: hot ? t.accent : t.fg }}>{w}{" "}</span>;
        })}
      </div>
    </Frame>
  );
};
