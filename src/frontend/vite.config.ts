import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import tailwind from '@tailwindcss/vite';
import path from 'path';

export default defineConfig({
  plugins: [vue(), tailwind()],
  server: {
    host: true,
    port: 5173,
    hmr: { host: 'privateer.localhost' },
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  root: '.',
});
