import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const watchByPolling = process.env.WATCH_BY_POLLING === "true";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    watch: watchByPolling ? { usePolling: true, interval: 300 } : undefined,
  },
});
