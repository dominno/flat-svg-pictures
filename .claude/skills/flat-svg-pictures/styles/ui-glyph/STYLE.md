# UI glyph

## 1. Essence, and what it is not

In this style, a picture is made of small filled glyphs in one ink on an app surface, each standing beside the word it serves, and things appear by one eased state change that plays once. A glyph is drawn on a 24 px grid and must still read at 16 px and at 32 px. Its counters are cut by a second fill in the surface colour, never by an outline. Colour is not decoration: every glyph is ink, and one sign hue may mark one glyph whose job is to show a state. The glyph helps a word to be found; it never replaces the word.

It must not slide into `pictogram`, where identical copies of one glyph are counted and their number is the data; here every glyph is different and none is counted. It is not default `flat` either: no side view, no floor, no contact shadow and no three tones per body. It must not become a sticker set of coloured icons or a mascot drawn small.

## 2. Materials and rendering

The family is `flat`: filled paths, rectangles and circles with no stroke, gradient, filter, mask or translucency. Each glyph is drawn in a 24 × 24 unit box with a 20 unit live area (2 to 22 on both axes). The glyph is centred by eye inside the live area, not by its bounding box: a glyph whose mass sits low (a bell, a cup, a pin) is nudged up by up to a unit, and a glyph with a thin top (a cup's steam) is nudged down, until its weight sits in the middle of the live area.

| Measure at 24 px | Value |
|---|---|
| Thinnest part (a bar, a ring, a tooth) | 2 px |
| Narrowest gap or counter | 2 px |
| Outer corner radius | 2 px (2.5 px on a tall device outline, 3 px on a 16 px block) |
| Inner corner radius and small parts | 1 px |
| A 2 px bar's end | half its width (round) |

The same glyph is placed at 16 and 32 px only by `scale(16/24)` or `scale(32/24)` on its placement group, never redrawn. Shapes paint in order: ink body first, then counters in the surface colour, then any ink detail that sits inside a counter (a lens inside a camera, the hands of a clock). Counters are separate single-subpath shapes, not even-odd holes, because `look` measures only single subpaths and arcs-free paths; write curves as cubic or quadratic segments.

The flat **radius** rule is switched off in this pack (`rules.radius: false`). Its table is for scene bodies (4 px from 13 px up, pills below 12 px) and would turn a 14 × 11 px lock body into a pill; the swap picture under the default `flat` pack shows eight such findings. The glyph radius family above replaces it and is checked by eye on the 2x capture. The 2 px minimums and the optical centre also have no rule.

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `ground` / surface | The app surface; also the paint of every counter. |
| `glyph` / ink | Every glyph, whole. |
| `type` / caption, caption-muted | The words beside glyphs; muted for headings of a sheet and size labels. |
| `divider` / rule | A 1 px zone line separating sections of a sheet. |
| `accent` / sign-safe, sign-warning, sign-prohibit, sign-info | One glyph that shows a state: done, delayed or at risk, failed or forbidden, for information. |

At most one accent colour per picture (`max_accents: 1`) and five declared paints (`max_inks: 5`); the pack's roles make every other colour an error. A glyph is either all ink or all one sign hue, never both. The word beside an accent glyph names the state ("Saved", "Delayed"), so the state survives for a reader who cannot tell the hue. A sign hue never tells glyphs apart, never marks a category and never colours a glyph only because it is important.

## 4. Type and captions

Use the platform sans-serif, declared in px between 12 and 24 (`min_text_px`, `max_text_px`). Words stand to the right of their glyph, 10 px after the 24 px box, on a baseline 17 px below the box's top, as they would in a menu, a button or a table cell. A sheet title may take 20 px and section labels 12 px in the muted caption. All words live in `<g class="captions">`; a glyph contains no letter, number or punctuation. Captions do not move. A static sheet holds every caption indefinitely; a revealed caption would hold for `max(1.8, words / 3 + 0.6)` s, but no approved reveal in this style reveals text.

## 5. Motion

Motion is rare. A picture may animate one glyph through one state change: a lock's shackle closing, a check settling in, a bell tilting once to say it has rung. The change takes 0.5 to 0.8 s with `ease-in-out`, starts after a short delay so the sheet is seen first, plays once (`animation-iteration-count: 1`, `fill-mode: both`) and holds its end state. It never loops, never repeats on a timer and never moves two glyphs. Only the moving part moves, on a group inside the placement group; the body stays still.

Pack data: every changing interval lasts at least 0.5 s (`max_motion_hz: 2`), at most 2 keyframe blocks and 4 stops per block. The shared reduced-motion rule disables the animation and shows the end state (the base transform is the end pose). "Plays once" and "one glyph" are review checks: no rule reads the iteration count.

`look` takes its motion evidence only from a generated timeline plan, and every generated station timeline loops. A one-shot state change is therefore written by hand, and `look` reports `motion_evidence: not run` on the animated proof while all its other measures pass. Run `look` on the static pose as well, and check the motion with `capture --range` and `--reduced-motion`.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Settled set | These actions sit side by side and are equally available. | A settings list; a kitchen timer's controls; a library's loan menu. |
| One state change, once | This one thing just changed, and this is its new state. | A door lock confirmed; a form saved; a train marked delayed. |
| Accent glyph, still | One item is in a state the reader must notice. | A failed payment row; an overdue book; an allergen warning on a menu. |
| Size ladder (16, 24, 32) | It is the same sign at every place it appears. | A design review of a toolbar; a ticket app's tab bar; a printed form's legend. |
| Hold | Everything is at true size so its grid can be checked. | A glyph sheet; a release note of new controls; a style audit. |

Only `hold` is in the pack's camera map: zooming would change the size a glyph is judged at.

## 7. Native moves

- **Glyph and word on one baseline** makes a control scannable without reading every word. *Fits content like:* a settings list; a recipe app's step tools; a museum audio-guide menu.
- **A counter in the surface colour** gives a solid shape an inside at tiny sizes. *Fits content like:* a phone's screen; a ticket's tear holes; a camera lens.
- **One accent glyph in a field of ink** points to the single item in a state. *Fits content like:* a delayed train in a timetable; a failed sync in a file list; an expired card in a wallet.
- **A part that moves to a new state** shows the change on the object itself. *Fits content like:* a padlock closing; a bookmark filling; a toggle knob crossing.
- **The same glyph at three sizes** proves the grid holds when a layout scales. *Fits content like:* a tab bar and its badge; a map legend; a form printed and on screen.
- **Two-part glyphs with a 2 px gap** (head and shoulders, bell and clapper, lid and bin) separate parts that a stroke would draw. *Fits content like:* an account menu; an alarm setting; a recycling bin.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Seen in the first proof capture: the key read as a small "o-π" at 16 px, lighter than its neighbours → its bow was 10 px across and its teeth 2 px with 2 px gaps that closed up when scaled → widen the bow to 11 px, the shaft and teeth to 2.4 px, and keep 2.2 px between teeth. | Review; no weight rule. |
| Seen in the second-subject sketch: the bed's pillow floated and the post vanished at 16 px → a 2 px post and a pillow far above a thin mattress → thicken the post to 2.5 px, raise the mattress to 6 px and seat the pillow 2 px above it. | Review; no legibility rule. |
| Seen while building the proof: `look` refused every glyph with "split subpaths" → counters were even-odd holes and corners were arcs → draw counters as separate surface-colour shapes and write curves as cubic or quadratic segments. | `look` geometry |
| Seen when the proof's geometry (its swap file) was linted under the default `flat` pack: eight radius errors on lock, phone and folder bodies → the scene radius table asks for pills or 4 px corners on glyph parts → lint with `--style ui-glyph`, where the glyph radius family replaces it. | `radius` (off in this pack) |
| Seen on the proof: `look` reports `motion_evidence: not run` → the one-shot state change is hand-written CSS, and `look` reads only generated timelines, which loop → keep the one-shot, run `look` on the static pose and capture the motion frames. | `look` motion evidence |
| Candidate: a set of glyphs looks like a sweet tray → sign hues tell glyphs apart → draw all in ink and give a hue to one glyph that shows a state. | `accents` |
| Candidate: a counter is a slightly different white than the surface → it was painted with a near-surface literal → paint counters with the surface token. | `colour` |
| Candidate: a ring looks thinner than the solid glyphs beside it → an outline stroke drew it → build rings as an ink disc with a surface disc 2 px smaller. | `stroke` |
| Candidate: a list fidgets → two glyphs move, or one loops → animate one glyph, once. | `budget`; iteration count by review |

## 9. Variation space

The proof is a 4 × 3 sheet of interface glyphs with a size ladder; the sketch is a trip planner's glyphs with one delayed clock in amber. Other compositions: a single settings list in one column, a toolbar of six glyphs with words below them, a table with one status column, a button row where one button's glyph changes state, or one glyph shown large beside its 16, 24 and 32 px placements. Open on the settled set, or on the one glyph in its old state; end on the new state held. Do not keep the 4 × 3 grid, the lock or the green check when the next subject needs a list, another state or no state at all.

## 10. When to use it

Choose it for the small signs inside a product: buttons, menu items, table cells, status chips, settings lists, tab bars and legends, and for sheets that review such a set. It suits content where a word already exists and needs a fast visual anchor, and where one state must stand out. Do not use it to explain a process, to count anything, to draw a scene or a character, or to replace a word; use `flat`, `pictogram` or an explainer style for those. Do not use it where a glyph would stand alone with no word, unless the same word is available to a screen reader and on hover.
