#!/usr/bin/env python3
"""Build the static model catalog site for GitHub Pages.

The site is generated, never hand-edited: model names, summaries,
warnings, and images come from models.json (the same manifest the
export scripts render from), and the bounding-box dimensions come
from scripts/check_stl.py's EXPECTED table (the same numbers CI
enforces on the rendered STLs). Adding a model to the manifest and
the checker adds it to the site; there is no third list to update.

Usage: python3 scripts/build_site.py [--out-dir _site]
The output directory defaults to _site under the repo root and is
gitignored. Standard library only; no OpenSCAD needed.

STL downloads and the in-page 3D viewer use rendered STLs from
openscad_scripts/stls/ when they exist at build time (the Pages
workflow renders them first; a local build without renders simply
omits the buttons). Models that have not been test-printed carry
their warning on the card, next to the downloads.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_stl  # noqa: E402

REPO_URL = "https://github.com/enonymous1/openscad-toolkit"
SITE_URL = "https://enonymous1.github.io/openscad-toolkit"

# The closed vocabularies models.json may use. A typo in either
# field fails the build instead of silently creating a new
# category chip or dropping a not-test-printed warning.
CATEGORIES = ("Calibration", "Storage", "Everyday carry",
              "Fidget", "Workshop")
# status meanings: render-verified = not test-printed, warning
# required; test-printed = proven on a real printer;
# calibration = no fit mechanism to prove, warning forbidden.
STATUSES = ("render-verified", "test-printed", "calibration")

CSS = """
:root, :root[data-theme="light"] {
  color-scheme: light;
  --bg: #f6f7f9;
  --surface: #ffffff;
  --text: #1a1d21;
  --muted: #5b6470;
  --border: #d9dee6;
  --accent: #826600;
  --warn-bg: #fdf3e0;
  --warn-border: #e3b341;
  --warn-text: #6b4e00;
  --code-bg: #eef1f5;
  --scrollbar-thumb: #b9c2cd;
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --bg: #111418;
  --surface: #1a1f26;
  --text: #e6e9ee;
  --muted: #9aa5b1;
  --border: #2c333d;
  --accent: #e3b341;
  --warn-bg: #2b2110;
  --warn-border: #8a6d1f;
  --warn-text: #f0cf8a;
  --code-bg: #232a33;
  --scrollbar-thumb: #3d4855;
}
* { box-sizing: border-box; }
html { scrollbar-gutter: stable; }
* {
  scrollbar-width: thin;
  scrollbar-color: var(--scrollbar-thumb) transparent;
}
*::-webkit-scrollbar { width: 10px; height: 10px; }
*::-webkit-scrollbar-track { background: transparent; }
*::-webkit-scrollbar-thumb {
  background: var(--scrollbar-thumb);
  border-radius: 999px;
  border: 2px solid transparent;
  background-clip: padding-box;
}
:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  background: var(--surface);
  color: var(--text);
  padding: 10px 16px;
  border: 1px solid var(--border);
  border-radius: 0 0 8px 0;
  z-index: 20;
}
.skip-link:focus { left: 0; }
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}
.theme-picker { position: relative; padding-top: 18px; }
.theme-picker-button {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  border-radius: 999px;
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  cursor: pointer;
  font: inherit;
}
.theme-icon { display: none; line-height: 0; }
:root[data-theme-mode="light"] .theme-icon-light,
:root[data-theme-mode="dark"] .theme-icon-dark,
:root[data-theme-mode="auto"] .theme-icon-auto { display: block; }
.theme-picker-menu {
  position: absolute;
  right: 0;
  top: calc(100% + 6px);
  min-width: 168px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  padding: 6px;
  z-index: 15;
}
.theme-picker-menu button {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  border: 0;
  background: none;
  color: var(--text);
  font: inherit;
  padding: 8px 10px;
  border-radius: 6px;
  cursor: pointer;
  text-align: left;
}
.theme-picker-menu button:hover { background: var(--code-bg); }
.theme-picker-menu button[aria-checked="true"] {
  background: var(--code-bg);
  font-weight: 600;
}
.theme-picker-menu .theme-icon { display: block; }
.theme-check { margin-left: auto; visibility: hidden; }
.theme-picker-menu button[aria-checked="true"] .theme-check {
  visibility: visible;
}
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif;
}
header, main, footer {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 20px;
}
header { padding-top: 40px; }
h1 { margin: 0 0 8px; font-size: 2rem; }
.tagline { color: var(--muted); margin: 0 0 20px; max-width: 65ch; }
.hero {
  width: 100%;
  height: auto;
  aspect-ratio: 1500 / 846;
  object-fit: contain;
  border: 1px solid var(--border);
  border-radius: 12px;
  display: block;
}
nav.site-nav {
  display: flex;
  gap: 18px;
  padding: 18px 0 0;
  font-weight: 600;
}
nav.site-nav a { text-decoration: none; }
nav.site-nav a[aria-current="page"] {
  color: var(--text);
  border-bottom: 2px solid var(--accent);
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  margin: 28px 0 16px;
  position: sticky;
  top: 0;
  z-index: 5;
  background: var(--bg);
  padding: 12px 0;
}
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 16px; }
.chip {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  border-radius: 999px;
  padding: 6px 14px;
  font: inherit;
  font-size: 0.92rem;
  cursor: pointer;
}
.chip[aria-pressed="true"] {
  background: var(--accent);
  border-color: var(--accent);
  color: var(--bg);
  font-weight: 600;
}
.card .category {
  align-self: flex-start;
  background: var(--code-bg);
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 0.82rem;
  color: var(--muted);
}
#to-top {
  position: fixed;
  right: 20px;
  bottom: 20px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  border-radius: 999px;
  padding: 8px 16px;
  font: inherit;
  cursor: pointer;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.18);
}
.prose { max-width: 72ch; }
.prose h2 { margin-top: 32px; font-size: 1.3rem; }
.prose li { margin: 6px 0; }
@media (prefers-reduced-motion: no-preference) {
  .card { transition: transform 0.15s ease, box-shadow 0.15s ease; }
  .card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.14);
  }
  html { scroll-behavior: smooth; }
}
.toolbar label { font-weight: 600; }
#filter {
  flex: 1 1 240px;
  padding: 9px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--text);
  font: inherit;
}
#count { color: var(--muted); }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
  padding-bottom: 8px;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.card img {
  width: 100%;
  aspect-ratio: 4 / 3;
  object-fit: cover;
  display: block;
  background: #ffffe5;
}
.card-body { padding: 16px; display: flex; flex-direction: column; gap: 10px; flex: 1; }
.card h2 { margin: 0; font-size: 1.15rem; }
.card p { margin: 0; color: var(--muted); }
.warning {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  color: var(--warn-text);
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 0.92rem;
}
table { border-collapse: collapse; width: 100%; font-size: 0.92rem; }
th, td { text-align: left; padding: 6px 8px; border-top: 1px solid var(--border); }
th { color: var(--muted); font-weight: 600; }
code {
  background: var(--code-bg);
  border-radius: 4px;
  padding: 1px 5px;
  font-size: 0.88em;
  overflow-wrap: anywhere;
}
.card .source { margin-top: auto; font-size: 0.92rem; }
a { color: var(--accent); }
section.notes { padding: 24px 0 8px; }
section.notes h2 { font-size: 1.3rem; }
pre {
  background: var(--code-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px 16px;
  overflow-x: auto;
}
pre code { background: none; padding: 0; }
footer {
  color: var(--muted);
  padding-top: 24px;
  padding-bottom: 40px;
  font-size: 0.92rem;
}
[hidden] { display: none !important; }
.view-btn {
  border: 1px solid var(--border);
  background: var(--code-bg);
  color: var(--text);
  border-radius: 6px;
  padding: 3px 10px;
  font: inherit;
  font-size: 0.88rem;
  cursor: pointer;
  white-space: nowrap;
}
dialog#viewer {
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface);
  color: var(--text);
  padding: 16px;
  width: min(720px, 94vw);
}
dialog#viewer::backdrop { background: rgba(0, 0, 0, 0.55); }
dialog#viewer h2 { margin: 0 0 4px; font-size: 1.15rem; }
dialog#viewer .viewer-note {
  color: var(--muted);
  margin: 0 0 10px;
  font-size: 0.92rem;
}
#viewer-canvas {
  width: 100%;
  aspect-ratio: 4 / 3;
  display: block;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  touch-action: none;
  cursor: grab;
}
.viewer-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  margin-top: 12px;
}
"""

# Pre-paint theme resolution: runs in <head> before first paint so
# the page never flashes the wrong theme. The stored value is the
# MODE (light/dark/auto), never the resolved theme; Auto follows
# the OS live via the matchMedia listener in THEME_JS.
PRE_PAINT_JS = """
(function () {
  var mode = "auto";
  try {
    var stored = window.localStorage.getItem("openscad-toolkit-theme-mode");
    if (stored === "light" || stored === "dark" || stored === "auto") {
      mode = stored;
    }
  } catch (error) { /* storage unavailable: stay on auto */ }
  var dark = mode === "dark" || (mode === "auto"
    && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.setAttribute("data-theme-mode", mode);
  document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
})();
"""

THEME_JS = """
(function () {
  var KEY = "openscad-toolkit-theme-mode";
  var root = document.documentElement;
  var button = document.querySelector("[data-theme-picker-button]");
  var menu = document.querySelector("[data-theme-picker-menu]");
  var options = [...menu.querySelectorAll("[data-theme-option]")];
  var media = window.matchMedia("(prefers-color-scheme: dark)");
  function mode() { return root.getAttribute("data-theme-mode") || "auto"; }
  function apply(next) {
    root.setAttribute("data-theme-mode", next);
    var dark = next === "dark" || (next === "auto" && media.matches);
    root.setAttribute("data-theme", dark ? "dark" : "light");
    for (var option of options) {
      option.setAttribute("aria-checked",
        option.dataset.themeOption === next ? "true" : "false");
    }
    button.setAttribute("aria-label", "Theme: " + next);
  }
  function closeMenu(refocus) {
    menu.hidden = true;
    button.setAttribute("aria-expanded", "false");
    if (refocus) button.focus();
  }
  button.addEventListener("click", function () {
    var opening = menu.hidden;
    menu.hidden = !opening;
    button.setAttribute("aria-expanded", opening ? "true" : "false");
    if (opening) {
      var active = options.find(
        (option) => option.dataset.themeOption === mode());
      if (active) active.focus();
    }
  });
  for (var option of options) {
    option.addEventListener("click", function () {
      var next = this.dataset.themeOption;
      try { window.localStorage.setItem(KEY, next); } catch (error) {}
      apply(next);
      closeMenu(true);
    });
  }
  document.addEventListener("click", function (event) {
    if (!menu.hidden && !event.target.closest("[data-theme-picker]")) {
      closeMenu(false);
    }
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !menu.hidden) closeMenu(true);
  });
  media.addEventListener("change", function () {
    if (mode() === "auto") apply("auto");
  });
  apply(mode());
})();
"""

# Sun / moon / half-circle icons for the picker button and menu.
# Inline SVG with currentColor; no emoji, no external assets.
_ICONS = {
    "light": (
        '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round">'
        '<circle cx="12" cy="12" r="4"/>'
        '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4'
        'M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
    ),
    "dark": (
        '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round">'
        '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
    ),
    "auto": (
        '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
        'stroke="currentColor" stroke-width="2">'
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" '
        'stroke="none"/></svg>'
    ),
}

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="12" fill="#111418"/>'
    '<path d="M32 10 52 21v22L32 54 12 43V21z" fill="none" '
    'stroke="#e3b341" stroke-width="4" stroke-linejoin="round"/>'
    '<path d="M12 21l20 11 20-11M32 32v22" fill="none" '
    'stroke="#e3b341" stroke-width="4" stroke-linejoin="round"/></svg>'
)


def cache_bust(path: Path) -> str:
    """Return a short content hash for cache-busting asset URLs."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def render_theme_picker() -> str:
    """Render the Light/Dark/Auto picker (icon button + menu)."""
    options = []
    for value, label in (("light", "Light"), ("dark", "Dark"),
                         ("auto", "Auto")):
        checked = "true" if value == "auto" else "false"
        options.append(
            f'<button type="button" role="menuitemradio" '
            f'aria-checked="{checked}" data-theme-option="{value}">'
            f'<span class="theme-icon" aria-hidden="true">'
            f'{_ICONS[value]}</span>{label} '
            f'<span class="theme-check" aria-hidden="true">'
            f'&#10003;</span></button>'
        )
    icons = "".join(
        f'<span class="theme-icon theme-icon-{value}" '
        f'aria-hidden="true">{_ICONS[value]}</span>'
        for value in ("light", "dark", "auto")
    )
    return (
        '<div class="theme-picker" data-theme-picker>'
        '<button type="button" class="theme-picker-button" '
        'data-theme-picker-button aria-haspopup="menu" '
        'aria-expanded="false" aria-label="Theme: auto">'
        f"{icons}</button>"
        '<div class="theme-picker-menu" data-theme-picker-menu '
        'role="menu" aria-label="Theme" hidden>'
        + "".join(options)
        + "</div></div>"
    )


