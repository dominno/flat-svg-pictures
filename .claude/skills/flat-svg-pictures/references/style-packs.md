# Style packs and poster profile

Pick the **diagram** profile for catalogued objects, UI states, and side-view explainers. The existing
`lint --tokens palette.css` selects it without changing your project. Pick **poster** for a layered illustration.

| Pack | Use | Guide |
| --- | --- | --- |
| `neon-cel` | Portraits and night scenes with hard-edged light | [Neon Cel](../assets/styles/neon-cel/STYLE.md) |
| `linen-print` | Limited-ink editorial and transit illustrations | [Linen Print](../assets/styles/linen-print/STYLE.md) |

Run `fsp lint picture.svg --style neon-cel --strict`. A directory input uses the same pack for **every** SVG it
contains; run each different pack separately. `--style` and `--tokens` are alternatives. Neither may override the other.

## Add a pack without changing Python

In a trusted project folder create a `style.json`, its palette, a guide for visual choices, and an original
reference image. Pass the JSON file explicitly with `--style path/to/style.json`. Built-in ids resolve inside the
installed skill alone, not the current project. A bare local file name includes its `.json` extension.

```json
{
  "schema_version": 1,
  "id": "evening-post",
  "title": "Evening Post",
  "profile": "poster",
  "tokens": "tokens.css"
}
```

All five fields are required; unknown fields or versions, duplicate keys, and unrecognized profiles are refused.
The palette is a CSS or JSON file alongside the card, named by its basename. Use the existing
[design-token format](style.md#tokens). A card selects a rule family and a palette; it does not load executable
extensions or generate geometry. New pack data needs no registration or rules in Python.

## Poster contract

1. Start with a value thumbnail and an undistracted head study; for a recurring character use a model sheet. Follow
   the [visual direction workflow](visual-review.md) before committing to a frame.
2. Draw a reference frame in SVG. Give its root a non-empty `data-view`. Use these top-level groups, in paint order:
   `<g data-plane="background">`, `<g data-plane="subject">`, `<g data-plane="foreground">`.
   Background and subject require vector shapes; foreground may be empty. Captions are a separate top-level
   `<g class="captions">`. Put a square architectural area in a `zone` as in a diagram.
3. Run strict lint. The same geometry, colour, text and motion rules still apply. The poster check additionally
   rejects missing, duplicate, nested and misordered planes and art outside a plane.
4. Render at full size and about 375 px wide. Review silhouette, lighting consistency, face/prop continuity and
   typography manually, or have a reviewer compare the renders. Structural lint is not approval of the image.
   Before using a frame in motion, require a matching [visual review record](visual-review.md#record-the-exact-reviewed-version).
5. Deliver the editable SVG and a PNG preview. The current CLI supports single-view CSS animations already
   described in [animation](animation.md); it does not yet orchestrate a multi-shot movie.

Use original prompts and artwork or materials you are allowed to redistribute. Treat a pack's documentary
references as examples of technique, not assets to import.
