"""Cross-check the benchmark editions and the two public download lists."""

from html import unescape
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "stateport-empirical-benchmark-v1.0.html"


class PublicBenchmarkTests(unittest.TestCase):
    def test_analysis_steps_match(self):
        markdown = PAPER.with_suffix(".md").read_text(encoding="utf-8")
        html = PAPER.read_text(encoding="utf-8")
        commands = markdown.split("```bash\n", 1)[1].split("\n```", 1)[0]
        self.assertIn(f"<code>{commands}</code>", unescape(html))
        self.assertEqual(commands.splitlines(), [
            "git clone https://github.com/lennertvhoy/stateport-scaffolding-bench.git",
            "cd stateport-scaffolding-bench",
            "python3 -m venv .venv",
            ".venv/bin/python -m pip install numpy matplotlib",
            ".venv/bin/python scripts/reproduce.py",
        ])
        for edition in (markdown, html):
            self.assertIn("results/reproduced/", edition)
            self.assertNotIn("316 live GUI", edition)

    def test_release_file_cards_match(self):
        def cards(filename):
            text = (ROOT / "download" / filename).read_text(encoding="utf-8")
            return re.findall(
                r'<span class="sp-dl-name">(StatePort-[^<]+)</span>\s*'
                r'<span class="sp-dl-desc">([\d,]+) bytes[^\n]*?<code>([0-9a-f]{64})</code>',
                text,
            )

        downloads = cards("index.html")
        self.assertEqual(len(downloads), 3)
        self.assertCountEqual(downloads, cards("technical-release-files.html"))
