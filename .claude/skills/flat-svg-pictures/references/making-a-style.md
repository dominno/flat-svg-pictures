# Making a new style

A style is a named way of drawing: which surface the picture sits on, what line and fill it is built from,
which colours carry which meaning, and how things appear and move. In this skill a style is three files under
`styles/<slug>/`, so it adds no copy of the linter:

| File | What it holds | Read by |
|---|---|---|
| `pack.json` | the machine part: family, colour roles, line weights, limits, allowed features, rules on or off, pitfalls | `lint --style`, `doctor` |
| `tokens.css` | the palette as design tokens | `lint --tokens`, `new-object --tokens` |
| `STYLE.md` | the human part: what the style is, in ten sections, in our own words | the author and the reviewer |

The pack format is in [styles/README.md](../styles/README.md). This page is the method: how to go from "we want a
look like X" to a style that two different authors would draw the same way.

## 1. Decide that it is a new style

A new style earns its slug only when it changes **how things are drawn**, not only what colour they are.

- A different palette on the same drawing is a token file for an existing style, not a new style.
- A different subject (a factory instead of a network) is a new picture, not a new style.
- A new style changes at least two of: the surface, the line (none, ink, chalk, marker), the depth (side view,
  isometric, layers, plates), the way things appear (fade, drawn stroke by stroke, stamped, built up in layers).

Write one sentence: "In this style, a picture is made of ___ on ___, and things appear by ___." If the sentence is
the same as an existing style's with a different colour, stop.

## 2. Choose the family

The family is the drawing mechanism the style stands on. Choose the one whose generator and rules already fit:

| Family | Mechanism | Fits looks like |
|---|---|---|
| `flat` | rounded bodies in three tones, no outlines | objects, icons, layered paper, production lines |
| `ink` | seeded, slightly wobbled strokes with `pathLength="1"`, drawn in order by the timeline | technical drawings, notes, boards, maps |
| `iso` | depth-sorted boxes, prisms and cylinders on 30° axes, three tones per material | dioramas, stacks, rooms seen from above |
| `print` | opaque ink plates composited with multiply, misregistration, generated paper | posters, screen prints, risograph-like plates |

If no family fits, the style needs a new mechanism. That is a separate code task with its own tests, done before
the style; never bend a family's rules off one by one until it draws something else.

## 3. Collect references, then put them away

