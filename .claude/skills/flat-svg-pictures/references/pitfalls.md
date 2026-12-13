# Pitfalls

Mistakes that happen again and again with drawn and animated pictures, what they look like, and the fix.

| Pitfall | Symptom | Fix | Guard |
|---|---|---|---|
| Translate inside a scaled group | A token on an object drawn at scale 0.5 travels half the distance (or twice it, when someone "corrects" it by hand) | Author motion in scene px on an unscaled wrapper; put the scale on an inner group; never divide by the scale by hand | `timeline` writes scene px for `.<name>-token` |
| CSS transform on a placed group | The object jumps to the top-left corner, or loses its scale, as soon as it animates | Move the animated class to a `<g>` inside the placement group | lint: transform |
| Shadow dragged along | A travelling token carries its contact shadow across the floor, or leaves one behind | Travelling tokens carry no shadow (they ride a belt, a track or the air); a part bobbing in place moves its body, not its shadow | your look |
| Seam jump | The picture jumps once per loop | First and last keyframes equal; return while hidden; no two stops at one time with different values | `timeline` builds it; lint: rate |
| Too many keyframes | A renderer or a review rejects the file; motion is lost after trimming | At most 16 stops per `@keyframes`; split a long story into two tokens | lint: budget; `timeline` refuses more than 6 stations |
| Frame 0 in every screenshot | Every "animation frame" shows the start | Pause the animations at the time you want; headless virtual time does not run CSS animations | `capture --at` |
| Flicker | A stroke shorter than 1/3 s, a blinking alarm | Lengthen the stroke or the loop | lint: rate |
| `steps()` and linear motion | Jerky or mechanical movement | Ease every stroke; linear only for whole turns | lint: steps, linear |
| No reduced-motion rule | Readers who switch motion off still see it move | Add the media query | lint: reduced-motion |
| Sign colours as decoration | A red box reads as an error, a green one as "all fine" | Bodies in materials only; sign hues only as a sign or a lamp meaning that state | lint: colour (tokens), your look |
| Colours too close | Two materials, or a material and a sign, read as the same thing | Keep about 20 Delta E apart; move the material, not the sign | your palette review |
| Literal colours | One-off hex values drift from the design system | Only token values | lint: colour |
| Near-miss objects | The same concept looks different in two views, or a generic shape stands in for a missing object | Inventory first, grow the catalogue, one object per concept | your review |
| Text in the drawing | Labels that do not scale, cannot be translated or read by a screen reader | Live text in `<g class="captions">` beside the picture | lint: text |
| Two scales of one class | A robot here is twice the robot there | Mark placements with `data-class` and `data-s`; one scale per class per view | scale-check |
| A still state that moves | A blocked or unknown object looks alive | States table: `moves: false`; ship no animation in that file | lint: states |
| A state file on another canvas | The object jumps or resizes when its state changes | One canvas, floor line and origin for all of an object's files | lint: states; `new-object --state` copies them |
| Outlines | Ink lines make the style heavy and break the flat look | No stroke on bodies; strokes only inside signs | lint: stroke |
| Black sign stroke | `look` fails `geometry: look fill needs a known hex/rgb token colour: #000000` on a sign's bar | A stroked path without `fill` is filled black: write `fill="none"` on every stroked path of a sign (`new-object` does) | look: geometry |
| Isometric composite overlap | A cap or a hatch covers a neighbouring component that should be in front | Leave screen clearance between projected parts; average x+y+z sorting does not resolve every intersection. Add a deliberate component `bias` and regenerate when overlap is intentional | lint: iso-order checks declared depth order; inspect the composition for clearance |
| Gradients and filters | Soft shading and blurred shadows break the flat style and slow rendering | Three flat tones and one flat contact shadow | lint: flat |
| Nothing seems to happen | Reviewers call the picture dead although parts spin | Add one travelling token and make each station react at its arrival; spinning parts alone do not tell a story | [pictures of a system](infographics.md#5-a-story-not-decoration) |
| Everything moves | The eye cannot follow the story | At most 2 to 3 moving things at once; stations are still outside their moment | your look at `capture --at` frames |
| Hand-written part motion beside a timeline | `look` reports `motion_evidence: not run: animations outside the timeline plan`; the arm's return drifts from the story clock | Give the station `react: turn`, `lift`, `press`, `swing`, `sweep` or `flip` with `origin`, `delay`, `move`, `hold`, `back` and `mark`, put `<name>-at-<id>-part` on the part, and delete the hand keyframes | `timeline --into`; `look --timeline` |
| A hand-written endless loop beside a timeline | A spinning gear or a running hourglass written by hand makes `look` report `motion_evidence: not run`; its period may not divide the story loop, so the view jumps once per loop | An `ambient` row per part (`turn`, `sweep`, `swing`, `sequence`) with a period that divides the duration; put `<name>-ambient-<id>` on the part and delete the hand keyframes | `timeline` refuses a period that does not divide; `look --timeline` |
| Keyframed `transform-origin` | A hand-written loop switches `transform-origin` between stops (sand that drains towards the neck, then grows from the floor after the glass turns); no source check can place it, and the browser jumps at the switch | A `sequence` pose with its own `origin`: the generator writes the pivot into the transform, so look measures it exactly; switch origins only while the part is flat or full | `look --timeline` |
| A one-shot change written as a delayed animation | `look` cannot sample it; reduced motion may show the start pose | A `"loop": false` timeline with `parts`; the still is the end pose | `look --timeline` reports `timeline plan (one-shot)` |
| Reactions missing from the still pose | The thumbnail or the printed copy shows stations before anything happened | Frame 0 (reduced motion) shows every station with its reaction visible | `capture --reduced-motion` |
| Moving labels | A caption slides with its object and cannot be read | Captions stay in `<g class="captions">` and never animate | lint: text; your look |
| One concept, two objects | The same service is a cloud in one view and a building in the next | Keep one concept-to-object list for the whole set and draw every view from it | your consistency sheet |
| Caption overflow after a rename | A longer name or a translation runs out of its card or over a drawing | Size caption boxes for about 1.5 times the text; recapture every view that shows the renamed thing | your look after each rename |
| Translated picture with a missing word | The second language shows the first language, or an empty caption | Translate from one table; make a missing entry fail the build | your build |
| Over budget | A renderer drops objects, or the view needs a magnifier to read | 8 to 12 objects per view; split into an overview and a detail view | your count; the renderer's limit |
| Out-of-date picture | The picture shows a part the system no longer has | Keep the generator and inputs; record digests; list every view of a concept before changing it | `digest` |
| Route through an object | A connection or a travelling token passes over a body | Route around bodies along the floor or above them; move the object, not the route's end | your look |
| Claimed but not checked | A report says "looks right" for a frame nobody captured | Report each rung of the ladder as done or not run | [verification](verification.md) |
