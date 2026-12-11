# Style: flat side view

One style for every picture of a project, so that an icon, an illustration and an animated explainer look like parts
of one world. `lint` checks the rules marked **(lint)**; the rest are for your eye on the contact sheet.

These are the default `flat` pack's rules. `lint --style <slug>` reads the named profile from
`styles/<slug>/pack.json`; `lint --list-styles` lists installed packs and `lint --explain <rule>` shows the selected
pack's pitfalls. The optional root `data-style` must match the selected profile. Packs can set permissions, rule
switches, palette roles and numeric limits; [the pack format](../styles/README.md) defines them. Only `flat` ships
today, and `doctor` validates every installed pack.

## The rules

| Rule | What it means |
|---|---|
| Projection | A 2D side elevation, seen straight from the front. No isometric view, no perspective, no pixel grid. |
| Flat fills | Only flat fills: no gradients, filters, masks, patterns, clip paths, images or scripts **(lint: flat)**. |
| No outlines | Bodies have no stroke; strokes are allowed only inside a sign glyph (`<g class="sign">`) **(lint: stroke)**. |
| Three tones | Each body: the **shade** tone along its bottom (and right) edge, the **base** tone, one **highlight** strip near the top. |
| Contact shadow | One flat ellipse in the `shadow` token on the floor line under each standing object; the only shadow. |
| Radius by size | Corner radius follows the shorter side of a body as drawn on screen **(lint: radius)**, see below. |
| Zones square, things round | Backgrounds, bands and regions are square (`class="zone"`); objects and controls are rounded. |
| Token colours | Every colour is the value of a design token **(lint: colour)**; a literal that is not a token fails. |
| Translucency | Only in a `shadow` or `veil` group, through a translucent token (`#rrggbbaa`) **(lint: opacity)**. |
| Signs carry state | Sign hues (red, amber, green, blue, grey) appear only as a sign or a lamp meaning that state, never as decoration. |
| Unknown | Grey on diagonal hatching with the unknown sign; never green, never "probably fine". |
| No text inside | Words, numbers and ids stand beside the picture as live text, in `<g class="captions">` of a view **(lint: text)**. |
| Counts are true | A drawn quantity equals the number in the text; draw at most 6 and write "+k". |

## Radius by size

The radius follows the shorter side of the body **as drawn on screen** (its size times the scale of the groups around
it, up to its placement):

| Shorter side on screen | Radius |
|---|---|
| up to 12 px | half the side (a pill) |
| 13 to 28 px | 4 px |
| 29 to 48 px | 6 px |
| over 48 px | 8 px |

Inside a placed object (a group with `data-class`, see [objects](objects.md)) the placement scale is left out: an
object is judged at its catalogue size, so one drawing can be placed at any scale. Elements drawn directly in a view
are judged at the size they are shown. Circles, ellipses and paths have no radius to check.

## Three tones in SVG

```svg
<g class="shadow"><ellipse cx="32" cy="56" rx="23" ry="3" fill="#1d243029"/></g>
<g class="body">
  <rect x="10" y="22" width="44" height="34" rx="6" fill="#a67a45"/>  <!-- shade: the full body -->
  <rect x="10" y="22" width="44" height="31" rx="6" fill="#c99a62"/>  <!-- base: 3 px shorter, the shade shows below -->
  <rect x="14" y="25" width="36" height="3" rx="1.5" fill="#e3bf8f"/> <!-- highlight: one pill strip near the top -->
</g>
```

A round body works the same way: the shade circle 2 px lower, the base circle over it, a short highlight pill near the
top. Details (planks, slots, a face) use the shade or light tone of the same material, or a second material.

## Tokens

`lint --tokens` and `new-object --tokens` read either file kind:

```css
:root {
  --wood: #c99a62;  --wood-shade: #a67a45;  --wood-light: #e3bf8f;
  --sign-prohibit: #d64545;  --sign-ink: #ffffff;
  --shadow: #1d243029;
}
```

```json
{"wood": {"$value": "#c99a62"}, "sign": {"prohibit": "#d64545", "ink": "#ffffff"}, "shadow": "#1d243029"}
```

