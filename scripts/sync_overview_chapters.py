"""Generate the static homepage timestamps from the player's chapter data."""

from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / "assets/media/stateport-overview-chapters.json"


def sync(page, chapters):
    """Preserve the spoken transcript while synchronizing both sets of labels."""
    if page.count('data-chapter-start="') != len(chapters):
        raise ValueError("Update the homepage chapter list to match the recording")
    for chapter in chapters:
        start = chapter["start"]
        title = re.escape(escape(chapter["title"]))
        minutes, seconds = divmod(int(start), 60)
        label = f"{minutes}:{seconds:02d}"
        button = (r'data-chapter-start="[\d.]+"([^>]*><span class="audio-chapter-time">)'
                  r'\d+:\d+(?=</span><span class="audio-chapter-title">' + title + r'</span>)')
        transcript = r'<strong>\d+:\d+(?= · ' + title + r'\.</strong>)'
        page, count = re.subn(button, f'data-chapter-start="{start:.2f}"' + r'\g<1>' + label, page)
        page, headings = re.subn(transcript, "<strong>" + label, page)
        if count != 1 or headings != 1:
            raise ValueError(f"Expected one control and one transcript heading for {chapter['title']}")
    return page


if __name__ == "__main__":
    path = ROOT / "index.html"
    data = json.loads(CHAPTERS.read_text(encoding="utf-8"))
    path.write_text(sync(path.read_text(encoding="utf-8"), data["chapters"]), encoding="utf-8")
