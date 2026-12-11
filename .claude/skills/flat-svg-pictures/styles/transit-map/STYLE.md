# Transit map

## 1. Essence, and what it is not

In this style, a picture is made of route lines and station marks on clean paper, and things appear by serving a stop before a passenger continues. A node is a station, an edge is a line segment and the current state is a train or passenger inside a “you are here” ring. Junction points, circle services, buffer stops and closed stations distinguish choices, retries, terminal failure and unreachable states. Unlike `line-cutaway`, the geometry is topological rather than a section through a real object; unlike `assembly-line`, stations do not contain machines or miniature rooms. It must not become a geographical street map, a generic arrow flowchart or a tangled free-angle network.

## 2. Materials and rendering

Use the `ink` family, with deliberately drafted paths and no intentional wobble. Route widths are 8 px, interchange rings and terminus bars are 4 px, and ordinary station rings, passenger details and junction detail are 2 px. The pack enforces the width classes; their assignment to semantic parts requires review. Route paths have unique ids and `pathLength="1"` so an existing draw reveal can serve a whole line. No new rail generator is needed.

Straight runs use only 0, 45 or 90 degrees, in either direction. A quadratic bend rounds the turn between those runs; it is an elbow, not a freely curved edge. A loop is a circle service: a closed rounded circuit, with horizontal, vertical and diagonal straights, returning to the same junction. A short connecting stem may join it to the main line. Stations are evenly spaced along the service, with matched intervals where the topology allows; this is schematic distance, not elapsed time. Angles, spacing, elbow tangent continuity and graph reachability need source and visual review because the shared ink checks do not infer graph topology. Technical marks intentionally bypass the flat-body radius rule; no other base restriction is disabled.

Entry and successful end are terminus stations at opposite ends of the principal service. Label the entry with its line name. A conditional edge leaves a junction with a small points switch. A dead end ends at a buffer stop; an unreachable node has no serving line and is visibly closed. Ordinary stops use paper-coloured ticks or rings, interchanges use larger paper-centred rings, and the current train sits at its actual station within an additional ring. Their exact sizes and sign shapes are review decisions, not additional pack limits. Use no perspective, body shading, gradients, blur or translucent lines.

## 3. Colour jobs

| Role / token | One job |
|---|---|
| `ground` / paper | The support and open station centres. |
| `ink` / ink | Words, neutral station edges, current-location ring and points detail. |
| `closed` / closed | The isolated, closed station mark. |
| `accent` / local | The principal service. |
| `accent` / branch | The conditional branch service. |
| `accent` / loop | The returning circle service. |
| `accent` / express | An optional fourth service. |

The pack admits at most four route hues and seven declared paints in total. Not every view needs all services. Each used hue has one named service in the legend; a train borrows its current service colour, never a new status colour. White-looking station centres are exposed paper, not extra accent colours. Colour does not encode the truth of a condition: the switch and labels explain the choice. The pack checks the hue budget and roles; service-to-legend correspondence needs review.

## 4. Type and captions

Use system sans-serif in the 18–36 px range. Put horizontal station names, the entry line name, legend and current-location words in a separate `g.captions`. Keep each name on a consistent side of its local route, with clear paper between the text and all lines. Labels never cross a track and never rotate along one. Numbered part references belong to `line-cutaway`, not this map. Font family, horizontal orientation and track clearance require source and visual review; lint enforces caption containment and declared sizes.

Static station names stay visible. A timed label holds fully opaque for at least `max(1.8, words / 3 + 0.6)` seconds. If the passenger is moving, retain the previous and upcoming names so its trip has readable context.

## 5. Motion

Approved reveals are a completed network, a route drawing and an eased station-to-station journey. Reveal one serving route with the existing draw mechanism, leaving the station names and paper centres readable. A train waits at a station before taking an edge; the current-location ring moves with the train and settles on the next station. Only the selected points position changes at a conditional junction. Never blink an isolated station into being as if it were served.

