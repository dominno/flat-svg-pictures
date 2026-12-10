# From one SVG to a multi-style short

Keep the skill centred on editable shapes and dependable checks. A visually approved SVG is useful without a film.
Do not grow a compositor, browser runtime, or video encoder inside the core.

| Milestone | Work | Acceptance |
|---|---|---|
| 1. Multi-style stills | Keep the legacy diagram route. Add a versioned card, the poster profile, two original styles, and one example per style. | Both styles and an unregistered project-local card work through the CLI; broken cards and malformed planes fail; existing diagrams remain valid. |
| 2. Repeat a look, not a picture | Draft the original Neon Cel model sheet and two expressions; use exact-frame review records. Add a second scene and a mobile crop before promotion. | A reviewer identifies the same person in a different pose at 375 px. A draft or changed preview must fail the separate visual gate. Renderer preserves layer order; two independent layouts have no clipping or captions colliding with the subject. |
| 3. Prove a short | Use a small shot manifest with stable ids, frame rate, integer frame ranges and hashes of approved stills. Produce original five-to-ten-second, two-shot pilots in Neon Cel and Linen Print. Same timeline handles cue positions; start silent. | Deterministic plan; a changed frame or timing invalidates approval; exact frame count and ratio verified; a fee-free local render replays with the same shot order. In the first pilot test one geometry group through the separate animation adapter rather than converting the whole poster. |
| 4. Add film adapters only when needed | Reuse animated-svg-infographics for compatible SVG artboards and motion, then a local render/encode path. Consider Canvas/WebGL only for styles whose look cannot be made with flat shapes, downstream of a valid artboard. Add audio/subtitles on the same timeline later. | A model-free smoke renders one short per style from pinned local assets; record input hashes and tool versions, verify video, duration, legibility, no network by default and no out-of-scope assets. |

## Architecture and gates

- **Hexagonal:** core parses cards, judges composed SVG, and later validates a shot plan, using plain values. Application
  code reads through Files and Tokens ports. A future adapter consumes an approved plan and renders; a browser,
  FFmpeg, or animation package is not imported by the core. Keep shell/process execution in the existing adapter seam.
- **SOLID:** a profile names structural checks; a pack holds art direction and palette; an encoder handles export only.
  New packs under the same profile need only data. Introduce a port only when a separate adapter must be swapped or
  tested. Never silently turn a failed render into a successful structural check.
- **DRY:** one card and palette per style, one artwork catalogue where practical, and one shot timeline for every
  downstream cue. Do not fork the linter or add a branch for each style.
- **KISS:** two profiles, two examples, one JSON contract first. Keep diagram syntax. No new Python runtime
  dependency, film framework, automatic installs, or publication.
- **Verification:** use existing architecture tests, CLI installed-copy smoke, strict SVG lint, visual review of
  example frames and a negative fixture for each new gate. Before using browser captures as evidence, make
  preflight verify an actual launch and shot, not just that a launcher file exists.
- **Integration:** SVG handoff is a supported-subset conversion, not raw execution. A poster with class-based CSS
  requires an explicitly normalized local variant for the current animation importer. No relaxing either validator.
- **Provenance:** style text, examples and palettes here are original. Do not ship reference-library prompts or
  example assets by copying them into this skill. Treat render inputs as local approved data.
