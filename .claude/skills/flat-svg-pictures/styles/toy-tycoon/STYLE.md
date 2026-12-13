# Toy tycoon

## 1. Essence, and what it is not

In this style, a picture is made of chunky toy bodies with a thick light top bevel and a dark plinth, standing on a tiled floor with a raised front edge, and things appear by dropping into place and settling with a small hop. Small worker robots, each in its own identity colour, do the work; finished units are counted as stacked blocks, stacked coins and filled meter cells, so progress is always something you can count by eye. Materials are saturated and cheerful, but sign hues still appear only as signs that mean a state. It is not plain `flat`, whose bodies are calm and muted with a thin highlight strip and which counts nothing; it is not `assembly-line`, whose work happens inside a cutaway building with walls and rooms; and it is not `pictogram`, whose identical glyphs form exact charts with a legend instead of a working floor. It must not become a slot-machine of decorative sparkle, a glossy rendered toy with gradients, or a scoreboard with no workers.

## 2. Materials and rendering

Use the `flat` family: filled shapes, no outlines, no gradients, filters, masks or patterns. Every body is three opaque layers drawn in this order on a 960 × 640 px reference canvas:

1. the whole silhouette in the material's `-shade` tone, as a rect with the shared on-screen radius (half the shorter side up to 12 px; 4 px up to 28; 6 px up to 48; 8 px above);
2. the base tone, a path with the same rounded top corners that stops above a **plinth** of 20 % of the body height, at least 3 px and at most 10 px, so the dark base shows as a band along the bottom;
3. the `-light` tone, a path with the same top corners and a square bottom edge, covering the top **bevel** of 30 % of the body height, at least the corner radius and at most 14 px.

The bevel and the base tone are paths because a short rect would take a smaller radius from the table and poke out of the body's corners. Lint checks the rect's radius; the 30 % bevel, the 20 % plinth and their caps are source-review numbers, since no flat rule measures layer proportions. Bodies at most 12 px tall (coins, treads, cells shorter than the radius) skip the layer whose height falls below the corner radius.

The floor is square `zone` tiles in two alternating tints (55 px wide, two rows across a 68 px band in the proof), then a front edge 20 px tall in the `lip` tint with a 6 px `lip-light` strip on top, so the floor reads as a raised toy board seen from the front. Objects stand on one floor line inside the tile band. One flat ellipse in the translucent `shadow` token sits under each standing object; travelling units carry no shadow.

A worker robot is 84 px tall at the proof scale: treads (rubber pill with three light rollers), a body and a head each with bevel and plinth, a rubber visor with two eyes in its identity's light tone, an antenna and one reaching arm in its identity's shade. All robots of a view share one scale (`data-class="robot"`, one `data-s`).

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `ground` / ground | The warm support behind the floor. |
| `type` / caption, caption-soft | Titles and counts; station names and secondary lines. |
| `floor` / tile, tile-alt, lip, lip-light | The tiled board and its raised front edge. |
| `contact` / shadow | The one translucent contact ellipse under a standing object. |
| `worker-identity` / aqua, grape, candy (three tones each) | One colour per robot, so a viewer can follow who did what. |
| `equipment` / caramel (three tones) | Machines, stalls, cranes and furniture: the toy-wood world. |
| `output` / gold (three tones) | Finished units wherever they are counted: blocks, coins, filled meter cells. |
| `trim` / rubber (three tones) | Treads, visors, belts and meter tracks; `rubber-light` is an empty meter cell. |
| `sign` / sign-safe, sign-warning, sign-prohibit, sign-info, sign-unknown, sign-ink | State, only inside a `g.sign`. |

An identity colour never paints a machine or an output, and the output gold never paints a worker; a viewer who sees gold knows it is counted value. Material hues keep at least 20 ΔE from every sign hue (the tightest pair in the shipped tokens is well above it). There is no decorative accent (`max_accents: 0`) and at most 32 declared paints (`max_inks`). Touching subject fills keep at least 10 ΔE (`min_delta_e`), which the bevel, base and plinth tones of each material meet. Lint enforces palette membership, roles and budgets; whether an identity colour stays on robots is a review check.

## 4. Type and captions

Use the platform sans-serif with declared sizes from 18 to 40 px (title 34, labels 20, small counts 18). All live words sit in `g.captions`, outside every drawing group: the title and subtitle above the floor at the left, station names below the raised front edge, and counts beside the meter they describe. A count caption says what one unit is worth when it is not one (`1 cell = 4 coins`). A drawn quantity equals the number in the text.

A caption revealed by the timeline (such as `+1 checked`) holds fully opaque for at least `max(1.8, words / 3 + 0.6)` seconds (`read_rate` 3, `read_pad` 0.6); static captions stay. Counters tick up by revealing a new cell or a new short caption, never by animating digits.

## 5. Motion

The approved reveals are a **drop-and-settle arrival** (a unit travels on an eased path to just above its pile, drops, and an outer wrapper hops it up 4 px and back), a **meter cell filling** (the next cell fades in with its `+1` caption when the work is checked) and a **worker hop** (a robot bobs once when it hands work on). The press-style **pulse** (scale to 1.08 from the bottom and back) is allowed for a machine acting on a unit. Use the shared timeline for all of them, so `look` has motion evidence: travel, `bob`, `pulse` and `appear` only.

