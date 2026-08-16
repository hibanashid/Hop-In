import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#171B2E",       // page background -- deep indigo, not pure black
        surface: "#20263F",   // cards / panels
        surfaceRaised: "#2A3252",
        line: "#3A4266",      // hairlines, dividers, perforations
        gold: "#F2A93B",      // primary accent -- route lines, CTAs
        coral: "#E8562C",     // secondary accent -- pins, highlights
        paper: "#F5F0E6",     // primary text (warm off-white, not pure white)
        muted: "#9AA0B4",     // secondary text
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      backgroundImage: {
        "dotted-line": "repeating-linear-gradient(to bottom, var(--tw-gradient-from) 0, var(--tw-gradient-from) 4px, transparent 4px, transparent 10px)",
      },
    },
  },
  plugins: [],
};

export default config;
