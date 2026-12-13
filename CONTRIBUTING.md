# Contributing

Thanks for helping improve openscad-toolkit. The README's
"Adding a model" section is the model-specific guide; this file
covers the gates every change has to pass.

## Before you open a pull request

Run the same gates CI runs (single-line commands, PowerShell-safe
where the command exists on Windows):

```powershell
python -m unittest discover tests -v
```

```powershell
ruff check --no-cache scripts/ tests/
```

```sh
./scripts/export_stl.sh
python3 scripts/check_stl.py openscad_scripts/stls
python3 scripts/build_site.py --out-dir _site
```

A successful export ends with one `PASS` line per STL (29 at the
time of writing) and a summary line. If a gate fails, fix the
model or the script — do not commit generated STLs to work
around it.

## Ground rules

- `models.json` is the single render list. Both export scripts,
  the checker, and the catalog site read it; adding a model means
  editing the manifest and `scripts/check_stl.py`'s `EXPECTED`
  table, never adding render calls to the scripts. Every model
  carries an explicit `status` (`render-verified`,
  `test-printed`, or `calibration`) and the warning field must
  agree with it — the tests enforce this.
- Honest labels: anything not proven on a real printer says so
  on its catalog card, with the test print that would prove it.
  Do not remove a not-test-printed warning without a test print.
- The Python scripts stay standard-library only and compatible
  with Python 3.9 (CI tests 3.9 and 3.12). A change that adds a
  dependency or raises the floor needs to argue for itself in
  the PR description.
- `scripts/export_stl.ps1` stays pure ASCII and PowerShell 5.1
  compatible, and keeps parity with `export_stl.sh` (including
  `-SkipCheck` semantics: unverified STLs are an explicit
  choice, never a silent fallback).
- Keep the catalog's theme picker behavior intact: Light/Dark/
  Auto, Auto follows the OS live, the stored value is the mode,
  no flash on load. The tests guard the markup; behavior changes
  need test updates in the same PR.
- Keep the Pages workflow split into validate / build / deploy
  jobs. See `docs/workflows.md` for why, and update that file in
  the same commit as any workflow change.
- Recapture the README screenshots when the catalog UI changes
  visibly, and update `screenshots/manifest.json` with them (see
  `screenshots/README.md`).
- Add a CHANGELOG entry for user-visible changes, and update
  README counts/history when they move — the tests guard the
  model/output counts, but not the prose around them.
