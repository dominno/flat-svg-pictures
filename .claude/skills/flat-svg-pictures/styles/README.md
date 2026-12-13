# Style packs

A pack is a lint profile, stored as `styles/<slug>/pack.json` inside the installed skill. The helper loads it
through the files port and parses it in pure core code. A family names a visual direction in the shared lint
pipeline; `ink` adds line-language checks, `iso` geometry checks and `print` ink-plate checks. Public profiles are
listed below. Folders beginning `_test-` (`_test-ink`, `_test-iso`, `_test-print`) are private
test fixtures, excluded from discovery and doctor and parsed directly by tests.

| Slug | Family | One line | When to use it |
|---|---|---|---|
| `flat` | flat | Rounded side-view bodies with three-tone parts. | Actors, tools and production flows on one floor. |
| [iso-diorama](iso-diorama/STYLE.md) | iso | A floating sectional board, quiet context and a followed subject. | Surface activity explained by hidden layers or local routes. |
| [pictogram](pictogram/STYLE.md) | flat | Identical unit glyphs form checked bars, grids and outlines. | Countable inventory, allocation and shared-denominator comparisons. |
| [paper-cut](paper-cut/STYLE.md) | flat | Opaque rounded sheets separate through overlap and offset shadows. | Containment, nesting and ordered construction. |
| [drafting](drafting/STYLE.md) | ink | A measured white-line sheet with axes, hidden edges, dimensions and numbered balloons. | Fit, structure and inspectable geometry. |
| [sketchnote](sketchnote/STYLE.md) | ink | Double fineliner, lower-right grey marker and one connecting accent on warm dots. | Workshop memory and connected practical ideas. |
| [whiteboard](whiteboard/STYLE.md) | ink | Three purposeful marker inks and ghost traces on a glossy board with continuous camera travel. | Sequential reasoning and diagnosis. |
| [night-board](night-board/STYLE.md) | ink | Chalk and slate with four fixed signals and a broken wrong route. | Teaching comparisons and visible misconceptions. |
| [silkscreen](silkscreen/STYLE.md) | print | Separate opaque pulls form stepped regions and exposed paper gaps. | Posters, bold comparisons and print-order explanations. |
| [assembly-line](assembly-line/STYLE.md) | flat | Cargo crosses occupied production rooms in a front-elevation cutaway. | Transformation chains and node-and-edge processes. |
| [line-cutaway](line-cutaway/STYLE.md) | ink | Thin technical sections name parts and follow one accent path. | Hidden mechanisms and material or force transfer inside an object. |
| [transit-map](transit-map/STYLE.md) | ink | Coloured services join stations around a current passenger. | Branching workflows, retries and reachability. |
| [toy-tycoon](toy-tycoon/STYLE.md) | flat | Chunky bevelled toy bodies on a raised tiled board; identity-coloured robots work and output is counted as stacked blocks, coins and meter cells. | Progress and throughput of work, gamified dashboards, onboarding milestones and empty states. |
| [sticker](sticker/STYLE.md) | flat | Two-tone objects on a white die-cut margin with a hard drop and a fixed tilt, pressed onto a plain surface. | Badge collections, achievements, onboarding checklists, mood boards and release highlights. |
| [ui-glyph](ui-glyph/STYLE.md) | flat | One-ink filled glyphs on a 24 px grid stand beside their words; a sign hue marks only a state. | Buttons, menu items, table cells, status chips and settings lists. |

Run `fsp lint --list-styles` to see installed packs, `fsp lint <target> --tokens <file> --style flat` to select one,
and `fsp lint --style flat --explain stroke` to read its advice. All three support `--json`. `fsp doctor` validates
every installed `pack.json` recursively, reports each invalid pack, and fails if the default `flat` pack is missing.
The exact path `_test-ink/pack.json` is reserved for the internal test fixture and excluded from discovery;
its `test-ink` slug is loaded directly by tests, not offered as an installed style.
The file must live directly inside the folder named by its slug. A picture may declare `data-style="flat"` on
its root; when present, it must agree with the selected pack. The marker never selects the pack automatically.

