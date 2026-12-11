# Pictogram

## 1. Essence, and what it is not

In this style, a picture is made of identical counted silhouettes on a quiet tally ground, and things appear by regrouping the same units into a bar, grid or outline. The unit legend is part of the evidence, not a footnote. An icon never grows to mean a larger value. This differs from `flat`, where a body represents an actor, and `iso-diorama`, where spatial location and hidden depth explain the story. It must not become a decorative icon collage or a chart of differently sized pictures.

## 2. Materials and rendering

The family is `flat`: front-facing silhouettes keep each unit's projected area constant, and a reader can count a column without decoding foreshortening. Use filled rounded paths with a base, a small shade part and a light inset; clone the complete glyph, including its paint. There is no stroke, wobble, perspective, cast shadow, filter or gradient. Keep all copies at one scale, changing placement only by translation. Their grouping creates the chart's length or occupied area.

The reference canvas is 960 × 640 px. The example's 86 px icon pitch and two row baselines are layout decisions, not universal pack thresholds; neither spacing quality nor silhouette recognition can be inferred by a source rule. Ordinary flat rectangle radii still apply. The `pictogram-count` rule is explicitly enabled in this pack: it checks declared integer units, complete explicit copies, identical glyph geometry/paint, category arithmetic and linked external captions. The source contract is in the styles README; it does not prove browser visibility or collision-free placement.

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `ground` / paper | The empty tally field. |
| `type` / caption | Unit, category values and total. |
| `counted-unit` / seed, seed-shade, seed-light | The same recognisable glyph on every unit. |
| `alignment` / rail | A baseline for comparing the groups. |

Base makes the silhouette, shade gives its small grounding part, and light describes its inset detail; none encodes category or status. Category is conveyed by position plus a word, never by recolouring some copies. There are no accent colours (`max_accents: 0`) and at most six declared paints. A legend icon, if desired, must be outside the chart and explicitly described as a key rather than added to the population. The shipped proof uses words for the key so no icon could be double-counted.

## 4. Type and captions

Use the platform sans-serif. Keep all live words in `g.captions`, outside the counted chart. The pack permits declared sizes from 18 to 36 px. Always state `1 icon = <integer> <unit name>` and show each category value and the whole population total. Keep the unit name consistent throughout; the arithmetic rule checks the number, while meaning and noun agreement remain review tasks. Static captions have unlimited reading time. Any revealed caption holds at full opacity for `max(1.8, words / 3 + 0.6)` seconds; read rate and pad are pack data and the floor is a shared rule.

## 5. Motion

A regroup changes positions while preserving the number, geometry, paint and scale of the icons. Keep the population visible throughout; no extra copy may travel behind a fading original. Use an eased translation with a settled starting and ending arrangement, or publish the settled arrangement alone as in the proof. Baselines and captions stay fixed. A grouping animation is a coordinated event; review its crossing paths for collisions and its settled poses for countability.

Every changing interval lasts at least 0.5 s (`max_motion_hz: 2`); the pack permits at most 12 keyframe blocks and 16 stops per block. Use ease-in-out and disable motion under reduced motion. A static unit bar is an approved reveal in itself. The other approved reveals are a count-preserving grid-to-bar regroup and an outline regroup. The current count rule validates source copies, not animated occlusion or the full CSS cascade; capture the intermediate pose before claiming a regroup preserves a visible tally.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Settled unit bars | Categories share a denominator and can be compared directly. | Nursery seedlings; repaired library books; community meals. |
| Grid-to-bar regroup | The same population has a different useful partition. | Volunteer assignments; reusable cups; inspected bridges. |
| Outline regroup | A count belongs to a meaningful whole. | Nesting birds; emergency seats; planted trees. |
| Hold | A reader can verify the count. | Spare boots; survey responses; stored batteries. |
| Pan | Adjacent categories remain comparable at one unit size. | Meal choices; habitat counts; shipping destinations. |
| Return / full-view | A subset reconnects with its original population. | Checked parcels; theatre seats; recovered artefacts. |

Camera zoom is deliberately absent: a unit must retain its visual size across the comparison.

## 7. Native moves

- **One glyph, one stated unit** turns the denominator into something inspectable. *Fits content like:* seedlings; pairs of boots; daily meals.
- **Equal-pitch unit bars** compare quantities without a numeric axis. *Fits content like:* returned books; checked fire doors; clinic kits.
- **Compact count grids** make a total easy to verify in rows. *Fits content like:* campsite spaces; fruit harvests; spare bicycle lights.
- **A population regroup** shows redistribution without a changed total. *Fits content like:* volunteers assigned to tasks; dishes sent to tables; museum objects moved to stores.
- **A filled outline made from whole icons** ties quantity to the thing it describes. *Fits content like:* bird habitats; occupied stadium seats; city planting sites.
- **An explicitly labelled remainder group** preserves units that do not fit the main partition. *Fits content like:* unassigned coats; unprocessed samples; unallocated classrooms. Choose a smaller integer unit if any remainder would require a fractional icon.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Candidate: a twelve-unit category shows only five two-unit icons → label and glyph count drifted apart → correct value, count and external caption together. | `pictogram-count` |
| Candidate: a key says three while metadata says two → the legend was edited independently → restore one explicit integer unit everywhere. | `pictogram-count` |
| Candidate: one glyph is larger or differently shaped → a copy was stretched to fill a gap → duplicate the original geometry and change only translation. | `pictogram-count` |
| Candidate: copies merge visually → their pitch is too tight → separate the footprints and inspect at shipping size. | Review; no collision rule. |
| Candidate: category colours imply unequal units → the glyph was recoloured per group → restore identical glyph paint; let labels and location name categories. | `pictogram-count` |
| Candidate: regrouping hides units temporarily → crossing paths overlap → change the travel lanes and capture the midpoint. | Review; no browser occlusion rule. |

## 9. Variation space

The proof groups nursery seedlings into horizontal bars: six icons for twelve basil seedlings and four for eight chard seedlings. The second subject is a grid of six boot icons, each representing one dry pair. Vertical bars, a compact grid with a labelled remainder, and a whole-icon outline all retain the same contract. Start with a settled population rather than an empty chart; end either on a complete total or on a partition that still adds to it. Do not keep the sprout motif, two categories or horizontal orientation when the next subject benefits from another arrangement.

## 10. When to use it

Choose it for small, discrete quantities where the reader benefits from checking the actual units. It is especially useful for allocation, inventory and comparisons that share a clear denominator. Use an ordinary chart for dense continuous measurements, uncertainty distributions or values that require partial icons. The example is an invented nursery tally, explicitly described as illustrative data; its arithmetic is real even though its observations are not a dataset.
