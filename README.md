# Flat SVG Pictures

Draws and animates flat vector pictures (icons, object illustrations, explainer infographics, animated diagrams and UI pictograms) in one consistent side-view style: rounded bodies in three tones, a flat contact shadow, no outlines, colours only from design tokens, state shown by a sign plus a live-text word. Grows a project catalogue of reusable objects (one file per object, fixed canvas and floor line, state table, review sheet) instead of substituting near misses, composes them at one scale per view with captions outside the drawing, and animates them with eased CSS on a story timeline (arrivals, reactions, seamless loops, reduced motion, at most 3 Hz). Verifies with a lint, contact sheets, frame captures and digests.

`flat-svg-pictures` is an [agent skill](https://agentskills.io) for Claude Code and Codex. Its helper script uses only the
Python 3.9+ standard library and follows a hexagonal (ports and adapters) layout that its tests enforce.
The agent starts it when a request matches its description, or you invoke it by name (`/flat-svg-pictures` or `$flat-svg-pictures`).

## Requirements

- Python 3.9 or newer.
- [Claude Code](https://claude.com/claude-code) or Codex to use it as a skill; the helper script also runs on its own.
- Node.js for the `npx skills` installer.

## Install

Run this in the project where you want to use the skill (add `-g` to install it for all your projects):

```sh
npx skills add dominno/flat-svg-pictures --skill flat-svg-pictures -a claude-code -a codex
```

Keep only the `-a` option for the agent you use. The installer copies the whole skill folder
([`.claude/skills/flat-svg-pictures`](.claude/skills/flat-svg-pictures/README.md)). Update with `npx skills update flat-svg-pictures`.

<details>
<summary>Alternative: the Claude Code plugin marketplace</summary>

```text
/plugin marketplace add dominno/flat-svg-pictures
/plugin install flat-svg-pictures@flat-svg-pictures
```

The plugin exposes the same skill folder, invoked as `/flat-svg-pictures:flat-svg-pictures`.
</details>

## Usage

| Agent | Invocation |
|---|---|
| Claude Code | `/flat-svg-pictures <request>` |
| Codex | `$flat-svg-pictures <request>` |

TODO: replace `<request>` above with one real request, and show what the skill answers.

Check the setup first:

```sh
python3 .claude/skills/flat-svg-pictures/scripts/flat-svg-pictures.py doctor
```

## How it works

The helper is a small hexagon: pure rules in `core/`, interfaces to the outside world in `port/`, their
implementations in `adapters/`, use cases in `app/` and the command line in `cli/`, which also wires each port to
its adapter. [Architecture and rules](.claude/skills/flat-svg-pictures/references/architecture.md) ·
[Commands](.claude/skills/flat-svg-pictures/references/commands.md)

## Development

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [changelog](CHANGELOG.md). Report security problems as described in
[SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 Dominik Szopa