def render_head(title: str, description: str, page: str) -> str:
    """Render the shared <head> for a site page."""
    favicon_v = hashlib.sha256(
        FAVICON_SVG.encode("utf-8")).hexdigest()[:8]
    hero_v = cache_bust(REPO_ROOT / "docs/assets/hero-collage.png")
    canonical = f"{SITE_URL}/" if page == "index.html" else (
        f"{SITE_URL}/{page}")
    return f"""<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f6f7f9">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#111418">
<meta name="description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="openscad-toolkit">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}/assets/hero-collage.png?v={hero_v}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="favicon.svg?v={favicon_v}" type="image/svg+xml">
<title>{html.escape(title)}</title>
<script>{PRE_PAINT_JS}</script>
<style>{CSS}</style>
</head>"""


FILTER_JS = """
const filter = document.getElementById('filter');
const cards = [...document.querySelectorAll('.card')];
const count = document.getElementById('count');
const chips = [...document.querySelectorAll('.chip')];
let activeCategory = 'All';
function applyFilter() {
  const q = filter.value.trim().toLowerCase();
  let shown = 0;
  for (const card of cards) {
    const inCategory = activeCategory === 'All'
      || card.dataset.category === activeCategory;
    const match = inCategory
      && (!q || card.textContent.toLowerCase().includes(q));
    card.hidden = !match;
    if (match) shown += 1;
  }
  count.textContent = shown === cards.length
    ? cards.length + ' models'
    : shown + ' of ' + cards.length + ' models';
}
filter.addEventListener('input', applyFilter);
for (const chip of chips) {
  chip.addEventListener('click', () => {
    activeCategory = chip.dataset.category;
    for (const other of chips) {
      other.setAttribute('aria-pressed',
        other === chip ? 'true' : 'false');
    }
    applyFilter();
  });
}
document.addEventListener('keydown', (event) => {
  if (event.key === '/' && document.activeElement !== filter) {
    event.preventDefault();
    filter.focus();
  }
});
const toTop = document.getElementById('to-top');
function toggleToTop() { toTop.hidden = window.scrollY < 600; }
window.addEventListener('scroll', toggleToTop, { passive: true });
toTop.addEventListener('click', () => window.scrollTo(0, 0));
toggleToTop();
applyFilter();
"""

