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
| `react` | `pulse` (scale up and back), `bob` (up 4 px and back), `appear` (fade in, stay until the end), `none`; or a part reaction `turn`, `lift`, `press`, `swing`, `sweep`, `flip` ([moving a part](#moving-a-part)) | `pulse` |
| `parts` | Part reactions at given times instead of arrivals: `id`, `at` (s), `react` and its parameters | none |
| `loop` | `false` plays the plan once and holds its end pose ([one-shot](#one-shot-state-changes)) | `true` |
| `ambient` | Parts that move all the time, each on its own period ([ambient motion](#ambient-motion)) | none |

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

### Moving a part

`pulse`, `bob` and `appear` move the whole station group. A part reaction moves one part of the station: put
`class="<name>-at-<id>-part"` on a `<g>` around that part, inside the placement and with no transform of its own
(**lint: transform**; `timeline --into` refuses a missing part or one on a placed group before writing). The
generated keyframes set `transform-box: view-box; transform-origin: 0 0`, so every pose is in the part's own px,
the coordinates its drawing uses.

| `react` | Parameters | Pose |
|---|---|---|
| `turn` | `angle` (degrees, not 0, at most 360 either way), `origin` `[x, y]` (the pivot, required) | `translate(x, y) rotate(angle) translate(-x, -y)` |
| `lift` | `dx`, `dy` (px; at least one not 0; negative `dy` is up) | `translate(dx, dy)` |
| `press` | `depth` (px down, > 0) | `translateY(depth)` |
| `swing` | `angle` (degrees, not 0, at most 180 either way), `origin` `[x, y]` (required), `count` (swings, 1 to 12, default 2) | rocks to `+angle`, `-angle`, ... `count` times, then back to rest |
| `sweep` | `dx`, `dy` (px; at least one not 0), `count` (as for swing) | slides to `+(dx, dy)`, `-(dx, dy)`, ... `count` times, then back to rest |
| `flip` | `origin` `[x, y]` (required; the part mirrors about the vertical line through x) | `translate(x, y) scale(-1, 1) translate(-x, -y)` |
| all | `delay` (s after the arrival, default 0), `move` (s of each stroke, default the fade), `back` (s of the stroke back, default `move`), `hold` (s in the pose), `mark` (`true`/`false`) | |

- **Timing.** The move starts at arrival + `delay`, reaches the pose after `move`, holds it `hold` seconds and
  returns in `back`. `turn` and `lift` hold by default until the return lands exactly at the loop's end; `press`
  holds 0 s (a quick down and up). `move` and `back` are at least 1/3 s (3 Hz) and every stroke is eased; a return
  that would end after the loop is refused, so 0% and 100% are the rest pose and the loop has no seam.
- **Swing and sweep** make `count` strokes to alternate sides and one stroke back to rest, each `move` seconds
  (at least 1/3 s, eased): a bell that rings, a lens that scans. They end at rest by themselves, so `hold` and `back`
  are refused.
- **Mark.** `"mark": true` also animates `class="<name>-at-<id>-mark"`: it fades in (over the fade) when the move
  lands and stays until the timeline's `end`, then fades out with the token. Draw the stamped seal, the lit sign or
  the dropped pin there; it may sit inside the token's wrapper.
- **Still pose.** The rule's own transform is the reacted pose, so reduced motion and a screenshot without
  animation show the arm lifted, the needle turned, the stamp down, the sign flipped, and the mark shown. A swing or
  sweep has no single reacted pose (a bell frozen at +10 degrees reads as crooked, not as ringing), so its still is
  the rest pose **with its mark shown**: draw the sound lines, the scan beam or the tick as the mark, and the still
  tells the story. Without a mark, a swing's still is just the part at rest.
- **Rest pose.** The drawing is the rest pose. When the drawing shows the reacted pose, wrap it in a group that
  undoes the move (`<g transform="rotate(-180 48 40)">` inside the part group for a needle turned by 180 degrees).
- **Budget.** Each part reaction is one `@keyframes`, a mark one more; with the travel and the other reactions
  they share the 12 blocks, or the spec is refused.

```json
{"id": "gate", "x": 460, "y": 262, "dwell": 2.2, "react": "turn", "angle": -82, "origin": [28, 80],
 "delay": 0.33, "move": 1.4, "hold": 2.1, "back": 1.3}
```

**A turn through several poses.** `angles` instead of `angle` lists the poses in order (1 to 8, degrees from rest,
the first not 0, none the same as the one before); `move` is one number for every step or a list of one per angle. A
vault dial that spins to 150, back past zero to -60, and settles at 0:

```json
{"id": "vault", "x": 910, "y": 262, "dwell": 2.4, "react": "turn", "angles": [150, -60, 0], "origin": [42, 53],
 "delay": 0.2, "move": [1.0, 0.8, 0.7]}
```

The still pose is the last angle (here 0: the dial set). Angles that end at 0 are back at rest by themselves, so
`hold` and `back` are refused; angles that end elsewhere hold and return as a single turn does.

**A bell that rings** (a `parts` row at a given time, with the sound lines as its mark):

```json
{"id": "bell", "at": 6.8, "react": "swing", "angle": 10, "origin": [40, 22], "count": 4, "move": 0.4, "mark": true}
```

**A sign arm that turns on its post** to point the way: `flip` mirrors it about its post. Draw the arm pointing the
new way and wrap it in a mirror inside the part group (`<g transform="matrix(-1 0 0 1 96 0)">` for a post at x = 48),
so the rest pose points the old way and the reacted pose the new way.

`look` counts these reactions as part of the plan; motion written by hand beside the plan still makes
`motion_evidence` "not run".

### One-shot state changes

`"loop": false` plays a plan once and holds its end pose (`animation: ... 1 both`): a lock that closes, a lamp that
turns on. It takes `parts` instead of `stations` (a travelling token always loops, so the two together are refused):

```json
{"name": "glyph", "duration": 2, "loop": false,
 "parts": [{"id": "lock", "at": 0.8, "react": "lift", "dy": 3, "move": 0.6}]}
```

- `turn`, `lift` and `flip` move once and stay (a turn with `angles` stays at its last angle); `hold` and `back`
  are refused. `press` goes down and up once; `swing` and `sweep` rock `count` times and rest.
- A mark appears when the move lands and stays to the end.
- The still pose (reduced motion, no animation) is the end pose: turned, lifted, a press back up, the mark shown.
- `duration` (2 to 60 s) is the length of the play; every move must land within it.
- `parts` also works in a looping plan, with or without stations: each row then returns like a station's part.

`timeline --json` prints `loop`; the text summary says `once`. `look --timeline` samples the plan's stops and
midpoints up to its end pose and reports `timeline plan (one-shot)` with no loop measure.

### Ambient motion

Some parts move all the time, whatever the token does: a gear turning, an hourglass running, a fan. Give each an
`ambient` row and put `class="<name>-ambient-<id>"` on a `<g>` around the part, inside the placement and with no
transform of its own (`timeline --into` refuses a missing class or one on a placed group). Poses are in the part's
own px, as for part reactions.

```json
"ambient": [
  {"id": "gear", "kind": "turn", "period": 4.5, "origin": [48, 40]},
  {"id": "glass", "kind": "sequence", "period": 8, "origin": [48, 44], "still": 1.4, "poses": [
    {"t": 0}, {"t": 2.8}, {"t": 4, "rotate": 180}, {"t": 6.8, "rotate": 180}, {"t": 8, "rotate": 360}]}
]
```

| `kind` | Parameters | Motion |
|---|---|---|
| `turn` | `origin` (required), `angle` (default 360) | `angle` ±360: one whole turn per period, linear (the only linear motion). Otherwise back and forth: rest, `angle`, rest, eased, starting at `at` (default 0), each stroke `move` s (default half the period) |
| `sweep` | `dx`, `dy`, `count` (default 2), `move` (default period / (count + 1)), `at` (default 0) | slides `+d`, `-d`, ... `count` times from `at`, back to rest, then rests until the period ends |
| `swing` | `origin`, `angle` (not 0, at most 180), `count`, `move`, `at` | as sweep, turning `±angle` about the origin |
| `sequence` | `poses` (2 to 16), `origin` (default `[0, 0]`) | each pose `{t, rotate, scale, dx, dy, opacity, origin}`: `t` rises from 0 to the period; `scale` is a number or `[x, y]`, about the pose's `origin` (default the row's); `opacity` 0 to 1 |
| all | `id`, `kind`, `period` (s), `still` (s into the period, default 0) | |

- **Period.** Each loop runs on its own `period`, which must divide the timeline `duration` a whole number of times (a
  4.5 s gear in a 9 s story); otherwise `timeline` refuses it (exit 4) and names the period. So the whole view
  repeats exactly once per story loop, with no seam.
- **Rate and easing.** Every stroke takes at least 1/3 s (whole turns: each quarter turn), or the row is refused.
  Strokes are eased; only whole turns are linear.
- **A sequence closes.** Its last pose equals its first, apart from whole turns of `rotate`, or it is refused.
  Express a part that changes shape (sand that drains) with `scale` about the edge it shrinks towards; the origin
  may move between poses while the part is flat or full, as the hourglass's sand does at its turn-over.
- **Still pose.** Reduced motion, and a screenshot without animation, show the pose at `still` seconds into the
  period, each number interpolated linearly between the poses around it: an hourglass with sand in both bulbs
  (`"still": 1.4`) says "running" better than a full top bulb.
- **Few moving things.** Ambient loops count towards the 2 to 3 moving things at once. Spend them on parts whose motion
  says something (the gear says "working"); everything else stays still, and a station's reaction is better tied to
  the token's arrival.
- **Budget.** Each ambient row is one `@keyframes` and shares the 12 blocks with the travel and the reactions.
- `ambient` works with `stations`, with `parts`, or alone (a looping plan with no token); a one-shot plan
  (`"loop": false`) refuses it.

`look --timeline` samples each ambient loop on its own period, every lap, at each stop and midpoint.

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
  story), so the whole picture repeats exactly once per loop: an `ambient` row checks it for you.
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
