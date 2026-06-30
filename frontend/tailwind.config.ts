import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // Earth-tone palette for an agri/remote-sensing dashboard.
        leaf: {
          50: "#f1f8e9",
          100: "#dcedc8",
          400: "#9ccc65",
          500: "#7cb342",
          600: "#558b2f",
          700: "#33691e",
        },
        soil: {
          800: "#3e2723",
          900: "#1b1410",
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
