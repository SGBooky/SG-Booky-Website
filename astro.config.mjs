// @ts-check
import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// Static output by default — deploy `dist/` to Cloudflare Pages or GitHub Pages.
// https://astro.build/config
export default defineConfig({
	site: 'https://sg-booky.com',
	output: 'static',
	vite: {
		plugins: [tailwindcss()]
	}
});
