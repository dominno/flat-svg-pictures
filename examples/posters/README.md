# Two original poster examples

- [Night Shift](neon-cel/night-shift.svg): a cool night city and a sharply shaded portrait in Neon Cel.
- [The Last Tram](linen-print/last-tram.svg): a red subject on warm paper and a quiet skyline in Linen Print.

Both are plain SVG with live text and named layers. They are stills, not an animation or a movie.
Run from the repository root:

```sh
fsp=.claude/skills/flat-svg-pictures/scripts/flat-svg-pictures.py
python3 "$fsp" lint examples/posters/neon-cel --style neon-cel --strict
python3 "$fsp" lint examples/posters/linen-print --style linen-print --strict
```
