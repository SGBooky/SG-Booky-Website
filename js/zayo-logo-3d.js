/**
 * Interactable extruded brand logos (Zayo / Chattie).
 * Tilts toward the cursor anywhere on-screen while visible — not hooked into landoGL.
 *
 * Home:   #zayo-logo-3d
 * On-track panels: canvas[data-logo-3d="zayo"|"chattie"]
 *
 * Taxi only reloads scripts with data-taxi-reload, and ES modules won't re-run anyway.
 * We watch [data-taxi] for swapped-in canvases and boot any that aren't inited yet.
 */
import * as THREE from "three";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";

/** @type {WeakSet<HTMLCanvasElement>} */
const initedCanvases = new WeakSet();

/** @typedef {{ svg: string, fallback: string, color: number, fill: number, alt: string, invertFallback?: boolean }} LogoPreset */

/** @type {Record<string, LogoPreset>} */
const PRESETS = {
  zayo: {
    svg: "/images/zayo-wordmark.svg",
    fallback: "/images/zayo-wordmark.png",
    color: 0xf58220,
    fill: 0xffe0c0,
    alt: "Zayo",
  },
  chattie: {
    svg: "/images/chattie-wordmark.svg",
    fallback: "/images/chattie-logo.png",
    color: 0xffffff,
    fill: 0xd8dee8,
    alt: "Chattie",
    invertFallback: true,
  },
};

/** Fraction of the viewport the logo may fill (leaves margin so edges aren't clipped). */
const FIT_PADDING = 0.72;
const MAX_TILT_X = 0.45;
const MAX_TILT_Y = 0.7;
const MAX_NUDGE = 1.2;

/**
 * @returns {boolean}
 */