Every stroke is eased; linear timing is for whole turns only. A changing interval lasts at least 1/3 s (`max_motion_hz: 3`), so the settle hop keeps its rhythm. At most 12 keyframe blocks and 16 stops per block. The proof loops in 10 s with a 0.36 s fade. The settle class sits on a wrapper without a transform, around the travelling token. Floors, piles, meters and captions never move; only the arriving unit, one reacting machine and one reacting worker move at a time. Under reduced motion the still pose shows the unit resting on top of the pile and the meter already ticked.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Drop-and-settle arrival | One more finished unit now counts. | A parcel reaching a depot shelf; a booked appointment joining a day; a sapling planted in a nursery row. |
| Meter cell filling | Progress toward a stated goal moved by one step. | A fundraising target; an onboarding checklist; a library's reading challenge. |
| Worker hop | This worker just handed work on. | A kitchen pass; a help-desk queue; a bicycle repair bench. |
| Machine pulse | A tool acted on the unit at this station. | A ticket stamper; a seed press; a label printer. |
| Hold | Piles and meters deserve comparison. | Daily sales stacks; sprint throughput; harvest crates by field. |
| Push | One counter matters now. | A record day; a milestone badge; an overdue order. |
| Pull / full-view | The counted unit belongs to a whole operation. | A farm co-op; a print shop; a volunteer drive. |
| Pan / return | Work moves along one floor and its result connects back to the start. | A recycling yard; a bakery line; a school book drive. |

`ride` is not permitted: the camera never follows a unit, so piles and meters keep their place on the floor.

## 7. Native moves

- **Stacks that are the chart.** A pile of blocks or coins is the bar, and its height is the number. *Fits content like:* daily earnings; tickets closed per week; seedlings potted per tray.
- **A meter of cells.** A rubber track with gold cells, empty cells in `rubber-light`, beside a caption naming the goal. *Fits content like:* a fundraising goal; course modules completed; warehouse slots filled.
- **Workers in identity colours.** Each robot's colour follows its work across the floor. *Fits content like:* who packed which parcel; kitchen stations; support shifts.
- **The raised board.** A tiled floor with a lip makes any process feel like a playable level. *Fits content like:* an onboarding path; a city recycling scheme; a classroom reward chart.
- **Drop-and-settle.** Arrival is physical and small, not a flash. *Fits content like:* a message landing in an inbox; a crate onto a truck bed; a badge onto a profile shelf.
- **A sign over a station.** A state sign appears exactly where work passed or failed. *Fits content like:* a quality gate; a vaccine check; a document review.
- **An empty state as an empty pile.** A pallet with nothing on it and a meter of empty cells say "nothing yet" without words. *Fits content like:* a new account; a fresh harvest season; an unopened project.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Seen in the first proof capture: a tall crane post was split into a huge light block and a huge dark block → bevel and plinth scaled with height without a cap → cap the bevel at 14 px and the plinth at 10 px. | Review; no layer-proportion rule. |
| Seen in the first sketch capture: lemonade cups were painted in a robot's aqua → a spare cheerful hue was taken from the identity role → paint products in output gold and containers in equipment caramel. | Review; `roles` checks membership, not meaning. |
| Seen in proof review: the block rises diagonally from the belt to the crane hook, so it looks thrown rather than lifted → the timeline travels in straight eased legs → place the drop point directly above the pile and keep the diagonal leg short, or add a lift station (the proof moved its pile 50 px toward the belt). | Review; no path rule. |
| Seen in the third proof capture: the `+1 checked` caption ran into the crane arm after the pile moved → a count caption was placed under its meter, in the drawing's airspace → stand count captions beside their meter on the caption side, clear of every drawn object. | Review; `text` only checks the captions group. |
| Candidate (avoided in the generator before drawing): a bevel rect would take a 4 px radius inside an 8 px body and its corners would poke out → the radius table applies to the bevel's own short height → draw bevel and base as paths that reuse the body's top corners. | `radius` (rects) |
| Seen in the token swap (step 7): in the default flat tokens the empty meter cells nearly vanish into the meter track and `look` warns at ΔE 4 → the calm palette's rubber tones sit too close for a cell-on-track device → keep `rubber-light` at least 10 ΔE from the track's tones when re-tokening. | `look` `delta_e` |
| Candidate: a robot or a coin reads as a warning or an all-clear → a sign hue was borrowed for cheer → keep sign hues in sign groups only. | `colour`, review |
| Candidate: the landing block jumps to the corner when it bounces → the settle class was put on the placed group → put it on an outer wrapper without a transform. | `transform` |
| Candidate: an empty meter cell is a faded full cell → translucency stood in for "not yet" → draw empty cells opaque in `rubber-light`. | `opacity` |
| Candidate: the `+1` caption vanishes before it is read → it was revealed at a late station → reveal counter captions at a station early enough to hold the reading time. | `readtime` |

## 9. Variation space

The proof is a left-to-right workshop: bin, pick, press, check, then a crane drop onto a pile, with an order meter top right. The sketch moves to a street stall: one robot, a striped awning, coin stacks per day as a bar chart and a weekly meter, all static. Other compositions: a vertical tower of floors for a long pipeline (each floor its own tiled board); a race between two teams' piles; a single pallet and an empty meter as an empty state; a ring of stations around a central meter for a cycle. Open on an empty pile, or on the full floor with one cell to go; end on a settled unit, a filled meter with a `safe` sign, or a pull back to every counter. Do not reuse the workshop silhouettes for unrelated verbs.

## 10. When to use it

Choose it for progress and throughput of work, gamified dashboards, onboarding milestones and empty states: anywhere the reader should feel that units are produced and counted toward a goal. It suits friendly product surfaces and internal tools that want encouragement without losing state colours. Avoid it for serious incidents, alarms and risk, for exact quantitative charts with many series, and for architecture or hidden mechanisms, where the playful tone would undercut the message; use `flat`, `pictogram` or `line-cutaway` there. The workshop, crane, stall, coins and robots are original scene geometry drawn for this style.