VIEWER_JS = """
// Minimal self-contained STL viewer: binary STL parse, flat-shaded
// WebGL, drag to rotate, wheel/pinch to zoom. No dependencies.
const dialog = document.getElementById('viewer');
const canvas = document.getElementById('viewer-canvas');
const viewerTitle = document.getElementById('viewer-title');
const viewerNote = document.getElementById('viewer-note');
const viewerDownload = document.getElementById('viewer-download');
const gl = canvas.getContext('webgl');
let program = null, buffer = null, vertexCount = 0;
let rotX = -0.9, rotY = 0.6, zoom = 1, spinning = true;
let center = [0, 0, 0], radius = 1;

function initGL() {
  const vs = `attribute vec3 pos; attribute vec3 norm;
    uniform mat4 mvp; uniform mat3 nm; varying float light;
    void main() {
      vec3 n = normalize(nm * norm);
      light = 0.35 + 0.65 * abs(n.z * 0.6 + n.y * 0.4 + n.x * 0.2);
      gl_Position = mvp * vec4(pos, 1.0);
    }`;
  const fs = `precision mediump float; varying float light;
    void main() { gl_FragColor = vec4(vec3(0.85, 0.68, 0.25) * light, 1.0); }`;
  function shader(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s); return s;
  }
  program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER, vs));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(program); gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  buffer = gl.createBuffer();
}

function parseSTL(data) {
  const view = new DataView(data);
  const count = view.getUint32(80, true);
  const verts = new Float32Array(count * 18);
  let min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9];
  for (let i = 0; i < count; i++) {
    const base = 84 + i * 50;
    const n = [0, 1, 2].map(k => view.getFloat32(base + k * 4, true));
    for (let v = 0; v < 3; v++) {
      const p = [0, 1, 2].map(
        k => view.getFloat32(base + 12 + (v * 3 + k) * 4, true));
      // STL is Z-up; WebGL view is Y-up: store (x, z, y).
      const stored = [p[0], p[2], p[1]];
      const storedN = [n[0], n[2], n[1]];
      for (let k = 0; k < 3; k++) {
        verts[i * 18 + v * 6 + k] = stored[k];
        verts[i * 18 + v * 6 + 3 + k] = storedN[k];
        min[k] = Math.min(min[k], stored[k]);
        max[k] = Math.max(max[k], stored[k]);
      }
    }
  }
  center = min.map((lo, k) => (lo + max[k]) / 2);
  radius = Math.max(...max.map((hi, k) => hi - min[k])) / 2 || 1;
  vertexCount = count * 3;
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, verts, gl.STATIC_DRAW);
}

function draw() {
  if (!program || !vertexCount) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = canvas.clientWidth * dpr, h = canvas.clientHeight * dpr;
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w; canvas.height = h;
  }
  gl.viewport(0, 0, w, h);
  const dark = document.documentElement.dataset.theme === 'dark';
  gl.clearColor(...(dark ? [0.07, 0.08, 0.09] : [0.96, 0.97, 0.98]), 1);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const aspect = w / h, near = 0.1, far = 100;
  const f = 1 / Math.tan(0.35);
  const proj = [f / aspect, 0, 0, 0, 0, f, 0, 0,
    0, 0, (far + near) / (near - far), -1,
    0, 0, 2 * far * near / (near - far), 0];
  const cx = Math.cos(rotX), sx = Math.sin(rotX);
  const cy = Math.cos(rotY), sy = Math.sin(rotY);
  const s = zoom / radius;
  // model = T(0,0,-3.2) * Rx * Ry * S(s) * T(-center), Z-up to Y-up
  const rot = [
    cy, 0, -sy,
    sx * sy, cx, sx * cy,
    cx * sy, -sx, cx * cy,
  ];
  const m = new Float32Array(16);
  for (let col = 0; col < 3; col++) {
    for (let row = 0; row < 3; row++) {
      m[col * 4 + row] = rot[row * 3 + col] * s;
    }
  }
  m[12] = -(rot[0] * center[0] + rot[1] * center[1] + rot[2] * center[2]) * s;
  m[13] = -(rot[3] * center[0] + rot[4] * center[1] + rot[5] * center[2]) * s;
  m[14] = -3.2 - (rot[6] * center[0] + rot[7] * center[1] + rot[8] * center[2]) * s;
  m[15] = 1;
  const mvp = new Float32Array(16);
  for (let col = 0; col < 4; col++) {
    for (let row = 0; row < 4; row++) {
      mvp[col * 4 + row] = [0, 1, 2, 3].reduce(
        (sum, k) => sum + proj[k * 4 + row] * m[col * 4 + k], 0);
    }
  }
  gl.uniformMatrix4fv(gl.getUniformLocation(program, 'mvp'), false, mvp);
  gl.uniformMatrix3fv(gl.getUniformLocation(program, 'nm'), false,
    new Float32Array([rot[0], rot[3], rot[6], rot[1], rot[4], rot[7],
                      rot[2], rot[5], rot[8]]));
  const posLoc = gl.getAttribLocation(program, 'pos');
  const normLoc = gl.getAttribLocation(program, 'norm');
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.enableVertexAttribArray(posLoc);
  gl.enableVertexAttribArray(normLoc);
  gl.vertexAttribPointer(posLoc, 3, gl.FLOAT, false, 24, 0);
  gl.vertexAttribPointer(normLoc, 3, gl.FLOAT, false, 24, 12);
  gl.drawArrays(gl.TRIANGLES, 0, vertexCount);
}

function animate() {
  if (!dialog.open) return;
  if (spinning) rotY += 0.008;
  draw();
  requestAnimationFrame(animate);
}

async function openViewer(button) {
  if (!program) initGL();
  viewerTitle.textContent = button.dataset.title;
  viewerNote.textContent = button.dataset.note;
  viewerDownload.href = button.dataset.stl;
  viewerDownload.textContent = 'Download ' + button.dataset.file;
  rotX = -0.9; rotY = 0.6; zoom = 0.82;
  spinning = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  dialog.showModal();
  viewerNote.textContent = 'Loading model…';
  try {
    const response = await fetch(button.dataset.stl);
    if (!response.ok) throw new Error(response.status);
    parseSTL(await response.arrayBuffer());
    viewerNote.textContent = button.dataset.note;
  } catch (error) {
    viewerNote.textContent = 'Could not load the STL; use the download link.';
    vertexCount = 0;
  }
  animate();
}

for (const button of document.querySelectorAll('.view-btn')) {
  button.addEventListener('click', () => openViewer(button));
}
document.getElementById('viewer-close')
  .addEventListener('click', () => dialog.close());
const pointers = new Map();
let pinchDistance = null;
function clampZoom() { zoom = Math.max(0.4, Math.min(4, zoom)); }
canvas.addEventListener('pointerdown', (event) => {
  pointers.set(event.pointerId, [event.clientX, event.clientY]);
  spinning = false;
  canvas.setPointerCapture(event.pointerId);
  pinchDistance = null;
});
canvas.addEventListener('pointermove', (event) => {
  if (!pointers.has(event.pointerId)) return;
  const previous = pointers.get(event.pointerId);
  pointers.set(event.pointerId, [event.clientX, event.clientY]);
  if (pointers.size === 2) {
    const [a, b] = [...pointers.values()];
    const distance = Math.hypot(a[0] - b[0], a[1] - b[1]);
    if (pinchDistance) {
      zoom *= distance / pinchDistance;
      clampZoom();
    }
    pinchDistance = distance;
    return;
  }
  rotY += (event.clientX - previous[0]) * 0.01;
  rotX += (event.clientY - previous[1]) * 0.01;
  rotX = Math.max(-1.5, Math.min(1.5, rotX));
});
function endPointer(event) {
  pointers.delete(event.pointerId);
  pinchDistance = null;
}
canvas.addEventListener('pointerup', endPointer);
canvas.addEventListener('pointercancel', endPointer);
canvas.addEventListener('keydown', (event) => {
  const step = 0.15;
  if (event.key === 'ArrowLeft') rotY -= step;
  else if (event.key === 'ArrowRight') rotY += step;
  else if (event.key === 'ArrowUp') rotX -= step;
  else if (event.key === 'ArrowDown') rotX += step;
  else if (event.key === '+' || event.key === '=') zoom *= 1.1;
  else if (event.key === '-' || event.key === '_') zoom *= 0.9;
  else if (event.key === '0') { rotX = -0.9; rotY = 0.6; zoom = 0.82; }
  else return;
  event.preventDefault();
  spinning = false;
  rotX = Math.max(-1.5, Math.min(1.5, rotX));
  clampZoom();
});
canvas.addEventListener('wheel', (event) => {
  event.preventDefault();
  spinning = false;
  zoom *= event.deltaY < 0 ? 1.1 : 0.9;
  clampZoom();
}, { passive: false });
"""


