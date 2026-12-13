# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

## Unreleased

### Added
- Starter catalogue shipped inside the skill (`assets/catalogue/`, 24 objects, 67 files) and `fsp catalogue list` /
  `fsp catalogue add <name> ... --dir <dir> [--tokens <file>] [--force]`, which copies objects with their states and
  recolours them by token name to a project's palette (refusing missing tokens, ambiguous values and overwrites).
- `fsp palette <tokens> [--min N] [--json]`: material bases, touching tones and sign hues that sit too close.
- Timeline part reactions `turn`, `lift` and `press` (with a `mark` that appears at the press) on a class the author
  puts on the moving part, and one-shot timelines (`"loop": false`) for a state change that plays once and holds.
- Timelines: `swing`, `sweep` and `flip` part reactions; `turn` takes `angles` (a sequence of poses, `move` shared or
  one per angle); `ambient` loops (`turn`, `sweep`, `swing`, `sequence`) with their own period, which must divide the
  duration (exit 4 otherwise), at most 3 Hz, linear only for whole turns, a `still` moment for reduced motion. Look
  samples ambient loops on their own period and interpolates transforms function by function, as browsers do.
- `look` measures the own motion of catalogue state files without a timeline (loop closes, no blank frame, rate).
- Three named styles in the flat family, each with `STYLE.md`, `pack.json`, tokens, a proof picture, a second
  subject and a token swap: `toy-tycoon` (chunky bevelled toy bodies, output counted as blocks, coins and meter cells),
  `sticker` (two-tone die-cut stickers with a white margin, a hard drop and a fixed tilt) and `ui-glyph` (one-ink
  filled interface glyphs on a 24 px grid that stand beside their words).
- `references/infographics.md`, "Pictures of a system": a metaphor dictionary for software, processes and rules, one
  vocabulary across a set of views, captions sized for longer and translated words, story motion with one token and
  station reactions, budgets, keeping a set up to date with digests, and reviewing like a stranger.
- Example catalogue grown from 4 to 24 objects with their states (server, database, cloud, laptop, phone, envelope,
  padlock, key, vault, barrier, stamp, document, magnifier, mailbox, hourglass, conveyor, signpost, gauge, shelf, bell)
  and four new animated explainers (`request`, `approval`, `inspection`, `routing`) with renders.
- Ten pitfall rows from drawing a large set of system pictures (dead or over-busy motion, reactions missing from the
  still pose, one concept drawn as two objects, caption overflow after a rename, missing translations, budgets,
  out-of-date pictures, routes through objects).
- Style packs: `lint --style <slug>` checks a picture against `styles/<slug>/pack.json` (colour roles, line weights,
  limits, rules on or off, pitfalls shown by `lint --explain`); `lint --list-styles`; `doctor` validates every pack.
  Today's rules are the default `flat` pack, with unchanged findings.
- Families beyond flat: `ink` (`stroke` command for seeded hand-drawn lines, stroke-order `draw` reveals),
  `iso` (`iso` command for depth-sorted boxes, prisms, cylinders and stacks) and `print` (ink plates, misregistration,
  `paper` command).
- Verification: `capture --range`, `strip` contact strips, `look` measures (contrast between touching fills,
  coverage, margins, loop closure, blank frames), a caption reading-time rule, and timeline camera keyframes with
  per-pack camera grammar.
- Eleven named styles (the first set), each with `STYLE.md`, tokens and a proof picture in `examples/styles`: drafting, sketchnote,
  whiteboard, night-board, line-cutaway, transit-map, iso-diorama, pictogram, paper-cut, assembly-line, silkscreen.
- `references/making-a-style.md`: the method for adding a new style.

### Changed
- Default tokens: `slate-light`, `rubber`, `rubber-light`, `rubber-shade` moved apart from `steel-shade` and
  `slate-shade` (ΔE 1.96 → 9.23, 4.04 → 11.26); examples recoloured. `fsp palette` still lists two pairs that never
  touch in a drawing, documented in `references/style.md`.
- All five explainers animate only from their timeline specs, so `look` measures their motion; the `ui-glyph` proof
  uses a one-shot timeline. Explainer renders refreshed. The toy-tycoon swap into the flat palette follows the new
  default tokens; a test keeps `*-with-flat` swaps on current tokens.

## 0.1.0 — 2026-12-10

### Added
- The method in `SKILL.md`: settle the palette, find the mechanism, take an object inventory (use, improve, new),
  grow the catalogue instead of substituting near misses, compose at one scale per view with captions outside the
  drawing, animate on a story timeline, verify on a ladder of checks and report what was not run.
- References: style (flat side view, three tones, contact shadow, radius by size, tokens, signs, hatching),
  objects (file contract, states table, catalogue growth), animation (motion rules, pivots, the story timeline,
  loop seams), verification (the ladder, frames, digests) and pitfalls.
- Helper commands: `doctor`, `new-object`, `lint`, `scale-check`, `timeline`, `sheet`, `digest` and `capture`
  (optional Playwright with Chromium; "not run" without it, or a binary named by `FLAT_SVG_PICTURES_CHROMIUM`).
- A neutral starter palette (`assets/tokens.css`) and examples: four catalogue objects with their states, one
  animated explainer, their contact sheet, digests and captured frames.
