# Copy Note HTML

An Anki add-on that copies every field of a note, as raw HTML, to the clipboard,
so you can paste the whole note into an LLM chat.

Press **Cmd+Option+C** (Ctrl+Alt+C on Windows/Linux) in:

- **Reviewer**: copies the note being studied (also in the "More" menu).
- **Browser**: copies the selected note, or all selected notes (also under Notes and in the right-click menu).
- **Add / Edit Current**: copies the note being edited, including unsaved changes.

## Output

```
Note type: Basic
Deck: Bio::Cells
Tags: bio cells
Note ID: 1792702010104

## Front
What does the <b>mitochondria</b> do?

## Back
<div>Makes ATP</div><img src="cell.png">
```

Multiple notes are separated by `---`.

## Install

Clone or symlink this folder into Anki's add-ons folder and restart Anki:

```
git clone https://github.com/mjohnsonnoya/anki-copy-note-html.git \
  ~/Library/Application\ Support/Anki2/addons21/copy_note_html
```

## Config

Tools → Add-ons → copy_note_html → Config. `shortcut` takes a Qt key sequence;
restart Anki after changing it.

Written for Anki 25.09.