def format_mm(value: float) -> str:
    """Format a millimetre dimension without trailing zeros."""
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def dimensions(file_name: str) -> str:
    """Return 'X × Y × Z mm' for an output, from the checker table.

    Raises KeyError if the manifest lists an output the checker does
    not know about; the caller turns that into a loud build failure
    instead of publishing a card with invented dimensions.
    """
    expected_min, expected_max = check_stl.EXPECTED[file_name]
    sizes = [hi - lo for lo, hi in zip(expected_min, expected_max)]
    return " × ".join(format_mm(size) for size in sizes) + " mm"


def load_models() -> list[dict]:
    """Load and validate the model entries from models.json."""
    with (REPO_ROOT / "models.json").open(encoding="utf-8") as f:
        manifest = json.load(f)
    models = manifest["models"]
    if not models:
        raise ValueError("models.json lists no models")
    names = [model.get("name") for model in models]
    if len(names) != len(set(names)):
        raise ValueError(f"duplicate model names in models.json: {names}")
    basenames = [Path(model.get("image", "")).name for model in models]
    if len(basenames) != len(set(basenames)):
        raise ValueError(
            f"duplicate image basenames in models.json: {basenames}")
    for model in models:
        for key in ("name", "category", "status", "summary", "source",
                    "image", "image_alt", "outputs"):
            if not model.get(key):
                raise ValueError(f"model entry missing {key!r}: {model!r}")
        if model["category"] not in CATEGORIES:
            raise ValueError(
                f"unknown category {model['category']!r} for "
                f"{model['name']!r}; expected one of {CATEGORIES}")
        if model["status"] not in STATUSES:
            raise ValueError(
                f"unknown status {model['status']!r} for "
                f"{model['name']!r}; expected one of {STATUSES}")
        if model["status"] == "render-verified" and not model.get("warning"):
            raise ValueError(
                f"{model['name']!r} is render-verified but has no "
                "warning; the not-test-printed label is required")
        if model["status"] != "render-verified" and model.get("warning"):
            raise ValueError(
                f"{model['name']!r} is {model['status']} but carries "
                "a warning; status and warning disagree")
        if not (REPO_ROOT / model["source"]).is_file():
            raise ValueError(f"model source missing: {model['source']}")
        if not (REPO_ROOT / model["image"]).is_file():
            raise ValueError(f"model image missing: {model['image']}")
        for output in model["outputs"]:
            dimensions(output["file"])  # KeyError = manifest/checker drift
    return models


