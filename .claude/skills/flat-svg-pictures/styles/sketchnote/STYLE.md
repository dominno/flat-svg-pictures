# Sketchnote

## 1. Essence, and what it is not

In this style, a picture is made of double fineliner contours and grey marker on a warm dot-grid page, and things appear by accumulating into a connected poster. The second pass is an independent wobble, not a shifted duplicate. A single coloured thread joins the thought across the page. It must not drift into `whiteboard`, which travels through a sequential demonstration, or `drafting`, which assigns a technical meaning to every interrupted line.

## 2. Materials and rendering

Work at the proof size of 960 × 640 px. The width classes are 1.2, 2.4 and 6 px: use 2.4 px for the main fineliner pass and 1.2 px for its echo; reserve 6 px for an exceptional broad emphasis. Generate contours with `stroke`, a recorded seed, `pressure: false` and `second_pass: true`. The existing generator displaces the main path along its normal by at most 0.545 times its weight (1.308 px here); the thinner echo has its own phases and an envelope of 0.7848 px. These amplitudes are properties of the current generator, not configurable pack fields.

Paint page, dots, marker volume, linked page-colour occlusion, double contours, then the continuous accent and external live captions. The proof's dots have 24 px spacing and 1 px radius. Marker volume lies toward the lower right; its object offsets are roughly 8–12 px on this canvas, never opposed on a second object. Dot geometry, marker direction, offsets, layer order and the recommended contour pairing require source/visual review; lint enforces the available width classes and fill ordering. No blur, texture filter or photographic paper is needed.

## 3. Colour jobs

| Token / role | Its one job |
|---|---|
| `paper` / ground | Warm page and opaque removal of background marks under an object. |
| `dots` / grid | Quiet positional scaffolding. |
| `ink` / ink | Fineliner geometry and readable live words. |
| `marker` / volume | One consistent lower-right depth cue. |
| `thread` / accent | The one causal connection through the poster. |

The palette budget is five paints with at most one accent. Do not scatter coloured badges or recolour bodies for emphasis. The thread may bend around the drawings, but it should remain one readable route; continuity is reviewed by eye, while the pack checks the accent budget.

## 4. Type and captions

Use a generic sans-serif face, with declared sizes in the pack's 20–36 px range. The proof's banner title is 28 px and its short captions are 24 px. Text is live in `captions`, outside the drawing groups; align the title within the empty banner space without turning words into paths. A banner encloses a claim, not every label. Static words remain visible; revealed captions use `max(1.8, words / 2.7 + 0.8)` seconds of full visibility. Face choice and banner fit require review; size bounds and reading holds are checked.

## 5. Motion

Build local sketches first, then join them with the accent. Draw the main pass and its owned echo together; do not make them vibrate. Use eased, one-shot drawing; the finished poster persists. The pack allows at most 2 Hz, 16 stops and 12 keyframe blocks. Allowed camera moves are hold, pull and full-view. The proof uses 0.8-second strokes at 1.25-second spacing inside a 16-second plan; those are example choices, not extra pack constraints. Reduced motion exposes the finished poster immediately. The banner and page remain available throughout so the opening already has context.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Ordered draw | Separate observations accumulate into an argument. | a rain garden; a rehearsal routine; a legal evidence summary |
| Hold | The growing page remains available for rereading. | a recipe adaptation; a team retrospective; a river habitat |
| Pull | A local detail belongs to a wider connected thought. | a repair habit; an orbit explanation; a school timetable |
| Full-view | The assembled poster is the takeaway. | a compost cycle; a research synthesis; a concert preparation |

## 7. Native moves

| Device | Use and fits content like |
|---|---|
| Double contour | Make an intentional hand-made edge; fits content like: a rain barrel, a drum, a courtroom bench. |
| Dot anchoring | Align loosely without a hard frame; fits content like: a meal plan, a telescope log, a meeting recap. |
| Marker underside | Give objects weight with one light direction; fits content like: a planter, a bicycle tool, a stack of records. |
| Single thread | Bind distant ideas causally; fits content like: runoff reuse, language practice, a public consultation. |
| Banner claim | Keep one organising thought visible; fits content like: a seed swap, a rhythm lesson, a testing strategy. |
| Margin clusters | Leave room for a later association; fits content like: a field notebook, a theatre warm-up, an incident review. |

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Candidate: colour becomes confetti → several emphasis hues compete → use only the thread accent. | `accents` |
| Candidate: the line looks like a mechanical offset → the same contour was translated → generate an independent owned echo. | Reviewer convention. |
| Candidate: objects lean under conflicting lighting → marker offsets point in different directions → repaint every volume cue toward the lower right. | Reviewer convention. |
| Candidate: echo paths fail to draw → the owner link or normalized id was lost → preserve generated ids and `data-ink-owner`. | `draw-ids` for main targets; owner linkage also needs review. |

## 9. Variation space

Use a spiral of observations, a vertical diary, a broad cause-and-effect river or a central idea with sparse satellites. Begin with a small practical object or a banner claim. End with the last open margin filled, a return of the thread to the claim, or a short unanswered prompt. The second-subject sketch is a rhythm-practice poster with a drum and crossing sticks; it reuses the double line and banner vocabulary without reusing the rain sequence.

## 10. When to use it

Choose sketchnote for accumulated observations, workshop memory, learning habits and practical connections that benefit from one rereadable page. Avoid it for precise dimensions, dense numeric comparisons or urgent warning screens. The proof is `Catch rain, grow roots`; independent sketch and token-swap evidence are recorded in the task review notes.
