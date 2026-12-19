import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { BAND, mono, Theme } from "./theme";

// Background, an optional title and the required source line around the content band.
// layout "band" (default): title at the top of the band, source at its foot, so the band can also be cropped into a split layout.
// layout "house" (the ScaleUp cards): bold title near the top with a small caps mono subtitle, the content band shrunk into the middle
// (420-1220 px), the caption lane left free at ~71%, and the source line at the foot of the frame (~88%).
export const Frame: React.FC<{ theme: Theme; title?: string; source?: string; children: React.ReactNode }> = ({ theme, title, source, children }) => {
  const frame = useCurrentFrame();
  const fade = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const srcFade = interpolate(frame, [10, 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const house = theme.layout === "house";
  const s = 800 / 960;   // house: band 480-1440 -> 420-1220
  return (
    <AbsoluteFill style={{ backgroundColor: theme.bg, color: theme.fg, fontFamily: theme.serif ? 'Georgia, "Times New Roman", serif' : theme.font }}>
      {title ? <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: house ? 230 : BAND.top + 20, textAlign: "center", fontSize: house ? 54 : 58, fontWeight: 800, lineHeight: 1.12, letterSpacing: house ? -0.5 : 0, opacity: fade }}>{title}</div> : null}
      {house && theme.subtitle ? <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: 306, textAlign: "center", fontSize: 22, fontFamily: mono, letterSpacing: 3, textTransform: "uppercase", color: theme.muted, opacity: fade }}>{theme.subtitle}</div> : null}
      {house ? <AbsoluteFill style={{ transform: `translateY(${420 - 480 * s}px) scale(${s})`, transformOrigin: "50% 0" }}>{children}</AbsoluteFill> : children}
      {source ? <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: house ? 1690 : BAND.bottom - 70, textAlign: house ? "left" : "center", fontSize: house ? 22 : 28, lineHeight: 1.35, fontFamily: mono, color: theme.muted, opacity: srcFade }}>{source}</div> : null}
    </AbsoluteFill>
  );
};
export const ease = Easing.out(Easing.cubic);