def render_card(model: dict, available_stls: set[str]) -> str:
    """Render one model card as an HTML fragment."""
    rows = []
    for output in model["outputs"]:
        define = output.get("define", "")
        part = define.split("=", 1)[1].strip('"') if define else "—"
        actions = ""
        if output["file"] in available_stls:
            controls = ("Drag to rotate, scroll or pinch to zoom, "
                        "arrow keys rotate, +/- zoom, 0 resets.")
            note = (
                "Not test-printed yet — render-verified only. "
                "Print the test piece first. " + controls
                if model["status"] == "render-verified"
                else controls
            )
            stl_url = (
                f"stls/{output['file']}?v="
                f"{cache_bust(REPO_ROOT / 'openscad_scripts/stls' / output['file'])}"
            )
            actions = (
                f' <button class="view-btn" data-stl="'
                f'{html.escape(stl_url)}" '
                f'data-file="{html.escape(output["file"])}" '
                f'data-title="{html.escape(model["name"])}'
                f'{" — " + html.escape(part) if part != "—" else ""}" '
                f'data-note="{html.escape(note)}">View 3D</button> '
                f'<a href="{html.escape(stl_url)}" '
                f'download>Download</a>'
            )
        rows.append(
            "<tr>"
            f"<td><code>{html.escape(output['file'])}</code>{actions}</td>"
            f"<td>{html.escape(part)}</td>"
            f"<td>{html.escape(dimensions(output['file']))}</td>"
            "</tr>"
        )
    warning = ""
    if model["status"] == "render-verified":
        warning = (
            f'<div class="warning"><strong>Not test-printed yet.</strong> '
            f"{html.escape(model['warning'])}</div>"
        )
    image_name = Path(model["image"]).name
    image_v = cache_bust(REPO_ROOT / model["image"])
    return f"""<article class="card" data-category="{html.escape(model['category'])}">
  <img src="assets/{html.escape(image_name)}?v={image_v}"
       alt="{html.escape(model['image_alt'])}"
       width="960" height="720" loading="lazy">
  <div class="card-body">
    <span class="category">{html.escape(model['category'])}</span>
    <h2>{html.escape(model['name'])}</h2>
    <p>{html.escape(model['summary'])}</p>
    {warning}
    <table>
      <thead><tr><th>STL output</th><th>Part</th><th>Bounding box</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
    <p class="source">Source:
      <a href="{REPO_URL}/blob/main/{html.escape(model['source'])}">
        <code>{html.escape(model['source'])}</code></a>
    </p>
  </div>
</article>"""


