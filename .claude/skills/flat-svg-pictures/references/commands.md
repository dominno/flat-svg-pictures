# Commands

Run the helper as `python3 "<skill>/scripts/flat-svg-pictures.py" <command>`; `--help` after any command lists its
options. With `--json` a command prints one JSON object with an `ok` field, errors included.

| Command | What it does | Changes anything? |
|---|---|---|
| `--version` | Prints `flat-svg-pictures <version>` | no |
| `doctor [--json]` | Checks the Python version and the programs listed in `core/config.py`; exits 1 when a required one is missing | no |
<!-- add-command: rows -->

Add a row for every command you add ([how](architecture.md#add-a-command)). Exit codes are listed in
[architecture](architecture.md#exit-codes).
