import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, withTheme, Theme } from "./theme";

export type TimelineProps = { title: string; items: { date: string; text: string }[]; source: string; theme?: Partial<Theme>; seconds?: number };

// 2-6 dated milestones on a vertical line, revealed in order. Every date and line comes from the script or a cited source.
export const Timeline = ({ title, items, source, theme }: TimelineProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const n = items.length, top = BAND.top + 170, step = Math.min(150, 640 / Math.max(1, n - 1));
  const lineK = interpolate(frame, [4, 4 + (n * 0.5) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Frame theme={t} title={title} source={source}>
      <div style={{ position: "absolute", left: 290, top: top + 18, width: 6, height: (n - 1) * step * lineK, backgroundColor: t.muted }} />
      {items.map((it, i) => {
        const k = interpolate(frame, [6 + i * 0.5 * fps, 6 + i * 0.5 * fps + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const y = top + i * step;
        return (
          <div key={i} style={{ opacity: k, translate: `0px ${(1 - k) * 24}px` }}>
            <div style={{ position: "absolute", left: BAND.left, width: 170, top: y, textAlign: "right", fontSize: 40, fontWeight: 900, color: t.accent }}>{it.date}</div>
            <div style={{ position: "absolute", left: 280, top: y + 8, width: 26, height: 26, borderRadius: 13, backgroundColor: i === n - 1 ? t.accent : t.fg }} />
            <div style={{ position: "absolute", left: 340, right: 1080 - BAND.right, top: y - 2, fontSize: 38, lineHeight: 1.15 }}>{it.text}</div>
          </div>
        );
      })}
    </Frame>
  );
};
