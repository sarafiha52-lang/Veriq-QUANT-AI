import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class", '[data-theme="dark"]'],
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Deep Ocean Official Palette Tokens
        ocean: {
          navy: "#071B2B",       // Deep Navy
          teal: "#167D8D",       // Ocean Teal
          aqua: "#B9E4E8",       // Ice Aqua
          grey: "#EEEEEE",       // Soft Grey
        },

        // Semantic Dynamic Design System Tokens
        canvas: "var(--bg-canvas)",
        surface: "var(--bg-surface)",
        elevated: "var(--bg-elevated)",
        subtle: "var(--bg-subtle)",
        mutedBg: "var(--bg-muted)",

        borderSubtle: "var(--border-subtle)",
        borderStrong: "var(--border-strong)",
        borderFocus: "var(--border-focus)",

        primaryText: "var(--text-primary)",
        secondaryText: "var(--text-secondary)",
        mutedText: "var(--text-muted)",
        disabledText: "var(--text-disabled)",

        accentBase: "var(--accent-base)",
        accentHover: "var(--accent-hover)",
        accentSubtle: "var(--accent-subtle)",
        accentText: "var(--accent-text)",

        aquaBase: "var(--aqua-base)",
        aquaHover: "var(--aqua-hover)",
        aquaSubtle: "var(--aqua-subtle)",
        aquaText: "var(--aqua-text)",

        // Status Tokens
        status: {
          successBg: "var(--status-success-bg)",
          successBorder: "var(--status-success-border)",
          successText: "var(--status-success-text)",
          warningBg: "var(--status-warning-bg)",
          warningBorder: "var(--status-warning-border)",
          warningText: "var(--status-warning-text)",
          dangerBg: "var(--status-danger-bg)",
          dangerBorder: "var(--status-danger-border)",
          dangerText: "var(--status-danger-text)",
          infoBg: "var(--status-info-bg)",
          infoBorder: "var(--status-info-border)",
          infoText: "var(--status-info-text)",
        },

        // Backward compatibility standard tokens
        background: "var(--background)",
        foreground: "var(--foreground)",
        border: "var(--border)",
        input: "var(--input)",
        ring: "var(--ring)",
        card: {
          DEFAULT: "var(--card)",
          foreground: "var(--card-foreground)",
        },
        primary: {
          DEFAULT: "var(--primary)",
          foreground: "var(--primary-foreground)",
        },
        secondary: {
          DEFAULT: "var(--secondary)",
          foreground: "var(--secondary-foreground)",
        },
        muted: {
          DEFAULT: "var(--muted)",
          foreground: "var(--muted-foreground)",
        },
        accent: {
          DEFAULT: "var(--accent)",
          foreground: "var(--accent-foreground)",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
        mono: ["var(--font-mono)", "JetBrains Mono", "SFMono-Regular", "Consolas", "monospace"],
      },
      borderRadius: {
        xs: "6px",
        sm: "8px",
        md: "12px",
        lg: "16px",
        xl: "22px",
      },
      boxShadow: {
        "ocean-sm": "0 2px 8px -1px rgba(7, 27, 43, 0.06)",
        "ocean-md": "0 8px 24px -4px rgba(7, 27, 43, 0.08)",
        "ocean-lg": "0 18px 40px -8px rgba(7, 27, 43, 0.12)",
        "ocean-glow": "0 0 24px rgba(22, 125, 141, 0.25)",
      },
    },
  },
  plugins: [],
};

export default config;
