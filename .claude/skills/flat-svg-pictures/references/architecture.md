# Architecture

The helper in `scripts/flat_svg_pictures/` is a hexagon (ports and adapters). `tests/test_architecture.py` in the
repository checks the rules marked **(tested)** by reading the code, and tests each check on bad and good examples;
the other rules are conventions to keep in review. The checks themselves live in `tests/hexagon/`, the same files the
hexagonal-skill-creator's `hexskill audit` runs over any skill, so the repository and an audit judge it alike. CI
also runs a type checker (mypy, pinned in `requirements-dev.txt`) over the helper: through the typed slots it compares
each adapter with its port's Protocol, rules marked **(type-checked)**. A static check cannot see everything: code
that builds names at run time (`getattr(module, name)`, `exec` of a built string) gets past it. Treat the tests as a
guard rail, not a proof.

## Layers

| Folder | Holds | May import |
|---|---|---|
| `core/` | Pure rules and data: settings (`config.py`), errors (`errors.py`), the `doctor` health rules (`health.py`). No I/O, no clock, no printing. | `core` |
| `port/` | Declarations only: one module per role with a `Protocol`, its errors and the `Slot` its adapter is bound to (`system.py`); the slot itself (`binding.py`). | `core`, `port` |
| `adapters/` | The ports' implementations (`local_system.py`) and `process.py`, the only module that starts programs. The only code that touches files, the network, the clock or other programs. | `core`, `port`, `adapters` |
| `app/` | Use cases (`doctor.py`): plain values in, results out; the outside world only through port slots. | `core`, `port`, `app` |
| `cli/` | The driving adapter: the parser (`parser.py`), one `<name>_cmd.py` per command listed in `registry.py`, printing (`output.py`) and the composition root (`wiring.py`). | `core`, `app`, `cli`; only `wiring.py` also imports `port` and `adapters` |

The package root holds only the version (`__init__.py`) and `__main__.py` **(tested)**. Dependencies point inward:
`cli -> app -> core, port` and `adapters -> port -> core` **(tested, including imports inside functions)**.

## This helper

