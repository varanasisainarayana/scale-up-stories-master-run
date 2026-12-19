import { Easing, interpolate, useCurrentFrame } from "remotion";
import { Frame } from "./Frame";
import { BAND, mono, withTheme, Theme } from "./theme";

export type MockPageProps = { url: string; title: string; rows: { label: string; value: string }[]; source: string; theme?: Partial<Theme>; seconds?: number };

// A drawn stand-in for a web page (title bar, address, rows with real figures). NOT a screenshot: no site's artwork or branding is copied.
export const MockPage = ({ url, title, rows, source, theme }: MockPageProps) => {
  const frame = useCurrentFrame();
  const t = withTheme(theme);
  return (
    <Frame theme={t} source={source}>
      <div style={{ position: "absolute", left: 70, right: 70, top: BAND.top + 40, borderRadius: 28, backgroundColor: "#1B1B1B", overflow: "hidden", opacity: interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" }) }}>
        <div style={{ height: 84, backgroundColor: "#262626", display: "flex", alignItems: "center", paddingLeft: 32, gap: 14 }}>
          {["#ff5f57", "#febc2e", "#28c840"].map((c) => <div key={c} style={{ width: 20, height: 20, borderRadius: 10, backgroundColor: c }} />)}
          <div style={{ marginLeft: 24, fontSize: 32, fontFamily: mono, opacity: 0.8 }}>{url}</div>
        </div>
        <div style={{ padding: "44px 56px 50px" }}>
          <div style={{ fontSize: 72, fontWeight: 900, marginBottom: 30 }}>{title}</div>
          {rows.map((r, i) => {
            const o = interpolate(frame, [16 + i * 10, 28 + i * 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
            return (
              <div key={r.label} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "26px 0", borderTop: "2px solid #333", fontSize: 50, opacity: o, translate: `0px ${(1 - o) * 30}px` }}>
                <span style={{ fontWeight: 700 }}>{r.label}</span><span style={{ fontWeight: 900, color: t.accent }}>{r.value}</span>
              </div>
            );
          })}
        </div>
      </div>
    </Frame>
  );
};