Look at real examples of the look (prints, drawings, boards, maps, other people's style guides). Note what is
**always** true across them: the surface, the line weights, how many colours, what is never coloured, how text sits,
what the medium does that others cannot. Then close them. Everything you write from here is in our words, with our
numbers, measured on our canvas.

- Ideas and observations may come from anywhere. Wording, palettes, demo subjects, layouts and pictures from a
  third-party guide may not; some public style guides are licensed for non-commercial use only.
- Name no living artist and no brand in the style. Describe the qualities instead.

## 4. Write STYLE.md, in this order

| # | Section | Write | It prevents |
|---|---|---|---|
| 1 | Essence, and what it is not | Three to five sentences on what every picture is made of; then the two or three neighbouring styles it must not slide into, by slug or by name | a style that drifts into its nearest cousin |
| 2 | Materials and rendering | The surface and the tools with numbers: line weights in px at the canvas size, wobble amplitude, offsets, layer order | "sketchy" meaning something different in every picture |
| 3 | Colour jobs | Each colour role and the one job it does; what is never coloured; the accent limit | colour as decoration; an accent that stops meaning anything |
| 4 | Type and captions | Face, sizes, where captions stand (always outside the drawing group), how long they hold | text pasted over the picture |
| 5 | Motion | Easing, durations, how things arrive and leave, what never moves | pops, jitter, motion for its own sake |
| 6 | Reveal and camera table | Three columns: **Move · What it expresses · Can serve** | a camera or a reveal used because it exists |
| 7 | Native moves | Five to eight devices this medium does well, each with *fits content like:* three unrelated examples | every picture in the style using the same trick |
| 8 | Pitfalls | **Symptom → cause → fix**, one row per failure actually seen | the same defect twice |
| 9 | Variation space | Compositions, openings and endings far from the example picture | every new picture being a remake of the first |
| 10 | When to use it | Which kinds of content it serves and which it does not | the right style used for the wrong idea |

Rules for the tables:
- "What it expresses" is a meaning, not a description of the move ("this is being built in order", not "lines
  appear").
- Each *can serve* and *fits content like* example comes from a different world (a network, a kitchen, a court case),
  so the next author sees the range.
- A move or device the style forbids goes in section 1 or 8, not as a row.
- A pitfall nobody has seen yet is marked *candidate*.

## 5. Turn the prose into a pack

Every number and every "never" in sections 2–5 should end up as data in `pack.json` where a rule can check it:

| STYLE.md says | pack.json field |
|---|---|
| "lines are 2, 4 and 6 px" | `weights: [2, 4, 6]` and `allow: ["stroke"]` |
| "one accent, used as a single thread" | `roles.accent`, `max_accents: 1` |
| "at most four inks" | `limits.max_inks: 4` |
| "never faster than twice a second" | `limits.max_motion_hz: 2` |
| "captions at least 20 px" | `limits.min_text_px: 20` |
| "the camera only pans, never zooms" | the allowed camera moves |
| a pitfall a rule can catch | a `pitfalls` entry under that rule's id, shown by `lint --explain <rule>` |

What a rule cannot check (balance, whether the picture explains the idea) stays in STYLE.md for the reviewer's eye.
If a style needs a check that does not exist, add it as a small, tested rule of the family; do not add a new family
inside a style task.

Then write `tokens.css`: one token per colour, named after its role (`--ink`, `--paper`, `--accent-value`), with
the shade and light tones a family needs.

## 6. Draw the proof picture

One picture on an **original subject** that shows the style's best native move, saved as `examples/styles/<slug>.svg`.

1. `lint examples/styles/<slug>.svg --style <slug> --tokens styles/<slug>/tokens.css` exits 0.
2. Capture frames and a strip of the animation (`capture --range`, `strip`), and look at them at the size they ship.
3. `look` passes: contrast between neighbouring fills, coverage, margins, loop closure, no blank frames.
4. Every caption the timeline reveals holds long enough to read (the reading-time rule).
5. Draw a **second** subject from a different world in the same style, at least as a sketch. If the style only works
   for the first subject, it is a picture, not a style: go back to section 1.

## 7. Prove it is distinct

Put the proof picture next to the closest existing style.

- Swap the two styles' tokens. If the picture still reads as the neighbour, the new style is a recolour.
- Name in one line what makes each unmistakable, for example "drafting is explained by dimension lines and balloons;
  night-board by four signal colours with one meaning each".
- Add a row to the table in `styles/README.md`: slug, family, one line, when to use it.

## 8. Keep it alive

- Each failure seen in a review, a capture or a lesson becomes a pitfall row the same day, and a rule if lint can
  catch it.
- Once a shipped picture names the style, a change that would alter its findings is recorded in the pack's summary
  or done as a new slug; never silently change what an accepted picture is checked against.
- `doctor` validates every pack; run it after editing any of them.

## Checklist before a style is used

- [ ] The one-sentence test of step 1 differs from every existing style in more than colour.
- [ ] Section 1 names at least two styles it is not.
- [ ] Every colour has exactly one job, and the pack's roles match the tokens.
- [ ] Every number in sections 2–5 is in the pack, or STYLE.md says why a rule cannot check it.
- [ ] The reveal/camera table has three columns and no row that only describes a move.
- [ ] Each native move has three unrelated *fits content like* examples.
- [ ] Every pitfall has a seen symptom (or is marked *candidate*), a cause and a fix.
- [ ] The proof picture is lint-clean under its own style, passes `look`, and a second subject works.
- [ ] No third-party wording, palette, demo subject, artist or brand.
