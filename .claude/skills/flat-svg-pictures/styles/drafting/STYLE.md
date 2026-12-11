# Drafting

## 1. Essence, and what it is not

In this style, a picture is made of measured white strokes on a deep blue sheet, and things appear by drafting the load-bearing geometry before its evidence. A line's weight and interruption tell the reader whether it describes a visible edge, a centre, a concealed edge or a possible position. Measurements and numbered leaders let a reader audit a claim. This is neither `night-board`, whose signals teach a choice, nor `sketchnote`, whose double contours collect associations.

## 2. Materials and rendering

Use the proof canvas of 960 × 640 px as the working scale. The four weight classes are 0.75 px for extension lines and axes, 1.5 px for leaders and hidden edges, 2.5 px for internal detail, and 4 px for the dominant silhouette. These are exact geometric paths: wobble amplitude is zero; the seeded stroke generator is available but unnecessary for this tool. Layer order is sheet, reference geometry, linked sheet-colour occlusion fills, visible edges, dimensions, then live captions.

Use a centre pattern of `18 5 3 5`, a hidden-edge pattern of `8 5`, and a phantom pattern of `28 5 3 5 3 5`, in scene px. Physical dashes must not inherit `pathLength="1"`, which rescales their lengths; normalized draw paths are separate solid edges. These patterns, their weight-to-job assignment, zero wobble, canvas and layer order are author/reviewer conventions: the existing pack checks admitted features, width classes and linked-fill order, not geometric intent. No shading, marker volume or decorative accent belongs here.

## 3. Colour jobs

| Token / role | Its one job |
|---|---|
| `sheet` / ground | The drafting surface and opaque removal of lines behind a part. |
| `ink` / ink | The asserted geometry and its live annotations. |
| `guide` / construction | Reference axes and the alternate position that is not asserted as a solid part. |

There are no signal accents (`max_accents: 0`) and at most three declared paints. A part never gains a colour to mean approved or rejected. The colour-role associations are data; the decision about which edge is merely a reference remains a review task.

## 4. Type and captions

Use a generic monospace face. Font bounds are 16–36 px; dimensions and title-block cells use the lower end, and the title uses 30 px in the proof. All live text is in `captions`, outside the geometry group, even when its screen position aligns with a leader or title cell. A number describes the dimension span in the stated units; never invent precision. The proof uses a schematic scale label, not a manufacturing certificate. Static captions remain visible. Revealed captions hold for `max(1.8, words / 2.7 + 0.8)` seconds; read rate and pad are pack fields. Face, typography hierarchy and truthful units need human review.

## 5. Motion

Draft the silhouette, fit the support, locate the joint, then add dimensions and balloons. Draw once with ease-in-out; finished geometry stays on the sheet. No construction line oscillates. The pack caps changing intervals at 2 Hz, 16 stops per block and 12 blocks. Camera moves are limited to hold, pan and full-view. In the proof each selected path takes 0.8 seconds and starts 1.25 seconds after the preceding start; these are example timing choices validated by the timeline rather than additional pack limits. Reduced motion shows the complete drawing. A reveal can begin with only references visible; that is not a blank finished pose.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Ordered draw | Each claim rests on the geometry already established. | a hinge fit; a leaf cross-section; a reservoir spillway |
| Hold | The measurement can be checked before proceeding. | a lens clearance; a pastry cutter; an archaeological fragment |
| Pan | Adjacent views are comparable at one scale. | a rail joint; a bone alignment; a crop row spacing |
| Full-view | A local measurement belongs to the whole assembly. | a stage rig; a river gauge; a folded enclosure |

## 7. Native moves

| Device | Use and fits content like |
|---|---|
| Weight hierarchy | Separate asserted edges from evidence; fits content like: a clamp, a shell section, a garden gate. |
| Centre chain | Expose symmetry before the contour; fits content like: a wheel hub, a seed pod, a microphone array. |
| Hidden edge | Explain an obstruction without removing it; fits content like: a pipe socket, a layered dessert, a buried drain. |
| Phantom position | Compare a possible pose with a solid pose; fits content like: a folding arm, a petal opening, a theatre door swing. |
| Dimension bridge | Make a distance inspectable; fits content like: a tray span, a climbing hold gap, a musical bridge position. |
| Numbered balloon | Connect a part to a short external name; fits content like: a valve assembly, a specimen anatomy, a loom mechanism. |
| Title block | State the drawing's scope and units; fits content like: a prototype review, a field survey, a museum reconstruction. |

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| A nominal hidden edge is solid in source scaling → px dashes were applied to a normalized path → separate physical dash paths from draw targets. Seen during source review. | Reviewer convention; no dedicated pattern rule. |
| Candidate: edges lose hierarchy → widths were improvised → choose one of the four tool classes. | `weights` |
| Candidate: an earlier reference shows through a solid part → paint order was reversed → link a ground fill and paint it before the outline. | `ink-order` |
| Candidate: a dimension is unreadable → lettering fell below the lower size bound → use the permitted type sizes. | `text-size` |

## 9. Variation space

Try a vertical elevation with a narrow section alongside it, a radial specimen centred on a datum, or a full-width mechanism with a small exploded detail. Open with a centreline or a measured empty clearance rather than a part. End with a tolerance question, a pair of views or an isolated section. The second-subject sketch is a leaf aperture study: its veins and measured span use the same line hierarchy without reusing the cradle layout. Its bounds are a drawing exercise rather than biological measurements.

## 10. When to use it

Choose drafting when location, fit, clearance or the order of geometric evidence matters. It also serves scientific structures whose parts can be inspected spatially. Avoid it for emotional montage, loose brainstorming or a status alarm: its line conventions imply a level of measurement those subjects may not possess. The proof is `Tilt tray cradle`; the second subject and the token-swap audit are recorded in the task review notes.
