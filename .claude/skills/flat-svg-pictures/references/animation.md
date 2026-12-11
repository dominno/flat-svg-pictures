# Animation

Pictures move with CSS keyframes inside the SVG's `<style>`: no SMIL, no script. That works in `<img>`, inline SVG and
HTML alike, and a browser can pause it at any moment for a frame capture.

## Motion rules

| Rule | Why | Check |
|---|---|---|
| Motion means "alive now" | Movement draws the eye; spend it only on what is happening. Still states never move. | lint: states |
| Frame 0 is the still pose | With reduced motion, or in a screenshot, the picture must tell the whole story by itself. | your look |
| Eased strokes | `ease-in-out` (or a cubic-bezier); never `steps()`. Linear only for endless whole turns. | lint: steps, linear |
| At most 3 Hz | Every stroke (a change between two keyframe stops) lasts at least 1/3 s. No blinking alarms. | lint: rate |
| Reduced motion | Every animated file carries `@media (prefers-reduced-motion: reduce) { * { animation: none !important } }`. | lint: reduced-motion |
| Few moving things | At most 2 to 3 moving things per view; a one-shot event plays once. | your look |
| Budget | At most 16 stops per `@keyframes` and 12 `@keyframes` per file. | lint: budget |
| Defined names | Every animation names a `@keyframes` that exists. | lint: keyframes |
| Labels never move | Captions stay where they are. | your look |
| Time to read | A revealed caption stays fully visible for `max(1.8, words / read_rate + read_pad)` seconds. | lint: readtime |

## Moving parts in place

```css
.spin { transform-box: fill-box; transform-origin: center; animation: spin 6s linear infinite }
@keyframes spin { from { transform: rotate(0deg) } to { transform: rotate(360deg) } }
.arm { transform-box: view-box; transform-origin: 66px 54px; animation: wave 1.6s ease-in-out infinite }
@keyframes wave { 0%, 100% { transform: rotate(0deg) } 50% { transform: rotate(-30deg) } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important } }
```

- `transform-box: fill-box` with `transform-origin: center` (or `50% 100%` for the bottom centre) turns a part
  about its own box; that box is measured before the animation, so a symmetric part (a wheel) stays centred, and it
  keeps working when the object is placed at another position or scale.
- `transform-box: view-box` with an origin in px pivots about a point of the file's own coordinates (a shoulder);
  use it in standalone object files. In a view, prefer `fill-box` origins, or check the pivot with a frame capture.
- **A CSS transform replaces the element's `transform` attribute.** Never animate the group that carries a
  placement (`translate(...) scale(...)`): put the moving class on a `<g>` inside it. **(lint: transform)**
- A part bobbing in place keeps its contact shadow on the floor: move the body group, not the shadow.

## The story timeline

An explainer tells one story: a token (a crate, a packet, a document) travels from station to station, and each
station answers when the token arrives. `timeline` turns a small spec into the CSS.

```json
{
  "name": "line",
  "duration": 9,
  "still_at": "press",
  "stations": [
    {"id": "load", "x": 236, "y": 228, "dwell": 1.0, "react": "bob"},
    {"id": "press", "x": 480, "y": 228, "dwell": 1.4, "react": "pulse"},
    {"id": "done", "x": 706, "y": 228, "dwell": 1.4, "react": "appear"}
  ]
}
```