def render_nav(current: str) -> str:
    """Render the site navigation with the current page marked."""
    links = []
    for href, label in (("index.html", "Catalog"), ("about.html", "About")):
        current_attr = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{current_attr}>{label}</a>')
    return (
        '<div class="top-bar"><nav class="site-nav">'
        + "".join(links)
        + "</nav>"
        + render_theme_picker()
        + "</div>"
    )


def render_page(models: list[dict], available_stls: set[str]) -> str:
    """Render the full catalog page."""
    cards = "\n".join(
        render_card(model, available_stls) for model in models
    )
    output_count = sum(len(model["outputs"]) for model in models)
    categories = ["All"] + sorted({model["category"] for model in models})
    if len(available_stls) == output_count:
        downloads_note = (
            "Each output above has a 3D view and an STL download, "
            "rendered and checker-verified by the same pipeline CI "
            "enforces."
        )
    elif available_stls:
        downloads_note = (
            f"{len(available_stls)} of {output_count} outputs above "
            "have a 3D view and an STL download in this build; the "
            "rest were not rendered when this page was generated."
        )
    else:
        downloads_note = (
            "This local build has no STL downloads or 3D views: no "
            "STLs were rendered when it was generated. The deployed "
            "catalog renders and checker-verifies every output first."
        )
    hero_v = cache_bust(REPO_ROOT / "docs/assets/hero-collage.png")
    chips = "".join(
        f'<button class="chip" data-category="{html.escape(category)}" '
        f'aria-pressed="{"true" if category == "All" else "false"}">'
        f"{html.escape(category)}</button>"
        for category in categories
    )
    head = render_head(
        "openscad-toolkit — parametric OpenSCAD models for the "
        "Bambu Lab P1S",
        "Parametric OpenSCAD models, calibration prints, and "
        "render-and-verify tooling for the Bambu Lab P1S.",
        "index.html",
    )
    return f"""<!DOCTYPE html>
<html lang="en" data-theme-mode="auto" data-theme="light">
{head}
<body>
<a class="skip-link" href="#main">Skip to models</a>
<header>
  {render_nav("index.html")}
  <h1>openscad-toolkit</h1>
  <p class="tagline">Parametric OpenSCAD models, calibration prints, and
  render-and-verify tooling for the Bambu Lab P1S. Everything is designed
  in millimeters. Sizes below are checker-verified bounding boxes — the
  same numbers CI enforces on every rendered STL. This page is generated
  from <code>models.json</code>, so it cannot drift from the models.</p>
  <img class="hero" src="assets/hero-collage.png?v={hero_v}"
       alt="Six models from the catalog: infinity cube, figure box,
       gift tag box, card tray, CD box, and money box"
       width="1500" height="846">
</header>
<main id="main">
  <div class="toolbar">
    <label for="filter">Filter models</label>
    <input id="filter" type="search"
           placeholder="e.g. tolerance, lid, tower (press / to focus)">
    <span id="count" role="status" aria-live="polite"></span>
  </div>
  <div class="chips">{chips}</div>
  <div class="grid">
{cards}
  </div>
  <section class="notes">
    <h2>Downloads and rendering them yourself</h2>
    <p>{downloads_note} Models
    marked <strong>not test-printed yet</strong> are render-verified
    only — their snap, spring, or hinge fit has not been proven on a
    real printer, so print the test piece named on the card first.
    To customize a model, clone the repo and render — a successful run
    ends with {output_count} <code>PASS</code> lines, one per STL, each
    checked for bounding box and closed mesh.</p>
    <pre><code>git clone {REPO_URL}.git
cd openscad-toolkit
./scripts/export_stl.sh        # Linux / macOS
.\\scripts\\export_stl.ps1      # Windows (PowerShell)</code></pre>
    <p>Requires OpenSCAD 2021.01 or newer and Python 3.9 or newer.
    Start with the calibration models, and print the ZenDrive lid
    before the box. Full instructions, printing notes, and the Bambu
    P1S reference are in the
    <a href="{REPO_URL}#readme">README</a>.</p>
  </section>
</main>
<footer>
  <p><a href="{REPO_URL}">enonymous1/openscad-toolkit</a> · MIT licensed ·
  Model images are OpenSCAD preview renders, not photographs of prints.</p>
</footer>
<button id="to-top" hidden>Back to top</button>
<dialog id="viewer">
  <h2 id="viewer-title"></h2>
  <p class="viewer-note" id="viewer-note"></p>
  <canvas id="viewer-canvas" tabindex="0" role="img"
    aria-label="3D model view. Drag to rotate, scroll or pinch
      to zoom, arrow keys rotate, plus and minus zoom, zero resets.">
  </canvas>
  <div class="viewer-bar">
    <a id="viewer-download" href="#" download>Download STL</a>
    <button class="view-btn" id="viewer-close">Close</button>
  </div>
</dialog>
<script>{THEME_JS}</script>
<script>{FILTER_JS}</script>
<script>{VIEWER_JS}</script>
</body>
</html>
"""


