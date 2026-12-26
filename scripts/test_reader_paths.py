"""Protect the published reader journeys without running an installer."""

from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import unittest

from sync_overview_chapters import CHAPTERS, ROOT, sync


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class ReaderPaths(unittest.TestCase):
    def test_readme_has_one_copy_of_each_step(self):
        text = read("README.md")
        for phrase in ("Before extracting a ZIP", "Ask for a spelling correction",
                       "In a second terminal", "--bind 127.0.0.1"):
            self.assertEqual(text.count(phrase), 1, phrase)
        self.assertIn("python3 -m http.server 4173 --bind 127.0.0.1\n", text)

    def test_release_history_and_scripted_actions(self):
        homepage = read("index.html")
        self.assertNotIn("New in <code>0.1.0-alpha.41</code>", homepage)
        self.assertIn("Included since Alpha.40", homepage)
        guide = read("docs/everyday-work.html")
        for route in ("study-state.html#try-sample", "../catalog/#local-install", "templates.html"):
            self.assertIn(f'href="{route}"', guide.split('id="agent-actions"')[0])
        self.assertIn("Scripted changes", guide)
        self.assertNotIn("Every application offers two kinds", guide)

    def test_slides_distinguish_screenshot_date_from_release(self):
        deck = json.loads(read("presentations/deck.json"))
        self.assertEqual(deck["sampleDate"], "20 December 2026")
        self.assertIn("0.1.0-alpha.41", deck["slides"][-1]["note"])
        self.assertNotIn("digests pending", json.dumps(deck))
        generator = read("presentations/build.mjs")
        self.assertEqual(generator.count("data.sampleDate"), 2)
        self.assertNotIn("5 September 2026", generator)

    def test_current_recovery_and_data_boundaries_come_first(self):
        updates = read("docs/updates.html")
        self.assertLess(updates.index('id="restore-a-separate-instance"'), updates.index('id="alpha26"'))
        models = read("docs/models.html")
        self.assertLess(models.index("Disabling file tools"), models.index('id="provider-setup"'))
        self.assertIn('href="models.html#keep-up"', read("docs/reference.html"))
        for path in ("docs/templates.html", "download/technical-release-files.html"):
            self.assertIn("5c1e0384", read(path))

    def test_chapter_labels_and_seek_targets(self):
        page = read("index.html")
        chapters = json.loads(CHAPTERS.read_text())["chapters"]
        self.assertEqual(sync(page, chapters), page)
        wrong = page.replace("0:58", "1:03").replace('start="58.44"', 'start="63.00"')
        self.assertNotEqual(wrong, page)
        self.assertEqual(sync(wrong, chapters), page)
        with self.assertRaises(ValueError):
            sync(page, chapters[:-1])

    def test_signed_list_before_native_shortcuts(self):
        page = read("download/index.html")
        # Hash the trusted key before verifying the list, then hash the archive.
        for key_check in ("sha256sum stateport-alpha-2026-08-cosign.pub",
                          r"Get-FileHash .\stateport-alpha-2026-08-cosign.pub"):
            self.assertLess(page.index(key_check), page.index("cosign verify-blob"))
        self.assertIn("does not provide an independent identity check", page)
        for os, script, check in (
            ("linux", "install-linux.sh", "sha256sum --check"),
            ("windows", "install-windows.ps1", r"Get-FileHash -Algorithm SHA256 .\StatePort-0.1.0-alpha.41-Windows.zip"),
        ):
            with self.subTest(os=os):
                section = page.split(f'<section id="{os}"', 1)[1].split("</section>", 1)[0]
                self.assertLess(page.index("cosign verify-blob"), page.index(check))
                self.assertLess(section.index('href="#verify"'), section.index(script))
                self.assertIn("only if Cosign is installed", section)
                self.assertIn("0.1.0-alpha.41", read("download/" + script))
        self.assertIn("http://127.0.0.1:8080/health", page)
        self.assertIn("systemctl --user status stateport-web.service", page)

    def test_script_fingerprints_and_order(self):
        page = unescape(read("download/index.html"))
        self.assertNotIn("| bash", page)
        self.assertNotIn("| iex", page)
        for script in (ROOT / "download").glob("install-*"):
            fingerprint = sha256(script.read_bytes()).hexdigest()
            launch = ("powershell.exe -NoProfile -File .\\" if script.suffix == ".ps1" else "bash ./") + script.name
            self.assertLess(page.index(fingerprint), page.index(launch))

    def test_old_route_is_labelled_and_never_executed_without_check(self):
        old = (ROOT / "download/0.1.0-alpha.26/bootstrap.sh").read_bytes()
        self.assertEqual(old, (ROOT / "download/install.sh").read_bytes())
        self.assertIn(b'STATEPORT_VERSION="0.1.0-alpha.26"', old)
        expected = sha256(old).hexdigest()
        for name in ("docs/updates.html", "docs/getting-started.html", "download/index.html"):
            page = unescape(read(name))
            self.assertNotIn("StatePort-Site/download/install.sh)", page)
            if name.startswith("docs/"):
                current, archive = page.split('<details id="alpha26">', 1)
                self.assertNotIn("stateport-alpha.26.sh", current)
                blocks = [b for b in re.findall(r"<pre><code>(.*?)</code>\s*</pre>", archive, re.S)
                          if "bash ./stateport-alpha.26.sh" in b]
                self.assertEqual(len(blocks), 2)
                for block in blocks:
                    self.assertIn(expected + "  stateport-alpha.26.sh' | sha256sum --check - &&\n", block)
                    self.assertLess(block.index(expected), block.index("bash ./stateport-alpha.26.sh"))

    def test_scripted_sample_and_review(self):
        for name in ("docs/index.html", "docs/getting-started.html"):
            self.assertIn('href="study-state.html#try-sample"', read(name))
        study = read("docs/study-state.html")
        self.assertLess(study.index('id="try-sample"'), study.index('id="watch"'))
        modes = read("docs/reference.html").split('id="does-chat-save-state"', 1)[1]
        for mode in ("none", "read", "edit"):
            self.assertIn(f"<code>{mode}</code>", modes)
        self.assertNotIn("never runs tools", modes)
        self.assertIn("Automatic write-back", read("docs/security-and-privacy.html"))

    def test_comparison_example_reveals_a_loss(self):
        page = unescape(read("docs/everyday-work.html"))
        examples = re.findall(r"<pre><code>(\{.*?\})</code></pre>", page)
        old, new = map(json.loads, examples[:2])
        self.assertEqual(sorted(old.values()), sorted(new.values()))
        self.assertEqual([k for k in old if old[k] == "caught" and new[k] == "missed"], ["archive"])
        self.assertIn('verdict in ("CLEAN", "GAINED") else 1', page)
        self.assertLess(page.index("uv pip install --require-hashes"), page.index("./stateport check-diff restore-demo\n"))
