# Visual direction and review

Use this before you call a poster a reference, or carry a frame into motion. A structural pass is not an art verdict.

## Make the picture first

1. **Find a focal point.** Sketch two compact value thumbnails using a bright subject, mid-tone support and dark or
   neutral negative space. Pick the one that reads without labels. Do not start with the signage, equipment or effects.
2. **For a character, solve the head without scenery.** Pick an angle, place brow, eyes, nose, mouth and jaw on the
   same turn, and make the near and far features agree with the cheek. Rotate neck and shoulders too. Use one dominant
   light, one base skin colour and one large shadow; add a small highlight only if it clarifies shape. Let the small
   silhouette read before adding face details, hair streaks, implants or decorative colour.
3. **For a recurring character, keep a model sheet.** Use front, three-quarter and profile, plus two expressions.
   Write what must remain constant (silhouette, one distinctive mark or accessory, colour relationships). Keep reusable
   source parts and pose-specific anchors in the project. Compare the same person in a genuinely different composition
   before carrying continuity into a film. A single portrait does not require the entire model sheet.
4. **Only then finish the frame.** Compare full-size and narrow images. Tone down scenery that pulls the eye away from
   the subject. Judge silhouette, proportions, lighting and hierarchy in the actual render. Ask an independent
   reviewer when practical; show the observed issue before changing the core. Keep glow, texture or film treatment
   downstream of the flat SVG. Do not relax the diagram rules to get a character effect.

## Record the exact reviewed version

After strict lint, put three local files in an evidence folder: `frame.svg`, a rendered `preview.png`, and the same
content as `thumbnail.png` at 375 px wide. For a wide sheet, also inspect each individual pose at phone size; this
thumbnail is not a substitute for that inspection. Use separate folders when updating an earlier candidate.

```sh
fsp review ./candidate-v1 --draft
fsp review ./candidate-v1 --json
```

The first command creates `review.json` with `status: draft` and SHA-256 fingerprints of all three files. It does
not overwrite a record. In JSON, `ok: true` for `--draft` means **saved**, not approved. The check without
`--draft` returns success only for an unchanged approved bundle. Draft, rejected and stale results fail.

Only a human reviewer who has actually opened the three files records `approved` or `rejected` in the trusted
workspace and fills `reviewer` and `note`. Agents cannot derive approval from lint, receipt creation, or a request
to make changes. Retain the old reviewed bundle and start a fresh draft after changes. The gate checks hashes and PNG
dimensions from the headers; it does not inspect pixels, authenticate the reviewer or attest how the previews were
rendered. A future film adapter should read the approved bytes it actually uses; this skill does not export a film.
