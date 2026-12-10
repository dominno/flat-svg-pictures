# Examples

Everything here was made with the skill's helper and checked with it. `fsp` below is
`python3 .claude/skills/flat-svg-pictures/scripts/flat-svg-pictures.py`, run from the repository root, and
`TOKENS=.claude/skills/flat-svg-pictures/assets/tokens.css`.

| Folder | Holds |
|---|---|
| [`catalogue/`](catalogue/index.html) | Four objects: `crate`, `gear` (+ `working`: the wheel turns), `lamp` (+ `working`: green with a soft glow, `blocked`: red with a prohibit sign), `robot` (+ `working`: waves its arm). The contact sheet `index.html`, and `digest.json`. |
| [`explainer/`](explainer/line.svg) | `line.svg`: a crate travels from the robot through the press to the lamp, which lights when it arrives; `line.timeline.json`, its story timeline; `digest.json`. |
| [`renders/`](renders/) | PNGs taken with `capture`: the contact sheet, the explainer at seconds 0.9, 4.0 and 7.6 and its still pose (reduced motion, 2x), and the working gear and robot at 2x. |

## How they were made

```sh
fsp new-object crate --dir examples/catalogue --what "A wooden crate that holds goods." \
    --material wood --width 64 --height 64
fsp new-object robot --dir examples/catalogue --what "A small wheeled robot with one arm that carries out tasks." \
    --material teal
fsp new-object robot --dir examples/catalogue --what "..." --material teal --state working
# ...gear and lamp the same way; then each placeholder body was replaced by the real drawing...
fsp lint examples --tokens $TOKENS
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
fsp lint examples --tokens $TOKENS && fsp scale-check examples/explainer/line.svg \
  && fsp digest examples/catalogue && fsp digest examples/explainer
```