def render_about(models: list[dict]) -> str:
    """Render the background page: OpenSCAD, workflow, honesty rules."""
    output_count = sum(len(model["outputs"]) for model in models)
    untested = sum(
        1 for model in models if model["status"] == "render-verified")
    tested_names = [model["name"] for model in models
                    if model["status"] == "test-printed"]
    calibration_names = [model["name"] for model in models
                         if model["status"] == "calibration"]
    rest = []
    if tested_names:
        rest.append(
            "test-printed on a real printer: "
            + ", ".join(tested_names))
    if calibration_names:
        rest.append(
            "calibration pieces with no fit mechanism to prove: "
            + ", ".join(calibration_names))
    rest_sentence = (
        "The models without the warning are " + "; ".join(rest) + "."
        if rest else "Every model currently carries the warning."
    )
    head = render_head(
        "About — openscad-toolkit",
        "What OpenSCAD is, how this toolkit's render-and-verify "
        "workflow works, and what has and has not been test-printed.",
        "about.html",
    )
    return f"""<!DOCTYPE html>
<html lang="en" data-theme-mode="auto" data-theme="light">
{head}
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header>
  {render_nav("about.html")}
  <h1>About this toolkit</h1>
  <p class="tagline">Parametric models designed in code, verified by
  rendering, and labeled honestly about what has actually been printed.</p>
</header>
<main class="prose" id="main">
  <h2>What OpenSCAD is</h2>
  <p><a href="https://openscad.org/">OpenSCAD</a> is a free, open-source
  CAD program where models are written as scripts instead of drawn with
  a mouse. A model is code: dimensions are variables, shapes are built
  from primitives combined with union, difference, and intersection, and
  the same script renders a 20 mm cubelet or a 30 mm one by changing a
  number. That makes it a natural fit for functional prints — boxes,
  trays, wallets, calibration pieces — where exact millimeters matter
  more than sculpted surfaces.</p>
  <p>Every model here exposes its useful dimensions as Customizer
  parameters with ranges, so adjusting capacity, wall thickness, or fit
  tolerance is a slider change in OpenSCAD's Customizer panel, not a
  code edit. Parameters that would produce a broken or unprintable part
  fail loudly with an assertion instead of rendering quietly wrong
  geometry.</p>

  <h2>Render and verify</h2>
  <p>The catalog currently lists {len(models)} models and
  {output_count} STL outputs. None of the numbers on the catalog page
  are hand-typed: <code>models.json</code> is the single manifest the
  export scripts render from, and the bounding boxes come from the
  checker's expected-dimensions table. A full export renders every
  model and checks each STL for bounding box and closed mesh; CI runs
  the same checks on every push, plus the unit tests and this site's
  build. If the manifest, the checker, and a model ever disagree, the
  build fails instead of publishing a wrong card.</p>
  <p>Models are designed for a Bambu Lab P1S (256 mm build plate) and
  assert their footprint against it, but nothing is P1S-exclusive:
  anything that fits your plate and holds tolerance will print them.</p>

  <h2>What "render-verified" means</h2>
  <p>{untested} of the {len(models)} models carry a
  <strong>not test-printed yet</strong> warning. Their geometry renders
  as a single closed mesh with the documented dimensions, and fit
  mechanisms (snaps, springs, hinges, ribs) are checked geometrically —
  clearances, overlaps, volume counts — but no physical print has
  proven the snap force or hinge freedom yet. The warning on each card
  names the test print that would settle it. {rest_sentence}
  STL downloads and 3D views are
  offered for every model, with the not-test-printed warning carried
  on the card and in the viewer: download freely, but print the test
  piece first before trusting a fit.</p>

  <h2>How models get in</h2>
  <ul>
    <li>Parametric first: dimensions that matter are Customizer
    parameters with ranges and loud assertions.</li>
    <li>Render-verified before commit: closed mesh, expected bounding
    box, preview image inspected, catalog card generated.</li>
    <li>Honest labels: anything unproven on a real printer says so on
    its card, with the test that would prove it.</li>
    <li>Generated drafts are treated as sketches, not sources: several
    models here started as AI-generated scripts whose geometry was
    broken in ways only rendering revealed, and were redesigned rather
    than transcribed.</li>
  </ul>
  <p>Full printing notes, the P1S reference, and the export scripts are
  in the <a href="{REPO_URL}#readme">README</a>. Back to the
  <a href="index.html">catalog</a>.</p>
</main>
<footer>
  <p><a href="{REPO_URL}">enonymous1/openscad-toolkit</a> · MIT licensed ·
  Model images are OpenSCAD preview renders, not photographs of prints.</p>
</footer>
<script>{THEME_JS}</script>
</body>
</html>
"""


