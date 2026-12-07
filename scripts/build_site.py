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

The site deliberately offers no STL downloads. Rendered STLs are
not published until the ZenDrive lid fit has been test-printed
(see README, Deployment); the site links to the .scad sources and
the render instructions instead.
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
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  margin: 28px 0 16px;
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
"""

FILTER_JS = """
const filter = document.getElementById('filter');
const cards = [...document.querySelectorAll('.card')];
const count = document.getElementById('count');
function applyFilter() {
  const q = filter.value.trim().toLowerCase();
  let shown = 0;
  for (const card of cards) {
    const match = !q || card.textContent.toLowerCase().includes(q);
    card.hidden = !match;
    if (match) shown += 1;
  }
  count.textContent = shown === cards.length
    ? cards.length + ' models'
    : shown + ' of ' + cards.length + ' models';
}
filter.addEventListener('input', applyFilter);
applyFilter();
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
        for key in ("name", "summary", "source", "image", "image_alt", "outputs"):
            if not model.get(key):
                raise ValueError(f"model entry missing {key!r}: {model!r}")
        if not (REPO_ROOT / model["source"]).is_file():
            raise ValueError(f"model source missing: {model['source']}")
        if not (REPO_ROOT / model["image"]).is_file():
            raise ValueError(f"model image missing: {model['image']}")
        for output in model["outputs"]:
            dimensions(output["file"])  # KeyError = manifest/checker drift
    return models


def render_card(model: dict) -> str:
    """Render one model card as an HTML fragment."""
    rows = []
    for output in model["outputs"]:
        define = output.get("define", "")
        part = define.split("=", 1)[1].strip('"') if define else "—"
        rows.append(
            "<tr>"
            f"<td><code>{html.escape(output['file'])}</code></td>"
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
    return f"""<article class="card">
  <img src="assets/{html.escape(image_name)}" alt="{html.escape(model['image_alt'])}" loading="lazy">
  <div class="card-body">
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


def render_page(models: list[dict]) -> str:
    """Render the full catalog page."""
    cards = "\n".join(render_card(model) for model in models)
    output_count = sum(len(model["outputs"]) for model in models)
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
    <input id="filter" type="search" placeholder="e.g. tolerance, lid, tower">
    <span id="count"></span>
  </div>
  <div class="grid">
{cards}
  </div>
  <section class="notes">
    <h2>Render them yourself</h2>
    <p>There are no STL downloads here yet: the ZenDrive lid fit is
    render-verified only, and publishing STLs would bless a fit that has
    not been test-printed. Clone the repo and render — a successful run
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
<script>{FILTER_JS}</script>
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
    index = out_dir / "index.html"
    index.write_text(render_page(models), encoding="utf-8")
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