Use ease-in-out, with changing intervals at least 0.5 s, at most 12 keyframe blocks and 16 stops per block. Hold, pan, ride, return and full-view cameras are permitted; zoom is excluded so station scale stays stable. A camera world uses non-scaling ink strokes and keeps live names in the screen group. Reduced motion shows the complete map and one stationary current-state marker. Journey topology, truthful current location and dwell meaning need frame review in addition to the shared timing checks. Both shipped examples are static maps; no animated route or loop-seam test is claimed.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Completed network | All reachable choices can be compared from one state. | An archive request; a kitchen order; a seed-testing protocol. |
| Route draw | A service makes a previously disconnected sequence available. | A support escalation; a crop-processing chain; a legal appeal. |
| Station-to-station journey | State changes only by taking an available transition. | A loan application; a meal order; a specimen assay. |
| Hold | A junction offers a real choice. | A repair diagnosis; an admissions decision; a recipe branch. |
| Pan / ride | The same passenger experiences changing local options. | A library request; a waste-sorting path; a course enrolment. |
| Return / full-view | A retry or local decision reconnects with the whole network. | A document revision; a sourdough check; an equipment inspection. |

## 7. Native moves

- **A line-labelled entry terminus** gives the journey a clear origin. *Fits content like:* an archive intake; a meal order; a laboratory submission.
- **A current train and location ring** places state in its reachable context. *Fits content like:* a permit request; a repair ticket; a crop trial.
- **An interchange ring** shows that routes share a node. *Fits content like:* a course pathway; a recycling transfer; a clinical referral.
- **A points switch** makes a conditional edge tangible. *Fits content like:* a cooking branch; an admissions decision; a device diagnosis.
- **A circle service** separates a retry from forward progress. *Fits content like:* a revision cycle; a dough proofing check; a calibration loop.
- **A buffer stop** gives a failed or exhausted branch an actual ending. *Fits content like:* a refused request; a rejected sample; a depleted production batch.
- **A closed unserved station** distinguishes existence from reachability. *Fits content like:* a retired process step; an unavailable course; an isolated supply depot.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Seen during source review: a decision label crossed its departing line → names were placed below every station indiscriminately → move this name into the clear side of the junction. | Review; no text/track intersection rule. |
| Candidate: the network resembles tangled wiring → free-angle segments were used → route on horizontal, vertical and diagonal straights with rounded elbows. | Review; ink lint does not measure route angles. |
| Candidate: a fifth service has no visual hierarchy → a new decorative hue was introduced → simplify or reuse one of the four service hues. | `accents` |
| Candidate: an ordinary stop competes with an interchange → arbitrary heavy stroke widths were added → keep the 2, 4 and 8 px width classes and their assigned jobs. | `weights` checks the classes; semantic jobs need review. |
| Candidate: a train carries a station name off the map → text was nested in its group → keep horizontal names in the fixed captions. | `text` |
| Candidate: a route draw misses its last stop → its target is absent or not normalized → use a unique complete route path with pathLength. | `draw-ids` |
| Candidate: a closed node appears reachable → a decorative line passes through it → remove every serving track and draw its closed mark. | Review; no reachability solver. |

## 9. Variation space

The proof follows an archive request from intake to delivery, with a refusal buffer, review circle and disconnected legacy stop. The second subject is a kitchen order splitting into hot service or cold packing, with no retry loop. Further maps can be vertical ladders, radial interchanges or several parallel services sharing stops. A circle need not be centred, and a branch need not be the same length as the main line. Open on the whole network or draw a service before the passenger leaves its terminus. End on the actual destination or hold at the junction whose choice is being explained. Do not copy the archive topology when the next graph has different reachability.

## 10. When to use it

Choose it for state machines, decision routes, node-and-edge workflows, retries and reachability. It gives branching systems a readable passenger perspective without turning every node into a text box. Avoid it when geography, travel distance or exact elapsed time matters, or when a dense graph cannot keep labels off the tracks. All maps here are original topology drawings, not reproductions of a transport operator's map. Measured `look` samples filled station centres and train shapes, not route strokes or text, so stroke contrast, station spacing and label clearance remain explicit source and visual review items.
