# flat-svg-pictures skill

This folder is the whole `flat-svg-pictures` agent skill: the instructions in [SKILL.md](SKILL.md), the helper in
`scripts/` and its documentation in `references/`. The helper uses only the Python 3.9+ standard library.
The agent starts it when a request matches its description, or you invoke it by name (`/flat-svg-pictures` or `$flat-svg-pictures`).

| Path | Contents |
|---|---|
| [`SKILL.md`](SKILL.md) | The method, step by step: palette, object inventory, drawing, composing, animating, verifying |
| `scripts/flat-svg-pictures.py` | The launcher: puts `scripts/` on `sys.path` and runs the `flat_svg_pictures` package |
| `scripts/flat_svg_pictures/` | The helper, in layers: `core/`, `port/`, `adapters/`, `app/`, `cli/` ([architecture](references/architecture.md)) |
| [`references/`](references/style.md) | [Style](references/style.md), [objects](references/objects.md), [animation](references/animation.md), [verification](references/verification.md), [pitfalls](references/pitfalls.md), [commands](references/commands.md), [architecture](references/architecture.md) |
| [`assets/tokens.css`](assets/tokens.css) | A neutral starter palette: materials in three tones, sign colours, zones, shadow and veil |
| `agents/openai.yaml` | Codex metadata |
| [`LICENSE`](LICENSE) | The MIT license, a copy of the repository's |

```sh
python3 scripts/flat-svg-pictures.py --version
python3 scripts/flat-svg-pictures.py doctor
python3 scripts/flat-svg-pictures.py new-object crate --dir pictures --what "A wooden crate that holds goods."
python3 scripts/flat-svg-pictures.py lint pictures --tokens assets/tokens.css
python3 scripts/flat-svg-pictures.py sheet pictures
```

Installation and the full overview: the [project README](https://github.com/dominno/flat-svg-pictures#readme).
