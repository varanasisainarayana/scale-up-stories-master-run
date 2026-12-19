import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Frame } from "./Frame";
import { BAND, withTheme, Theme } from "./theme";

export type RouteMapProps = { title: string; places: { name: string; lat: number; lon: number; year?: string }[]; geojson?: any; connect?: boolean; source: string; theme?: Partial<Theme>; seconds?: number };

// Places placed by real latitude/longitude on a flat (equirectangular) map, revealed in order, optionally joined by arcs.
// Land outlines come from a GeoJSON you supply (Natural Earth is public domain); with none, only a graticule is drawn: nothing invented.
export const RouteMap = ({ title, places, geojson, connect = true, source, theme }: RouteMapProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = withTheme(theme);
  const lats = places.map((p) => p.lat), lons = places.map((p) => p.lon);
  const padLat = Math.max(4, (Math.max(...lats) - Math.min(...lats)) * 0.35), padLon = Math.max(6, (Math.max(...lons) - Math.min(...lons)) * 0.35);
  const lat0 = Math.min(...lats) - padLat, lat1 = Math.max(...lats) + padLat, lon0 = Math.min(...lons) - padLon, lon1 = Math.max(...lons) + padLon;
  const mid = (lat0 + lat1) / 2, cosl = Math.cos((mid * Math.PI) / 180);
  const W = 860, Hh = 640;
  const sc = Math.min(W / ((lon1 - lon0) * cosl), Hh / (lat1 - lat0));
  const ox = 540 - ((lon1 - lon0) * cosl * sc) / 2, oy = BAND.top + 170;
  const X = (lon: number) => ox + (lon - lon0) * cosl * sc, Y = (lat: number) => oy + (lat1 - lat) * sc;
  const rings: number[][][] = [];
  const addGeom = (g: any) => { if (!g) return; if (g.type === "Polygon") g.coordinates.forEach((r: number[][]) => rings.push(r)); else if (g.type === "MultiPolygon") g.coordinates.forEach((p: number[][][]) => p.forEach((r) => rings.push(r))); else if (g.type === "GeometryCollection") g.geometries.forEach(addGeom); };
  if (geojson) (geojson.features ? geojson.features.map((f: any) => f.geometry) : [geojson.geometry || geojson]).forEach(addGeom);
  const grid: React.ReactElement[] = [];
  for (let la = Math.ceil(lat0 / 5) * 5; la <= lat1; la += 5) grid.push(<line key={"a" + la} x1={X(lon0)} x2={X(lon1)} y1={Y(la)} y2={Y(la)} stroke="#2A2F35" strokeWidth={1.5} />);
  for (let lo = Math.ceil(lon0 / 5) * 5; lo <= lon1; lo += 5) grid.push(<line key={"o" + lo} x1={X(lo)} x2={X(lo)} y1={Y(lat0)} y2={Y(lat1)} stroke="#2A2F35" strokeWidth={1.5} />);
  const pts = places.map((p) => ({ ...p, x: X(p.lon), y: Y(p.lat) }));
  return (
    <Frame theme={t} title={title} source={source}>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        {grid}
        {rings.map((r, i) => <polygon key={i} points={r.map(([lo, la]) => `${X(lo)},${Y(la)}`).join(" ")} fill="#232A31" stroke="#3A434C" strokeWidth={1.5} />)}
        {connect && pts.slice(1).map((p, i) => {
          const a = pts[i], k = interpolate(frame, [8 + (i + 1) * 0.55 * fps - 8, 8 + (i + 1) * 0.55 * fps + 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
          const cx = (a.x + p.x) / 2, cy = (a.y + p.y) / 2 - 70;
          return <path key={i} d={`M ${a.x} ${a.y} Q ${cx} ${cy} ${p.x} ${p.y}`} fill="none" stroke={t.accent} strokeWidth={5} strokeDasharray="1200" strokeDashoffset={1200 * (1 - k)} opacity={0.9} />;
        })}
        {pts.map((p, i) => { const k = interpolate(frame, [8 + i * 0.55 * fps, 8 + i * 0.55 * fps + 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }); return <circle key={i} cx={p.x} cy={p.y} r={14 * k} fill={t.accent} stroke={t.bg} strokeWidth={4} />; })}
      </svg>
      {pts.map((p, i) => { const k = interpolate(frame, [8 + i * 0.55 * fps, 8 + i * 0.55 * fps + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }); return (
        <div key={i} style={{ position: "absolute", ...(p.x > 640 ? { right: 1080 - p.x + 22, textAlign: "right" as const } : { left: p.x + 22 }), top: p.y - 30, fontSize: 34, fontWeight: 800, opacity: k, textShadow: "0 2px 6px rgba(0,0,0,.8)", whiteSpace: "nowrap" }}>{p.name}{p.year ? <span style={{ color: t.accent, fontSize: 28 }}> {p.year}</span> : null}</div>
      ); })}
    </Frame>
  );
};
