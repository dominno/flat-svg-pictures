# Commands

Run the helper as `python3 "<skill>/scripts/flat-svg-pictures.py" <command>`; `--help` after any command lists its
options. With `--json` a command prints one JSON object with an `ok` field, errors included. Paths may be relative
to the current folder.

| Command | What it does | Changes anything? |
|---|---|---|
| `--version` | Prints `flat-svg-pictures <version>` | no |
| `doctor [--json]` | Checks Python, validates all style packs and checks whether the optional browser for `capture` (Playwright with Chromium) is ready | no |
| `new-object <name> --dir <folder> --what <text> [--state <s>] [--json]` | Writes the starting file of one catalogue object: the base file with its states table, or one state file on the base file's canvas | writes one new `.svg`; never overwrites |
| `lint <folder or file> --tokens <file> [--style <slug>] [--strict] [--json]` | Checks every `.svg` against the selected pack's rules; exits 1 on an error (with `--strict`, also on a warning) | no |
| `lint --list-styles [--json]` | Lists installed packs, with slug, title, family and summary; needs no target or tokens | no |
| `lint --explain <rule> [--style <slug>] [--json]` | Shows the selected pack's symptom, cause and fix advice for a registered rule; needs no target or tokens | no |
| `scale-check <view.svg> [--json]` | Checks that each class of placed object is drawn at one scale and that every `data-s` matches its transform; exits 1 otherwise | no |
| `timeline <spec.json> [--into <svg> \| --out <css>] [--json]` | Turns a story timeline spec into CSS: arrival times, the travelling token, the station reactions, a seamless loop and reduced motion | writes `--out`, or the marked block of `--into`; otherwise prints |
| `sheet <folder> [--out <html>] [--title <text>] [--json]` | Writes an HTML contact sheet of every `.svg` under the folder, each at 1x on a floor tint and at 2x on white | writes the sheet (default `<folder>/index.html`) |
| `digest <folder> [--input <file>]... [--write] [--json]` | With `--write`, records the sha256 of the folder's `.svg`, `.html` and `.css` files and of the inputs; without, reports CURRENT, STALE, CHANGED or MISSING (exit 1 unless CURRENT) | with `--write`, writes `<folder>/digest.json` |
| `capture <file> --out <png> [--at <s>] [--scale <k>] [--reduced-motion] [--json]` | Writes a PNG of an `.svg` or `.html` file with every animation paused at `--at` seconds; needs Playwright with Chromium, else exits 1 with "not run" | writes the PNG |
<!-- add-command: rows -->

## new-object

| Option | Default | Meaning |
|---|---|---|
| `<name>` | required | lowercase words joined by single hyphens, starting with a letter (`cargo-box`) |
| `--dir` | required | the catalogue folder; created when missing |
| `--what` | required | one sentence: what the object shows (becomes `<desc>`) |
| `--state` | `idle` | `idle` writes `<name>.svg`; any other state of the base file's table writes `<name>--<state>.svg` with the base file's canvas |
| `--width`, `--height` | 96 | the canvas in px at 1x (16 to 1024; base file only) |
| `--floor` | height - 8 | y of the floor line, in the lower half of the canvas (base file only) |
| `--origin` | width / 2 | x of the anchor on the floor line (base file only) |
| `--material` | the first with three tones | the material token; `<material>-shade` and `<material>-light` must exist too |
| `--tokens` | the skill's `assets/tokens.css` | the token file (CSS or JSON); needs `shadow`, and `sign-<kind>` plus `sign-ink` for a state with a sign |

Refused (exit 4): a bad name, an existing file, a state file before its base file, a state that is not in the table,
a floor line outside the lower half, a material without its tones, a sign without its colours.

## lint

Reads every `.svg` under the folder (hidden folders skipped), or the one file named. Each finding prints as
`<file>:<line>: <level> [<rule>] <message>`. Rules: `xml`, `root`, `flat`, `stroke`, `colour`, `opacity`, `radius`,
`text`, `steps`, `reduced-motion`, `rate`, `linear` (warning), `budget`, `keyframes`, `transform`, `states`, `style`,
`features`, `roles`, `accents`, `inks`, `text-size`. What each
one means: [style](style.md), [animation](animation.md), [objects](objects.md). A folder with no `.svg` file is a
failure (exit 1), not a pass.

`--style <slug>` defaults to `flat` and loads `<skill>/styles/<slug>/pack.json` through the files port. A root
`data-style="<slug>"` is optional; a different value produces a `style` finding. The marker does not choose a pack.
`--list-styles` and `--explain <rule>` are mutually exclusive information modes; both support `--json` and need
neither a target nor `--tokens`. An unknown rule or invalid pack is refused (exit 4); an unreadable pack fails
(exit 1). A known rule with no advice returns an empty pitfalls list. [Pack format and flat pitfalls](../styles/README.md).

## scale-check

Every element with `data-class` is a placed object; it needs a numeric `data-s` equal to the `scale()` in its own
`transform` (1 when it has none). Fails when a class is drawn at scales more than 2% apart, when a mark is missing
or wrong, or when no element is marked at all (nothing checked is not a pass).

## timeline

The spec fields are in [animation](animation.md#the-story-timeline). Refused (exit 4): a bad name, a loop outside 2
to 60 s, fewer than 2 or more than 6 stations, repeated station ids, an unknown reaction, a fade under 1/3 s, first
or last dwell shorter than the fade, a leg shorter than 1/3 s, two stations in a row at one point, `--into` without
both markers. `--json` prints `name`, `duration`, `arrivals` (`id`, `arrive`, `leave` in seconds, `arrive_pct`),
`stops`, `written` and `css`.

## sheet

Cards are sorted by path; a file that is not well-formed SVG gets a card with the reason. The page holds no date, so
the same pictures give the same bytes. The image sources are relative to the sheet, so keep the sheet and the folder
together.

## digest

`--input` paths are stored relative to the folder; a check reads them again from the manifest. `--manifest <name>`
changes the manifest's file name. `--json` prints `status`, `stale_inputs`, `changed`, `missing` and `unlisted`.

## capture

| Option | Default | Meaning |
|---|---|---|
| `--out` | required | the `.png` to write |
| `--width`, `--height` | the SVG's size; 1280 x 800 for HTML | the viewport in CSS px |
| `--scale` | 1 | device pixels per CSS px (2 for a 2x picture), at most 4 |
| `--at` | 0 | seconds into the animations (0 is the still pose) |
| `--reduced-motion` | off | emulate `prefers-reduced-motion: reduce` |

`FLAT_SVG_PICTURES_CHROMIUM` may name a Chromium or `headless_shell` binary to use instead of Playwright's own
download. Without Playwright or a browser it exits 1 with `not run: ...` and the install command.

## Exit codes

`0` success; `1` a check found a problem, or a command could not finish (a missing file, no browser); `2` invalid
arguments; `4` a rule refused the input; `130` interrupted. See [architecture](architecture.md#exit-codes).