function prefersReducedMotion() {
  return (
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

/**
 * @param {HTMLElement} host
 * @param {LogoPreset} preset
 * @returns {void}
 */
function showFallback(host, preset) {
  host.classList.add("is-logo-3d-fallback");
  host.classList.remove("is-ready");
  if (host.classList.contains("is-zayo-logo-3d")) {
    host.classList.add("is-zayo-logo-fallback");
  }
  const canvas = host.querySelector("canvas");
  if (canvas) {
    canvas.hidden = true;
    canvas.style.opacity = "0";
  }
  let img = host.querySelector(
    "img.logo-3d-fallback, img.zayo-logo-3d-fallback, img.swe-hero-logo",
  );
  if (!img) {
    img = document.createElement("img");
    img.className = "logo-3d-fallback zayo-logo-3d-fallback";
    img.loading = "lazy";
    host.appendChild(img);
  }
  img.alt = preset.alt;
  if (!img.getAttribute("src")) img.src = preset.fallback;
  img.hidden = false;
  img.style.opacity = "1";
  if (preset.invertFallback && !img.classList.contains("is-chattie")) {
    img.style.filter = "invert(1) brightness(1.15)";
  }
}

/**
 * @param {THREE.Object3D} object
 * @returns {void}
 */
function centerOnOrigin(object) {
  object.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(object);
  const center = box.getCenter(new THREE.Vector3());
  object.position.x -= center.x;
  object.position.y -= center.y;
  object.position.z -= center.z;
}

/**
 * @param {string} svgText
 * @param {number} color
 * @returns {THREE.Group}
 */
function buildLogoGroup(svgText, color) {
  const loader = new SVGLoader();
  const data = loader.parse(svgText);
  const group = new THREE.Group();
  const material = new THREE.MeshStandardMaterial({
    color,
    roughness: 0.55,
    metalness: 0.12,
    flatShading: false,
    side: THREE.DoubleSide,
  });

  const extrudeSettings = {
    depth: 28,
    bevelEnabled: true,
    bevelThickness: 1.8,
    bevelSize: 1.1,
    bevelOffset: 0,
    bevelSegments: 2,
    curveSegments: 8,
  };

  for (const path of data.paths) {
    const shapes = SVGLoader.createShapes(path);
    for (const shape of shapes) {
      const geometry = new THREE.ExtrudeGeometry(shape, extrudeSettings);
      group.add(new THREE.Mesh(geometry, material));
    }
  }

  // Unit scale first; fitToView scales into the panel.
  group.scale.set(0.01, -0.01, 0.01);
  centerOnOrigin(group);
  return group;
}

/**
 * Scale the logo so its bounds fit inside the camera view with padding.
 * @param {THREE.Object3D} logo
 * @param {THREE.PerspectiveCamera} camera
 * @returns {void}
 */
function fitToView(logo, camera) {
  logo.scale.set(0.01, -0.01, 0.01);
  logo.position.set(0, 0, 0);
  centerOnOrigin(logo);
  logo.updateMatrixWorld(true);

  const box = new THREE.Box3().setFromObject(logo);
  const size = box.getSize(new THREE.Vector3());
  if (size.x < 1e-6 || size.y < 1e-6) return;

  const dist = Math.abs(camera.position.z);
  const vFov = THREE.MathUtils.degToRad(camera.fov);
  const viewH = 2 * Math.tan(vFov / 2) * dist;
  const viewW = viewH * camera.aspect;

  const scaleX = (viewW * FIT_PADDING) / size.x;
  const scaleY = (viewH * FIT_PADDING) / size.y;
  const s = Math.min(scaleX, scaleY);

  logo.scale.multiplyScalar(s);
  centerOnOrigin(logo);
}

/**
 * @param {HTMLCanvasElement} canvas
 * @returns {"global" | "local"}
 */
function resolveTrackMode(canvas) {
  const mode = (canvas.getAttribute("data-logo-track") || "").trim().toLowerCase();
  if (mode === "local" || mode === "box") return "local";
  // On-track internship panels default to local hit-testing.
  if (canvas.closest(".swe-hero-panel")) return "local";
  return "global";
}

/**
 * @param {HTMLCanvasElement} canvas
 * @param {HTMLElement} host
 * @returns {HTMLElement}
 */
function resolveTrackTarget(canvas, host) {
  return (
    canvas.closest(".swe-hero-col") ||
    canvas.closest("[data-logo-track-target]") ||
    host
  );
}

/**
 * @param {HTMLCanvasElement} canvas
 * @param {LogoPreset} preset
 * @returns {Promise<void>}
 */
async function initScene(canvas, preset) {
  const host = canvas.parentElement;
  if (!host) return;

  const trackMode = resolveTrackMode(canvas);
  const trackTarget = resolveTrackTarget(canvas, host);

  if (prefersReducedMotion()) {
    showFallback(host, preset);
    return;
  }

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      powerPreference: "low-power",
    });
  } catch {
    showFallback(host, preset);
    return;
  }

  renderer.setClearColor(0x000000, 0);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
  camera.position.set(0, 0, 40);

  const key = new THREE.DirectionalLight(0xffffff, 1.35);
  key.position.set(6, 8, 12);
  scene.add(key);
  const fill = new THREE.DirectionalLight(preset.fill, 0.35);
  fill.position.set(-8, -2, 6);
  scene.add(fill);
  scene.add(new THREE.AmbientLight(0xffffff, 0.45));

  const anchor = new THREE.Group();
  scene.add(anchor);

  /** @type {THREE.Group | null} */
  let logo = null;
  try {
    const res = await fetch(preset.svg, { credentials: "same-origin" });
    if (!res.ok) throw new Error("svg fetch failed");
    const svgText = await res.text();
    logo = buildLogoGroup(svgText, preset.color);
    anchor.add(logo);
  } catch (err) {
    console.warn("[logo-3d]", preset.alt, err);
    renderer.dispose();
    showFallback(host, preset);
    return;
  }

  const spin = { x: 0, y: 0 };
  const nudge = { x: 0, y: 0 };
  let visible = true;
  let raf = 0;

  /**
   * @returns {void}
   */
  function resize() {
    const w = Math.max(1, host.clientWidth);
    const h = Math.max(1, host.clientHeight);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (logo) fitToView(logo, camera);
  }

  /**
   * @returns {void}
   */
  function tick() {
    raf = 0;
    if (!visible) return;

    anchor.rotation.x += (spin.x - anchor.rotation.x) * 0.12;
    anchor.rotation.y += (spin.y - anchor.rotation.y) * 0.12;
    anchor.position.x += (nudge.x - anchor.position.x) * 0.12;
    anchor.position.y += (nudge.y - anchor.position.y) * 0.12;

    renderer.render(scene, camera);
    raf = requestAnimationFrame(tick);
  }

  /**
   * @returns {void}
   */
  function ensureLoop() {
    if (visible && !raf) raf = requestAnimationFrame(tick);
  }

  /**
   * @returns {void}
   */
  function resetTilt() {
    spin.x = 0;
    spin.y = 0;
    nudge.x = 0;
    nudge.y = 0;
    ensureLoop();
  }

  /**
   * Point the logo toward the cursor. Global = whole page; local = only inside the box.
   * @param {PointerEvent} e
   * @returns {void}
   */
  function onPointerMove(e) {
    if (!visible) return;
    const rect =
      trackMode === "local"
        ? trackTarget.getBoundingClientRect()
        : canvas.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;

    let nx;
    let ny;
    if (trackMode === "local") {
      const halfW = Math.max(rect.width / 2, 1);
      const halfH = Math.max(rect.height / 2, 1);
      nx = Math.max(-1, Math.min(1, (e.clientX - cx) / halfW));
      ny = Math.max(-1, Math.min(1, (e.clientY - cy) / halfH));
    } else {
      // Normalize by viewport so far-away cursor still has smooth influence.
      nx = Math.max(-1, Math.min(1, (e.clientX - cx) / (window.innerWidth * 0.45)));
      ny = Math.max(-1, Math.min(1, (e.clientY - cy) / (window.innerHeight * 0.45)));
    }

    spin.y = nx * MAX_TILT_Y;
    spin.x = -ny * MAX_TILT_X;
    nudge.x = nx * MAX_NUDGE;
    nudge.y = -ny * MAX_NUDGE;
    ensureLoop();
  }

  if (trackMode === "local") {
    trackTarget.style.touchAction = "none";
    trackTarget.addEventListener("pointermove", onPointerMove, { passive: true });
    trackTarget.addEventListener("pointerenter", onPointerMove, { passive: true });
    trackTarget.addEventListener("pointerleave", resetTilt, { passive: true });
  } else {
    window.addEventListener("pointermove", onPointerMove, { passive: true });
  }

  const ro = new ResizeObserver(() => {
    resize();
    ensureLoop();
  });
  ro.observe(host);

  const io = new IntersectionObserver(
    (entries) => {
      visible = entries.some((entry) => entry.isIntersecting);
      if (visible) ensureLoop();
      else if (raf) {
        cancelAnimationFrame(raf);
        raf = 0;
      }
    },
    { rootMargin: "80px", threshold: 0.01 },
  );
  io.observe(host);

  /**
   * @returns {void}
   */
  function markReady() {
    host.classList.add("is-ready");
    const fallbackImg = host.querySelector("img.logo-3d-fallback, img.swe-hero-logo");
    if (fallbackImg) fallbackImg.style.opacity = "0";
    canvas.style.opacity = "1";
  }

  resize();
  ensureLoop();
  // First paint can race layout; re-fit once after the page intro reveals.
  requestAnimationFrame(() => {
    resize();
    markReady();
    ensureLoop();
  });
  window.setTimeout(() => {
    resize();
    markReady();
    ensureLoop();
  }, 800);
}

