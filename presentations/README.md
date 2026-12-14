# StatePort slides maintained through code

Edit `deck.json`, then rebuild. `build.mjs` creates editable PowerPoint text boxes and
embedded screenshots, plus a standalone HTML presentation with all assets included. This
is a local JavaScript CLI workflow with no hosted API, accounts, subscriptions, or
third-party runtime scripts. Source screenshots come from `../assets/media/` in this
repository.

## Build

Install Node.js and a local `pptxgenjs` package (or set `RUNTIME_NODE_MODULES` to your
local `node_modules` directory), then run `build.mjs` into an output directory outside
this repository:

```bash
export RUNTIME_NODE_MODULES="/path/to/node_modules"
node presentations/build.mjs presentations/deck.json /tmp/stateport-slides-out
```

Use a fresh output directory for each revision: finalization refuses to overwrite an
existing final PPTX. Keep generated outputs outside the public site tree. The output
folder contains `stateport-introduction.pptx` and `stateport-introduction.html`. Open the
HTML directly in a browser without build tools or credentials. The PPTX requires a
compatible presentation viewer (DejaVu Sans is the configured font; another machine may
substitute it if unavailable).

## Present and control

Browser presentation controls: Previous/Next buttons, arrow keys, Page Up/Down, Home/End,
Show all, and Fullscreen. Without JavaScript, all slides remain readable. Programmatic
browser API (zero-based slide index):

```js
window.stateportDeck.go(2);
window.stateportDeck.next();
window.stateportDeck.previous();
window.stateportDeck.index;
window.stateportDeck.count;
```

Fullscreen uses the browser's [Fullscreen API](https://developer.mozilla.org/en-US/docs/Web/API/Fullscreen_API)
and may require a user gesture. Speaker notes record the current evidence limits.

## Edit an existing PowerPoint on a copy

`edit.mjs` is a narrow title-edit experiment for tested decks. It checks the existing
title and resulting title and does not promise arbitrary layout editing. Keep its output
as a candidate until rendered and compared:

```bash
node presentations/edit.mjs original.pptx new-candidate.pptx 1 'Old title' 'New title'
```

To inspect exported slides visually, convert the PPTX to PDF with headless LibreOffice:

```bash
soffice --headless --convert-to pdf --outdir /tmp/slides-preview /tmp/stateport-slides-out/stateport-introduction.pptx
```

## Tested results and limits

- Five-slide source-first deck (`deck.json` -> `build.mjs`): package, geometry, and font
  checks passed, and all five slides rendered cleanly in headless LibreOffice. Text
  remains editable, screenshots stay separate images, and speaker notes survive export.
- Browser playback passed keyboard, button, API, fullscreen, and no-JavaScript
  readability checks.
- **Existing-deck round-trip is lossy.** In an experiment copying and title-editing an
  existing 28-slide deck, rendered comparison showed missing arrow connectors and minor
  shape-count changes (325 to 311), and note-page numbering disappeared.
- Links, animation, audio/video, charts, SmartArt, and rendering in Microsoft PowerPoint
  were **not tested**; headless LibreOffice rendering is a separate compatibility claim.

Use source-first rebuilds (`deck.json` -> `build.mjs`) for this deck, and keep originals
before experimenting with round-trip edits. Microsoft's
[PresentationML structure guide](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document)
explains why slides, relationships, masters, layouts, and notes need separate checks.
