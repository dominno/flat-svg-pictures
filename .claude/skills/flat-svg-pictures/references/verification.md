# Verification

A picture is done when each rung of this ladder has been run and its result reported. Structural checks, browser
captures and your own look are separate results: a passing lint says nothing about how a picture looks, and a
capture you did not read proves nothing. Report each rung as passed, failed or not run, with the reason.

## The ladder

| Rung | Command | Proves | Does not prove |
|---|---|---|---|
| 1. Lint | `fsp lint <folder> --tokens <tokens>` | well-formed SVG, root attributes, flat elements, token colours, no outlines, translucency, radius, text only in captions, reduced motion, eased timing, at most 3 Hz, keyframe budget and names, no transform clash, the object and state rules | that it looks right |
| 2. Scale | `fsp scale-check <view.svg>` | one scale per class; every mark matches its transform | that the classes are the right sizes |
| 3. Contact sheet | `fsp sheet <folder>` and read it | every picture at 1x on the floor tint and at 2x on white, side by side | motion |
| 4. Look | `fsp look <file or folder> --tokens <tokens> [--style <slug>] [--timeline <spec>]` | numeric token contrast, subject coverage and edge gaps; planned loop endpoints and ground-only poses | human recognition or a browser rendering |
| 5. Frames | `fsp capture <file> --out <png> --at <seconds>` and read the PNG | what a browser draws at that moment | other moments |
| 6. Still pose | `fsp capture <file> --out <png> --reduced-motion` | what readers who switch motion off see | |
| 7. Seam | captures at `--at 0` and `--at <loop length>` | the loop has no jump: the two must be the same picture | |
| 8. Record | `fsp digest <folder> --tokens <tokens> --timeline <spec> --write` | the exact bytes you checked | |

`--strict` makes lint warnings (linear timing that is not a whole turn, a moving state without motion, a state file
linted without its base file) fail too.

## Measured look

Look is a separate rung from lint and human inspection. Its pack thresholds do not change legacy lint findings.
Every failed measure, including a contrast warning, makes `look` exit 1. `digest --write --tokens` runs the same
measurements and stores the numbers, thresholds, contacts and motion evidence in its manifest.

| Measure | Calculation | Default flat limit |
|---|---|---|
| `delta_e` | Smallest CIE76 distance between the sRGB token colours of touching or overlapping subject outlines; pairs of the same colour are one region and are left out | at least 8; warning below it |
| `subject_share` | Subject bounding-box area / canvas area; not the sum of painted areas | 0.01 through 0.9 |
| `edge_margin` | Minimum of left/right gap divided by canvas width and top/bottom gap divided by height | at least 0.02; negative means outside the canvas |
| `loop_difference` | Number of unequal properties at 0% and 100% in the looping timeline keyframes | 0 |
| `blank_frames` | Number of tested poses with no visible subject intersecting the canvas | 0 |
| `geometry`, `motion_evidence` | Unsupported geometry count and availability of matching timeline evidence | no unknown geometry; motion evidence available |

The subject excludes `zone`, `ground`, `floor`, `shadow`, `veil` and `captions` classes and `data-role="ground"`,
including their descendants. Definitions do not count as painted subjects. Mark backgrounds explicitly; an unmarked
full-canvas rectangle counts as subject. Coverage and margins use the source's static pose and viewBox coordinates.
The contact check compares all touching or overlapping subject pairs, including contained shapes; pairs of one
colour are counted but left out of the minimum. It is conservative about occlusion: an earlier fill fully covered by a later fill may still be a candidate.
Alpha is not composited; contrast uses the token's opaque RGB components. These are geometry/palette measures,
not text accessibility ratios or a substitute for reading the picture.

Rectangles (including rounded corners), circles, ellipses, polygons, polylines and single-subpath M/L/H/V/Q/C/S/T/A/Z
paths are supported; each elliptical arc becomes cubic Beziers of at most 90 degrees. Curves use 32 samples per Bezier segment, ellipses use 64 and each rounded corner uses 16;
contacts and curved bounds are source-sampled approximations. Translate, scale, rotate, skew and matrix transforms
compose through groups. Presentation attributes, inline styles and type/id/class/descendant stylesheet selectors
supply fills, visibility and opacity; `var(--token)` resolves through the supplied palette. Compound paths,
clipping, masking, filtering, use references, unsupported selectors and conditional CSS outside reduced motion
fail rather than receiving invented measurements. Look does not measure stroke-only subjects.