/**
 * @param {HTMLCanvasElement} canvas
 * @returns {LogoPreset | null}
 */
function resolvePreset(canvas) {
  // data-logo-3d does NOT become dataset.logo3d (digit after hyphen).
  const key = (
    canvas.getAttribute("data-logo-3d") ||
    canvas.dataset.logo3d ||
    ""
  )
    .trim()
    .toLowerCase();
  if (key && PRESETS[key]) return PRESETS[key];
  if (canvas.id === "zayo-logo-3d") return PRESETS.zayo;
  return null;
}

/**
 * @returns {HTMLCanvasElement[]}
 */
function collectCanvases() {
  /** @type {HTMLCanvasElement[]} */
  const canvases = [];
  const home = document.querySelector("#zayo-logo-3d");
  if (home instanceof HTMLCanvasElement) canvases.push(home);
  document.querySelectorAll("canvas[data-logo-3d]").forEach((el) => {
    if (el instanceof HTMLCanvasElement && !canvases.includes(el)) {
      canvases.push(el);
    }
  });
  return canvases;
}

/**
 * @param {Node} node
 * @returns {boolean}
 */
function nodeHasLogoCanvas(node) {
  if (!(node instanceof Element)) return false;
  if (node instanceof HTMLCanvasElement && resolvePreset(node)) return true;
  return Boolean(node.querySelector?.("#zayo-logo-3d, canvas[data-logo-3d]"));
}

/**
 * @returns {void}
 */
function boot() {
  for (const canvas of collectCanvases()) {
    if (initedCanvases.has(canvas)) continue;
    const preset = resolvePreset(canvas);
    if (!preset) continue;
    initedCanvases.add(canvas);
    void initScene(canvas, preset).catch((err) => {
      console.warn("[logo-3d] init failed", preset.alt, err);
      const host = canvas.parentElement;
      if (host) showFallback(host, preset);
    });
  }
}

/**
 * Re-run boot when Taxi (or anything else) injects new logo canvases.
 * @returns {void}
 */
function bindNavigationReboot() {
  const root = document.querySelector("[data-taxi]") || document.documentElement;
  let scheduled = 0;

  /**
   * @returns {void}
   */
  function scheduleBoot() {
    if (scheduled) return;
    scheduled = window.requestAnimationFrame(() => {
      scheduled = 0;
      boot();
    });
  }

  const mo = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      for (const node of mutation.addedNodes) {
        if (nodeHasLogoCanvas(node)) {
          scheduleBoot();
          return;
        }
      }
    }
  });
  mo.observe(root, { childList: true, subtree: true });

  // BFCache / back-forward can restore a view without a full reload.
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) scheduleBoot();
  });
}

/**
 * @returns {void}
 */
function start() {
  boot();
  bindNavigationReboot();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", start, { once: true });
} else {
  start();
}
