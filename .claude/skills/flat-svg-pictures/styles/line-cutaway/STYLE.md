# Line cutaway

## 1. Essence, and what it is not

In this style, a picture is made of thin black contours on warm paper, and things appear by opening the object before following one internal path. The object has a real casing, recognisable working parts and a plausible section through them. Numbered leaders connect the exposed parts to names outside the drawing. Unlike `transit-map`, the geometry describes physical parts rather than graph reachability; unlike `iso-diorama`, depth comes from an opened shell and hidden detail rather than filled projected faces. It must not become a loose notebook sketch, a shaded product rendering or a multi-colour wiring diagram.

## 2. Materials and rendering

Use the existing `ink` family with unfilled paths. Main cut contours are 2 px; leaders, hatch marks and secondary details are 1 px. The pack admits exactly those width classes. Drafted contours use zero intentional wobble: they can be authored directly as SVG paths, without adding a new generator or altering `stroke`'s seeded wobble mechanism. This geometric regularity is a review requirement, not a configurable pack limit.

Warm paper fills may occlude earlier lines. Link each such shape with `data-ink-fill-for` to a later stroked, unfilled outline. Put the ground fill first, the shell contour next, then interior parts, the accent path and external leaders. The order of explicitly linked fills is checked by `ink-order`; physical section plausibility and whether the opening really exposes the named parts require review. Fine hatch marks may identify the cut wall, but never fill the whole object as a texture. Keep hidden lines subordinate. Technical rectangles do not use flat-object rounding, so `radius` is disabled; opacity, feature, palette and ink-order checks remain enabled. No gradient, blur, mask, pattern or translucent casing is admitted.

## 3. Colour jobs

| Role / token | One job |
|---|---|
| `ground` / paper | The warm support and opaque occlusion within the opened object. |
| `ink` / ink | Every structural contour, reference leader and live word. |
| `accent` / flow | The single path being explained. |

Use all explanation strokes in black except the one flow thread. No component receives a coloured body fill, and the accent does not colour part names or leader numbers. The pack allows at most one accent colour and three declared paints; whether every accent stroke belongs to the same explanation requires review. A fork may show one path splitting, but a second independent explanation needs its own view. Exactly one explained path is a source-review requirement; the shared accent rule caps distinct hues rather than counting path components.

## 4. Type and captions

Use system sans-serif in the pack's 18–36 px range. Set all live words in a separate `g.captions`, outside the shell, with horizontal numbered names such as “3  Burr gap”. A leader starts at the named part, leaves the section by a clear route, and ends short of that reference's text. Numbers establish correspondence without filling the object with words. Font family, number-to-part correspondence and leader clearance require source and visual review; the pack checks placement, token paints and declared sizes.

Static references remain visible indefinitely. A revealed reference holds fully opaque for at least `max(1.8, words / 3 + 0.6)` seconds. Reveal the name with its leader, never after the viewer has already been asked to identify the part.

## 5. Motion

Approved reveals are a completed section and an ordered contour-to-interior-to-path draw. Use unique `pathLength="1"` targets and the existing draw timeline; the filled occluder remains still while its contour is drawn. Ease each reveal in and out, with changing intervals at least 0.5 s, at most 12 keyframe blocks and 16 stops per block. Once visible, a structural line stays visible. The final accent makes the mechanism readable; do not loop an idle stream of particles through the whole object.

A camera may hold, push, pull, pan, return or restore the full view. Put live references in the fixed screen group; camera-world ink needs `vector-effect="non-scaling-stroke"` so the drafting weight survives a zoom. Use the shared reduced-motion rule and the complete section as its still pose. Structural persistence, path meaning and final still-pose completeness need frame review beyond lint. Both shipped subjects are static, so they claim no animated reveal or loop verification.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Complete section | A hidden mechanism explains a familiar outside shape. | A hand grinder; a drain trap; a bicycle bell. |
| Shell-to-interior draw | The casing is a boundary around a working system. | A lock; a seed capsule; a piston pump. |
| Accent path draw | One transfer connects the named parts. | Water through a valve; force in a bell; beans through burrs. |
| Hold | The part-to-name correspondence deserves time. | A hinge; a flower section; a kitchen tap. |
| Push / pull | A local connection must be understood within its housing. | A watch spring; a pressure regulator; a pod seam. |
| Pan / return / full-view | A traced path reconnects with the whole object. | A siphon; a sewing bobbin; a pen reservoir. |

## 7. Native moves

- **An opened shell** makes hidden structure available without replacing the object. *Fits content like:* a grinder; a seed pod; a door lock.
- **Numbered leaders** support exact reference without text on parts. *Fits content like:* a bicycle bell; a pressure valve; a fruit section.
- **A single accent thread** explains one transfer through complex black geometry. *Fits content like:* water in a trap; force in a lever; air in a whistle.
- **Thin hidden detail** distinguishes concealed surfaces from cut edges. *Fits content like:* a pump casing; a folding hinge; a shell chamber.
- **Local section hatching** names the cut material without tonal shading. *Fits content like:* a timber joint; a metal valve; a layered seed coat.
- **Persistent contour drawing** builds an explanation in dependency order. *Fits content like:* a lock release; a tap cartridge; a flower's internal route.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Candidate: a leader is as heavy as the shell → widths were chosen independently → use 1 px for references and 2 px for cut contours. | `weights` admits the classes; their semantic placement needs review. |
| Candidate: black fills conceal the mechanism → a path both fills and strokes → separate the paper occluder from its unfilled outline. | `ink-order` |
| Candidate: several coloured systems compete → a second hue was added → keep the sole accent on one explained path. | `accents` |
| Candidate: the path seems to pass through solid material → the section was drawn without a plausible gap → open the actual transfer clearance. | Review; no physical-mechanism rule. |
| Candidate: a reveal omits a part → its target id is missing or not normalized → give the contour a unique id and pathLength. | `draw-ids` |
| Candidate: a zoom changes the drafting weight → strokes scale with the camera → use non-scaling strokes in the camera world. | `camera` |
| Candidate: the part number touches a contour → the leader ended inside the text → move the reference into clear surrounding paper. | Review; no text-clearance rule. |

## 9. Variation space

The proof is a front section through a hand grinder, with a beans-to-grounds path beside its burrs. The second subject is a bicycle bell, whose accent transfers force from a lever to a striker. One concerns material flow and the other mechanical release; their housings and internal geometry differ. Further views can be a longitudinal pen section, a circular valve or a corner cut into a seed capsule. Open on the whole section or draw the shell before its internals. End with the complete numbered object, even after inspecting a detail. Keep exploded components for a different style: this one explains parts in place.

## 10. When to use it

Choose it when the question is what happens inside an identifiable object, especially when one route, force or release explains the behaviour. It suits part references and teaching sections where truthful relationships matter more than surface appearance. Avoid it for multi-route graphs, exact manufacturing tolerances or simultaneous systems that need many accent colours. The grinder and bell are original explanatory schematics, not dimensioned engineering drawings. Measured `look` currently samples filled geometry, so paper occlusion silhouettes provide coverage evidence; it does not prove stroke contrast or leader legibility. Those remain explicit visual-review items.
