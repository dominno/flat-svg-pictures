# flat-svg-pictures skill

This folder is the whole `flat-svg-pictures` agent skill: the instructions in [SKILL.md](SKILL.md), the helper in
`scripts/` and its documentation in `references/`. The helper uses only the Python 3.9+ standard library.
The agent starts it when a request matches its description, or you invoke it by name (`/flat-svg-pictures` or `$flat-svg-pictures`).

| Path | Contents |
|---|---|
| [`SKILL.md`](SKILL.md) | What the agent does, in order, and the rules it follows |
| `scripts/flat-svg-pictures.py` | The launcher: puts `scripts/` on `sys.path` and runs the `flat_svg_pictures` package |
| `scripts/flat_svg_pictures/` | The helper, in layers: `core/`, `port/`, `adapters/`, `app/`, `cli/` ([architecture](references/architecture.md)) |
| [`references/`](references/architecture.md) | [Architecture](references/architecture.md) and [commands](references/commands.md) |
| `agents/openai.yaml` | Codex metadata |
| [`LICENSE`](LICENSE) | The MIT license, a copy of the repository's |

```sh
python3 scripts/flat-svg-pictures.py --version
python3 scripts/flat-svg-pictures.py doctor
```

Installation and the full overview: the [project README](https://github.com/dominno/flat-svg-pictures#readme).
