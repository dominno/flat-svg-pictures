# Pictures of a system

How to explain a software system, a process or a set of rules with drawn objects instead of boxes and arrows, and
how to keep a whole set of such pictures consistent while the system changes. Lessons from drawing a large
architecture atlas (about forty views, from a one-screen overview down to single modules) and the screens of an
operator panel in this style.

## 1. One sentence, then the actors

Write the mechanism in one sentence before you open a canvas: *what moves where, and what decides?*

> "A change travels from the worker into an isolated runner, which re-runs the checks and stamps a receipt that the
> core accepts."

Then pick 3 to 6 actors from the sentence. Each is a physical object doing something, not a box with a name. If the
sentence has no verb you can draw (travels, stamps, refuses, waits, locks), the picture will not move either: find
the verb first.

## 2. A dictionary of metaphors

Pick metaphors that already mean the right thing to people who never read the documentation. Once a concept has an
object, every picture of the set uses that object for it, and no other concept borrows it.

| Concept | Object | Why it reads |
|---|---|---|
| unit of work, a task, a message | crate, parcel, envelope | it travels and can be opened |
| queue, backlog | conveyor with items on it | order is visible, the next item is obvious |
| worker, agent, executor | small robot (one identity colour per kind) | does things, has a face to show its state |
| check that can refuse | gate, barrier, turnstile | open or closed, nothing in between |
| inspection, test, scan | magnifier over a plate, scanner beam | something is looked at, then judged |
| evidence, receipt, signed record | stamped document, receipt on a spike | the stamp shows who vouched for it |
| approval by a person | a hand or a face on a phone, then a stamp | the human step is visible and separate |
| protected store | vault, safe | heavy, closed, has one way in |
| secret, credential | key | one key opens one thing |
| lock, exclusive lease | padlock | locked or open |
| isolation, sandbox | sealed chamber, glass bell jar | you can see in, nothing gets out |
| database, store of records | drum cylinder, filing drawers | the shape most readers already know |
| cache | shelf with boxes near the worker | close at hand, may be stale |
| service on another host | cloud on a post, or a building | "not here" |
| router, dispatcher | signpost with boards | the choice is a direction |
| limit, budget, quota | gauge with a needle, coins in a row | how full, how close to the end |
| alert | bell, lamp | heard or seen, not read |
| delay, timeout, waiting | hourglass, clock | time passes visibly |
| retry | the same item going round once more on a loop track | the second pass is drawn |
| rollback, recovery | rewind sign, an item going back along the belt | direction reversed |
| state of a thing | lamp on the object, plus a word beside it | lit = live; a sign tells which state |
| stale, unknown | grey body on hatching | not green, not red: not known |
| network between devices | a cable or a road between places, with a tunnel for a private network | where data may pass |
| configuration, rules | tablet, printed sheet pinned on a board | read, not changed while working |

Draw what is missing. A picture that needs a "canary release" gets a canary, not a coloured box.

## 3. One vocabulary for the whole set

A set of pictures (an overview, then a picture per module, then pictures of flows) is read as one world. The reader
learns an object once and then recognises it everywhere.

- **One concept, one object, in every view.** Keep a single list (a JSON model, a table) from concept to catalogue
  object and draw every view from it. Inconsistency between views is what readers notice first.
- **One scale per class per view, the same class height across views** (`data-class`, `data-s`, `scale-check`).
  A robot that is twice the size of the robot on the previous page reads as a different robot.
- **Zoom by drilling down, not by shrinking.** The overview shows 8 to 12 objects big enough to read; each of them
  links to its own picture where its parts are drawn at the same class height.
- **A region per concept.** Give the group of each actor an id (for example `n-<concept>`) and each connection an id
  (`e-<from>-<to>`). A viewer page can then make regions clickable, show a popover, and a check can prove that every
  concept of the model is on the picture and nothing else is.

## 4. Text: captions only, short, translatable

- Live text only in `<g class="captions">`: a title of at most 4 words, captions of at most 4 words, about 12 words
  in all. Nothing inside an object.
- **Leave room for longer words.** A caption that fits today overflows when a name grows (a longer host name, a
  translated word). Size the caption box for about 1.5 times the current length, and look again after every rename.
- **Translate by table, never by hand.** Keep every caption of every picture in one table from the source language
  to each target language, render one picture per language from it, and make a missing entry fail the build. Text
  that is not in the table cannot ship.
- Numbers and identifiers stay as they are in every language.

## 5. A story, not decoration

Motion says "this is alive now". The most useful motion in a system picture is one story per picture:

1. **One token travels** along one route through the stations (a crate, an envelope).
2. **Each station answers when the token arrives**: the gate lifts, the stamp presses, the lamp lights, the robot
   bobs. Before and after its moment, the station is still. This is what makes a picture readable while it moves:
   one thing happens at a time, in reading order.
3. **Frame 0 tells the whole story.** With motion off, every station shows its reaction (the stamp mark is on the
   document, the lamp is lit), so a printed copy or a thumbnail explains the same thing.
4. **Labels never move.** Only bodies and tokens move; captions stay where they were read.
5. **At most 2 to 3 things move at once.** A picture where everything moves reads as noise; a picture where nothing
   moves reads as dead. If reviewers say "nothing happens", add the travelling token, not more spinning parts.

`fsp timeline` writes exactly this: arrival times from distances, one reaction class per station, a seamless loop
and the reduced-motion rule. See [animation](animation.md#the-story-timeline).

## 6. Budgets

- **Objects per view.** Renderers and readers both have limits: plan 8 to 12 catalogue objects per view. A detailed
  object costs many shapes; a moving belt with turning rollers costs many more. When a view is over budget, split it
  into an overview and a detail view rather than shrinking objects.
- **Moving things per view:** 2 to 3 at once (above).
- **Words per view:** about 12.
- **Colours with meaning:** sign hues only for state. A red or green body reads as an error or as "all fine".

## 7. Keep the set true while the system changes

A picture of a system goes out of date silently. Treat it like generated code:

- **Keep the generator, not only the SVG.** Each view is rebuilt from its source (a script, a scene file, a
  timeline spec) and its inputs (tokens, the concept model).
- **Record digests.** `fsp digest <folder> --write` records the inputs and outputs; a later `fsp digest <folder>`
  says CURRENT, or which input changed. A view may be declared stale on purpose, with a note, until it is redrawn;
  an undeclared stale view fails.
- **When a concept changes, update every picture that shows it**, and the pages that show the same thing in another
  form (a screen mockup, a diagram). List the views that contain the concept before you start.
- **Look at a consistency sheet.** Put the same object from every view side by side on one page (`fsp sheet`); a
  drifted copy stands out at once.

## 8. Review like a stranger

Before you show a set to the people who will read it:

1. Capture frame 0 and the arrival moments (`fsp capture --at`), and read the PNGs yourself.
2. Ask someone who has not seen the source (or a separate agent that sees only the PNGs) one question per picture:
   *what moves where, and what decides?* If the answer differs from your sentence in step 1, the picture is wrong,
   not the reader.
3. Click every region in the viewer: each opens what it should.

## Where pictures do not belong

Decision forms, tables of evidence, cost tables and queues the reader must act on stay as text and tables. A picture
next to them may show the state at a glance, but the state is always also a word: the picture is never its only
carrier. See [style](style.md#where-pictures-help-and-where-they-do-not).
