import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  base: process.env.VITE_BASE_PATH || '/',
  plugins: [react()],
  build: {
    target: 'es2022',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('preload-helper') || id.includes('commonjsHelpers')) {
            return 'vendor-react';
          }
          if (!id.includes('node_modules')) return undefined;
          if (id.includes('@react-three/rapier') || id.includes('@dimforge/rapier')) {
            return 'vendor-rapier';
          }
          if (
            id.includes('/three/') ||
            id.includes('\\three\\') ||
            id.includes('three-stdlib') ||
            id.includes('@react-three/fiber') ||
            id.includes('@react-three/drei')
          ) {
            return 'vendor-three';
          }
          if (
            id.includes('/react/') ||
            id.includes('\\react\\') ||
            id.includes('/react-dom/') ||
            id.includes('\\react-dom\\') ||
            id.includes('/scheduler/') ||
            id.includes('\\scheduler\\') ||
            id.includes('/zustand/') ||
            id.includes('\\zustand\\')
          ) {
            return 'vendor-react';
          }
          return undefined;
        },
      },
    },
  },
});