Each named ink folder contains its own ten-section `STYLE.md` and `tokens.css`. Draw reveals use the existing
ordered, one-shot `draw` timeline grammar admitted by stroke/pathLength; camera permissions are explicit below.

## Format

The root is a JSON object. Unknown keys, duplicate keys, unsupported rule ids, wrong types and invalid ranges
are errors that name the offending key. Booleans do not count as numbers. Numbers must be finite. There are no
includes, executable expressions or discovery hooks. The parser returns a frozen `StylePack`; its maps, lists,
limits and pitfalls are immutable too. JSON lists become tuples or a frozenset, and maps become read-only maps.

| Field | Type and default | Meaning |
|---|---|---|
| `slug` | required string | Lowercase words separated by single hyphens, beginning with a letter; matches its folder. `_test-print` is the sole reserved test-fixture exception. |
| `title` | required nonempty string | Human-readable name. |
| `family` | required string | One of `flat`, `ink`, `iso`, `print`; `ink` adds its line-language checks, `iso` its geometry checks, `print` its plate checks. |
| `summary` | required nonempty string | One sentence on one line. |
| `roles` | object, `{}` | Role name to a nonempty list of token names without `--`; names use letters, digits, underscores and hyphens, starting with a letter or underscore. |
| `max_accents` | nonnegative integer or `null`, `null` | Maximum distinct used colours from the role named `accent`; `null` leaves it unlimited. |
| `allow` | list of feature names, `[]` | Families admitted beyond the flat restrictions; see below. Duplicate names are errors. |
| `dash_role` | string or `null`, `null` | Ink only: a declared role whose paints alone may carry patterned dashes (`ink-dashes`); normalized continuous draw masks remain permitted. |
| `weights` | list of positive numbers, `[]` | Allowed stroke widths in px. Body strokes require both `allow: ["stroke"]` and a nonempty width list. Sign strokes remain exempt from the body restriction. |
| `read_rate` | positive finite number, `3` | Caption reading speed in words/s. |
| `read_pad` | nonnegative finite number, `0.6` | Extra caption reading time in seconds; zero is allowed. |
| `limits` | object, `{}` | Numeric limits below; omitted members use their defaults. |
| `rules` | object, `{}` | Known rule ids mapped to JSON `true` or `false`. Omitted rules are enabled. |
| `pitfalls` | list, `[]` | Advice records with exactly `id`, `symptom`, `cause`, `fix`, all nonempty strings. `id` is a registered rule id. Advice never changes lint logic. |
| `camera` | object, `{}` | Allowed move names mapped to nonempty one-line text describing what each expresses. Missing moves are forbidden; see [Camera](../references/animation.md#camera). |

Camera names come from a fixed vocabulary: `hold`, `push`, `pull`, `pan`, `ride`, `return`, `full-view`.
For example, `"camera": {"hold": "Let the viewer read a settled moment.", "push": "Bring one detail forward."}`.
`lint --explain camera` shows this map alongside any camera pitfall advice; JSON adds a `camera` object.
Camera maps are immutable. Unknown names, empty descriptions, line breaks and non-string descriptions are errors.
This field governs camera motion; the existing `draw` reveal grammar keeps its own timing and target checks.

Roles are optional. When supplied, every named token must exist and every declared paint colour must belong to
at least one role. Roles classify the palette for the whole picture; they do not imply SVG class names. Accent and
ink budgets count distinct normalised colour values per file, so two tokens with the same value count once.
`max_accents: 0` forbids accent colours, while `null` sets no cap. Empty roles and uncapped budgets preserve the
existing token-colour check without requiring any new token names.

### Allowed families

`stroke`, `stroke-dasharray`, `mix-blend-mode`, `pathLength` and `translucency` control their named declarations.
`stroke` needs `weights` too; `translucency` admits opacity declarations outside shadow and veil groups.
`gradients` admits linear and radial gradients; `filters` admits filter elements, blur/drop-shadow elements and
the filter attribute; `masks` admits masks and the mask attribute; `patterns` admits patterns; `clip-paths` admits
clipPath elements. Images, scripts and foreignObject have no allow entry. Token-colour checks still apply to
permitted paints. A rule switch can disable a broader restriction, such as `flat` or `radius`.

### Limits

| Key | Default | Accepted values |
|---|---|---|
| `max_inks` | `null` | Nonnegative integer, or `null` for unlimited distinct declared paint colours; print counts plate colours and requires a finite limit. |
| `min_registration_px` | `0.5` | Positive number; print plate translation magnitude lower bound in px. |
| `max_registration_px` | `2` | Positive number at least `min_registration_px`; inclusive upper bound. |
| `min_text_px` | `null` | Positive number, or `null` for no lower bound on declared font sizes. |
| `max_text_px` | `null` | Positive number, or `null` for no upper bound; must be at least `min_text_px` when both exist. |
| `max_motion_hz` | `3` | Positive number; every changing keyframe interval lasts at least its reciprocal in seconds. |
| `max_stops` | `16` | Positive integer; maximum stops per keyframes block. |
| `max_keyframes` | `12` | Positive integer; maximum keyframes blocks per file. |
| `min_delta_e` | `8` | Finite number in 0..1000; minimum CIE76 distance for touching subject fills in `look`. |
| `min_subject_share` | `0.01` | Finite number in 0..1; minimum subject bounding-box area divided by canvas area. |
| `max_subject_share` | `0.9` | Finite number in 0..1; maximum bounding-box share; at least `min_subject_share`. |
| `min_edge_margin` | `0.02` | Finite number in 0..0.5; minimum edge gap, divided by the corresponding canvas side. |

`look` limits are separate from lint rules: changing them never adds or removes lint findings.

Pack-specific feature and palette checks inspect presentation attributes, inline style and stylesheet declarations,
including nested blocks. Widths accept unitless numbers or `px`; the SVG stroke default is 1 px, and attribute/inline
widths inherit through groups. Declared stylesheet widths are checked independently. Font-size bounds check declared
sizes in unitless px or `px`; when bounds are set, a picture containing text must declare a font size. These are source
checks: they do not resolve stylesheet selectors, CSS variables, browser defaults or the cascade, and paint budgets
count declarations even in unused selectors or definitions. The original flat checks keep their existing scope.

### Rule ids

`xml`, `root`, `flat`, `stroke`, `colour`, `opacity`, `radius`, `text`, `steps`, `reduced-motion`, `rate`, `linear`,
`budget`, `keyframes`, `transform`, `states`, `style`, `features`, `roles`, `accents`, `inks`, `text-size`,
`weights`, `ink-order`, `ink-dashes`, `draw-ids`, `iso-axes`, `iso-tones`, `iso-order`, `iso-alpha`, `readtime`, `camera`, `pictogram-count`. `readtime` checks
timeline caption holds against `max(1.8, words / read_rate + read_pad)` seconds, excluding fades; it skips static
pictures. See [Caption reading time](../references/animation.md#caption-reading-time) for the source contract.
`weights`, `ink-order` and
`draw-ids` apply only to family `ink`: allowed widths (including signs), linked ground fills before outlines, and
normalized reveal targets; see [Ink family](../references/style.md#ink-family) and
[Drawing on](../references/animation.md#drawing-on). The four `iso-` rules run only for `family: iso`; their
contracts are in [Isometric family](../references/style.md#isometric-family). The print rules `registration`, `plates-per-area` and `knockout` run only for
`family: print`; see [Print family](../references/style.md#print-family).
`camera` checks world/screen separation, the fixed camera stop ceiling, pack move permissions and non-scaling ink
strokes inside the world. It runs only when camera groups or camera animations are present, preserving findings
for pictures without a camera. The flat pack permits hold, push, pull, pan, return and full-view.
The fixed registry is `scripts/flat_svg_pictures/core/rule_registry.py`. Switches filter findings by id after the
same lint pipeline runs. Disabling `xml` suppresses its finding but an unparseable file still cannot be inspected.

The `flat` data file explicitly enables the original rules, permits no extra families, leaves roles empty and colour/text
budgets uncapped, and sets motion limits to 3 Hz, 16 stops and 12 keyframes. Its legacy findings retain the same
messages, levels and ordering. The `features` check additionally makes the new allow-list vocabulary enforceable.

## Counted pictogram source contract

`pictogram-count` is explicitly opt-in: only `rules: {"pictogram-count": true}` runs it. Other packs, including
the unchanged default `flat`, keep their existing findings. It uses filled flat geometry, not a new family.

- A chart is a visible `<g id="population" data-count-unit="2" data-count-total="20">`, outside definitions
  and other counted charts. Unit is a positive integer; total and category values are nonnegative integers.
  The source contract accepts at most twelve decimal digits, without signs, fractions or leading zeroes.
- Direct category groups declare unique ids and `data-count-value`; their values sum to the chart total.
  Categories admit only those two attributes and an optional translation, with no visibility or paint overrides.
- Each category directly contains one `<g data-count-icon="sprout" transform="translate(x y)">` per complete
  unit. Its only attributes are the marker and an optional translation. Its direct children are explicit filled
  paths, rectangles, circles, ellipses or polygons. No references, nested groups, class/style/id overrides,
  transforms, opacity or hidden declarations occur inside the glyph. Every glyph has identical child tags and
  attribute values (attribute order is ignored); outer translations may differ. No half glyph or scaled copy.
- Category value equals icon count times unit. One external `text` in `g.captions` with
  `data-count-legend="population"` states `1 icon = 2 seedlings`. Each category has one external caption with
  `data-count-label="category-id"` beginning with its value, such as `12 basil`. One external caption with
  `data-count-summary="population"` begins with the total, such as `20 seedlings total`.

This checks declared copies and arithmetic, not browser visibility, CSS cascade, occlusion, overlap, animations
or the truth of a dataset. Keep chart/category contents confined to the declared groups and glyphs; do not use
external CSS to alter counted geometry, visibility or paint. Inspect the shipped size and any animated midpoint.
The named styles' approved reveal vocabulary is recorded in each pack's `summary` and expanded in its STYLE.md
table. Camera permissions, timing limits and admitted SVG features use the existing machine fields. There is no
new reveal generator or blanket waiver of family rules.

## Flat pitfalls

These are the advice records shipped in `flat/pack.json` and returned by `lint --explain <id>`.

| Rule | Symptom | Cause | Fix |
|---|---|---|---|
| `xml` | The SVG cannot be parsed. | Tags or attributes are malformed. | Close each tag and quote each attribute once. |
| `root` | The canvas or accessible name is missing. | The SVG root lacks its required metadata. | Set width, height, matching viewBox, role="img" and a title. |
| `flat` | A shape paints depth or texture. | A restricted element, filter or mask is present. | Build the object from flat filled shapes. |
| `stroke` | A body has an outline. | A stroke sits outside a sign group. | Use filled geometry for body details and keep glyph strokes inside signs. |
| `colour` | A paint is outside the token palette. | A literal colour has no matching token value. | Choose a colour from the project token file. |
| `opacity` | A body declares opacity. | Translucency sits outside a shadow or veil group. | Put the translucent token in a shadow or veil group. |
| `radius` | A body corner looks too square or too round. | Its radius does not match its shorter side at catalogue scale. | Use the radius table and mark square background regions as zones. |
| `text` | A word appears inside the drawing. | Text is in an object or outside the view captions. | Place live text beside the picture in a captions group. |
| `steps` | Motion jumps between poses. | A stepped timing function is present. | Ease each stroke with ease-in-out. |
| `reduced-motion` | The picture keeps moving under reduced motion. | The stylesheet has no reduced-motion override. | Add a prefers-reduced-motion rule that disables animation. |
| `rate` | A motion stroke is too quick. | Changing keyframe stops are less than one third second apart. | Lengthen the animation or widen the interval between changing stops. |
| `linear` | A sliding or bobbing part moves at constant speed. | Linear timing is used for something other than whole turns. | Ease the motion or make the rotation complete whole turns. |
| `budget` | The motion has too many keyframes or stops. | The stylesheet exceeds twelve animations or sixteen stops per animation. | Combine repeated motion and remove redundant stops. |
| `keyframes` | An animation has no poses. | Its name has no matching keyframes block. | Define the named keyframes or correct the animation name. |
| `transform` | A moving object loses its placement. | CSS motion replaces the element transform attribute. | Move an outer wrapper and keep placement on an inner group. |
| `states` | Catalogue states disagree. | A filename, state table, canvas, motion or sign differs from the object contract. | Check the base object together with its state files. |
| `style` | The root names a different style. | The data-style value differs from the selected pack. | Select the intended --style or correct the root data-style value. |
| `features` | A declaration uses an unapproved feature. | The pack does not allow that attribute family. | Remove the declaration or use a pack that allows it. |
| `roles` | A paint falls outside the declared roles. | A role token is missing or a colour has no role. | Supply every named token and use colours from the declared roles. |
| `accents` | The picture uses too many accent colours. | Distinct colours from the accent role exceed max_accents. | Reuse an accent or reduce the number of accent colours. |
| `inks` | The picture uses too many paint colours. | Distinct declared paint colours exceed max_inks. | Reuse colours from the permitted palette. |
| `text-size` | A declared text size is outside the pack range. | The font-size uses another unit or exceeds a bound. | Declare a font-size in px within the selected pack limits. |
| `registration` | The ink plates have no visible offset. | A plate translation is missing or outside the pack range. | Give each plate a nonzero translate(x y) within the registration limits. |
| `plates-per-area` | Three inks cover the same area. | Too many plate geometries intersect. | Cut back one plate so at most two inks cover each sampled point. |
| `knockout` | A knockout still overprints earlier ink. | The knockout geometry intersects an earlier plate. | Cut a gap in earlier plates or move the knockout clear of them. |
| `readtime` | A caption disappears before it can be read. | Its fully opaque hold is shorter than the pack's reading time. | Reveal it earlier or fade it out later, or shorten the caption. |

## Print-specific source contract

`family: "print"` enables the ink-group, registration, coverage and knockout checks. Declare one direct root
`<g class="plate" data-ink="token-name">` per opaque ink colour, an explicit matching fill, one nonzero
`translate(x y)` in the pack's registration range and inline `mix-blend-mode:multiply`. Allow that blend feature
in the pack. Other families keep their existing declaration-based ink budget and produce no print geometry findings.
Paper and captions are outside the print ink budget. Geometry and sampling limits, paper approximation and browser
probe status are in [Print family](../references/style.md#print-family). Print-only rule switches filter findings
just like other rule switches.


## Optional ink dash role

`dash_role` must name an existing role in an ink pack; omit it to keep the current unrestricted dash language.
`ink-dashes` resolves shape attributes, inline declarations, inherited group paint and simple tag/id/class plus
descendant stylesheet selectors. Patterned dashes on shapes must use a literal stroke from that role; a simple
`var(--token)` stroke is resolved against the supplied tokens. Unknown stroke expressions and unsupported dashed
selectors fail rather than being guessed. A `stroke-dasharray: 1` on a path with `pathLength="1"` is a continuous
drawing mask and is exempt. The rule does not infer a branch's meaning from geometry: night-board associates the
wrong role with the rejected route, and the author still reviews whether the route is actually wrong.
