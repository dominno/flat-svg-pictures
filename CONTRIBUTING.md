# Contributing

Bug reports, documentation fixes and new features are welcome. Open an issue first for larger changes, and report
security problems privately as described in [SECURITY.md](SECURITY.md).

## Setup

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

On Windows: `py -3 -m venv .venv`, `.venv\Scripts\pip install -r requirements-dev.txt`,
`.venv\Scripts\python -m pytest -q`; turn on symbolic links first (Developer Mode, then
`git config --global core.symlinks true` before cloning) so `.agents/skills/flat-svg-pictures` is a link. The suite runs
offline and needs no account.

## Project rules

- Python 3.9+ standard library only at run time; `pytest` and `mypy` only for tests. The optional browser adapter
  imports Playwright inside its methods: without it `capture` reports "not run" and the real-browser tests skip;
  install Playwright and Chromium yourself to run them.
- Everything the skill needs at run time stays in [`.claude/skills/flat-svg-pictures/`](.claude/skills/flat-svg-pictures/README.md):
  installers copy that folder alone. Files outside it (this guide, the README, `tests/`, `.github/`) are for the
  repository only. `.agents/skills/flat-svg-pictures` is a relative symlink to it for Codex; do not replace it with a copy.
- `SKILL.md` stays at 200 lines or fewer and links only inside the skill folder.
- The code follows the layers and rules in
  [the architecture reference](.claude/skills/flat-svg-pictures/references/architecture.md), which also lists what
  `tests/test_architecture.py` checks and what it cannot.
- Use only fake data and invented keys in tests, examples and bug reports.

## Check a change

```sh
.venv/bin/python -m pytest -q                         # Windows: .venv\Scripts\python
.venv/bin/python -m mypy .claude/skills/flat-svg-pictures/scripts   # the type check CI runs (mypy needs Python 3.10+)
git diff --check
npx skills add "$PWD" --list   # the Skills CLI still discovers flat-svg-pictures
```

Add a test for every behaviour change and a [changelog](CHANGELOG.md) entry under **Unreleased** (until the first
release, describe the skill in the first version's entry instead). Releases follow [RELEASING.md](RELEASING.md).
Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).
