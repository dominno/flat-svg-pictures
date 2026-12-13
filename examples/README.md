# Examples

Everything here was made with the skill's helper and checked with it. `fsp` below is
`python3 .claude/skills/flat-svg-pictures/scripts/flat-svg-pictures.py`, run from the repository root, and
`TOKENS=.claude/skills/flat-svg-pictures/assets/tokens.css`.

| Folder | Holds |
|---|---|
| [`catalogue/`](catalogue/index.html) | 24 objects with their states (67 files), the contact sheet `index.html` and `digest.json`. The SVGs are a byte-identical copy of the starter catalogue shipped in `.claude/skills/flat-svg-pictures/assets/catalogue/` (a test holds them equal); change that one first. The table below lists them. |
| [`explainer/`](explainer/) | Five animated explainers, each with its story timeline (`<name>.timeline.json`) and `digest.json`; the table below lists them. |
| [`styles/`](styles/index.html) | One proof picture per named style, a second subject per style in `sketches/`, token swaps in `swaps/` (each style drawn with a neighbour's tokens), PNG captures and the timelines of the animated proofs. |
| [`renders/`](renders/) | PNGs taken with `capture`: the contact sheet, each explainer at its arrival moments and its still pose (reduced motion, 2x), and the working gear and robot at 2x. |

### Catalogue

The objects are chosen for pictures of software, processes and rules; the metaphor each one carries is in
[pictures of a system](../.claude/skills/flat-svg-pictures/references/infographics.md#2-a-dictionary-of-metaphors).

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

### Explainers

| Picture | Story |
|---|---|
| [`line.svg`](explainer/line.svg) | A crate travels from the robot through the press to the lamp, which lights when it arrives. |
| [`request.svg`](explainer/request.svg) | A request travels from the laptop through the cloud to the server and the database; the answer lamp lights. |
| [`approval.svg`](explainer/approval.svg) | A crate is stamped, waits at the barrier until it lifts, and is locked in the vault. |
| [`inspection.svg`](explainer/inspection.svg) | Crates queue on the conveyor, the magnifier inspects each, the passed one goes into the mailbox; the hourglass marks the wait. |
| [`routing.svg`](explainer/routing.svg) | A parcel reaches the signpost, is routed to the shelf, the gauge rises, and the bell rings when the limit is near. |

## How they were made

```sh
fsp new-object crate --dir examples/catalogue --what "A wooden crate that holds goods." \
    --material wood --width 64 --height 64
fsp new-object robot --dir examples/catalogue --what "A small wheeled robot with one arm that carries out tasks." \
    --material teal
fsp new-object robot --dir examples/catalogue --what "..." --material teal --state working
# ...gear and lamp the same way; then each placeholder body was replaced by the real drawing...
fsp lint examples/catalogue --tokens $TOKENS
fsp sheet examples/catalogue --title "Example catalogue"

# The explainer: robot, gear and lamp placed at scale 1.5 (classes robot and machine), the crate token at 1
fsp timeline examples/explainer/line.timeline.json --into examples/explainer/line.svg
fsp scale-check examples/explainer/line.svg

fsp capture examples/explainer/line.svg --out examples/renders/explainer-at-4.0s.png --at 4.0
fsp capture examples/explainer/line.svg --out examples/renders/explainer-still.png --scale 2 --reduced-motion
fsp digest examples/catalogue --input $TOKENS --write
fsp digest examples/explainer --input $TOKENS --input examples/explainer/line.timeline.json --write
```

Check them again at any time:

```sh
fsp lint examples/catalogue --tokens $TOKENS && fsp lint examples/explainer --tokens $TOKENS \
  && for v in line request approval inspection routing; do fsp scale-check examples/explainer/$v.svg || break; done \
  && fsp digest examples/catalogue && fsp digest examples/explainer
```

The style examples are checked each against its own pack, never against the default one:

```sh
for s in toy-tycoon sticker ui-glyph paper-cut pictogram; do
  fsp lint examples/styles/$s.svg --style $s --tokens .claude/skills/flat-svg-pictures/styles/$s/tokens.css || break
done
```
