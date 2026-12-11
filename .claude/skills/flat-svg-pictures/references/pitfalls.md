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
| Isometric composite overlap | A cap or a hatch covers a neighbouring component that should be in front | Leave screen clearance between projected parts; average x+y+z sorting does not resolve every intersection. Add a deliberate component `bias` and regenerate when overlap is intentional | lint: iso-order checks declared depth order; inspect the composition for clearance |
| Gradients and filters | Soft shading and blurred shadows break the flat style and slow rendering | Three flat tones and one flat contact shadow | lint: flat |
| Claimed but not checked | A report says "looks right" for a frame nobody captured | Report each rung of the ladder as done or not run | [verification](verification.md) |