For motion, the supplied timeline's generated block must occur unchanged in the SVG. Look checks its loop endpoints,
then samples keyframe stop times and interval midpoints, applying generated opacity and wrapper transforms to subject
geometry. The report lists sample count and blank times. This checks planned poses, not every rendered browser frame;
CSS easing, transform origins, stroke reveals and full browser layout remain the frame rung's job. Part reactions
(`turn`, `lift`, `press`, `swing`, `sweep`, `flip` and their marks) and ambient loops are part of the plan, and their
poses are exact in px because the generator writes the pivot into the transform. An ambient loop is sampled on its own
period, every lap of it within the story loop. Between two stops whose transforms list the same functions, look
interpolates each number as a browser does (a turn passes through its angles); other pairs interpolate their
matrices. Additional animations outside the plan, inline animations, or an animated view
without a plan fail `motion_evidence` as "not run". Drawing-only plans are one-shot sequences and have no loop
measurement. A one-shot plan (`"loop": false`) is sampled up to its end pose, which the forwards fill holds; it reports
`timeline plan (one-shot)`, `end_time`, and no loop measure. A static SVG needs no plan and checks its single pose.

An object state file (root `data-object`, for example `gear--working.svg`) with its own in-place motion needs no
timeline: look samples each declared animation over its own duration (a looping one wraps, so a 1.6 s wave and a 6 s
spin are both measured over 6 s), at every stop and interval midpoint. It reports `object loop: N animation(s) ...;
fastest stroke S s (H Hz, max M Hz)` and `max_hz`. `loop_difference` counts unequal first and last keyframes of the
looping animations (transforms compare as matrices, so a whole turn closes); `blank_frames` lists moments with no
visible subject; `motion_evidence` fails when the fastest stroke is quicker than the pack's `max_motion_hz`, or when an
animation names no timed `@keyframes` or a transform look cannot read ("not run"). Transform origins are not applied
there either: a pivoting part is placed approximately, which is enough to find blank frames but not to judge the pose.

Lint also checks **readtime** for captions revealed by timeline opacity keyframes. Each fully opaque hold must
last `max(1.8, words / read_rate + read_pad)` seconds; defaults are 3 words/s and a 0.6 s pad. A finding identifies
the caption and reports its hold, required hold and shortfall in seconds. Static pictures are skipped. Change the
pack's `read_rate`/`read_pad`, shorten the caption, or extend the interval between completed fade-in and the start
of fade-out; longer fades do not add reading time. This source check does not prove that the caption is unobscured
or readable at its rendered size. See [caption reading time](animation.md#caption-reading-time) for its scope.

## Frames

`capture` opens the file in headless Chromium through Playwright, pauses every animation of the document at the
time `--at` names (default 0, the still pose) and writes a PNG:

```sh
fsp capture view.svg --out frames/t-4.0.png --at 4.0          # second 4 of the loop, 1x
fsp capture view.svg --out frames/still@2x.png --scale 2 --reduced-motion
fsp capture view.svg --out frames/t.png --range 0:8:0.5   # includes 0 and 8
fsp strip frames/t-*.png --out frames/strip.html
fsp capture catalogue/index.html --out sheet.png --width 1200 --height 900
```

- Take one frame at each station's arrival (`timeline --json` lists them), one in the middle of a leg, and the
  still pose.
- Read frames at `--scale 2` when details are small; a downscaled page hides 1 px problems.
- A screenshot without pausing shows frame 0 whatever you wait for: headless virtual time does not advance CSS
  animations. `capture` pauses at the time you ask for, so use it rather than a plain screenshot tool.

## When there is no browser

`capture` needs the Python package `playwright` and a Chromium for it:

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
```

Or point `FLAT_SVG_PICTURES_CHROMIUM` at a Chromium or `headless_shell` binary that is already installed. Ask the
user before installing anything. Without a browser, `capture` exits 1 with a message that starts with `not run:`,
and `doctor` shows `warn browser`. Then say that frames were not captured, and ask the user to open the contact sheet
and the view in a browser.

## Digests

`digest` keeps a manifest (`digest.json`) of the sha256 and size of every `.svg`, `.html`, `.css` and `.png` file in a
folder, and of the inputs you name (the token file, a timeline spec):

| Status | Meaning | What to do |
|---|---|---|
| `CURRENT` | every file and input matches the record | nothing |
| `STALE` | an input changed since the record | regenerate what depends on it, check again, `--write` |
| `CHANGED` | an output differs from the record, or a new file is not recorded | review the change; `--write` when it is intended |
| `MISSING` | a recorded file or input is gone | restore it, or `--write` to drop it on purpose |

With `--write --tokens <tokens> [--style <slug>] [--timeline <spec>]`, the manifest also holds `look` with all
measurements. It hashes the selected pack, tokens and timeline automatically; changing one makes the record STALE.
A check reports the recorded look result, not a fresh measurement. Failed look measures make digest exit 1 even
when hashes are CURRENT. Without `--tokens`, digest preserves the existing byte-only workflow.

Only the manifest's `generated` field holds a time; the pictures never do, so the same sources always give the same
bytes and the same digests.
