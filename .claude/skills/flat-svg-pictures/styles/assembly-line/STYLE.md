# Assembly line

## 1. Essence, and what it is not

In this style, a picture is made of connected production rooms on a flat cutaway elevation, and things appear by handing cargo from one station to the next. Every room contains one recognisable machine and a worker occupied by one concrete task. The cargo, rather than an arrow diagram, connects the steps into a process. Unlike `flat`, the composition is an inhabited building section with a continuous route; unlike `iso-diorama`, it has no projected side faces or depth-sorted solids. It must not become a grid of labelled boxes, a bird's-eye factory plan or a room full of decorative machinery.

## 2. Materials and rendering

Use the `flat` family: rounded filled parts, three equipment tones and no outlines. Building walls and the shared floor are square `zone` shapes; machine bodies retain the shared on-screen radius table. Up to 12 px on the shorter side takes half that side as radius; up to 28 takes 4 px, up to 48 takes 6 px, and larger bodies take 8 px. These are shared core constants, not duplicate pack fields. A solid, flat offset shadow anchors each machine; it does not blur or move with passing cargo.

The front wall is removed, leaving a roof or wall strip, dividers and one floor. Corridors or pipes visibly carry output from left to right. There is one machine per room and one action per faceless worker; these semantic counts, the front elevation and the relative size of workers need review because there is no machine-recognition or actor-action rule. Use one scale per class, with each placed group marked `data-class` and `data-s`. Source scale checks enforce consistency; they cannot recognise a false machine silhouette. Do not add perspective, lighting gradients, masks, textures or body strokes.

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `ground` / paper | The outside support around the open building. |
| `type` / caption | Words and directional markers. |
| `architecture` / wall, floor | Fixed building surfaces. |
| `contact` / shadow | The solid offset footprint of fixed equipment. |
| `equipment` / machine, machine-shade, machine-light | Three-tone machine parts. |
| `labour` / worker, worker-shade, worker-light | Three-tone work clothing. |
| `skin` / skin | Faceless exposed heads. |
| `raw-output` / raw | Material entering the line. |
| `formed-output` / formed | Intermediate output. |
| `fired-output` / fired | Completed output. |

The output role names recall the pottery proof, but the second subject reassigns their meanings explicitly in its legend: collected, filtered and delivered water. A spot colour identifies one output kind throughout a view; it never decorates a worker or a building wall. The pack admits at most 15 declared paints and no decorative accents (`max_accents: 0`). Tokens enforce palette membership; the one-to-one output legend and equipment tone placement require review. Keep the brightest equipment strip narrow so it describes a part rather than a second cargo type.

## 4. Type and captions

Use a system sans-serif with declared sizes in the 18–40 px range. Put all live words in a separate `g.captions`, above the rooms or below the shared floor, including the output legend. The drawing should identify the machine before the label names the station. Station labels are short action words; the legend names material kinds rather than repeating the machine labels. Font choice, concise wording and label clearance are review checks.

A static label remains visible. A timed label holds fully opaque for at least `max(1.8, words / 3 + 0.6)` seconds. When the cargo moves onward, leave earlier room names visible so the viewer can compare the process.

## 5. Motion

Approved reveals are the complete line, a room arriving and a cargo handoff. A room arrives as one settled architectural group; a handoff moves a cargo wrapper through the corridor and causes one worker or machine action on arrival. Use ease-in-out, with changing intervals at least 0.5 s, at most 12 keyframe blocks and 16 stops per block. Keep equipment contact shadows on the floor; moving cargo has no travelling shadow. The world moves only through the permitted camera vocabulary; buildings never tilt or breathe.

Use the existing timeline for arrivals, pauses and reactions. Keep placement on an inner group because CSS transforms replace a moving wrapper's transform attribute. Under reduced motion, show the complete line with a representative cargo pose. Spatial handoff, shadow attachment and causal reaction need source and frame review beyond the existing timing checks. Both shipped subjects are static explanations of the entire process.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Complete line | Each result depends on work in earlier rooms. | Pottery production; rainwater treatment; document approval. |
| Room arrival | A new capability extends the process. | A bakery; a battery-repair shop; a museum intake. |
| Cargo handoff | Responsibility or material crosses a boundary. | A laundry; a laboratory sample; a court filing. |
| Hold | Different transformations deserve comparison. | A timber mill; a software build; a meal service. |
| Pan / ride | The same cargo survives successive transformations. | Seed cleaning; parcel sorting; evidence custody. |
| Return / full-view | A downstream outcome can be traced to its source. | A coffee roastery; water recycling; a publishing workflow. |

Zoom is excluded to preserve the room and worker scale across the process.

## 7. Native moves

- **A removed front wall** exposes hidden work while preserving a place. *Fits content like:* a pottery works; a municipal archive; a laboratory.
- **A readable machine per station** makes each verb physical. *Fits content like:* a flour mill; a water filter; a print bindery.
- **Corridor cargo** embodies graph edges without abstract arrow boxes. *Fits content like:* parcels; dough trays; clinical samples.
- **A colour legend for outputs** distinguishes transformations along one route. *Fits content like:* treated water; fabric preparation; document states.
- **Tiny occupied workers** give a scale and a causal action. *Fits content like:* greenhouse irrigation; bicycle repair; food packing.
- **A fixed floor with offset shadows** holds diverse equipment in one elevation. *Fits content like:* a recycling line; a stage workshop; a school kitchen.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Seen during proof lint: workers and a wheel had oversized corners → one radius was reused for every small part → apply the shared size-dependent radius table. | `radius` |
| Seen during measured review: a worker merged into a machine shade → adjacent tones had insufficient separation → darken the clothing shade while keeping output hues exclusive. | `colour` checks membership; `look` checks neighbouring fill separation. |
| Seen during source review: the kiln worker reached away from the kiln → an arm was copied from a rightward pose → turn that action toward the machine. | Review; no causal-action rule. |
| Candidate: rooms read as boxes in a flowchart → machines were replaced by labelled blocks → draw the recognisable working mechanism. | Review; no object-recognition rule. |
| Candidate: a machine looks wired → outlines replaced filled parts → use equipment base, shade and highlight shapes. | `stroke` |
| Candidate: a cargo tray loses its placement → motion and placement share one wrapper → move the outer wrapper and place its child. | `transform` |
| Candidate: an output colour changes meaning downstream → a hue was reused as decoration → restore one legend entry per output kind. | Review; `colour` cannot infer meaning. |

## 9. Variation space

The proof connects a pugmill, wheel and kiln with trays and cups. The second subject connects a collection tank, filter and planting bed with a water pipe. These change the cargo, station silhouettes and output meanings while retaining rooms, a shared floor and occupied workers. Further lines can turn a long sequence into several connected storeys, provided reading order and vertical transfers are explicit; they can also show a branch with physically separate corridors. Open on all rooms or on the input room. End at the visible output or pull back to compare the complete chain. Do not reuse the pottery silhouettes for unrelated verbs.

## 10. When to use it

Choose it for node-and-edge processes whose steps transform, inspect or transfer something tangible. It works for organisational workflows when each abstract step has a specific physical metaphor. Avoid it for exact three-dimensional equipment dimensions, very dense networks or comparisons with no causal order. The subject inventory is original: pugmill, wheel, kiln, workers and cups in the proof; tank, filter, pipe, planting bed and workers in the sketch. They are new scene geometry rather than changes to existing catalogue objects.
