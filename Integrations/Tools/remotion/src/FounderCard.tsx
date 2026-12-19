import { CanvasImage, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, withTheme, Theme } from "./theme";

export type FounderCardProps = { name: string; role: string; detail?: string; photo: string; credit: string; theme?: Partial<Theme>; seconds?: number };

// A real, licensed photo with a slow push-in, the name and a role line. The photo credit is mandatory and shown.
export const FounderCard = ({ name, role, detail, photo, credit, theme }: FounderCardProps) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = withTheme(theme);
  const k = interpolate(frame, [0, durationInFrames], [1, 1.07], { extrapolateRight: "clamp" });
  const rise = interpolate(frame, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <Frame theme={t} source={`Photo: ${credit}`}>
      {photo ? <div style={{ position: "absolute", left: 190, top: BAND.top + 40, width: 700, height: 560, overflow: "hidden", borderRadius: 10 }}><CanvasImage src={staticFile(photo)} style={{ width: 700, height: 560, objectFit: "cover", scale: k }} /></div> : null}
      <div style={{ position: "absolute", left: BAND.left, right: 1080 - BAND.right, top: BAND.top + 640, textAlign: "center", opacity: rise }}>
        <div style={{ fontSize: 66, fontWeight: 900 }}>{name}</div>
        <div style={{ fontSize: 38, color: t.accent, marginTop: 8, fontWeight: 700 }}>{role}</div>
        {detail ? <div style={{ fontSize: 32, color: t.muted, marginTop: 6 }}>{detail}</div> : null}
      </div>
    </Frame>
  );
};
