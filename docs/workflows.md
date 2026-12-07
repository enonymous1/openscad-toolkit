# Workflows

What automation runs on this repo, when, and why. Update this file
in the same commit as any workflow change, so it never describes a
setup that no longer exists.

## At a glance

| Automation | File | When it runs | What it does |
| --- | --- | --- | --- |
| CI | `.github/workflows/ci.yml` | Push to `main`, and pull requests to `main` | Unit tests, render every model in `models.json` with OpenSCAD, verify STL bounding boxes and closed meshes, validate the profile JSON, fail if a generated artifact is tracked |
| Release | `.github/workflows/release.yml` | Push of a `v*.*.*` tag | Verify the tag matches the newest CHANGELOG heading, re-run tests and the render pipeline, then create a GitHub Release with a source zip and `SHA256SUMS.txt` |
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
- **No STL assets, on purpose:** rendered STLs are not attached
  until the ZenDrive lid fit has been test-printed. Shipping them
  earlier would bless geometry that is only render-verified.
- **Permissions:** read-only until the final job, which alone gets
  `contents: write` to create the release.
- **Versioning:** the tag and the newest CHANGELOG heading move
  together; the verify job enforces it. Prove a changed release
  workflow with an `-rc` tag first, check the assets, then tag the
  real release on the same commit.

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