def render_404() -> str:
    """Render the not-found page (GitHub Pages serves it for 404s)."""
    head = render_head(
        "Not found — openscad-toolkit",
        "That page does not exist in the openscad-toolkit catalog.",
        "404.html",
    )
    return f"""<!DOCTYPE html>
<html lang="en" data-theme-mode="auto" data-theme="light">
{head}
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header>
  {render_nav("")}
  <h1>Not found</h1>
  <p class="tagline">That page does not exist. The catalog lists
  every model; the About page explains the workflow.</p>
</header>
<main id="main">
  <p><a href="index.html">Back to the catalog</a> ·
  <a href="about.html">About this toolkit</a></p>
</main>
<footer>
  <p><a href="{REPO_URL}">enonymous1/openscad-toolkit</a> · MIT licensed</p>
</footer>
<script>{THEME_JS}</script>
</body>
</html>
"""


def render_robots() -> str:
    """Render robots.txt pointing crawlers at the sitemap."""
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def render_sitemap() -> str:
    """Render sitemap.xml for the two public pages."""
    urls = "".join(
        f"  <url><loc>{SITE_URL}/{page}</loc></url>\n"
        for page in ("", "about.html")
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}</urlset>\n"
    )


def build(out_dir: Path) -> Path:
    """Build the site into out_dir; return the index.html path.

    The output directory is cleaned first, so a local rebuild after
    removing or renaming a model cannot leave stale assets or STLs
    behind. Refuses to clean the repo root, its parent, or any
    ancestor of it — those are never a site output directory.
    """
    models = load_models()
    resolved = out_dir.resolve()
    if resolved == REPO_ROOT or resolved in REPO_ROOT.parents:
        raise ValueError(
            f"refusing to clean {resolved}: it contains the repo")
    if out_dir.is_dir():
        for child in out_dir.iterdir():
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    images = {model["image"] for model in models}
    images.add("docs/assets/hero-collage.png")
    for image in sorted(images):
        shutil.copyfile(REPO_ROOT / image, assets_dir / Path(image).name)
    stls_dir = REPO_ROOT / "openscad_scripts" / "stls"
    available_stls = set()
    if stls_dir.is_dir():
        site_stls = out_dir / "stls"
        site_stls.mkdir(parents=True, exist_ok=True)
        for model in models:
            for output in model["outputs"]:
                source = stls_dir / output["file"]
                if source.is_file():
                    shutil.copyfile(source, site_stls / output["file"])
                    available_stls.add(output["file"])
    index = out_dir / "index.html"
    index.write_text(render_page(models, available_stls), encoding="utf-8")
    (out_dir / "about.html").write_text(render_about(models),
                                        encoding="utf-8")
    (out_dir / "404.html").write_text(render_404(), encoding="utf-8")
    (out_dir / "robots.txt").write_text(render_robots(), encoding="utf-8")
    (out_dir / "sitemap.xml").write_text(render_sitemap(),
                                         encoding="utf-8")
    (out_dir / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    return index


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "_site",
        help="output directory (default: _site under the repo root)",
    )
    args = parser.parse_args(argv[1:])
    try:
        index = build(args.out_dir)
    except (OSError, ValueError, KeyError) as exc:
        print(f"FAIL site build: {exc}", file=sys.stderr)
        return 1
    print(f"Built {index}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
