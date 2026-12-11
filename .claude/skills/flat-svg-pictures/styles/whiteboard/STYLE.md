# Whiteboard

## 1. Essence, and what it is not

In this style, a picture is made of purposeful marker strokes on a glossy white board, and things appear in writing order while the camera carries attention through neighbouring regions. Erased traces show that the explanation has been worked through. The camera travels continuously and the lesson remains one board. This differs from `sketchnote`, whose double contours culminate in a poster, and `night-board`, whose four signals distinguish a teaching choice.

## 2. Materials and rendering

Use a 960 × 640 px proof canvas. Tool widths are 2, 4 and 7 px: fine traces, ordinary marker and the broad frame/emphasis tool. The example uses seeded single-pass 4 px marker lines with `pressure: false`; there is no echo. The existing generator's normal-displacement envelope is 0.545 times width, or 2.18 px for this marker. That formula is generator behaviour rather than pack data.

Paint board, rim and flat white sheen, faint opaque ghost marks, linked board-colour occlusions, current marker geometry, then screen captions. The sheen is a sharply bounded patch, never a gradient; ghost marks use their own near-board token, never reduced body opacity. The proof's frame sits 16 px from the canvas boundary and its sheen at 28–39 px from the top; these layout choices and the ghost density require review, not lint. Every stroked shape in a camera world carries its own non-scaling-stroke attribute. No cut, jump, erase animation or moving live label belongs in the board vocabulary.

## 3. Colour jobs

| Token / role | Its one job |
|---|---|
| `board` / ground | Writing surface and opaque occlusion. |
| `rim` / frame | The physical boundary of the board. |
| `gloss` / sheen | The board's hard reflection patch. |
| `ghost` / erased | The faint trace of a discarded explanation. |
| `structure` / ink | Observed geometry and ordinary live labels. |
| `question` / ink + accent | An unresolved test or comparison. |
| `result` / ink + accent | The demonstrated answer or repair. |

Only three colours act as current marker inks; the four surface tokens are not additional markers. The union of declared paints is at most seven, with at most two signal accents. A question remains blue until evidence warrants an answer, and green never decorates the frame. Pack roles enforce membership and budgets; whether a mark is truly an unresolved question needs review.

## 4. Type and captions

Use generic sans-serif live text, declared within 20–36 px. The proof uses a 32 px title and 24 px region labels. Keep every text element in `captions` inside the separate screen group; it stays fixed while geometry travels. Use short labels that identify stages rather than trying to simulate handwriting with letter paths. Revealed words hold for `max(1.8, words / 2.7 + 0.8)` seconds; the proof's captions remain visible. Face, label placement and meaning are reviewed; size, placement contract and reading time have lint rules.

## 5. Motion

Write a region's container before its contents, then the test before the repair. Draw once, eased, and keep completed work. Pan between regions and hold when the viewer must compare. Camera zoom is unavailable in this pack: it would make marker width and physical board scale ambiguous. The pack permits hold, pan and full-view and caps motion at 2 Hz, 16 stops and 12 blocks. Example draws last 0.8 seconds with 1.25-second spacing. Its camera translates through 0, -40 and -65 px before returning to full view at 16 seconds; those travel amounts are specimen layout choices, checked by captures when available rather than pack fields. Reduced motion shows the finished board in its opening camera pose.

## 6. Reveal and camera table

| Move | What it expresses | Can serve |
|---|---|---|
| Ordered draw | The answer is earned by visible intermediate work. | a leak diagnosis; a lever experiment; a sentence revision |
| Hold | The current evidence deserves time to be compared. | a soil test; a budget estimate; a rhythm count |
| Pan | The next step follows from the same shared workspace. | a repair lesson; an election count; a bread fermentation |
| Full-view | The answer can be traced back to the original question. | a garden plan; a proof by construction; a stage-light setup |

## 7. Native moves

| Device | Use and fits content like |
|---|---|
| Ghost predecessor | Suggest prior thinking without competing with the answer; fits content like: a rejected route, an early recipe ratio, a revised hypothesis. |
| Container-first writing | Establish context before detail; fits content like: a cup test, a grammar tree, a voting district. |
| Question marker | Keep the unknown visible; fits content like: a leak location, a missing beat, a crop anomaly. |
| Answer overlay | Place validated evidence exactly where it matters; fits content like: a sealed gap, a lever response, a solved term. |
| Travelling region | Maintain a spatial trail of reasoning; fits content like: a repair tutorial, a language lesson, a packing method. |
| Gloss edge | Anchor the explanation to one shared physical surface; fits content like: a team planning session, a physics lesson, a kitchen test. |

## 8. Pitfalls

| Symptom → cause → fix | Rule |
|---|---|
| Candidate: marker width changes during travel → a world shape lacks its own vector effect → set non-scaling-stroke on every path including generated starts. | `camera` |
| Candidate: words drift with the drawing → captions were placed in the world → keep them in the screen group. | `camera` |
| Candidate: a camera zoom substitutes for a teaching step → a push or pull was used → pan to the next region at the same scale. | `camera` |
| Candidate: ghosts look like a fourth active marker → they are too dark or used for current work → use only the erased token for old marks. | Reviewer convention. |

## 9. Variation space

Arrange a long horizontal derivation, a descending diagnosis, or two parallel experiments joined by a central test. Begin with an empty container, a surprising observation or a trace left by a previous attempt. Finish at the answer and then reconnect to full view, or hold on two comparable outcomes. The second-subject sketch tests a lever: a blue push and green response replace the cup diagnosis without changing the board's tool roles.

## 10. When to use it

Choose whiteboard for sequential reasoning, diagnosis and demonstrations where each step must visibly inherit the last. Avoid it for poster memory, precise engineering dimensions and four-way status systems. The proof is `Find the leak`; the second subject and token-swap audit are recorded in the task review notes.