Nested JSON names join with `-` (`sign-prohibit`). Only colour values count; `#abc`, `#aabbcc`, `#aabbccdd`, `rgb()`
and `rgba()` are understood, and a picture may write a token's value in any of these forms.

Name the tokens by what they are, not by where they are used:

- **Materials** (`steel`, `wood`, `teal`...): each with `-shade` and `-light`. Derive the two tones from the base
  in a perceptual space (for example CIE Lab: light about L+12 with a little less chroma, shade about L-13), and
  keep each material far from the sign hues and from the materials it stands next to (a colour difference of about
  20 Delta E is a good minimum).
- **Signs**: `sign-safe`, `sign-warning`, `sign-prohibit`, `sign-info`, `sign-unknown` and `sign-ink` for the
  marks drawn on them.
- **Zones**: a wall, a floor band and a slab edge, three tints of one hue.
- **Translucent**: `shadow` and `veil` (an "off" cover), nothing else.
- **Captions**: the text colours of the live text beside the picture.

`<skill>/assets/tokens.css` is a neutral starter palette in this shape.

## Signs

Five sign kinds, each a small glyph in a 16 px box: `safe` (a tick on a disc), `warning` (an exclamation mark on a
triangle), `prohibit` (a barred circle), `info` (an i on a disc), `unknown` (a question mark on a disc). Draw them as
`<g class="sign" data-sign="<kind>">` in the room above the object that its canvas keeps free. `new-object` draws the
sign of a state that has one. The glyphs are simple geometry of their own and make no claim to match any standard's
safety signs.

## Hatching for unknown

Diagonal stripes drawn as polygons cut at the edges of their area, so the file needs no `<pattern>` and no clip path
and inlines anywhere. A 40 x 12 band with 4 px stripes every 8 px:

```svg
<g class="zone"><rect width="40" height="12" fill="#e4e7ec"/>
  <path fill="#d5dae1" d="M0 0H4L0 4Z M8 0H12L0 12V8Z M16 0H20L8 12H4Z M24 0H28L16 12H12Z M32 0H36L24 12H20Z
                          M40 0V4L32 12H28Z M40 8V12H36Z"/></g>
```

## Where pictures help, and where they do not

Use a picture where it lets the reader grasp a state or a flow faster than words: a status, a pipeline, how a part
works. Do not put pictures in decision areas, dense tables, charts or alarm banners, and never draw one only to
decorate.

## Ink family

An `ink` pack admits lines with `allow: ["stroke", "stroke-dasharray", "pathLength"]` and a nonempty
`weights` list. Widths are classes in scene px, not arbitrary pressure values. Every pass, including sign
strokes, must use a listed width (**lint: weights**). The `flat` pack continues to reject body outlines.
An ink pack can disable the flat radius rule when its shapes need a different corner language.

`stroke` samples a polyline or a sequence of absolute line, quadratic and cubic Bezier segments. A local seeded
32-bit generator chooses phases for two broad waves and a finer tremor; displacement follows the path normal,
so a straight stroke advances steadily while its edge wanders. Closed strokes pass the start once and continue a
short distance along the opening edge, without a straight `Z` seam. The output is rounded, unfilled paths with
`pathLength="1"`. The enclosing group supplies a literal stroke colour from the project's tokens.

