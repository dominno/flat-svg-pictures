# Commands

Run the helper as `python3 "<skill>/scripts/flat-svg-pictures.py" <command>`; `--help` after any command lists its
options. With `--json` a command prints one JSON object with an `ok` field, errors included.

| Command | What it does | Changes anything? |
|---|---|---|
| `--version` | Prints `flat-svg-pictures <version>` | no |
| `doctor [--json]` | Checks the Python version and the programs listed in `core/config.py`; exits 1 when a required one is missing | no |
| `new-object <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
| `lint <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
| `scale-check <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
| `timeline <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
| `sheet <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
| `digest <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
| `capture <target> [--json]` | TODO: say what it does | TODO: say whether it changes anything |
<!-- add-command: rows -->

Add a row for every command you add ([how](architecture.md#add-a-command)). Exit codes are listed in
[architecture](architecture.md#exit-codes).
