# A five-slide introduction to StatePort

StatePort is a local browser application for reviewing proposed changes to files.
These slides show students and project owners how to start a study activity, check
the receipt and save a reflection without a model account.

The screenshots in `assets/media/` were published on 20 December 2026. They show
an earlier build. The [Alpha.41 release record](https://lennertvhoy.github.io/StatePort-Site/releases/)
covers the signed checksum list, native Windows without Linux sandboxing and the
remaining gaps in testing. A restart in the earlier walkthrough does not establish
recovery after a power loss.

## Build from the source files

Edit `presentations/deck.json` and rebuild to update both the standalone browser
presentation and the editable PowerPoint file. The browser presentation embeds
its images and needs no account. PowerPoint or another compatible viewer is
needed for the slide file. Install DejaVu Sans to preserve the typeface.

The build runs locally. It requires Git, Bash, Node.js 24 and an existing
presentation runtime with the `@oai/artifact-tool` package and Python environment.
It also requires the Presentations skill with its package and layout validators.
These dependencies are supplied separately from this repository. A standalone
Node.js installation is insufficient. The steps below use Linux and ask for
both installed directories. Set the runtime directory to the folder containing
`dependencies` and the skill directory to the folder containing `container_tools`.

```bash
git clone https://github.com/lennertvhoy/StatePort-Site.git
cd StatePort-Site
read -r -p "Presentation runtime directory > " RUNTIME_ROOT
read -r -p "Presentations skill directory > " PRESENTATIONS_SKILL
export RUNTIME_ROOT PRESENTATIONS_SKILL
export PATH="$RUNTIME_ROOT/dependencies/node/bin:$PATH"
workspace=$(mktemp -d)
node presentations/build.mjs presentations/deck.json "$workspace"
```

Open `stateport-introduction.html` or `stateport-introduction.pptx` inside the
printed `output` folder. Use a fresh workspace for every build. The validator
refuses to overwrite a final slide file. Keep generated files outside the site.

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
soffice --headless --convert-to pdf --outdir "$workspace" "$workspace/output/stateport-introduction.pptx"
```

## Earlier tests and limits

These observations describe the original build workflow. Verify new exports separately.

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
