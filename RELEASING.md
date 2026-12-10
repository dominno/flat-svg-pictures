# Releasing

1. List the changes under **Unreleased** in the [changelog](CHANGELOG.md).
2. Pick the version ([semantic versioning](https://semver.org/)) and let the hexagonal-skill-creator set it
   everywhere (`hexskill release X.Y.Z --repo .`), or set it by hand:
   `__version__` in [`scripts/flat_svg_pictures/__init__.py`](.claude/skills/flat-svg-pictures/scripts/flat_svg_pictures/__init__.py)
   (`pyproject.toml` reads it from there), `"version"` in [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json),
   a `## X.Y.Z — YYYY-MM-DD` heading under **Unreleased** in the changelog, and `"version"` under `"spec"` in
   `.hexskill.json` if the repository has one. `tests/test_skill_layout.py` checks that the first three agree.
3. Run `.venv/bin/python -m pytest -q` (Windows: `.venv\Scripts\python`) and wait for CI, including the Skills CLI install job.
4. Tag and publish: `git tag vX.Y.Z && git push origin main vX.Y.Z`, then create a GitHub release from the tag with
   the changelog entry as its notes. Plugin users get the new version through the manifest's `version`.
5. Check the published skill: `npx skills add dominno/flat-svg-pictures --list` shows `flat-svg-pictures`.
