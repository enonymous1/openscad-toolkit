# Workflows

What automation runs on this repo, when, and why. Update this file
in the same commit as any workflow change, so it never describes a
setup that no longer exists.

## At a glance

| Automation | File | When it runs | What it does |
| --- | --- | --- | --- |
| CI | `.github/workflows/ci.yml` | Push to `main`, and pull requests to `main` | Unit tests, render every model in `models.json` with OpenSCAD, verify STL bounding boxes and closed meshes, validate the profile JSON, build the catalog site, fail if a generated artifact is tracked |
| Release | `.github/workflows/release.yml` | Push of a `v*.*.*` tag | Verify the tag matches the newest CHANGELOG heading, re-run tests and the render pipeline, then create a GitHub Release with a source zip and `SHA256SUMS.txt` |
| Pages | `.github/workflows/pages.yml` | Push to `main`, or manual dispatch | Build the static model catalog from `models.json` and deploy it to GitHub Pages |
| Dependabot | `.github/dependabot.yml` | Monthly (version updates); security updates as needed | One grouped PR for GitHub Actions bumps — the only ecosystem that applies, since the project has zero dependencies |

## CI

- **Trigger:** pushes to `main` and pull requests to `main`. Tag
  pushes do not run CI — the release workflow runs the same checks
  itself.
- **What it proves:** every model in `models.json` renders, each
  STL's bounding box matches `scripts/check_stl.py`'s `EXPECTED`
  table, every mesh is closed, the manifest and the checker agree,
  and no generated artifact (`.stl`, `.pdf`, `.gcode`, `.3mf`) is
  tracked.
- **Font check:** CI installs `fonts-liberation` and fails if
  Liberation Sans is not visible to fontconfig. The ZenDrive lid
  engraving asks for that font by name; without it OpenSCAD silently
  substitutes a fallback and the engraving changes width without
  failing any bounding-box check.
- **Permissions:** `contents: read` only. CI never writes to the
  repo.
- **Concurrency:** one run per ref; a newer push cancels the older
  run instead of queueing behind it.

## Release

- **Trigger:** pushing a tag matching `v*.*.*` (for example
  `v2.1.0`, or `v2.1.0-rc.1` for a prerelease), after pushing
  `main` so the workflow file is in the tagged commit. Branch
  pushes never release anything.
- **Jobs, in order:**
  1. `verify` — checks the tag matches the newest `CHANGELOG.md`
     heading (a `-` suffix is allowed for prereleases), so a
     mistyped tag fails before anything is published; then runs
     the unit tests and the full render-and-verify pipeline. Tag
     pushes skip CI, so this job is the gate.
  2. `release` — packages a source zip with `git archive`
     (`openscad-toolkit-<version>.zip`, files under a matching
     top-level folder), writes `SHA256SUMS.txt`, and creates the
     GitHub Release with generated notes. Tags containing `-` are
     marked prereleases. If no files match, the step fails instead
     of publishing an empty release.
- **No STL assets:** releases stay source-only; rendered STLs are
  published through the Pages catalog instead, where untested
  models carry their not-test-printed warning next to the
  download.
- **Permissions:** read-only until the final job, which alone gets
  `contents: write` to create the release.
- **Versioning:** the tag and the newest CHANGELOG heading move
  together; the verify job enforces it. Prove a changed release
  workflow with an `-rc` tag first, check the assets, then tag the
  real release on the same commit.

## Pages

- **Trigger:** pushes to `main`, plus manual dispatch. Pull
  requests never deploy; the site build is exercised on every
  push/PR by CI and `tests/test_build_site.py`.
- **Jobs, in order:**
  1. `build` — configures Pages, runs the unit tests, installs
     OpenSCAD, renders every STL with `scripts/export_stl.sh`
     (checker-verified, for the catalog's 3D viewer and downloads),
     generates the catalog and About page with
     `scripts/build_site.py` (from `models.json` plus the checker's
     `EXPECTED` dimensions, so the site cannot drift from the
     models), and uploads it as the Pages artifact.
  2. `deploy` — publishes the artifact to GitHub Pages. It alone
     gets `pages: write` and `id-token: write`.
- **Split on purpose:** build and deploy are separate jobs because
  a single job that uploads the artifact and deploys it in the same
  job intermittently fails with deploy-pages unable to see an
  artifact that uploaded fine moments earlier. Split, a failed
  deploy can be re-run on its own. (If a re-run ever reports
  multiple `github-pages` artifacts, delete the run's artifacts
  first, or push a fresh commit.)
- **Concurrency:** one Pages run at a time, never cancelled
  mid-deploy.
- **One-time setup:** repo Settings → Pages → Build and deployment
  → Source: **GitHub Actions**. Until that is set, the deploy job
  fails while the build job still runs as a check.
- **STL downloads and 3D viewer:** every output gets a download
  and an in-page WebGL view (self-contained, no CDN). Models that
  have not been test-printed carry that warning on the card and
  in the viewer.

## Dependabot

- **Ecosystem:** `github-actions` only. The Python code is standard
  library only and there is no package manifest, so there is nothing
  else for Dependabot to update.
- **Shape:** grouped (all actions in one PR) and monthly, so action
  bumps arrive as one reviewable change instead of a stack of
  single-action PRs. Coupled actions must move together in that PR.

## Actions used

Every `uses:` reference in this repo, where it comes from, and what
it is for. GitHub's own actions are published by the
[actions](https://github.com/actions) organization; community
actions are marked as such.

| Action | Pinned | Vendor / where to find it | Typical usage | Used here for |
| --- | --- | --- | --- | --- |
| `actions/checkout` | `v7` | GitHub — [github.com/actions/checkout](https://github.com/actions/checkout), also in the [Marketplace](https://github.com/marketplace/actions/checkout) | Check out the repository into the runner workspace; the first step of almost every workflow | Checking out `main`, pull requests, and release tags in CI and Release |
| `softprops/action-gh-release` | `v3` | Community (softprops) — [github.com/softprops/action-gh-release](https://github.com/softprops/action-gh-release), also in the [Marketplace](https://github.com/marketplace/actions/github-release) | Create or update a GitHub Release for a tag and upload asset files to it | Creating the release and uploading the source zip + `SHA256SUMS.txt`, with `fail_on_unmatched_files` so an empty release fails |
| `actions/configure-pages` | `v6` | GitHub — [github.com/actions/configure-pages](https://github.com/actions/configure-pages) | Extract GitHub Pages metadata (base URL, origin, path) and configure supported static site generators | Configuring Pages in the build job; this site is plain generated HTML, so no generator options are passed |
| `actions/upload-pages-artifact` | `v5` | GitHub — [github.com/actions/upload-pages-artifact](https://github.com/actions/upload-pages-artifact) | Package a directory of static assets as the `github-pages` artifact a Pages deployment consumes | Uploading the generated `_site/` catalog from the build job |
| `actions/deploy-pages` | `v5` | GitHub — [github.com/actions/deploy-pages](https://github.com/actions/deploy-pages) | Deploy an uploaded `github-pages` artifact as the repository's GitHub Pages site | Publishing the catalog in the deploy job; its `page_url` output feeds the `github-pages` environment |
