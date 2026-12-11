# Iso diorama

## 1. Essence, and what it is not

In this style, a picture is made of opaque miniature solids on a lifted sectional board, and things appear by exposing a layer or handing attention along a leader. The board belongs to the explanation: its open edge tells what supports the activity above. A ring picks out one subject while quieter, still-solid neighbours retain its location. This differs from `flat`, whose bodies stand in side view, and `paper-cut`, whose depth comes from sheet order. It must not become a perspective room, an outlined technical drawing or a transparent model.

## 2. Materials and rendering

Use the `iso` generator, with a single world-unit scale and its fixed 30° horizontal axes. Every solid has a top in its material's light token, a left face in the base token and a right face in the shade token. Put a stepped cut through the board and keep generated face depths and cut/hatch metadata. The lift shadow is a flat, opaque ellipse; the pale ground carries separate filled dots, never a pattern element. Context dimming means replacing its material with the opaque context triple, never reducing alpha.

At the reference canvas of 960 × 640 px, leader and tracking-ring strokes are 2 px; these are the pack's only stroke weight, confined to `g.label`. Never outline a solid. The example uses a 24 px dot pitch, 1.5 px dot radius and a board lift gap of roughly 30 px. Those composition dimensions, the single scale, and whether a leader actually points to its subject require source/visual review; the pack cannot infer ground spacing or semantic attachment. The generator and iso rules check the projection and three-tone contract. No wobble, gradients, filters, masks or texture plates are admitted.

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `ground` / paper | The empty support surface. |
| `grid` / lattice | A quiet reference lattice beneath the miniature. |
| `type` / caption | All live words. |
| `accent` / accent | The attention connection: ring and its leaders. |
| `stratum-soil` / soil triple | Identify the absorbent layer through face orientation. |
| `stratum-drain` / stone triple | Identify the drainage layer through face orientation. |
| `roof-surface` / roof triple | Identify the usable surface through face orientation. |
| `followed-subject` / reservoir triple | Identify the followed object through face orientation. |
| `context` / context triple | Keep neighbouring objects locatable but quiet. |
| `lift` / shadow | Separate the whole board from its ground. |

Each triple uses light only on top, base only on left and shade only on right; generated cut hatches use the documented tone exception. These are geometric jobs, not status colours. No sign hue marks a material. At most one distinct accent colour is used; the palette has at most 20 declared paint colours (`max_inks`). Context remains readable against the strata, including after a token swap.

## 4. Type and captions

Use the platform sans-serif, with live text in `g.captions` outside all drawing/world groups. Declared sizes stay within the pack's 18–36 px bounds; a title uses the upper bound. Captions describe the relationship at the end of a leader rather than occupying a face. Font choice and caption placement relative to visible geometry require review: the source rule checks the captions group, not collision detection. Static captions hold indefinitely. For a reveal, hold fully opaque for at least `max(1.8, words / 3 + 0.6)` seconds; the rate and pad are pack fields and 1.8 seconds is the shared rule floor.

## 5. Motion

Keep the board, lattice and lift shadow still. A ring can follow the same subject along a leader; a change of focus is one eased handoff, never a pulsing decoration. Every changing interval takes at least 0.5 s (`max_motion_hz: 2`), with at most 12 keyframe blocks and 16 stops per block. Use ease-in-out and the shared reduced-motion override. Those limits are pack data; whether movement has explanatory meaning remains a review check.

The approved reveals are a settled cut-away, a leader trace and a ring handoff. A static cut-away is the preferred proof when the section itself is the story. CSS transforms on iso solids are refused by current iso lint; keep geometry fixed and author focus changes in label geometry or separate settled views. Do not promise a world-camera animation until its generated CSS also passes the current iso checks. Camera permissions describe intended moves, not an exemption from those checks.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Settled cut-away | What supports an apparently simple surface. | A roof drain; a chilled food store; a geological sample. |
| Leader trace | Which hidden component explains the visible effect. | A rain reservoir; a bread oven; a legal archive route. |
| Ring handoff | The same subject is being followed to a new location. | A spare part; an animal tag; a library return. |
| Hold | Surface and section deserve comparison. | A wet roof; a battery housing; a school garden. |
| Pan / ride | A local event belongs to a wider route. | A water channel; a parcel conveyor; a seed dispersal path. |
| Return / full-view | A detail now explains the larger arrangement. | A ventilation cabinet; a harbour platform; a museum store. |

The camera rows are constrained by the current iso-transform limitation in section 5. Zoom is absent from the pack; the unit scale stays stable.

## 7. Native moves

- **Strata at the edge** expose support without removing the surface. *Fits content like:* roof drainage; freezer insulation; archaeological layers.
- **A ring with a destination leader** connects subject and consequence. *Fits content like:* a retained water tank; a checked-out specimen; a replacement valve.
- **Quiet opaque context** preserves landmarks while making the subject dominant. *Fits content like:* a cabinet in an archive; a hatch in a greenhouse; a platform in a station.
- **A hovering board** isolates a meaningful local system. *Fits content like:* a rooftop garden; a kitchen prep station; a disaster-relief depot.
- **Repeated material orientation** makes a section readable without arrows everywhere. *Fits content like:* a battery stack; a sediment core; a sandwich assembly.
- **Ground lattice and broad lift shadow** establish a miniature's footprint. *Fits content like:* a storage yard; a surgical tray layout; a water-treatment bed.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| The drainage top merged with a quiet fixture in the first source `look` → their fills were too close → separate the stone and context lightness/chroma; retain the measured contrast floor. | `colour` checks membership; contrast is checked by `look`, not this lint rule. |
| Candidate: the top and side look interchangeable → faces reused a fill → regenerate from the material triple. | `iso-tones` |
| Candidate: context becomes translucent → opacity was used for dimming → use the opaque context triple. | `iso-alpha` |
| Candidate: the tank looks outlined → label ink leaked into the body → contain leaders and rings in `g.label`. | `stroke` |
| Candidate: a moving section fails lint → CSS transforms were applied to projected solids → use settled views until that path passes iso checks. | `iso-axes` |
| Candidate: a caption vanishes during comparison → its fade consumed its reading hold → lengthen the fully visible interval. | `readtime` |

## 9. Variation space

The proof is a wide roof board with an open front edge. A tall archive cabinet can instead occupy a compact board with an insulation section below it; the second-subject sketch demonstrates that change. A series of narrow boards can compare successive storage states without zooming. Open on an already-exposed section or on the followed item, and end with either the complete board or a settled section/detail pair. A circular footprint, an orthogonal notch and separated board islands are possible provided generated faces retain their axes and sorting. Do not reuse the reservoir layout for every subject.

## 10. When to use it

Choose it when surface activity depends on a hidden support, path or layered construction. It works for storage, circulation and site relationships where a miniature makes location easier to understand. Use another style for exact engineering dimensions, transparent internal anatomy or a population count. The proof and second sketch are original constructions from the local primitive vocabulary; no external style guide supplied their language, palette or composition.