The numeric `weight` chooses one of the pack's widths. A short pressure start uses the next wider listed class;
`second_pass: true` adds an independently wobbled pass in the next thinner class. With no wider class, set
`pressure: false`; a second pass requires a thinner class. Generated pressure and second paths have `-start` and
`-echo` IDs and `data-ink-owner` naming the main path, so a drawing reveal includes them. IDs must remain unique
across the whole fragment. The same spec, seed and pack produce the same bytes; no clock or global random state
participates. The input format and bounds are in [commands](commands.md#stroke).

### Ground fills and paint order

An outline has `fill="none"`. To hide earlier lines behind an object, paint a separate opaque shape in a token
from the pack's `ground` role, then paint its outline. Link the fill with `data-ink-fill-for="<outline-id>"`:

```svg
<!-- Earlier strokes may continue behind this shape. Use your token values for these paints. -->
<path data-ink-fill-for="cup-rim" d="M20 20 H90 V70 H20 Z" fill="#e4e7ec" stroke="none"/>
<g stroke="#1d2430">
  <path id="cup-rim" pathLength="1" d="M20 20 H90 V70 H20 V20" fill="none" stroke-width="2"/>
</g>
```

This ground-colour fill before the outline is an allowed occlusion technique (**lint: ink-order**). The check
requires one later stroked, unfilled path with that ID, a ground-role fill and no stroke on the fill. A path that
both fills and strokes is rejected. This is a declared paint-order contract: lint does not infer overlapping
geometry, compare silhouettes, resolve stylesheet selectors or prove that a fill hides a particular earlier line.
Use presentation attributes or inline style for these contracts; inherited group paints are supported.

Only the default `flat` style is public in this release. `styles/_test-ink/pack.json` is an internal fixture,
read directly by tests and omitted from installed-style discovery. Named ink styles will supply their own palette
roles and width classes; no public ink style is implied by the fixture.

## Isometric family

A pack with `family: "iso"` adds the isometric rules to the common SVG, palette and motion checks. The default
`flat` pack continues to use the side-view rules above. Create a project pack with its own slug; enable `stroke`
and supply `weights` if it needs leaders or rings. The fixture at `styles/_test-iso/pack.json` is for tests only,
is parsed directly by tests and is excluded from installed-pack discovery and doctor. It is not a selectable style.

`iso scene.json --out fragment.svg` builds filled polygons. Its output is a reusable `<g>`, so insert it inside an
accessible `<svg>` with width, height, matching viewBox and title. Translate the group to leave room above and on
both sides; a world origin projects to screen (0, 0), and positive z extends above it. Geometry and fills are
inline attributes: no scripts, fonts, external resources, gradients or patterns. The enclosing SVG works in `<img>`.

The projection is `screen-x = (x-y) * sqrt(3)/2`, `screen-y = (x+y)/2-z`. Positive x goes down-right, positive y
down-left, and positive z up. Use one world-unit scale across a composition. Boxes and orthogonal footprint prisms
have edges at 30, 90 or 150 degrees; cylinder rims approximate an ellipse with chords.

| Rule | Contract |
|---|---|
| `iso-axes` | Polygon edges, after inherited SVG transforms, follow 30/90/150 degrees within 0.5 degrees. A `data-iso-curve="cyl"` face explicitly admits cylinder rim chords; its side facets still need four vertices and two vertical edges. Use SVG transform attributes; CSS transforms are refused. |
| `iso-tones` | Every solid polygon declares `data-face` as top, left or right and a `data-material` token name (the material can inherit from a group). Fill must equal that material's `-light` for top, base for left, `-shade` for right. All three tokens must exist. |
| `iso-order` | Every solid polygon carries finite `data-depth`, the mean of x+y+z across its world-space vertices. Document order must be non-decreasing in `data-depth + data-bias`; bias defaults to zero and can inherit from a composite group. |
| `iso-alpha` | Solids have opaque paints and full opacity, including inherited and inline declarations. Alpha colour channels and opacity declarations in stylesheets are checked too. A translucent material triple is refused by the generator. |
| `stroke` | Ink is confined to a `<g class="label">`, at a weight from the pack. Sign groups do not exempt iso body outlines. Leaders and rings belong here; live words still belong in `captions`. |

Cut surfaces carry `data-cut="true"`. Their filled hatch strips also carry `data-hatch="true"` and share the
supporting surface's depth, so each strip follows its surface in painter order. These overlays use the same
material's shade token on top/left and its base token on right. This explicit hatch marker is the tone exception;
it does not permit another colour or translucency. Hatches follow the projected axes and need no `<pattern>`.

Iso paint checks resolve presentation attributes, inline style, and simple tag/id/class compound and descendant
selectors, with specificity and source order. Complex paint selectors are refused rather than guessed. Stylesheet
alpha declarations are conservatively rejected even in unused selectors or animation blocks. This is a source
check, not a full browser cascade. Metadata records intent; order lint cannot infer the 3D geometry from edited 2D
points. Inspect composites visually, especially touching or interpenetrating parts: average-depth sorting cannot
solve every overlap. Leave clearance, or give the affected component a deliberate bias and regenerate.
