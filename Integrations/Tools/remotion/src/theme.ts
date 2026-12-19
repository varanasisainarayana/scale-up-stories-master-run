// One theme shape shared by every graphic. Styles pass their own colours; defaults are neutral and dark.
export type Theme = { bg: string; fg: string; muted: string; accent: string; positive: string; negative: string; panel: string; font: string; serif: boolean; layout?: "band" | "house"; subtitle?: string };
export const defaultTheme: Theme = { bg: "#0B0B0B", fg: "#FFFFFF", muted: "#9AA0A6", accent: "#FFD400", positive: "#3DDC84", negative: "#FF6B5B", panel: "#1A1A1A", font: '"Helvetica Neue", Helvetica, Arial, sans-serif', serif: false };
export const mono = 'Menlo, "SF Mono", monospace';
export const withTheme = (t?: Partial<Theme>): Theme => ({ ...defaultTheme, ...(t || {}) });
// All graphic content lives inside this band so it can be shown full-screen OR cropped into the top half of a split layout.
export const BAND = { top: 480, bottom: 1440, left: 90, right: 990 };
export const fmt = (n: number, decimals = 0) => n.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
