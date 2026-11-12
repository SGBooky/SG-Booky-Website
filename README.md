# SG-Booky Website

Fast static personal site for [sg-booky.com](https://sg-booky.com).

## Tech stack

| Layer | Choice | Role |
| --- | --- | --- |
| **Framework** | Astro 7 | Builds pages; static HTML by default |
| **Language** | TypeScript | Typed source; compiled at build time |
| **Styling** | Tailwind CSS v4 | Utility CSS via Vite plugin |
| **Font** | DM Sans Variable (`@fontsource-variable`) | One self-hosted font |
| **Output** | Static (`output: 'static'`) | Site is plain files in `dist/` — no Node server in production |
| **Site URL** | `https://sg-booky.com` | Set in `astro.config.mjs` |
| **Local tooling** | Node ≥ 22 + npm | Install/run scripts |
| **Production host** | GitHub Pages today (Cloudflare Pages ready) | Serves the built `dist/` on a CDN |

**Project layout that matters:**

- `src/pages/` — routes (`index.astro` → `/`)
- `src/layouts/` — shared HTML shell
- `src/styles/global.css` — Tailwind + font
- `public/` — static files copied as-is (favicon, `CNAME`, `robots.txt`)
- `dist/` — production build output (generated; don’t edit)

**Performance model:** pages ship HTML + CSS (+ fonts). No client JavaScript unless you later add an Astro island.

## How to run locally (test your changes)

### 1. One-time setup

From the project folder:

```sh
npm install
```

Needs **Node 22+**. Check with `node -v`.

### 2. Day-to-day development (hot reload)

```sh
npm run dev
```

- Starts Astro’s local dev server (usually `http://localhost:4321`)
- Edit files under `src/` → browser updates automatically
- Use this for almost all local testing

Stop it with `Ctrl+C`.

### 3. Production-like local test (optional but useful)

```sh
npm run build
npm run preview
```

- `build` generates optimized static files into `dist/`
- `preview` serves that build locally (closer to what GitHub Pages / Cloudflare will show)
- Use this before pushing when you care about final HTML/CSS/font output

### 4. Type check (optional)

```sh
npm run check
```

Runs Astro/TypeScript diagnostics without starting a server.

## Local vs live site

| Environment | Command / trigger | Who sees it |
| --- | --- | --- |
| **Local dev** | `npm run dev` | Only you |
| **Local production preview** | `npm run build` → `npm run preview` | Only you |
| **Live (sg-booky.com)** | Push to `main` → GitHub Actions deploys `dist/` | Public |

Local changes are **not** on the internet until you commit, push, and the deploy workflow finishes.

## Typical workflow

1. `npm run dev`
2. Change `src/pages/index.astro` (or layout/styles)
3. Confirm in the browser
4. Optionally `npm run build` + `npm run preview`
5. Commit/push when you want it live

## Hosting

Local isn’t hosting — it’s only for building/previewing on your machine. Visitors never see that.

### Cloudflare Pages (recommended)

Connect the GitHub repo in the Cloudflare dashboard:

| Setting | Value |
| --- | --- |
| Framework preset | Astro |
| Build command | `npm run build` |
| Build output directory | `dist` |
| Node version | `22` (or newer) |

Custom domain: point `sg-booky.com` at Cloudflare Pages in the dashboard.

### GitHub Pages (current workflow)

The Actions workflow on `main` builds with npm and deploys `dist/`.  
`public/CNAME` keeps the custom domain wired for GitHub Pages.
