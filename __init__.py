"""Copy the raw HTML of every field of a note to the clipboard, for pasting into an LLM.

Works in the reviewer, the Browser (current selection, multiple notes allowed),
and the Add / Edit Current windows. Shortcut is configurable in config.json.
"""

from __future__ import annotations

from collections.abc import Sequence

from anki.notes import Note
from aqt import gui_hooks, mw
from aqt.browser import Browser
from aqt.editor import Editor, EditorMode
from aqt.qt import QAction, QApplication, QKeySequence, QMenu
from aqt.reviewer import Reviewer
from aqt.utils import tooltip

ACTION_LABEL = "Copy Note HTML"


def shortcut() -> str:
    config = mw.addonManager.getConfig(__name__) or {}
    return config.get("shortcut", "Ctrl+Alt+C")


def format_note(note: Note) -> str:
    col = note.col
    lines = [f"Note type: {note.note_type()['name']}"]
    if decks := sorted({col.decks.name(c.current_deck_id()) for c in note.cards()}):
        lines.append(f"Deck: {', '.join(decks)}")
    if note.tags:
        lines.append(f"Tags: {' '.join(note.tags)}")
    if note.id:
        lines.append(f"Note ID: {note.id}")
    for name, value in note.items():
        lines += ["", f"## {name}", value]
    return "\n".join(lines)


def copy_notes(notes: Sequence[Note]) -> None:
    if not notes:
        tooltip("No note to copy.")
        return
    text = "\n\n---\n\n".join(format_note(note) for note in notes)
    QApplication.clipboard().setText(text)
    noun = "note" if len(notes) == 1 else f"{len(notes)} notes"
    tooltip(f"Copied {noun} ({len(text):,} chars)")


# Reviewer


def copy_from_reviewer() -> None:
    if card := mw.reviewer.card:
        copy_notes([card.note()])


def on_state_shortcuts(state: str, shortcuts: list) -> None:
    if state == "review":
        shortcuts.append((shortcut(), copy_from_reviewer))


def on_reviewer_menu(reviewer: Reviewer, menu: QMenu) -> None:
    menu.addSeparator()
    menu.addAction(ACTION_LABEL, copy_from_reviewer)


# Browser


def copy_from_browser(browser: Browser) -> None:
    def copy() -> None:
        # Prefer the editor's in-memory note so just-typed edits are included.
        current = browser.editor.note
        copy_notes(
            [
                current if current and current.id == nid else mw.col.get_note(nid)
                for nid in browser.selected_notes()
            ]
        )

    browser.editor.call_after_note_saved(copy)


def on_browser_menus(browser: Browser) -> None:
    # Adding to the Notes menu also puts it in the table's right-click menu.
    action = QAction(ACTION_LABEL, browser)
    action.setShortcut(QKeySequence(shortcut()))
    action.triggered.connect(lambda: copy_from_browser(browser))
    browser.form.menu_Notes.addSeparator()
    browser.form.menu_Notes.addAction(action)


# Add / Edit Current windows


def on_editor_shortcuts(shortcuts: list[tuple], editor: Editor) -> None:
    # The Browser's editor is covered by the menu action; registering the same
    # key twice in one window would make Qt treat it as ambiguous.
    if editor.editorMode == EditorMode.BROWSER:
        return

    def copy() -> None:
        editor.call_after_note_saved(lambda: copy_notes([editor.note] if editor.note else []))

    shortcuts.append((shortcut(), copy, True))


gui_hooks.state_shortcuts_will_change.append(on_state_shortcuts)
gui_hooks.reviewer_will_show_context_menu.append(on_reviewer_menu)
gui_hooks.browser_menus_did_init.append(on_browser_menus)
gui_hooks.editor_did_init_shortcuts.append(on_editor_shortcuts)
