# Flat SVG Pictures

Draws and animates flat vector pictures (icons, object illustrations, explainer infographics, animated diagrams and
UI pictograms) in one consistent side-view style: rounded bodies in three tones, a flat contact shadow, no outlines,
colours only from design tokens, state shown by a sign plus a live-text word. Grows a project catalogue of reusable
objects instead of substituting near misses, composes them at one scale per view with captions outside the drawing,
and animates them with eased CSS on a story timeline. Verifies with a lint, contact sheets, frame captures and
digests.

`flat-svg-pictures` is an [agent skill](https://agentskills.io) for Claude Code and Codex. Its helper script uses only the
Python 3.9+ standard library and follows a hexagonal (ports and adapters) layout that its tests enforce.
The agent starts it when a request matches its description, or you invoke it by name (`/flat-svg-pictures` or `$flat-svg-pictures`).

![Four catalogue objects and their states on the contact sheet](examples/renders/catalogue-sheet.png)

![The example explainer at second 4: the crate has reached the press, which pulses](examples/renders/explainer-at-4.0s.png)

## What you get

- **A method** in [`SKILL.md`](.claude/skills/flat-svg-pictures/SKILL.md): settle the palette, find the mechanism,
  list the objects (use, improve or new), draw what is missing into the catalogue, compose at one scale per view,
  animate on a story timeline, verify on a ladder of checks, report what was and was not checked.
- **Fifteen styles** as data packs ([table](.claude/skills/flat-svg-pictures/styles/README.md)): the default flat
  side view plus drafting, sketchnote, whiteboard, night-board, line-cutaway, transit-map, iso-diorama, pictogram,
  paper-cut, assembly-line, silkscreen, toy-tycoon, sticker and ui-glyph, each with its own `STYLE.md`, tokens and a proof picture in
  [`examples/styles`](examples/styles). [Making a new style](.claude/skills/flat-svg-pictures/references/making-a-style.md)
  is the method for adding one.
- **References** for the details: [style](.claude/skills/flat-svg-pictures/references/style.md),
  [objects](.claude/skills/flat-svg-pictures/references/objects.md),
  [animation](.claude/skills/flat-svg-pictures/references/animation.md),
  [verification](.claude/skills/flat-svg-pictures/references/verification.md),
  [pitfalls](.claude/skills/flat-svg-pictures/references/pitfalls.md),
  [pictures of a system](.claude/skills/flat-svg-pictures/references/infographics.md) (a metaphor dictionary for
  software and processes, one vocabulary across a set of views, story motion, budgets, keeping a set up to date).
- **A starter catalogue** of 24 objects with their states, shipped inside the skill and copied into a project by
  `fsp catalogue add` ([sheet](examples/catalogue/index.html)) and five
  animated explainers ([examples](examples/README.md)).
- **A helper** with one command per step ([commands](.claude/skills/flat-svg-pictures/references/commands.md)):

  | Command | Does |
  |---|---|
  | `doctor` | checks Python and the optional browser |
  | `new-object` | writes the starting file of one catalogue object (canvas, floor line, origin, states table) |
  | `lint` | style, motion and object rules: token colours, no outlines, radius by size, flat elements, text in captions, reduced motion, at most 3 Hz, keyframe budget, states |
  | `scale-check` | one scale per class in a view |
  | `timeline` | a story timeline spec becomes CSS: arrival times, a travelling token, station reactions (pulse, bob, appear, turn, lift, press), a seamless loop or a one-shot change |
  | `catalogue` | lists the 24 starter objects shipped with the skill and copies chosen ones into a project, recoloured to its tokens |
  | `palette` | reports material colours, tones and sign hues of a token file that sit too close to tell apart |
  | `sheet` | an HTML contact sheet at 1x and 2x |
  | `digest` | a sha256 manifest: CURRENT, STALE, CHANGED or MISSING |
  | `capture` | a PNG at any moment of the animation (optional Playwright with Chromium; "not run" without it) |

- **A neutral starter palette** in [`assets/tokens.css`](.claude/skills/flat-svg-pictures/assets/tokens.css).

The pictures are plain SVG with inline CSS: no script, no fonts, no external references. They work in `<img>`, in
Markdown and inline in HTML, and respect `prefers-reduced-motion`.

## Requirements

- Python 3.9 or newer.
- [Claude Code](https://claude.com/claude-code) or Codex to use it as a skill; the helper script also runs on its own.
- Optional, for frame captures: `python3 -m pip install playwright && python3 -m playwright install chromium`, or
  set `FLAT_SVG_PICTURES_CHROMIUM` to a Chromium binary you already have.
- Node.js for the `npx skills` installer.

## Install

Run this in the project where you want to use the skill (add `-g` to install it for all your projects):

```sh
npx skills add dominno/flat-svg-pictures --skill flat-svg-pictures -a claude-code -a codex
```

Keep only the `-a` option for the agent you use. The installer copies the whole skill folder
([`.claude/skills/flat-svg-pictures`](.claude/skills/flat-svg-pictures/README.md)). Update with `npx skills update flat-svg-pictures`.

Or copy the folder by hand: `cp -R .claude/skills/flat-svg-pictures ~/.claude/skills/` for every project, or into a
project's `.claude/skills/`.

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

For example: `/flat-svg-pictures draw an animated explainer of how an order moves from the warehouse robot through
the packing press to the shipping lamp`. The agent writes the object inventory (robot: use, press: new, lamp:
improve with a "done" state), draws the missing objects into your catalogue, composes the view, writes the timeline
spec and runs `timeline --into`, then reports the lint, scale-check and digest results and the frames it captured at
each arrival, or says that captures were not run.

Check the setup first:

```sh
python3 .claude/skills/flat-svg-pictures/scripts/flat-svg-pictures.py doctor
```

## Examples

[`examples/`](examples/README.md) holds a catalogue of four neutral objects (crate, gear, lamp, robot, with their
state files) and one animated explainer, all made with the helper and checked with it.

| | |
|---|---|
| ![Still pose with reduced motion](examples/renders/explainer-still.png) | The still pose (reduced motion): the crate at the press, the lamp lit. The whole story without motion. |
| ![Second 0.9](examples/renders/explainer-at-0.9s.png) | Second 0.9: the crate appears at the robot, which bobs. |
| ![Second 7.6](examples/renders/explainer-at-7.6s.png) | Second 7.6: the crate reaches the lamp, which lights green. |

## How it works

The helper is a small hexagon: pure rules in `core/`, interfaces to the outside world in `port/`, their
implementations in `adapters/`, use cases in `app/` and the command line in `cli/`, which also wires each port to
its adapter. [Architecture and rules](.claude/skills/flat-svg-pictures/references/architecture.md) ·
[Commands](.claude/skills/flat-svg-pictures/references/commands.md)

## Related

[animated-svg-infographics](https://github.com/dominno/animated-svg-infographics) (MIT) renders scene JSON to animated
SVG, responsive HTML players, GIF and video. It is not needed here; use it when a picture should become an HTML
player or a video.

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
