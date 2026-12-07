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
import html
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_stl  # noqa: E402

REPO_URL = "https://github.com/enonymous1/openscad-toolkit"

CSS = """
:root {
  color-scheme: light dark;
  --bg: #f6f7f9;
  --surface: #ffffff;
  --text: #1a1d21;
  --muted: #5b6470;
  --border: #d9dee6;
  --accent: #8a6d00;
  --warn-bg: #fdf3e0;
  --warn-border: #e3b341;
  --warn-text: #6b4e00;
  --code-bg: #eef1f5;
}
@media (prefers-color-scheme: dark) {
  :root {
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
  }
}
* { box-sizing: border-box; }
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
  max-height: 420px;
  object-fit: cover;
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
dialog#viewer .viewer-note { color: var(--muted); margin: 0 0 10px; font-size: 0.92rem; }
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
  const dark = matchMedia('(prefers-color-scheme: dark)').matches;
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
let dragging = null;
canvas.addEventListener('pointerdown', (event) => {
  dragging = [event.clientX, event.clientY];
  spinning = false;
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener('pointermove', (event) => {
  if (!dragging) return;
  rotY += (event.clientX - dragging[0]) * 0.01;
  rotX += (event.clientY - dragging[1]) * 0.01;
  rotX = Math.max(-1.5, Math.min(1.5, rotX));
  dragging = [event.clientX, event.clientY];
});
canvas.addEventListener('pointerup', () => { dragging = null; });
canvas.addEventListener('wheel', (event) => {
  event.preventDefault();
  spinning = false;
  zoom = Math.max(0.4, Math.min(4, zoom * (event.deltaY < 0 ? 1.1 : 0.9)));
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
    for model in models:
        for key in ("name", "category", "summary", "source", "image",
                    "image_alt", "outputs"):
            if not model.get(key):
                raise ValueError(f"model entry missing {key!r}: {model!r}")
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
            note = (
                "Not test-printed yet — render-verified only. "
                "Print the test piece first."
                if model.get("warning")
                else "Drag to rotate, scroll to zoom."
            )
            actions = (
                f' <button class="view-btn" data-stl="stls/'
                f'{html.escape(output["file"])}" '
                f'data-file="{html.escape(output["file"])}" '
                f'data-title="{html.escape(model["name"])}'
                f'{" — " + html.escape(part) if part != "—" else ""}" '
                f'data-note="{html.escape(note)}">View 3D</button> '
                f'<a href="stls/{html.escape(output["file"])}" '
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
    if model.get("warning"):
        warning = (
            f'<div class="warning"><strong>Not test-printed yet.</strong> '
            f"{html.escape(model['warning'])}</div>"
        )
    image_name = Path(model["image"]).name
    return f"""<article class="card" data-category="{html.escape(model['category'])}">
  <img src="assets/{html.escape(image_name)}" alt="{html.escape(model['image_alt'])}" loading="lazy">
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
      <a href="{REPO_URL}/blob/main/{html.escape(model['source'])}"><code>{html.escape(model['source'])}</code></a>
    </p>
  </div>
</article>"""


def render_nav(current: str) -> str:
    """Render the site navigation with the current page marked."""
    links = []
    for href, label in (("index.html", "Catalog"), ("about.html", "About")):
        current_attr = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{current_attr}>{label}</a>')
    return '<nav class="site-nav">' + "".join(links) + "</nav>"


def render_page(models: list[dict], available_stls: set[str]) -> str:
    """Render the full catalog page."""
    cards = "\n".join(
        render_card(model, available_stls) for model in models
    )
    output_count = sum(len(model["outputs"]) for model in models)
    categories = ["All"] + sorted({model["category"] for model in models})
    chips = "".join(
        f'<button class="chip" data-category="{html.escape(category)}" '
        f'aria-pressed="{"true" if category == "All" else "false"}">'
        f"{html.escape(category)}</button>"
        for category in categories
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="Parametric OpenSCAD models, calibration prints, and render-and-verify tooling for the Bambu Lab P1S.">
<title>openscad-toolkit — parametric OpenSCAD models for the Bambu Lab P1S</title>
<style>{CSS}</style>
</head>
<body>
<header>
  {render_nav("index.html")}
  <h1>openscad-toolkit</h1>
  <p class="tagline">Parametric OpenSCAD models, calibration prints, and
  render-and-verify tooling for the Bambu Lab P1S. Everything is designed
  in millimeters. Sizes below are checker-verified bounding boxes — the
  same numbers CI enforces on every rendered STL. This page is generated
  from <code>models.json</code>, so it cannot drift from the models.</p>
  <img class="hero" src="assets/hero-assembled.png"
       alt="Rendered ZenDrive U9M box with the lid seated in its groove">
</header>
<main>
  <div class="toolbar">
    <label for="filter">Filter models</label>
    <input id="filter" type="search" placeholder="e.g. tolerance, lid, tower (press / to focus)">
    <span id="count"></span>
  </div>
  <div class="chips">{chips}</div>
  <div class="grid">
{cards}
  </div>
  <section class="notes">
    <h2>Downloads and rendering them yourself</h2>
    <p>Each output above has a 3D view and an STL download, rendered
    and checker-verified by the same pipeline CI enforces. Models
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
  <canvas id="viewer-canvas"></canvas>
  <div class="viewer-bar">
    <a id="viewer-download" href="#" download>Download STL</a>
    <button class="view-btn" id="viewer-close">Close</button>
  </div>
</dialog>
<script>{FILTER_JS}</script>
<script>{VIEWER_JS}</script>
</body>
</html>
"""


def render_about(models: list[dict]) -> str:
    """Render the background page: OpenSCAD, workflow, honesty rules."""
    output_count = sum(len(model["outputs"]) for model in models)
    untested = sum(1 for model in models if model.get("warning"))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="What OpenSCAD is, how this toolkit's render-and-verify workflow works, and what has and has not been test-printed.">
<title>About — openscad-toolkit</title>
<style>{CSS}</style>
</head>
<body>
<header>
  {render_nav("about.html")}
  <h1>About this toolkit</h1>
  <p class="tagline">Parametric models designed in code, verified by
  rendering, and labeled honestly about what has actually been printed.</p>
</header>
<main class="prose">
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
  names the test print that would settle it. Models without the warning
  are the calibration pieces and the original ZenDrive box body; even
  there, the lid fit is the open item. STL downloads and 3D views are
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
</body>
</html>
"""


def build(out_dir: Path) -> Path:
    """Build the site into out_dir; return the index.html path."""
    models = load_models()
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    images = {model["image"] for model in models}
    images.add("docs/assets/hero-assembled.png")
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