| Field | Meaning | Default |
|---|---|---|
| `name` | Prefix of the classes and keyframes (`line-token`, `line-at-press`) | required |
| `duration` | Loop length, 2 to 60 s | required |
| `start`, `end` | When the token appears at the first station and is gone at the last | 0.4 s, duration - 0.5 s |
| `fade` | Fade in and out, and the stroke of each reaction (at least 1/3 s) | 0.35 s |
| `still_at` | The station where the still pose (reduced motion) shows the token | the first |
| `stations` | 2 to 6 stops: `id`, `x`, `y` (scene px, the token's anchor), `dwell` (s), `react` | |
| `react` | `pulse` (scale up and back), `bob` (up 4 px and back), `appear` (fade in, stay until the end), `none` | `pulse` |

What it computes:

- **Arrival times.** The travel time left after the dwells is shared between the legs by their length, so the token
  moves at one speed. Each leg must take at least 1/3 s, or the spec is refused. `--json` prints every arrival.
- **The token's keyframes** in scene px for `.<name>-token`: hidden at the first station, fade in, dwell, travel,
  ..., fade out at the last station, and return to the start while hidden, so 0% and 100% are the same frame and
  the loop has no seam. Each stop pair is eased.
- **One reaction per station** for `.<name>-at-<id>`, starting at that station's arrival.
- **The still pose**: `.<name>-token` stands at `still_at` when animations are off.
- **The reduced-motion rule** for every class it animates.

It writes everything between `/* timeline:<name> begin */` and `/* timeline:<name> end */` in the file named by
`--into`, so you can run it again after changing the spec; `--out` writes a CSS file and no option prints the CSS.

### Wiring the view

```svg
<style>
  /* timeline:line begin */
  /* timeline:line end */
</style>
<g id="robot" data-class="robot" data-s="1.5" transform="translate(150 228) scale(1.5)">
  <g class="line-at-load"><g transform="translate(-48 -88)">...robot...</g></g>
</g>
<g class="line-token">                                    <!-- unscaled: its keyframes are scene px -->
  <g data-class="item" data-s="1" transform="translate(-32 -56)">...crate body, no shadow...</g>
</g>
```

- **Travel on an unscaled wrapper.** A translate inside a group scaled by k moves k times as far. The token's
  wrapper has no transform of its own; its scale and the shift to its origin sit on the inner group.
- **The reaction class goes inside the placement**, on a group with no transform of its own.
- An `appear` reaction fits a lamp that lights, a sign that shows, a tick that lands: draw the "after" layer over the
  "before" layer and give the after layer the class.

### Caption reading time

When a timeline reveals a caption, give each caption a `<text id="...">` inside `class="captions"`. Put the
reaction class on that text or a wrapper. A multiline caption can use `<tspan>` children in the same text element.
For example, `<g class="captions"><text id="done-caption" class="line-at-done">Ready to ship</text></g>`
uses the `done` station's `appear` reaction without moving the label.

`lint` reads the timeline plan's emitted opacity keyframes and animation duration from the SVG; it needs no
separate spec file or browser. The hold starts when opacity reaches 1 and ends when the fade-out begins.
Neither fade counts. For `appear`, that means arrival + fade through the timeline's `end`, rather than the
station's dwell. Adjacent fully opaque intervals merge; separate reveals are checked individually and their
times are never added. A reveal that only peaks at opacity 1 has a zero-second hold.

The required hold is `max(1.8, words / read_rate + read_pad)` seconds. Packs set the top-level fields `read_rate`
(positive words/s, default 3) and `read_pad` (nonnegative seconds, default 0.6); the 1.8 s minimum is fixed.
Words are whitespace-separated pieces containing a letter, digit or underscore, including text in tspans;
punctuation-only pieces do not count. XML entities are decoded before counting. Four words therefore need
1.93 s with the defaults. A short hold produces an error such as
`[readtime] caption done-caption: hold 1.00 s; required 1.93 s; shortfall 0.93 s`.
The finding uses the text's id, the nearest ancestor id when absent, or its source line as a fallback.

Static pictures, always-visible captions and animations with no changing opacity are skipped. This is a source
check of explicit opacity stops in embedded stylesheets, including handwritten equivalents of the generated
keyframes. It matches type, class and id selectors with descendant/child relationships and comma lists, and
checks animated wrappers too. Nested reactions with the same duration share the timeline clock, so their opaque
windows must overlap for long enough. Other CSS selectors, inline animation declarations, animation delays,
independent clocks, clipping, occlusion and the browser cascade are outside this check; use frame captures for
those. Keep caption reveals on the generated timeline clock. Packs can disable the finding with
`"rules": {"readtime": false}`. [Pack fields](../styles/README.md)

## Loop seams

- The first and last keyframes are equal (except whole turns, which end where they started).
- A token returns to its start while it is invisible.
- Two stops at the same time with different values make a jump: `timeline` refuses that, and `lint` reports it as a
  stroke faster than 3 Hz.
- Give every endless motion in a view (a wheel turning) a period that divides the story loop (a 4.5 s turn in a 9 s
  story), so the whole picture repeats exactly once per loop.
- Check the seam with captures at `--at 0` and `--at <duration>`: they must be the same picture. One just before
  the end (`<duration minus 0.05>`) shows how close the last frame comes.

## Camera

Add `camera` to a timeline, either alone or alongside `stations` and/or `draw`. The camera moves the world;
captions and UI stay on the screen. It uses the same timeline markers and `--into`/`--out` commands.

```json
{
  "name": "detail",
  "duration": 8,
  "camera": [
    {"t": 0, "x": 0, "y": 0, "zoom": 1},
    {"t": 3, "x": -120, "y": -40, "zoom": 2},
    {"t": 5, "x": -120, "y": -40, "zoom": 2},
    {"t": 8, "x": 0, "y": 0, "zoom": 1}
  ]
}
```

```svg
<g class="detail-camera">
  <!-- world objects, placements, travelling wrappers and reactions -->
  <path d="M20 40 H60" fill="none" stroke="var(--caption)" stroke-width="2"
        vector-effect="non-scaling-stroke"/>
</g>
<g class="detail-screen">
  <g class="captions"><text x="20" y="24">One detail</text></g>
  <g class="ui"><!-- fixed screen controls, if present --></g>
</g>
```

Use exactly one world `<g class="<name>-camera">` without a placement transform and a separate
`<g class="<name>-screen">`; neither contains the other. Captions, UI and live text stay outside the world.
In ink packs, set `vector-effect="non-scaling-stroke"` on **each stroked shape** in the world, including pressure
and second passes. Vector effect does not inherit from a group. Inline or simple stylesheet declarations on the
shape work too. The screen group receives no camera CSS.

Each key requires `t`, `x`, `y`, `zoom`, with optional `move`. Times are finite seconds within the timeline's
2–60 s duration, in strictly increasing order. `x` and `y` are finite screen translations within +/-1000000 px;
zoom is between 0.000001 and 1000000. The transform is `translate(xpx, ypx) scale(zoom)`, with view-box origin 0,0:
world point `(X, Y)` appears at `(zoom * X + x, zoom * Y + y)`. Full view is `(0, 0, 1)`.
A changing interval takes at least 1/3 s. Identical poses hold. Missing times at 0 or duration add boundary holds.

Camera motion plays **once**, holds its final pose, and shows its first input pose under reduced motion or with
animation disabled. An explicit final return rejoins the opening view. A travelling token still loops; camera
and drawing reveals remain one-shot. Camera-only plans report empty `arrivals` and zero travel `stops`.

Within each interval, progress `u` eases as `e = u*u*(3 - 2*u)`. Zoom samples use
`1 / ((1-e)/zoom0 + e/zoom1)`; a push from 1 to 2 has midpoint 4/3. Translations are sampled at the same progress.
The generator spends available stops on up to four subdivisions per zoom interval, preserving at least 1/3 s
between changing samples. Cubic timing curves match zoom tangents at each sample, approximating the reciprocal
curve between them without restarting an ease at each sample. Output uses ordinary 2D transform keyframes,
without script, registered CSS properties or 3D projection. Large zoom ratios with few available stops are
coarser; add time or split the story when needed. Input keys, samples and boundary holds share `config.MAX_STOPS`
(16); boundary holds that would exceed it are refused. Camera, travel, reactions and draws share 12 keyframe blocks.

The pack's `camera` map lists allowed moves and a one-line expression for each. Read it with
`fsp lint --style <slug> --explain camera` (also `--json`). Lint infers moves from successive input poses:

| Move | Pose change |
|---|---|
| `hold` | Repeated pose, or a single static key. |
| `push` / `pull` | Zoom increases / decreases. A simultaneous translation also needs `pan`. |
| `pan` | Translation changes between neighbouring keys. |
| `ride` | Explicit `"move": "ride"` on translation-only keys following the subject's path. |
| `return` | Exact match of an earlier non-adjacent pose. |
| `full-view` | Return to translation 0,0 and zoom 1; takes priority over `return`. |

`move` can explicitly name an inferred move; it cannot conceal a combined push/pan, invent a return, or attach a
ride to a zoom. The initial pose does not spend a move unless explicitly marked, or it is the only key. Flat
allows all moves above except `ride`; ink's internal fixture also permits rides. Missing pack `camera` means no
moves are allowed. The `camera` rule checks group separation, fixed ink widths, move permissions and a stop
ceiling of the smaller of `config.MAX_STOPS` and the pack's `max_stops`.

`--into` checks groups and caption placement before writing. Run lint with the intended pack after splicing for
ink and permission checks. Generated CSS includes a comment containing the original poses; lint verifies its
stops against that data so sampled returns and rides retain their meaning. Regenerate after editing the spec.
Handwritten camera animations without that comment must use the same `translate(xpx, ypx) scale(zoom)` form;
lint infers moves from their stops. Ink source checks support tag/id/class compounds and descendant selectors,
not a full browser cascade. Capture the first key, a midpoint, the last key and reduced motion, including
`<img>` use, before claiming the result looks right.

## Drawing on

An ink drawing can reveal its strokes once, in order, with a `draw` list. It can stand alone without `stations`,
or accompany a travelling story. Use the same timeline markers and `--into`/`--out` commands as above.

```json
{
  "name": "sketch",
  "duration": 4,
  "draw": [
    {"id": "cup-rim", "t0": 0.4, "d": 1.2},
    {"id": "cup-handle", "t0": 1.8, "d": 1.0}
  ]
}
```

Each entry names exactly one `<path id="..." pathLength="1">`. `t0` is its start in seconds and `d` is its
drawing time, at least 1/3 s. Times must be finite, nonnegative and fit inside `duration` (2 to 60 s). The list is
in time order with no overlapping entries or repeated IDs. Together, travel, reactions and draws may use at most
12 keyframe blocks. A drawing-only plan reports no arrivals and zero travel stops.

The generated CSS sets `stroke-dasharray: 1` and animates `stroke-dashoffset` from 1 to 0 with `ease-in-out`:
slow start, faster middle, slow finish. A delay and `both` fill mode hold each path hidden before its turn and
finished afterward. These are one-shot reveals; they do not restart with a travelling token's loop. Paths carrying
`data-ink-owner="<id>"` (pressure starts and thinner second passes) reveal with their owner. Avoid starting another
animation on these same paths because the animation shorthand would replace it.

Reduced motion explicitly disables the reveal and shows offset 0. With no animation support the base rule also
shows the finished drawing. For this one-shot ink mode, ordinary frame 0 may be blank; the reduced-motion still
is the completed drawing. Capture at the end of the last draw and with `--reduced-motion`: the pixels must match
for a drawing-only scene. When travel is also present, compare the drawing layer separately from the token's
loop pose. The browser test suite checks the standalone SVG and `<img>` forms when Playwright is installed.

`--into` refuses a missing, repeated or unnormalized draw target before changing the SVG. When writing CSS
separately, run `lint --style <ink-pack>` after pasting it: **draw-ids** checks the ID selectors of dash-offset
animations against the document, including the `pathLength="1"` contract. The usual eased-motion and rate checks
still apply. No script, fonts or external references are generated.
