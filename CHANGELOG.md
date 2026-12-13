# Changelog

The version scheme follows the other IFDD repositories: `YY.MM.XY`, X is the
variant (0 development/demo, 1 first production variant, …), Y the attempt;
releases before 26.11.11 followed `YY.MM.N`. Earlier tags of this repository
(up to v26.11.2) have no entries here.

## [Unreleased]

- README_1st: the honesty notes name the first run of level 3 on GitHub.
- `test_the_blocks_run` lists the blocks that ran; the workflow shows it
  (`pytest -rP`).
- CHANGELOG: the version scheme `YY.MM.XY`.
- Screenshots: `tests/screenshots.py` signs in as `ifdd-demo`, checks the ui
  dashboard (version of be), the list of products (be answers 200) and the
  Grafana overview, then takes 1280×800 pictures. Level 3 runs it at the
  marker in step 5 when `IFDD_README_SCREENSHOTS` is set; the workflow
  uploads them as the artifact `screenshots` (Playwright pinned in
  `tests/requirements-full.txt`).
- Screenshots: the script gets the browsers of Playwright through
  `PLAYWRIGHT_BROWSERS_PATH`; the blocks run in a fresh home directory without
  them (first run of level 3 on 2026-12-12).
- Screenshots: Grafana signs in from a fresh browser context; with the
  Keycloak session of the ui the login form did not appear (single sign-on).
  A failed check leaves `failed-<step>.png`; the artifact is uploaded after a
  failure too.
- Screenshots: the Grafana picture waits for a row of "Objects with time
  series" (an @id of be) instead of five seconds; "No data" fails the check
  (ts 26.12.11, re-tagged on 2026-12-12, fixes the query).
- Screenshots: a fourth picture, `grafana-object.png` (dashboard IFDD object
  with the curves of the first object); the list of products without the
  ripple of the click.
- README_1st: step 5 shows the four pictures ("What to expect", German "Das
  erwartet Dich") from `docs/screenshots/`; the link test also checks `href`
  and `src` of HTML links and images.

## [26.12.11] - 2026-12-11

- Version aligned across all ifdd-de repositories (26.12.11).
- `README_1st_en.md` and `README_1st_de.md`: a running installation on one
  Linux machine in a few copyable shell blocks, and a first overview of the
  system; linked from `README.md`.
- `tests/test_readme_1st.py` with the workflow `readme-1st.yml`: both pages
  have the same shell blocks, the blocks pass `bash -n` and run (levels 2 and
  3), the links exist.
- `CONTRIBUTING.md`: the German page as the one exception to English.
