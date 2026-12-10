# Goal — mt-frontmatter-lint app page

Before starting this step:

- In tools/mt-frontmatter-lint/ only, add app/index.html: an offline page wrapping frontmatter_lint.py logic in-browser.
- Page behaviour: paste SKILL.md text; flag unclosed front matter, duplicate keys, and missing/empty name/description; show a 0/1-style result (0 clean, 1 problems, mirroring CLI exit codes 0/1).
- Add app/ to README usage.
- Update GOAL.md before starting (this file) and ARTIFACTS.md after.
- Keep checker/test unchanged: do not edit frontmatter_lint.py or self_test.py.
- Run python3 tools/mt-frontmatter-lint/self_test.py and log real output; mark UNTESTED if the run is unavailable.

Status at writing: goal recorded before the app/README/ARTIFACTS edits in the same commit. Run unavailable from this environment — marked UNTESTED in README.md and ARTIFACTS.md pending the host self-test run.
