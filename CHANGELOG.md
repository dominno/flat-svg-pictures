# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

## Unreleased

- Separate visual review from structural lint: add a hash-bound review draft/check and an original unapproved Neon Cel model study.

- Add versioned style cards, two original poster packs and a poster profile with ordered SVG planes.
  Legacy diagram lint is unchanged. Add reference artwork and a staged roadmap for multi-shot films.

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
