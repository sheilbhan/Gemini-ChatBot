import { defineConfig } from "vite";
import react from "@vitejs/plugin-react-swc";

// Adjust target backend URL if needed (Flask default: http://localhost:5000)
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173
  }
});


