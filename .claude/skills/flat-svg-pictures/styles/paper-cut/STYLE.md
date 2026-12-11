# Paper cut

## 1. Essence, and what it is not

In this style, a picture is made of opaque rounded sheets on a light paper ground, and things appear by settling a layer above the one beneath. A sheet has one flat colour and one small solid silhouette shadow below it. Depth comes only from document order, overlap and the exposed shadow edge. This differs from `flat`, whose bodies carry three-tone parts, and `iso-diorama`, whose faces describe projected solids. It must not become a bevelled extrusion, a blurred collage or a multicolour shaded object.

## 2. Materials and rendering

Use the `flat` family because the existing filled-path and contact-shadow mechanism already supports a stack without projection. Draw a sheet as a closed path with soft quadratic or cubic joins. Put a duplicate silhouette, filled with the shadow token, immediately before it and translate that duplicate downward. Keep the pair together, then draw the next pair above it. Use no outline, wobble, perspective face, blur, mask, gradient or multiply plate. Rectangular body corners retain the shared flat radius rule; curved sheet paths are reviewed by eye because lint does not measure path curvature.

At a 960 × 640 px reference canvas, use a 5 px downward shadow offset. The offset and identity of the duplicate path require source review: the existing flat family has no sheet-pair geometry rule, and they are not pack-enforced numbers. Layers use their full flat silhouettes; do not darken their lower rims to suggest thickness. The reference composition has a broad rounded backing and several nested cut edges; the number of layers depends on the explanation, not on this landscape.

## 3. Colour jobs

| Role / tokens | One job |
|---|---|
| `ground` / paper | The light uncut support. |
| `type` / caption | All live words outside the stack. |
| `separation` / shadow | An opaque offset copy that separates neighbouring sheets. |
| `backing-sheet` / horizon | The broad supporting sheet of the stack. |
| `first-overlap` / ridge | The first major cut boundary above the backing. |
| `second-overlap` / grove | A closer cut boundary. |
| `front-sheet` / water | The foremost major region. |
| `light-inset` / moon | A small light cut shape within the composition. |

The token names recall the proof landscape, but their jobs are positional. They can serve a fruit section, a storage tray or a theatre without becoming scenery. Each visible sheet receives exactly one of these fills. There is no decorative accent (`max_accents: 0`) and at most eight declared paints. No sheet is transparent, and the shadow token never fills the face of a sheet. The pack restricts palette membership; one-fill-per-sheet, shadow pairing and layer semantics remain source-review checks.

## 4. Type and captions

Use the platform sans-serif, with declared sizes in the pack's 18–36 px range. Put live words in `g.captions` outside all paper-layer groups. Keep labels in the surrounding ground; they should describe the relation of the sheets rather than look cut from the same material. The font family and text/shape clearance require review. Static labels hold indefinitely. A revealed label holds fully opaque for `max(1.8, words / 3 + 0.6)` seconds, using the pack's reading rate and pad and the shared reading-time floor.

## 5. Motion

The approved reveals are a settled stack, a sheet settling from a short offset and a sheet withdrawing to expose what it covered. Move a sheet with its own offset shadow; the support ground stays still. Do not change the shadow's softness, scale or direction during a reveal. Use ease-in-out, a changing interval of at least 0.5 s (`max_motion_hz: 2`), at most 12 keyframe blocks and 16 stops per block. Provide the shared reduced-motion override and show the completed stack as the still pose.

The proof stays still so every cut boundary can be compared simultaneously. Motion must explain order or exposure; idle drifting would suggest independent floating objects instead of a paper stack. Shadow-pair motion and the completed still pose require frame review because the pack checks timing, budgets and reduced-motion presence rather than pairing semantics.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Settled stack | Several regions contribute to one whole. | A wetland basin; a fruit section; a theatre set. |
| Sheet settle | This layer is added after the support exists. | A meal assembly; a habitat map; a packing sequence. |
| Sheet withdrawal | Something hidden explains the surface. | A garment lining; a soil horizon; a nested storage tray. |
| Hold | Boundaries deserve comparison. | Catchment banks; a fruit stone; a building plan. |
| Pan | Separated regions belong to one continuous stack. | A river valley; a dinner setting; a garden border. |
| Return / full-view | A local opening reconnects with the composition. | A seed cavity; a costume panel; a stage platform. |

Zoom is absent from this pack, preserving the apparent cut-edge and shadow sizes.

## 7. Native moves

- **Nested silhouettes** reveal containment without perspective. *Fits content like:* a fruit section; a nesting tray; a watershed.
- **Offset shadow lips** distinguish adjacent regions with no outline. *Fits content like:* a landscape bank; a garment panel; a theatre flat.
- **A light inset** opens a quiet focal space in denser layers. *Fits content like:* a night sky; a seed cavity; a window in a stage wall.
- **Sheet withdrawal** reveals a dependency beneath the surface. *Fits content like:* an insulation stack; a filled pastry; an archaeological trench.
- **A broad backing sheet** unifies separate shapes into a local scene. *Fits content like:* a meal arrangement; an island habitat; a storage insert.
- **Alternating cut contours** make boundaries, rather than shading, carry structure. *Fits content like:* wetland banks; textile folds; interlocking packaging.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Candidate: a sheet looks airbrushed → a blur or gradient was used as depth → replace it with a solid offset duplicate. | `flat` |
| Candidate: the rim looks inked → a stroke separates neighbours → use an exposed shadow lip instead. | `stroke` |
| Seen in the first proof picture (lead review): stacked hills read as flat vector bands with no depth → each hill's shadow was offset downwards, so it lay hidden under its own sheet and the frame → offset a front sheet's shadow towards the sheet behind it (up for hills stacked bottom to front), so a lip shows along its cut edge. | Review; no offset-direction rule. |
| Candidate: a body has three shaded rims → a side-view object was pasted into the stack → reduce each sheet to one flat fill. | Review; no sheet-tone rule. |
| Candidate: a shadow floats sideways → a duplicate was placed independently → restore the same downward offset for the pair. | Review; no sheet-pair rule. |
| Candidate: the backing looks like a card with sharp corners → a plain rectangle replaced the cut contour → use the shared radius or a rounded path. | `radius` checks rectangles; paths need review. |
| Candidate: a revealed word is too brief → the hold was counted together with its fade → lengthen the fully visible interval. | `readtime` |

## 9. Variation space

The proof uses horizontal contour bands in a basin. The second-subject sketch uses concentric fruit layers, replacing geography with anatomy while retaining offset silhouettes. Other compositions can be radial, a corner reveal, a long strip or several linked openings on one backing. Open on the completed stack or a support with one layer about to settle; end with a readable whole or an exposed region. Keep real depth out: a sheet edge stays a contour, never a projected side face.

## 10. When to use it

Choose it when containment, order, nesting or overlapping regions carry the explanation. It works well for landscape boundaries, simple anatomy and layered construction where tactile separation makes relationships clearer. Avoid it for exact three-dimensional dimensions, continuous tonal data or counts that require inspecting identical repeated units. Its ground and cut edges are drawn directly from original path geometry, without external texture or style references.
