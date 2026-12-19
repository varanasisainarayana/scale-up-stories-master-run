import { Composition } from "remotion";
import { NumberCard } from "./NumberCard";
import { LogoCard } from "./LogoCard";
import { MockPage } from "./MockPage";
import { BarGrowth } from "./BarGrowth";
import { Comparison } from "./Comparison";
import { Timeline } from "./Timeline";
import { Share } from "./Share";
import { Flow } from "./Flow";
import { LessonCard } from "./LessonCard";
import { FounderCard } from "./FounderCard";
import { RouteMap } from "./RouteMap";

// 1080x1920 at 30 fps, matching the styles. Every graphic takes `seconds` (default 3.5) so its length matches the B-roll beat.
const dur = ({ props }: { props: { seconds?: number } }) => ({ durationInFrames: Math.max(45, Math.round((props.seconds ?? 3.5) * 30)) });
const common = { fps: 30, width: 1080, height: 1920, calculateMetadata: dur as any };

export const RemotionRoot = () => {
  return (
    <>
      <Composition id="NumberCard" component={NumberCard as any} durationInFrames={105} {...common} defaultProps={{ title: "Sales growth in 3 months", prefix: "", value: 40, decimals: 0, suffix: "%", caption: "", source: "Source: bakery owner interview" }} />
      <Composition id="BarGrowth" component={BarGrowth as any} durationInFrames={105} {...common} defaultProps={{ title: "Monthly sales", unit: "Rs lakh", tone: "growth", decimals: 0, source: "Source: company statement", items: [{ label: "Jan", value: 10 }, { label: "Feb", value: 12 }, { label: "Mar", value: 14 }] }} />
      <Composition id="Comparison" component={Comparison as any} durationInFrames={105} {...common} defaultProps={{ title: "Revenue, FY24", unit: "Rs crore", a: { label: "Company A", value: 120 }, b: { label: "Company B", value: 180 }, decimals: 0, source: "Source: annual reports" }} />
      <Composition id="Timeline" component={Timeline as any} durationInFrames={105} {...common} defaultProps={{ title: "How it unfolded", source: "Source: company history", items: [{ date: "2015", text: "Founded" }, { date: "2018", text: "First profit" }, { date: "2022", text: "Listed" }] }} />
      <Composition id="Share" component={Share as any} durationInFrames={105} {...common} defaultProps={{ title: "Market share", other_label: "Others", decimals: 0, source: "Source: industry report", parts: [{ label: "Leader", value: 45 }, { label: "Challenger", value: 25 }] }} />
      <Composition id="Flow" component={Flow as any} durationInFrames={105} {...common} defaultProps={{ title: "How it makes money", steps: [{ label: "Customers subscribe" }, { label: "Monthly fee collected" }, { label: "Costs stay low", detail: "shared infrastructure" }] }} />
      <Composition id="LessonCard" component={LessonCard as any} durationInFrames={105} {...common} defaultProps={{ text: "Answer faster and customers stay longer.", emphasis: ["faster"], label: "The lesson", attribution: "" }} />
      <Composition id="FounderCard" component={FounderCard as any} durationInFrames={105} {...common} defaultProps={{ name: "Founder Name", role: "Founder, Company", detail: "", photo: "", credit: "user supplied" }} />
      <Composition id="RouteMap" component={RouteMap as any} durationInFrames={105} {...common} defaultProps={{ title: "Expansion", connect: true, source: "Source: company history", places: [{ name: "Hyderabad", lat: 17.38, lon: 78.48, year: "2015" }, { name: "Dubai", lat: 25.2, lon: 55.27, year: "2019" }] }} />
      <Composition id="LogoCard" component={LogoCard as any} durationInFrames={75} {...common} defaultProps={{ name: "Company", logo: "", source: "" }} />
      <Composition id="MockPage" component={MockPage as any} durationInFrames={105} {...common} defaultProps={{ url: "example.com/pricing", title: "Pricing", source: "Redrawn from the public pricing page; figures as published", rows: [{ label: "Starter", value: "$9" }, { label: "Team", value: "$29" }] }} />
    </>
  );
};
