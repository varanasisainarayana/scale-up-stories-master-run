import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, withTheme, Theme } from "./theme";

export type FlowProps = { title: string; steps: { label: string; detail?: string }[]; source?: string; theme?: Partial<Theme>; seconds?: number };

// 3-5 steps for a business model or process: boxes joined by arrows, revealed in order. Concept only: no invented figures.
export const Flow = ({ title, steps, source, theme }: FlowProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const n = steps.length, top = BAND.top + 170, boxH = n <= 4 ? 130 : 105, gap = n <= 4 ? 60 : 38;
  return (
    <Frame theme={t} title={title} source={source}>
      {steps.map((s, i) => {
        const k = interpolate(frame, [6 + i * 0.45 * fps, 6 + i * 0.45 * fps + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const y = top + i * (boxH + gap);
        return (
          <div key={i} style={{ opacity: k, translate: `0px ${(1 - k) * 20}px` }}>
            <div style={{ position: "absolute", left: 130, right: 130, top: y, height: boxH, backgroundColor: t.panel, border: `3px solid ${i === n - 1 ? t.accent : "#3A3F45"}`, borderRadius: 14, display: "flex", alignItems: "center", paddingLeft: 36 }}>
              <div style={{ fontSize: 46, fontWeight: 900, color: t.accent, width: 64 }}>{i + 1}</div>
              <div><div style={{ fontSize: 42, fontWeight: 800 }}>{s.label}</div>{s.detail ? <div style={{ fontSize: 28, color: t.muted, marginTop: 4 }}>{s.detail}</div> : null}</div>
            </div>
            {i < n - 1 ? <div style={{ position: "absolute", left: 540 - 14, top: y + boxH + 6, fontSize: 36, color: t.muted }}>{"\u25BC"}</div> : null}
          </div>
        );
      })}
    </Frame>
  );
};
