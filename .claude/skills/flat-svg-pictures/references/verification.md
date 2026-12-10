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
| 4. Frames | `fsp capture <file> --out <png> --at <seconds>` and read the PNG | what a browser draws at that moment | other moments |
| 5. Still pose | `fsp capture <file> --out <png> --reduced-motion` | what readers who switch motion off see | |
| 6. Seam | captures at `--at 0` and `--at <loop length>` | the loop has no jump: the two must be the same picture | |
| 7. Record | `fsp digest <folder> --input <tokens> --input <spec> --write` | the exact bytes you checked | |

`--strict` makes lint warnings (linear timing that is not a whole turn, a moving state without motion, a state file
linted without its base file) fail too.

## Frames

`capture` opens the file in headless Chromium through Playwright, pauses every animation of the document at the
time `--at` names (default 0, the still pose) and writes a PNG:

```sh
fsp capture view.svg --out frames/t-4.0.png --at 4.0          # second 4 of the loop, 1x
fsp capture view.svg --out frames/still@2x.png --scale 2 --reduced-motion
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

`digest` keeps a manifest (`digest.json`) of the sha256 and size of every `.svg`, `.html` and `.css` file in a
folder, and of the inputs you name (the token file, a timeline spec):

| Status | Meaning | What to do |
|---|---|---|
| `CURRENT` | every file and input matches the record | nothing |
| `STALE` | an input changed since the record | regenerate what depends on it, check again, `--write` |
| `CHANGED` | an output differs from the record, or a new file is not recorded | review the change; `--write` when it is intended |
| `MISSING` | a recorded file or input is gone | restore it, or `--write` to drop it on purpose |

Only the manifest's `generated` field holds a time; the pictures never do, so the same sources always give the same
bytes and the same digests.
