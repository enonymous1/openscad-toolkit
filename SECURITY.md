# Security policy

## Reporting a vulnerability

Please report security issues privately through GitHub: open the
repository's **Security** tab and choose **Report a vulnerability**
(private vulnerability reporting), rather than filing a public
issue. Include what you found, how to reproduce it, and the impact
you expect. You should get a response within a few days.

## Scope notes

This repo is OpenSCAD source, standard-library Python scripts, and
a generated static catalog site: no server code, no accounts, no
database, and the catalog pages load no external assets. The
realistic issue classes are therefore a script that does something
unexpected with a crafted `models.json` or STL, content injection
into the generated catalog through a future change, a compromised
action in the build pipeline, and anything accidentally committed
to the repository. Reports about any of those are welcome.

Models marked not test-printed are a print-safety/honesty label,
not a security issue; the warning on each card names the test
print that would settle the fit.
