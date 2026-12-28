import { defineConfig } from 'vite';

// GitHub Pages serves project sites beneath the repository name.
export default defineConfig(({ command }) => ({
  base: command === 'build' ? '/the-sound-universe/' : '/',
}));
