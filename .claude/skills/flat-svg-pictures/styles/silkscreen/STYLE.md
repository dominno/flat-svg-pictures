# Silkscreen

## 1. Essence, and what it is not

In this style, a picture is made of separate opaque ink pulls on exposed paper, and things appear by completing one impression after another. Broad shapes carry the image; a lighter region is a new bounded band or bare paper, never a softened version of its neighbour. Small disagreements between plate edges reveal the physical order of the pulls. Unlike `paper-cut`, depth does not come from duplicate silhouette shadows; unlike `assembly-line`, the image is not a set of three-tone machines on a shared floor. It must not drift into photographic shading, translucent washes or decorative distress.

## 2. Materials and rendering

Use the existing `print` family. Each ink occupies one direct root `g.plate`, with a matching `data-ink`, an opaque token fill and inline `mix-blend-mode:multiply`. Pull the lightest ink first, then intermediate colours, then the dark key impression. A poster uses four to six inks: the pack caps six, while the four-ink minimum and light-to-dark order require source review because the existing plate rules do not enforce a minimum or rank luminance. The proof uses four, in that order. Paper and caption paints do not consume the plate budget.

Translate every plate by a nonzero magnitude from 0.5 to 2 px. Exposed paper seams must be wider than the opposing registration shifts; judge their survival at shipping size. Draw convex polygons, rectangles, circles or ellipses; split a concave region into convex pieces within the same plate. Leave at most two plates covering any sampled point. Stepped strips replace gradients. There are no body outlines, cast shadows, masks, filters or simulated fibre textures. Square ink blocks are intentional, so only `radius` is disabled; the other family checks remain active. Seam clearance and the shape of the stepped bands need review, rather than a new texture mechanism.

## 3. Colour jobs

| Role / token | One job |
|---|---|
| `ground` / paper | The unprinted support, including the brightest image gaps and reverse letters. |
| `light-pass` / ochre | The first, broad light impression. |
| `middle-pass` / clay | The intermediate stepped region. |
| `deep-pass` / lagoon | The deeper contrasting region. |
| `key-pass` / key | The final structural and typographic impression. |

Token names describe this original palette; their jobs follow print order rather than an obligatory landscape. There are no accent tokens (`max_accents: 0`). To add a fifth or sixth ink, extend the roles and token file together, assigning each a single position in the pull sequence. Never paint a white highlight: leave that region free of ink. Multiply is compositing between opaque plates, not permission for partial-opacity shapes. Semantic order and unprinted highlights are reviewed from the source and the finished impression.

## 4. Type and captions

Use a system sans-serif, bold for the poster message and regular for contextual words. Declare sizes within 20–64 px. The key plate prints a broad type band last; its live words follow all plates in a separate `g.captions`, using key ink on paper or paper-coloured reverse letters. Captions are an explicit print-family exception to plate geometry: they are not nested in a plate, because the plate sampler does not inspect text. Do not put an earlier ink beneath reverse letters. The band's print order, font choice and letter clearance are review checks; `text`, `text-size` and `colour` check the source contracts.

Static words remain visible. For a timed proof, the fully opaque hold is at least `max(1.8, words / 3 + 0.6)` seconds. This is the shared reading-time floor plus the pack's reading rate and padding.

## 5. Motion

Approved reveals are a finished impression and separate plate proofs followed by a settled composite. Do not animate geometry, visibility or paint inside a print plate: the existing plate sampler deliberately refuses animated plates. If explaining the pull sequence, show separate static impressions in a surrounding presentation and finish on the complete SVG. Such presentation timing needs its own review; this pack does not grant an animation exception.

A permitted camera pan uses ease-in-out; changing intervals last at least 0.5 s, with at most 12 keyframe blocks and 16 stops per block. Camera motion needs the shared reduced-motion still pose. Keep registration constant. The proof is static, so no loop, timed caption or reduced-motion animation is claimed. The pack's camera vocabulary is hold, pan and full-view; no zoom can exaggerate the small registration shifts.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Finished impression | Independent contributions form one public statement. | A salt harvest; a theatre programme; a seed-dispersal lesson. |
| Separate plate proofs | The final result depends on an ordered set of contributions. | A food-preservation guide; a voting explanation; a mechanical balance. |
| Hold | Hard boundaries deserve comparison. | Soil bands; stacked musical registers; material layers in a shoe. |
| Pan | Distant regions belong to one continuous impression. | A river crossing; a kitchen worktop; a geological transect. |
| Full-view | The local detail contributes to a complete statement. | A garden calendar; a civic notice; a turbine section. |

## 7. Native moves

- **Stepped value bands** separate quantities without tonal interpolation. *Fits content like:* evaporation pans; a sound spectrum; heating zones in a kiln.
- **Bare-paper channels** make absence as strong as an inked region. *Fits content like:* gaps in a reef; a fold in cloth; clearance in a bearing.
- **A final key impression** unites separate colour fields. *Fits content like:* a harvest poster; a theatre programme; an anatomy plate.
- **Small plate disagreement** exposes a production sequence. *Fits content like:* a food label; an astronomical diagram; a mechanical balance.
- **Broad flat silhouettes** stay legible at a distance. *Fits content like:* a seed head; a harbour crane; a kitchen vessel.
- **Two-ink overlaps** establish a deliberate shared region. *Fits content like:* paired habitats; intersecting permissions; overlapping musical ranges.

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Candidate: the impression looks digitally perfect → plate origins coincide → use the permitted nonzero registration offsets. | `registration` |
| Candidate: a muddy patch hides a step → three inks cover the area → redraw the separations so at most two plates overlap. | `plates-per-area` |
| Candidate: one pull changes hue → a child overrides the plate fill → restore the single matching opaque ink. | `inks` |
| Candidate: a highlight looks painted on → a pale shape covers an earlier plate → cut a true paper opening in earlier geometry. | Review; `knockout` checks explicitly marked plate clearances only. |
| Candidate: reverse letters look tinted → an earlier plate covers the type band → clear the earlier geometry from the band. | Review; text is outside plate sampling. |
| Candidate: a digital fade pretends to be a pull → a plate is animated → use separate static plate proofs. | `plates-per-area` |
| Candidate: words vanish before the message lands → a fade consumed the reading hold → preserve the fully opaque reading interval. | `readtime` |

## 9. Variation space

The proof is a tall poster of salt pans, with a circular light field and horizontal stepped basins. The second subject is a wide beam balance, replacing terraces with opposed loads and a sloping beam. Both retain discrete impressions, exposed support and a final type band. Other compositions can be radial seed heads, diagonally braced bridges or tightly cropped vessel sections. Start with the completed message or with a separate light-plate proof; end with the whole impression and readable type. Avoid repeating the proof's sun-and-terraces layout as a universal template.

## 10. When to use it

Choose it for concise public explanations, strong silhouettes and comparisons that benefit from discrete regions. It suits a small number of memorable parts, with print order itself available as a teaching device. Avoid it for continuous precision fields, long technical legends or geometry whose meaning depends on perfect registration. The words, palette, subjects and geometry here were composed locally from the brief and repository mechanisms, without third-party references.