| Layer | Modules |
|---|---|
| `core/` | `svg.py` (a small strict SVG reader), `colors.py` (colours and tokens), `css.py` (rules, `@keyframes`, animations), `lint.py` with `lint_style.py`, `lint_motion.py` and `lint_objects.py`, `findings.py`, `objects.py` and `signs.py` (the object scaffold), `scale.py`, `timeline.py`, `sheet.py`, `digest.py`, `capture.py` (the `Shot` to take), `markup.py` (escaping), `health.py`, `config.py` (every limit and rule value), `errors.py` |
| `port/` | `files` (read, write and list files), `tokens` (load a token file), `browser` (optional: say what is missing, take a shot), `clock` (now, for manifests only), `system` (doctor's machine facts) |
| `adapters/` | `files.py` (the local file system), `tokens.py` (reads the file, parses it with `core.colors`), `browser.py` (Playwright with Chromium, imported inside its methods), `clock.py` (UTC), `local_system.py`, `process.py` |
| `app/` | one use case per command: `doctor`, `new_object`, `lint`, `scale_check`, `timeline`, `sheet`, `digest`, `capture` |
| `cli/` | one `<name>_cmd.py` per command, listed in `registry.py`; `wiring.py` binds the five ports |

The clock reaches only the `generated` field of a digest manifest, so the same sources always give the same picture
bytes. The browser is optional: without it `capture` fails with a "not run" message and `doctor` warns.

Style packs use the existing `files` port: `app/stylepacks.py` loads and validates the installed JSON files;
`core/stylepack.py` parses them into frozen data, `core/rule_registry.py` defines the vocabulary, and
`core/lint_profile.py` checks pack-specific declarations and budgets. `lint` and `doctor` share that loader.
`core/lint_readtime.py` computes caption reading holds from explicit timeline opacity stops with the selected
pack's reading rate and pad; it reads no spec files and does not change timeline output.
`core/lint_print.py` checks print-family plates with pure bounded geometry from `core/plate_geometry.py`;
`core/colors.py` computes explicit overprint fallback tokens. The `paper` command follows the same hexagon:
`cli/paper_cmd.py` calls `app/paper.py`, which resolves tokens and writes through ports; `core/paper.py` owns
validation, a specified seeded PRNG and SVG generation. It never uses the clock or process-global random state.

Ink geometry stays pure in `core/stroke.py` (local seeded generator and path output) and `core/stroke_geometry.py`
(polyline/Bezier sampling). `app/stroke.py` reads and writes through `files`; `cli/stroke_cmd.py` only handles flags
and output. `core/draw.py` builds one-shot reveal CSS and validates its targets; `core/lint_ink.py` checks explicit
ground-fill paint order. The existing timeline composes draw CSS with travel without changing station-only output.

`core/camera.py` parses camera poses and produces bounded reciprocal-zoom transform samples; `timeline.py`
composes its CSS with travel and reveals. `core/lint_camera.py` checks screen separation, pack move grammar and
fixed ink widths. `core/css_selectors.py` shares the simple source selector reader with isometric checks. Camera
advice remains data in style packs; `lint --explain camera` returns it through the existing style-pack use case.

Isometric generation uses `core/iso.py` for scene validation and fragment serialization, `core/iso_geometry.py`
for world-space surfaces and projection, and `app/iso.py` for scene/token reads and the fragment write through
existing ports. `cli/iso_cmd.py` drives it. `core/lint_iso.py` adds checks only for packs of family `iso`, with
screen-space transforms in `core/iso_transform.py`. `core/json_data.py` shares duplicate-key rejection between
scene and style-pack parsing. Test-only `_test-` pack folders are excluded by the app loader.

Measured verification adds `core/look.py` (numeric measures), `look_geometry.py` (sampled source outlines and affine
transforms), `look_scene.py` (subject paint resolution), `look_motion.py` (timeline evidence), and `frames.py` (PNG
header dimensions). The `look` and `strip` use cases use existing ports; strip reuses `core/sheet.py`. Capture range
planning remains in `core/capture.py`. Digest may run look, recording its results and all measurement dependencies.

## Rules

- **Hexagonal.** `core/` and `app/` import only pure standard library modules from an allowlist, by their exact
  names (`PURE_MODULES` in `tests/hexagon/rules.py`: `re`, `json`, `csv`, `collections.abc`, `dataclasses`, `typing`,
  `datetime` and the like; from `pathlib` only `PurePath` and `PurePosixPath`), never `os`, `subprocess`, sockets or
  third-party packages, and nothing with `import *`; they do not call the I/O functions of allowed modules
  (`posixpath.exists`, `posixpath.abspath`, ...) or reach through them to another module (`posixpath.os`, or
  `urllib.request` after `import urllib.parse`); they do not use `open`, `eval`, `exec`, `__import__` or
  `__builtins__` unless they define such a name themselves; and they do not read the clock (`datetime.now`,
  `date.today`, aliased or not): pass the date in, or read it through a `clock` port **(tested)**. Parsing text a
  use case was given (`csv.reader` over lines, `json.loads`) is pure and belongs in `core/`; reading the file is an
  adapter's work. They reach the outside only through a port, at call time:
  `system.use().find_tool('git')`, never at import time (module level, class bodies, default values, decorators),
  and never by importing a slot by name **(tested)**.
- **Ports only declare.** A port module imports only typing helpers, `datetime`, `decimal` and `core`; at module
  level it holds imports, classes and constant or `Slot(...)` assignments; what runs at import (class bodies,
  default values, decorators) calls nothing but `Slot`, `TypeVar`, `NewType`, `dataclass`, `field`, `frozenset`,
  `tuple` and `auto`, and no port names `open` or another builtin that does I/O; its Protocol methods are stubs, its
  other classes (errors, dataclasses, enums) have no methods, and it has no lambdas **(tested)**. Its errors subclass
  `core.errors.Failed`, so the command line reports them with exit code 1 without importing the port.
- **One process seam.** Only `adapters/process.py` imports `subprocess` or `ctypes` (also by
  `importlib.import_module`); nothing else uses `os.system`, `os.exec*`, `os.spawn*`, `os.fork`,
  `asyncio.create_subprocess_*` or `ProcessPoolExecutor`, under any alias or through another module (`shutil.os`); no
  call into `subprocess` or the seam passes `shell=` (also through `**{...}`); only adapters import the seam, and
  none takes its private names; the launcher is held to the same rule and imports only `os`, `sys` and the cli
  **(tested)**. `process.run()` itself refuses an argv that runs a shell with a command option (`sh -c`, `bash -lc`,
  `env sh -c`, `cmd /c`, `powershell -Command`) or with no script, however the list was built **(tested)**.
- **Only the command line talks to the user.** Only `cli/` (and `__main__.py`) prints (`print`, also as
  `say = print`, and `pprint.pprint`), reads input, logs, warns, exits (`sys.exit`, `exit()`), starts a debugger,
  touches `sys.stdout`, `sys.stderr`, `sys.stdin` (or their `sys.__stdout__` originals) or `sys.argv`, or parses
  arguments **(tested)**. An adapter that cannot do its work raises its port's error instead of exiting, so the
  command line reports it, as JSON with `--json`.
- **Single responsibility.** One role per module. Modules have at most 400 lines and functions at
  most 50 **(tested)**. A command handler parses flags, calls one use case and prints its result.
- **Open/closed.** A new external system is a new port module, a new adapter module, two lines in `cli/wiring.py`
  and a test; a new command is a new `cli/<name>_cmd.py` listed in `cli/registry.py`, its use case and a test.
  Existing modules stay unchanged.
- **Liskov substitution.** Every port is bound in `cli/wiring.py`, and every adapter class a binding names
  (`Adapter` or `module.Adapter`, alternatives chosen by configuration included) has each method of the port's
  Protocol **(tested)**. Parameters, return types, properties and data members must match the Protocol
  **(type-checked, through `<role>.use.bind(...)`; a factory function only when it declares its return type; test
  doubles are not checked)**.
- **Interface segregation.** A port's `Protocol` has at most 7 members **(tested)**; split a
  bigger role.
- **Dependency inversion.** Use cases depend on ports; only `cli/wiring.py` names adapters, binds slots, and gives
  nothing but `wire()` to other modules, however it is imported; a name taken from a module that imported it counts
  as the module it came from (`cli/` cannot take a port slot from `app/`); the package root holds only the version
  **(tested)**.
- **DRY.** No two functions of four statements or more (nested ones count, so a body that is one `try` or `with`
  block is compared too) have the same body, even with renamed local variables **(tested; copies with other changes
  are not found)**. Shared logic moves into `core/`.
- **KISS.** Standard library only; no plug-in discovery or metaprogramming: the wiring is plain code to read.

## Slots and adapters

`port/<role>.py` ends with `use: Slot[<Protocol>] = Slot('<role>')`. `cli/wiring.py` binds a factory, usually the
adapter class: `<role>.use.bind(MyAdapter)`. The first `use()` builds the adapter, so a command builds only the
adapters it needs; keep adapter constructors free of I/O and read settings in the methods. To choose between two
adapters (a real service or a local fake, say), decide in `wiring.py`, for example from an environment variable.
Tests swap an adapter for a fake with `with <role>.use.bound(fake): ...`. Never cache `use()` or what it returns
(`functools.lru_cache`, a module variable): the cached adapter outlives `bound()`, and the test runs the real one
(**tested** for cache decorators).

## Add a port and its adapter

1. `port/<role>.py`: a `Protocol` with the few methods the use cases need, its errors, and the slot.
2. `adapters/<name>.py`: a class with exactly those methods, doing the real work.
3. `cli/wiring.py`: import both above `# add-port: imports` and bind the adapter above `# add-port: bindings`.
4. `tests/test_<role>_port.py`: test the use case with a fake inside `<role>.use.bound(fake)`, and the adapter
   against temporary files or a local fake service, offline.

The hexagonal-skill-creator does all four with `hexskill add-port <role> --adapter <name> --repo .`; replace the
lines it marks `# scaffold:`.

## Add a command

Write `cli/<name>_cmd.py` with `add_parser(subparsers)` and `run(args)`: it calls one use case from `app/` and prints
through `cli/output.py`. List the module in `cli/registry.py` and document it in [commands](commands.md). The creator
does this with `hexskill add-command <name> --repo .`.

## Dependencies

The helper uses only the standard library, so an installed skill folder runs without an install step. If a package
is truly needed, keep it out of `core/` and `app/` and import it inside the methods of one adapter, not at the top
of the module: `cli/wiring.py` imports every adapter module, so a top-level import of a missing package would break
every command, `doctor` included. When the import fails, raise the port's `Failed` error with the install command,
and document that command in `SKILL.md` and the README. Add the package to `requirements-dev.txt` too, so that the
tests and the type checker in CI can import it.

## Exit codes

`0` success; `1` the command ran and failed (`core.errors.Failed`, a failed `doctor` check); `2` invalid arguments;
`4` a rule refused the input (`core.errors.Refused`); `130` interrupted. With `--json` an error prints
`{"ok": false, "error": ..., "message": ...}`.
