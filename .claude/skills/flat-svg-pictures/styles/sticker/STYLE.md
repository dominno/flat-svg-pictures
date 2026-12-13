# Sticker

## 1. Essence, and what it is not

In this style, a picture is made of die-cut stickers on a plain surface, and things appear by being pressed on. Every sticker is a flat two-tone object (a base and one highlight) riding on a thick paper-white margin that follows its silhouette, with one hard offset drop beneath and a small fixed tilt. Stickers are loose, separate things: they sit side by side, may overlap at a corner, and one can be peeled back to show that its state has changed. The surface stays plain so the white margins do the separating.

It is not `paper-cut`: paper-cut stacks opaque sheets so that overlap and order explain containment and depth; a sticker never contains another sticker, and overlap between stickers carries no meaning beyond "both were collected". It is not default `flat`: flat bodies use three tones, stand on a floor with a contact shadow and act out a process; stickers have two tones, a white die margin, no floor and no action beyond arriving and changing state. It must not slide into a badge chart of circles (that is `pictogram`'s job when the count matters) or into embossed, glossy or bevelled badges.

## 2. Materials and rendering

The family is `flat`: filled shapes, no outlines, no filters. Build each sticker in this order inside one placed group:

1. **Drop**: a copy of the die shape, filled with the translucent `drop` token, inside a `g.shadow`, translated 5 px right and 6 px down in screen space (outside the tilt), then rotated with the sticker.
2. **Die margin**: one filled path, the union of the body parts grown evenly by 9 px with round joins. Holes smaller than the margin are filled, as a real die cut would leave them.
3. **Body**: base parts, then highlight parts, of one or two materials.

At the 960 × 640 px reference canvas the margin is 9 px for every sticker in a picture, whatever its size: a large badge and a small star have the same margin width. A sticker held in the air before it is pressed on is drawn straight, with its drop pushed to 12 px right and 15 px down. Each stuck sticker keeps one tilt between 2° and 10° either way; neighbours alternate direction. Sticker bodies are paths and circles; rectangles inside a sticker follow the shared radius rule. A peeled sticker folds along a straight chord: the part beyond the chord is reflected over it and compressed to about half its depth, filled with `die` (the paper back of the sticker) and given its own drop.

The margin width, drop offsets, tilt range and fold are source-review values: the flat family has no rule that measures a grown outline, an offset copy or a rotation angle. Lint checks the palette, roles, accent budget, motion and caption sizes.

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `surface` / page, board | The plain thing the stickers are stuck on: a notebook page or a laptop lid. |
| `surface-mark` / rule | Printed marks of the surface: ruled lines and the faint print of an empty slot. |
| `margin` / die | Every die-cut margin and the paper back of a peeled flap. Nothing else. |
| `drop` / drop | The one translucent drop under every sticker and flap. |
| `type` / caption | All live words, outside the stickers. |
| `body` / berry, leaf, sky, plum (each with `-light`) | Object materials, base plus one highlight. |
| `pending` / locked, locked-light | A sticker that is not earned yet. |
| `accent` / star, star-light | The done mark and the reward, and nothing else. |

Two tones per material: there is no shade tone; the drop and the margin give the depth a third tone would. The accent pair may appear only on the done mark or the reward (`max_accents: 2`, its base and highlight). At most 18 declared paints. Surfaces and slot prints are zones; they are never stickers. Grey is spent only on the pending state, so a grey sticker always means "not yet".

## 4. Type and captions

Use the platform sans-serif at 18–36 px declared sizes (pack limits). Captions sit on the surface beside the stickers, like handwriting on the page, in `g.captions`, never on a sticker. A sticker carries no words: an achievement's name is a caption next to it. Static captions hold indefinitely; a caption revealed with a state change holds fully opaque for at least `max(1.8, words / 3 + 0.6)` seconds (pack read rate 3 words/s, pad 0.6 s).

## 5. Motion

Arrival is a press: the held sticker (straight, long drop) travels to its spot, and the stuck copy appears there at rest with its own tilt and short drop. The appear stroke is quick, 0.35 s, so the pack admits up to 3 Hz (`max_motion_hz: 3`); every motion is eased with ease-in-out, at most 12 keyframe blocks and 16 stops per block. A state change is a peel-back: the peeled layer (the new state beneath, the folded flap above) appears over the old sticker, never a recolour of the old one. Build both with the `timeline` generator (stations with `appear`), so `look` can read the plan; the held sticker is the travelling token and its wrapper has no transform of its own.

Captions, the surface and stuck stickers never move. A stuck sticker never wobbles or bobs; motion means "this one was just added" or "this one just changed". The loop resets by fading the pressed stickers out while the held one is hidden. Reduced motion shows the finished collection.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Press-on in order | This was earned, one at a time, in this order. | An onboarding checklist; a reading log; a vaccination card. |
| Peel-back | Something underneath was true all along and is now visible. | A locked achievement; a scratch-off prize; a release flag turned on. |
| Settled collection | These things belong together, gathered over time. | Release highlights; a travel case lid; a team's mood board. |
| Hold | The set is finished and can be read as a whole. | A completed course card; a season's badges; a conference laptop. |
| Push | One sticker matters more than the rest right now. | The badge just unlocked; a newly earned rank; a warning tag on a crate. |
| Pan | The collection continues along one surface. | A long checklist; a wall of mood images; a timeline of releases. |
| Return / full-view | A detail rejoins the whole set. | One stamp in a passport; a single highlight in a release; one task in a week. |

## 7. Native moves

- **The white margin as a frame**: any object, however busy, reads as one thing you could pick up. *Fits content like:* a feature in a release; an ingredient on a recipe card; a species on a field sheet.
- **Press-on into an empty slot**: the faint print of the slot shows what is still missing. *Fits content like:* onboarding steps; a stamp card at a café; a museum trail.
- **Peel-back to a new state**: the old state folds away and the new one is already beneath. *Fits content like:* a locked badge; a "beta" tag turned stable; a sold-out label over a ticket.
- **Corner overlap**: a later sticker sits over an earlier one, showing accumulation without a hierarchy. *Fits content like:* a laptop lid of tools; a travel suitcase; a moodboard.
- **Tilt rhythm**: small alternating tilts make a set feel hand-placed rather than generated. *Fits content like:* achievement walls; a classroom chart; a festival wristband collection.
- **One reward colour**: the done mark is the only gold thing in the picture. *Fits content like:* streaks; tests passed; chores done.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Seen in the first proof: the folded flap read as a white half-disc covering the lock, not as a peel → the cap beyond the fold was reflected at full depth → compress the reflected flap to about half its depth towards the fold, and give it its own drop. | Review; no fold rule. |
| Seen in the first proof: the watering can's spout ran into its row caption → captions were placed by the body width, not the die width → place captions at least one margin beyond the die. | Review; no caption clearance rule. |
| Seen in the second-subject sketch: on the dark laptop lid the translucent drop almost vanishes → the one drop tone is tuned for light surfaces → let the white margin separate on dark surfaces; do not add a second drop tone. | Review. |
| Candidate: the margin is uneven, thick on one side → it was drawn by hand or as a stroke → grow the union of the body parts by one fixed width. | `stroke` refuses outlines; width needs review. |
| Candidate: the sticker floats on a soft halo → a blur filter replaced the hard drop → use the translucent drop token in a `g.shadow`. | `flat`, `opacity` |
| Candidate: gold appears on ordinary stickers → the accent pair was used as a material → keep it for done marks and rewards. | `accents` (budget only) |
| Candidate: a sticker loses its tilt when it appears → the reaction class sits on the placed group → wrap the placed group in an untransformed reaction group. | `transform` |
| Candidate: three tones on a body → a flat catalogue object was pasted in → drop its shade tone; the margin and drop give the lift. | Review; no tone-count rule. |

## 9. Variation space

The proof is a vertical checklist on a ruled page ending in a peel-back badge; the sketch is a scatter of overlapping stickers on a laptop lid with no motion. Other compositions: a grid of slots filling left to right like a stamp card; a single large sticker peeled back in three steps across a story; a cluster growing on a board around a title; a row of tags along a crate or suitcase edge. Open on an empty surface with printed slots, or on a finished collection with one sticker about to change; end on a full set or on the one sticker that changed. Do not keep the star, the garden or the ruled page as defaults: the surface and the reward mark belong to the subject.

## 10. When to use it

Use it for collections of separate, earned or chosen things: icon sets and badge collections, achievements, onboarding checklists, mood boards, release highlights, a passport of visits. It suits content where each item is a whole and the story is "gathered over time" or "this one changed". Avoid it for processes with cause and effect (use `flat` or `assembly-line`), for containment and nesting (use `paper-cut`), for exact counts where units must be compared (use `pictogram`), and for anything needing measured geometry or hidden internals.
