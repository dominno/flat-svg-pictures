# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

## Unreleased

### Added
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
