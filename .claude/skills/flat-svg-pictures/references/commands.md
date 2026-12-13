# Commands

Run the helper as `python3 "<skill>/scripts/flat-svg-pictures.py" <command>`; `--help` after any command lists its
options. With `--json` a command prints one JSON object with an `ok` field, errors included. Paths may be relative
to the current folder.

| Command | What it does | Changes anything? |
|---|---|---|
| `--version` | Prints `flat-svg-pictures <version>` | no |
| `doctor [--json]` | Checks Python, validates all style packs and checks whether the optional browser for `capture` (Playwright with Chromium) is ready | no |
| `new-object <name> --dir <folder> [--what <text>] [--state <s>] [--json]` | Writes the starting file of one catalogue object: the base file with its states table, or one state file copied from the base file | writes one new `.svg`; never overwrites |
| `lint <folder or file> --tokens <file> [--style <slug>] [--strict] [--json]` | Checks every `.svg` against the selected pack's rules; exits 1 on an error (with `--strict`, also on a warning) | no |
| `lint --list-styles [--json]` | Lists installed packs, with slug, title, family and summary; needs no target or tokens | no |
| `lint --explain <rule> [--style <slug>] [--json]` | Shows the selected pack's advice; `camera` also lists allowed moves and their expressions; needs no target or tokens | no |
| `scale-check <view.svg> [--json]` | Checks that each class of placed object is drawn at one scale and that every `data-s` matches its transform; exits 1 otherwise | no |
| `timeline <spec.json> [--into <svg> \| --out <css>] [--json]` | Turns a story timeline spec into CSS: travel, reactions, optional drawing reveals and camera poses, with reduced motion | writes `--out`, or the marked block of `--into`; otherwise prints |
| `stroke <spec.json> --out <file.svg-fragment> [--style <slug>] [--json]` | Turns seeded polylines and curves into normalized ink paths in the selected pack's width classes | writes the fragment |
| `sheet <folder> [--out <html>] [--title <text>] [--json]` | Writes an HTML contact sheet of every `.svg` under the folder, each at 1x on a floor tint and at 2x on white | writes the sheet (default `<folder>/index.html`) |
| `digest <folder> [--input <file>]... [--write] [--tokens <file>] [--style <slug>] [--timeline <spec>] [--json]` | With `--write`, records the sha256 of the folder's `.svg`, `.html`, `.css` and `.png` files and of the inputs; without, reports CURRENT, STALE, CHANGED or MISSING (exit 1 unless CURRENT) | with `--write`, writes `<folder>/digest.json` |
| `capture <file> --out <png> [--at <s> \| --range <a:b:step>] [--scale <k>] [--reduced-motion] [--json]` | Writes a PNG of an `.svg` or `.html` file with every animation paused at `--at` seconds; needs Playwright with Chromium, else exits 1 with "not run" | writes the PNG |
| `strip <frames...> --out <html> [--title <text>] [--json]` | Lays PNG frames on the existing sheet page at 1x and 2x, in argument order | writes HTML with relative image sources |
| `look <file or folder> --tokens <file> [--style <slug>] [--timeline <spec>] [--json]` | Measures source geometry, token contrast and motion evidence (a timeline plan, looping or one-shot, or an object state file's own loops); exits 1 if any measure fails, including a contrast warning | no |
| `iso <scene.json> --out <fragment> [--tokens <file>] [--json]` | Builds isometric boxes, footprint prisms, faceted cylinders and stratified stacks as depth-sorted polygons | writes a `<g>` SVG fragment |
| `paper --seed <int> --w <px> --h <px> --kind grain\|halftone-bands\|fibres --out <svg> [--tokens <file>] [--json]` | Generates one seeded paper group in a standalone SVG | writes one new `.svg`; never overwrites |
| `palette <tokens.css> [--min <dE>] [--json]` | Lists material bases closer than `--min` (default 20 Delta E), tones of different materials closer than 8, and material bases within 20 of a sign colour; exits 1 when it lists a pair | no |
| `catalogue list [--json]` | Lists each object of the starter catalogue shipped in the skill (`assets/catalogue`): name, title, canvas, states and desc | no |
| `catalogue add <name>... --dir <folder> [--tokens <file>] [--force] [--json]` | Copies the named objects' base and state files into a project catalogue; with `--tokens`, recolours each colour by token name to the project's values | writes the object files; never overwrites without `--force` |
<!-- add-command: rows -->

## new-object

| Option | Default | Meaning |
|---|---|---|
| `<name>` | required | lowercase words joined by single hyphens, starting with a letter (`cargo-box`) |
| `--dir` | required | the catalogue folder; created when missing |
| `--what` | required for the base file | one sentence: what the object shows (becomes `<desc>`); a state file copies the base file's `<desc>`, so leave it out there |
| `--state` | `idle` | `idle` writes `<name>.svg`; any other state of the base file's table writes `<name>--<state>.svg`: the base file's canvas, title, `<desc>` and drawing (shadow and body), the state's sign and, for a moving state, the eased motion around the drawing but not its shadow |
| `--width`, `--height` | 96 | the canvas in px at 1x (16 to 1024; base file only) |
| `--floor` | height - 8 | y of the floor line, in the lower half of the canvas (base file only) |
| `--origin` | width / 2 | x of the anchor on the floor line (base file only) |
| `--material` | the first with three tones | the material token; `<material>-shade` and `<material>-light` must exist too (base file only; a state file keeps the base file's drawing) |
| `--tokens` | the skill's `assets/tokens.css` | the token file (CSS or JSON); needs `shadow`, and `sign-<kind>` plus `sign-ink` for a state with a sign |

Refused (exit 4): a bad name, an existing file, a base file without `--what`, a state file before its base file, a
state that is not in the table, a state file whose `--what` or `--material` differs from the base file (a state file
never restates them; the same values pass), a floor line outside the lower half, a material without its tones, a sign
without its colours.

## lint

Reads every `.svg` under the folder (hidden folders skipped), or the one file named. Each finding prints as
`<file>:<line>: <level> [<rule>] <message>`. Rules: `xml`, `root`, `flat`, `stroke`, `colour`, `opacity`, `radius`,
`text`, `steps`, `reduced-motion`, `rate`, `linear` (warning), `budget`, `keyframes`, `transform`, `states`, `style`,
`features`, `roles`, `accents`, `inks`, `text-size`, `readtime`, `camera`; for ink packs, `weights`, `ink-order`,
`draw-ids`; for `family: iso`, `iso-axes`, `iso-tones`, `iso-order`, `iso-alpha`; for `family: print`,
`registration`, `plates-per-area`, `knockout`. What each
one means: [style](style.md), [animation](animation.md), [objects](objects.md). A folder with no `.svg` file is a
failure (exit 1), not a pass.

`rate` reads a stroke's duration only from the rule that starts the animation (the `animation` shorthand or
`animation-duration` beside `animation-name`); a rule that declares no duration is not rate-checked, never read as a
0 s stroke.

`--style <slug>` defaults to `flat` and loads `<skill>/styles/<slug>/pack.json` through the files port. A root
`data-style="<slug>"` is optional; a different value produces a `style` finding. The marker does not choose a pack.
`--list-styles` and `--explain <rule>` are mutually exclusive information modes; both support `--json` and need
neither a target nor `--tokens`. An unknown rule or invalid pack is refused (exit 4); an unreadable pack fails
(exit 1). A known rule with no advice returns an empty pitfalls list. [Pack format and flat pitfalls](../styles/README.md).
`--explain camera` additionally prints allowed moves and one-line expressions. JSON includes these as a `camera`
object, even when it is empty.

`readtime` checks fully opaque caption holds from the timeline's embedded opacity keyframes. The requirement is
`max(1.8, words / read_rate + read_pad)` seconds, excluding fades. Packs set top-level `read_rate` (positive, default
3 words/s) and `read_pad` (nonnegative, default 0.6 s). Each error reports the caption id, actual hold, required hold
and shortfall in seconds, in both text and JSON messages. Static pictures are skipped. `lint --explain readtime`
shows advice; `rules.readtime: false` disables the finding. [Reading-time scope](animation.md#caption-reading-time)

## paper

`--seed`, `--w`, `--h`, `--kind` and `--out` are required. The integer dimensions must be 1 to 16384 px, inclusive.
`--seed` accepts signed integers; the generator uses their low 32 bits and records the supplied seed. `--tokens`
defaults to the skill's `assets/tokens.css`; a custom CSS/JSON palette must define one opaque `paper-tone` colour.
`--kind` selects `grain` (stepped flecks), `halftone-bands` (rows of stepped dots) or `fibres` (stepped strips).

The output has width, height, matching viewBox and title, plus one `<g class="paper" data-paper="<kind>"
data-seed="<seed>" data-tone="paper-tone">` with an inherited token-value fill. Copy this group before ink plates
in a print picture. There are at most 384 marks, all within the canvas. No patterns, filters, scripts, fonts or
external references are emitted. These marks suggest paper texture; they do not simulate ink spread or physical
grain. The same seed, dimensions, kind and resolved token value produce identical SVG bytes.

An existing output, invalid dimensions, or missing/translucent paper tone is refused (exit 4). Unreadable token
files fail (exit 1). JSON success prints `ok`, `written`, `seed` and `kind`. See [Print family](style.md#print-family)
for plate markup, geometry limits and browser verification status.

## scale-check

Every element with `data-class` is a placed object; it needs a numeric `data-s` equal to the `scale()` in its own
`transform` (1 when it has none). Fails when a class is drawn at scales more than 2% apart, when a mark is missing
or wrong, or when no element is marked at all (nothing checked is not a pass).

## timeline

The spec fields are in [animation](animation.md#the-story-timeline). Refused (exit 4): a bad name, a loop outside 2
to 60 s, fewer than 2 or more than 6 stations, repeated station ids, an unknown reaction, a fade under 1/3 s, first
or last dwell shorter than the fade, a leg shorter than 1/3 s, two stations in a row at one point, `--into` without
both markers. `--json` prints `name`, `duration`, `arrivals` (`id`, `arrive`, `leave` in seconds, `arrive_pct`),
`stops`, `written`, `css` and `loop`.

Part reactions (`turn`, `lift`, `press`, `swing`, `sweep`, `flip`, on a station or in a `parts` list), ambient
loops (`ambient`) and one-shot plans (`"loop": false`) are described in [moving a part](animation.md#moving-a-part),
[ambient motion](animation.md#ambient-motion) and [one-shot state changes](animation.md#one-shot-state-changes).

| Spec field | Where | Values |
|---|---|---|
| `react` | station, `parts` row | `pulse`, `bob`, `appear`, `none`, `turn`, `lift`, `press`, `swing`, `sweep`, `flip` |
| `angle` / `angles` | `turn` | one angle (not 0, at most 360 either way), or 1 to 8 angles in order (the first not 0, none repeated in a row) |
| `origin` | `turn`, `swing`, `flip` | `[x, y]`, the pivot (for `flip` the mirror line x) in the part's own px |
| `dx`, `dy` | `lift`, `sweep` | px; at least one not 0 |
| `depth` | `press` | px down, > 0 (default 4) |
| `count` | `swing`, `sweep` | swings to alternate sides, 1 to 12 (default 2) |
| `delay`, `move`, `back`, `hold`, `mark` | all part reactions | seconds (`move` a list of one per angle with `angles`), `mark` true/false |
| `at` | `parts` row | start in seconds, >= 0 |
| `ambient` | top level | rows of `id`, `kind` (`turn`, `sweep`, `swing`, `sequence`), `period`, `still` and the kind's parameters |
| `period` | `ambient` row | seconds; must divide `duration` a whole number of times |
| `poses` | `sequence` | 2 to 16 of `{t, rotate, scale, dx, dy, opacity, origin}`, `t` from 0 to the period, last pose = first |

Also refused (exit 4): a missing or zero `angle`, both `angle` and `angles`, a `move` list without `angles` or of
another length, a missing `origin`, a `lift` or `sweep` with neither `dx` nor `dy`, a `depth` <= 0, a `count` outside
1 to 12, `move` or `back` under 1/3 s, a part that returns after the loop's end or lands after a one-shot's duration,
`hold` or `back` on a one-shot `turn`/`lift`/`flip` or on a part that ends at rest by itself (`swing`, `sweep`,
`angles` ending at 0), a mark that lands after `end`, unknown part parameters, part parameters on
`pulse`/`bob`/`appear`/`none`, a non-boolean `loop`, `"loop": false` with stations or with `ambient`, an ambient
`period` that does not divide `duration` (the message names the period), an ambient stroke under 1/3 s (whole
turns: each quarter), ambient motion that ends after its period, a `sequence` whose last pose differs from its first
or whose `t` does not rise from 0 to the period, a `still` outside the period, repeated ambient ids, more than 12
`@keyframes` together, and with `--into` a part, mark or ambient class that no element carries or that sits on an
element with a `transform` attribute (checked before writing).

A `draw` list adds ordered one-shot path reveals, and may replace `stations` entirely. See
[Drawing on](animation.md#drawing-on). Invalid draw times, overlapping entries, repeated IDs and a combined
keyframe count above 12 are refused. With `--into`, missing, repeated or unnormalized target paths are refused
before writing. CSS-only output defers that document check to ink lint. Drawing-only output has empty `arrivals`
and zero travel `stops`.

A `camera` list adds one-shot world transforms and can replace `stations`, or accompany travel and drawing.
Keys are `{t, x, y, zoom}` with an optional semantic `move`; see [Camera](animation.md#camera) for coordinate
semantics, reciprocal zoom sampling and the move vocabulary. Invalid keys, fast changes, boundary holds exceeding
16 stops or a combined count above 12 blocks are refused. `--into` requires separate `<name>-camera` and
`<name>-screen` groups and refuses captions/UI inside the world before writing. The `camera` lint rule checks
allowed moves, fixed ink widths and stops against the selected pack. Camera-only output has empty `arrivals`
and zero travel `stops`; rerunning a spec produces identical CSS and splicing is idempotent.

## stroke

Select an installed ink pack using the spec's `style` field or `--style <slug>`; if both are given they must agree.
Only `flat` ships publicly today, so install an ink pack before using this command. The internal test fixture is
not selectable as an installed style. A fragment inherits its stroke paint from the group you paste it into.

```json
{
  "style": "your-ink-pack",
  "seed": 1729,
  "weight": 2,
  "strokes": [
    {"id": "cup-rim", "points": [[20, 20], [90, 20], [90, 70], [20, 70]],
     "closed": true, "second_pass": true},
    {"id": "cup-handle", "start": [90, 30], "segments": [
      {"type": "Q", "control": [120, 10], "to": [120, 45]},
      {"type": "C", "control1": [125, 70], "control2": [105, 75], "to": [90, 60]},
      {"type": "L", "to": [90, 55]}
    ]}
  ]
}
```

This example assumes the installed pack permits widths `[1, 2, 3]`; `your-ink-pack` is a placeholder slug.

| Field | Default | Meaning |
|---|---|---|
| `style` | `--style` | Installed pack slug; family must be `ink`, with `allow: ["stroke"]` and nonempty `weights` |
| `seed` | 0 | Integer 0 through 4294967295 for a local deterministic generator |
| `weight` | required globally or per stroke | Numeric width class, exactly one of the pack's `weights` |
| `strokes` | required | 1 to 100 stroke objects, each with a unique lowercase, hyphen-separated `id` |
| `points` | alternative to segments | 2 to 1000 `[x, y]` points for an open polyline |
| `start`, `segments` | alternative to points | Start point and 1 to 1000 absolute `L`, `Q` or `C` segment objects as above |
| `closed` | false | Close to the start, then overshoot briefly along the opening edge |
| `pressure` | true | A short wider start, using the next wider pack class; requires one to exist |
| `second_pass` | false | A separate wobbled pass using the next thinner class; requires one to exist |

`closed`, `pressure`, `second_pass` and a `weight` override belong on each stroke. Coordinates must be finite
numbers within +/-1000000. Booleans do not count as numbers. Geometry is sampled at approximately 2 px intervals;
more than 20000 samples in one stroke is refused. Unknown spec, stroke and segment keys are refused.
IDs include generated `-start` and `-echo` suffixes, so user IDs must not collide with those. All paths have
`pathLength="1"`, `fill="none"`, rounded caps and joins. The generated passes carry `data-ink-owner` so a timeline
draw entry can reveal all of them. No colour, font, script or external reference is emitted.

`--out` is required. `--json` returns `written`, `style` and `fragment`. A malformed spec, unavailable width class,
non-ink pack or unsupported pressure/second-pass width is refused (exit 4); unreadable files fail (exit 1).

## sheet

Cards are sorted by path; a file that is not well-formed SVG gets a card with the reason. The page holds no date, so
the same pictures give the same bytes. The image sources are relative to the sheet, so keep the sheet and the folder
together.

## digest

`--input` paths are stored relative to the folder; a check reads them again from the manifest. `--manifest <name>`
changes the manifest's file name. `--json` prints `status`, `stale_inputs`, `changed`, `missing`, `unlisted` and
`look` (null when no look was recorded).

Use `--write --tokens <file> [--style <slug>] [--timeline <spec>]` to run look now and store its full numeric report
in the manifest's `look` member. The token file, selected pack and timeline spec are automatically hashed as inputs.
`--timeline` requires `--tokens`; `--tokens` requires `--write`. A later check reuses the recorded measures and checks
all source hashes; it does not pretend to have rerun look. Failed measures are recorded too and make both write and
check exit 1, even if the byte status is CURRENT. Legacy digests without `--tokens` remain byte checks.

## capture

| Option | Default | Meaning |
|---|---|---|
| `--out` | required | the `.png` to write |
| `--width`, `--height` | the SVG's size; 1280 x 800 for HTML | the viewport in CSS px |
| `--scale` | 1 | device pixels per CSS px (2 for a 2x picture), at most 4 |
| `--at` | 0 | seconds into the animations (0 is the still pose); exclusive with `--range` |
| `--range` | absent | `start:end:step` seconds, inclusive when the endpoint falls on the grid; 0 <= start <= end, step > 0, at most 1000 frames |
| `--reduced-motion` | off | emulate `prefers-reduced-motion: reduce` |

For example, `capture view.svg --out frames/t.png --range 0:8:0.5` writes `t-0000.png` through `t-0016.png`.
The output stem is a naming prefix; the unnumbered `t.png` is not written. Decimal grids avoid accumulated float
error; a nondivisible endpoint is not appended. All requests are validated before capturing. `--json` returns
`frames`, an ordered list of the same metadata as a single capture (`out`, dimensions, scale, `at`, bytes).
A browser failure may leave earlier successful frames on disk and still exits 1.

`FLAT_SVG_PICTURES_CHROMIUM` may name a Chromium or `headless_shell` binary to use instead of Playwright's own
download. Without Playwright or a browser it exits 1 with `not run: ...` and the install command.

## strip

Pass one or more PNG paths in time order; a shell glob over capture's zero-padded names has that order. The existing
sheet renderer shows each at native pixel dimensions and at 2x, with relative, URL-escaped image sources. PNG IHDR
headers supply the sizes; strip does not decode pixels or infer animation times from filenames. It preserves
argument order, even when filenames sort differently. The same arguments produce identical HTML.

```sh
fsp strip frames/t-*.png --out frames/strip.html --title "Trip frames"
```

## look

`--tokens` supplies CSS or JSON token colours; `--style` selects the same installed pack as lint. `--timeline`
supplies the spec whose generated CSS is installed in the SVG. Read the [measured look rung](verification.md#measured-look)
for the geometry scope and limitations. A folder with no SVGs fails. Invalid XML, unknown geometry or unavailable
motion evidence cannot pass. Contrast is labelled a warning below the pack threshold and still makes look exit 1.

`--json` reports `ok`, `style` and `files` keyed by path. Each file has `measures` (name, value, minimum, maximum,
ok, level, detail), the subject `bbox`, each contact's lines, fills and `delta_e`, `motion` evidence and `problems`.
Null contrast means there were no touching pairs; null loop difference means no loop was checked. Inspect
`motion_evidence` before treating an animated picture as verified.

```sh
fsp look view.svg --tokens tokens.css --timeline trip.json --json
fsp digest output --write --tokens tokens.css --timeline trip.json
```

## palette

Reads a CSS or JSON token file (the `--tokens` kinds) and measures CIE76 Delta E, the same measure as `look`'s
`delta_e`, over opaque colours only. A material is a name with `-shade` and `-light` beside it; a sign colour is a
`sign-*` name other than `sign-ink`. It lists three kinds of pair, nearest first:

| Kind | Pair | Listed below |
|---|---|---|
| `material` | the bases of two materials | `--min` (default 20) |
| `tone` | a shade or light of one material and any tone of another (they meet where two parts touch) | 8, the flat pack's `look` contrast |
| `sign` | a material base and a sign colour | 20 |

Exit `0` when nothing is listed, `1` when a pair is listed, `4` when the file has no material or `--min` is not
above 0 and at most 200. `--json` prints `ok`, `minimum`, `tone_minimum`, `sign_minimum`, `materials`, `signs` and
`pairs` (each `kind`, `first`, `second`, `first_value`, `second_value`, `delta_e`, `minimum`). The starter palette
lists two pairs on purpose; [style](style.md#tokens) says why.

```sh
fsp palette tokens.css
fsp palette tokens.css --min 25 --json
```

## catalogue

The skill ships a starter catalogue in `assets/catalogue`: 24 objects with their states (67 files), drawn in the
starter palette `assets/tokens.css`. The list is in [objects](objects.md#starter-catalogue).

`catalogue list` prints one line per object, `<name> "<title>" <W>x<H> floor <y> origin <x> [<states>]: <desc>`;
`--json` prints `ok` and `objects` (each `name`, `title`, `desc`, `canvas` as width, height, floor y and origin x,
`states` with the base file's first, and `files`).

`catalogue add` copies each named object's base file and every state file into `--dir` (created when missing).

| Option | Default | Meaning |
|---|---|---|
| `<name>...` | required | one or more shipped objects |
| `--dir` | required | the project catalogue folder |
| `--tokens` | none: copy unchanged | the project token file (CSS or JSON). Each colour literal is mapped to the starter token whose value it is, then written as that token's value in this file. A value two starter tokens share (`paper-light` and `sign-ink` are both `#ffffff`) is settled by where it is drawn: inside `<g class="sign">` by the `sign-` token, elsewhere by the other |
| `--force` | off | replace files that already exist |

Refused (exit 4), before any file is written: an unknown name (the message names close ones); a colour that is no
starter token's value, or that still matches several tokens; tokens the project file lacks (all named at once); files
that already exist, without `--force` (all named). Lint the result with the project's tokens afterwards.

```sh
fsp catalogue list
fsp catalogue add lamp crate robot --dir pictures/catalogue --tokens design/tokens.css
fsp lint pictures/catalogue --tokens design/tokens.css
```

## Exit codes

`0` success; `1` a check found a problem, or a command could not finish (a missing file, no browser); `2` invalid
arguments; `4` a rule refused the input; `130` interrupted. See [architecture](architecture.md#exit-codes).

## iso

`iso <scene.json> --out <fragment> [--tokens <file>] [--json]` writes a reusable SVG `<g>` fragment. `--out` is
required. `--tokens` defaults to the installed `assets/tokens.css`; a project can pass CSS or JSON tokens.
`--json` reports `ok` and the absolute `written` path. Invalid scenes are refused (exit 4), missing files fail
(exit 1), and validation happens before output is written or replaced. Wrap the fragment as described in
[Isometric family](style.md#isometric-family).

```json
{
  "seed": 7,
  "objects": [
    {"type": "box", "at": [0, 0, 0], "size": [40, 30, 20], "material": "wood"},
    {"type": "prism", "at": [60, 0, 0], "height": 20, "material": "steel",
     "footprint": [[0, 0], [30, 0], [30, 12], [15, 12], [15, 30], [0, 30]]},
    {"type": "cyl", "at": [0, 60, 0], "radius": 15, "height": 25, "facets": 24, "material": "teal"},
    {"type": "stack", "at": [60, 60, 0], "size": [35, 25], "material": "paper",
     "layers": [{"height": 5}, {"height": 7, "material": "wood"}]}
  ]
}
```

The scene has only `objects` (1 to 1000 entries) and optional integer `seed` (default 0). Geometry uses no random
choices; seed is accepted for repeatable scene pipelines and does not change these primitives. Repeated inputs
produce byte-identical bytes, without clocks or global random state. Duplicate keys, unknown fields, booleans in
numeric fields and non-finite numbers are refused. Coordinates and bias have absolute magnitude at most 1,000,000;
dimensions are positive and at most 1,000,000. Values use world units. Output numbers have six decimal places at
most; leave room for rounding when choosing very small dimensions.

Every object needs `type` and `material`. Common optional fields are `at` (three coordinates, default `[0,0,0]`),
`bias` (default 0, added to each face's mean x+y+z sort key), and `cut` (below). A material requires opaque base,
`-light` and `-shade` tokens. Faces across all objects and strata are sorted together; exact ties keep input order.

| Type | Additional fields |
|---|---|
| `box` | `size: [width, depth, height]`; the lower rear corner is `at`. |
| `prism` | `height` and `footprint: [[x,y], ...]`, 4 to 64 perimeter points relative to `at`, without a repeated closing point. A simple orthogonal perimeter can be concave; clockwise input is reversed. Edges must follow world x or y. |
| `cyl` | `radius`, `height`, and optional `facets` (default 24, a multiple of 4 from 8 to 96). `at` is the bottom centre. The visible half of the rim is extruded into vertical facets. |
| `stack` | `size: [width, depth]` and `layers`, 1 to 64 objects with positive `height` and optional `material` overriding the parent. Strata rise in list order; total height is the sum. |

For example, add `"cut": {"face": "right", "depth": 12, "steps": 3}` to any object to remove a stair-shaped
region. `face` is `top` (default), `left` or `right`. A right cut retreats from maximum x; left and top cuts open
from maximum y. Each higher stratum of the cut retreats farther, reaching `depth` at the final level. The original
full cap/side is replaced by stepped surfaces and opaque filled hatch strips. `depth` defaults to half the
footprint span along the cut axis and must be smaller than that span. `steps` defaults to 3, from 2 to 16. A stack
applies the same cut to each material layer. Choose a footprint whose clipped portions stay connected.

The helper sorts average depths, not a general solid model. It does not resolve intersecting composites, subtract
one object from another or detect screen clearance; use placement and `bias` deliberately and inspect the result.
