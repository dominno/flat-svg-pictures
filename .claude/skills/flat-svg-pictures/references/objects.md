# Objects and the catalogue

A project keeps one catalogue folder of objects. Every picture is composed from it, so the same thing always looks the
same, and the catalogue grows each time a picture needs something new.

## Growing the catalogue

1. **Inventory first.** Before any layout, list every object the picture needs, each with its physical metaphor
   ("a lamp = a status", "a gate = a check that can refuse", "a filing drawer = stored records").
2. **Mark each one**: **use** (in the catalogue, fits as it is), **improve** (in the catalogue; add a state, a part or
   a size in its own file), **new**.
3. **Draw what is new** with `new-object`, in its own file; look at it at 1x and 2x on the contact sheet until it
   reads at a glance at the size it will be shown; lint it; only then place it.
4. **Never substitute a near miss**: a generic box for a truck, a gear for a wrench, a line icon, a box with a word
   on it, or a one-off drawing inside a view script when it could be a catalogue object.
5. **One concept, one object**: when a concept already has an object, every view uses that object for it; a prop
   never borrows the object of a different concept.
6. **Report** the objects you added or improved.

## Starter catalogue

The skill ships 24 objects with their states in `assets/catalogue`, drawn in the starter palette `assets/tokens.css`
and chosen for pictures of software, processes and rules (the metaphors are in
[pictures of a system](infographics.md#2-a-dictionary-of-metaphors)). Check it first, before the project's own
catalogue grows: in the inventory, mark each object **use**, **improve** or **new** against both. For **use**, copy
it into the project with `fsp catalogue add <name>... --dir <catalogue> --tokens <tokens>`, which recolours it by
token name to the project's palette; **improve** starts from the copied files; **new** is drawn as below.
`fsp catalogue list` shows each object's title, canvas and states. [Commands](commands.md#catalogue)

| Object | Stands for | States beyond the base |
|---|---|---|
| `crate`, `envelope` | a unit of work, a message | |
| `robot` | a worker | working (waves) |
| `gear` | a running process | working (turns) |
| `lamp` | the state of a thing | working (green), blocked |
| `conveyor` | a queue | working (rollers turn), blocked |
| `server` | a machine that runs a service | working, blocked, unknown |
| `database` | a store of records | working, blocked |
| `cloud` | a service on another host | working, unknown |
| `laptop`, `phone` | a person's device | working, blocked |
| `padlock` | a lock, an exclusive lease | open, blocked |
| `key` | a secret, a credential | working (turns), unknown |
| `vault` | a protected store | working (dial turns), blocked |
| `barrier` | a check that can refuse | open, working (lifts) |
| `stamp` | approval, a signed record | working (presses, the seal appears) |
| `document` | evidence, a record | blocked, unknown |
| `magnifier` | inspection, a test | working (sweeps), blocked |
| `mailbox` | delivery, an outbox | working (flag rises), blocked |
| `hourglass` | waiting, a timeout | working (sand runs, turns over), unknown |
| `signpost` | a router, a choice of way | working (a board turns), unknown |
| `gauge` | a limit, a budget | working, warning, blocked |
| `shelf` | a cache, a store close at hand | working (a box slides in), unknown |
| `bell` | an alert | working (rings), blocked |

## The object file

One object is one base file `<name>.svg` plus one file per further state, `<name>--<state>.svg`:

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img"
     data-object="crate" data-state="idle" data-floor="56" data-origin="32">
  <title>Crate</title>
  <desc>A wooden crate that holds goods.</desc>
  <metadata>{"states": {"idle": {"moves": false, "sign": "", "look": "still, wood tones"},
                        "blocked": {"moves": false, "sign": "prohibit", "look": "still, prohibit sign"}}}</metadata>
  <g class="shadow">...</g>
  <g class="body">...</g>
</svg>
```

| Part | Rule |
|---|---|
| Canvas | `width` and `height` in px at 1x, `viewBox="0 0 W H"` (1 unit = 1 px). Every state file of one object keeps the same canvas, so a state change never resizes or jumps **(lint: states)**. |
| Floor line | `data-floor` = y of the line the object stands on; draw upward from it, the contact shadow centred on it. Leave room below for the shadow. |
| Origin | `data-origin` = x of the anchor on the floor line; a view places the object by this point. |
| Room for a sign | The canvas keeps the top-right corner free for a 16 px sign. |
| Accessible name | `role="img"` and a `<title>`; `<desc>` says in one sentence what it shows **(lint: root)**. |
| States table | JSON in the base file's `<metadata>`: each state with `moves` (true or false), `sign` (one of `safe`, `warning`, `prohibit`, `info`, `unknown`, or empty) and `look` (advice for drawing it). |
| State files | `data-state` names a state of the table; a still state never animates; a state with a sign shows `<g class="sign" data-sign="...">` **(lint: states)**. |
| Moving parts | Each part that moves sits in its own `<g>` with a class (`spin`, `arm`), so CSS can move it without touching anything else. |

The default table that `new-object` writes is a starting point; edit it to fit the object:

| State | Moves | Sign | Look |
|---|---|---|---|
| idle | no | | still, the base colours |
| working | yes | | moves in place: eased, at most 3 Hz, the shadow stays on the floor |
| blocked | no | prohibit | still, prohibit sign |
| unknown | no | unknown | grey body on hatching, unknown sign |

States that mean "nothing is happening" (blocked, stale, unknown, off) never move. An "off" state can lay the `veil`
token over the body.

## Scaffold

```sh
fsp new-object crate --dir pictures/catalogue --what "A wooden crate that holds goods." \
    --width 64 --height 64 --material wood --tokens design/tokens.css
fsp new-object crate --dir pictures/catalogue --what "A wooden crate that holds goods." --state blocked \
    --tokens design/tokens.css
```

The first command writes the base file (state `idle`) with a contact shadow, a three-tone placeholder body and the
states table; the second reads the base file's canvas and table and writes `crate--blocked.svg` with its sign. Both
pass `lint` as written; then replace the placeholder body with the real drawing.

## Drawing an object well

- Pick the one silhouette that says what it is; add at most two or three details (a face screen, planks, a slot).
- Keep parts large enough to survive 1x: nothing thinner than 2 px, no gap smaller than 2 px.
- Use the shade and light tones of the same material for details before reaching for another colour.
- One identity colour per object kind at most (a robot's accent), chosen from the materials.
- Look at it on the contact sheet at 1x on the floor tint and at 2x on white; fix what does not read.

## Placing an object in a view

Copy its `shadow` and `body` groups into the view inside a placement group that moves the origin to 0,0:

```svg
<g id="press" data-class="machine" data-s="1.5" transform="translate(480 228) scale(1.5)">
  <g transform="translate(-48 -88)"> <!-- the object's origin x and floor y -->
    ...the object's shadow and body groups...
  </g>
</g>
```

`data-class` is the object's class in this view (robot, machine, item) and `data-s` the placement scale;
`scale-check` reads both and fails when one class is drawn at two scales or a mark does not match its transform.
Classes are yours to name; keep a class's height the same across the views of one project.
