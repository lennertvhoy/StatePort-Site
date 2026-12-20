"""Check the published Linux commands against an inert copy of the ZIP layout."""

from hashlib import sha256
from html import unescape
from pathlib import Path
import re
import shlex
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


GUIDE = Path(__file__).resolve().parents[1] / "docs" / "layer9-preview.html"
ARCHIVE = "StatePort-Layer9-Linux.zip"
FOLDER = "StatePort-Layer9"
LAUNCHER = "stateport-linux.pyz"


def release(folder, fault):
    data = b"placeholder"
    zip_path = folder / ARCHIVE
    with ZipFile(zip_path, "w") as archive:
        archive.writestr(f"{FOLDER}/{LAUNCHER}", data + (b"x" if fault == "inner" else b""))
        archive.writestr(f"{FOLDER}/SHA256SUMS", f"{sha256(data).hexdigest()}  {LAUNCHER}\n")
    (folder / "SHA256SUMS").write_text(
        f"{sha256(zip_path.read_bytes()).hexdigest()}  {ARCHIVE}\n"
        f"{'0' * 64}  StatePort-Layer9-Windows.zip\n"
    )
    if fault == "outer":
        with zip_path.open("ab") as stream:
            stream.write(b"x")


class QuickstartTests(unittest.TestCase):
    def setUp(self):
        self.html = unescape(GUIDE.read_text(encoding="utf-8"))

    def test_linux_sequence(self):
        section = self.html.split('id="install-linux"', 1)[1].split('id="install-windows"', 1)[0]
        block = re.search(r"<pre><code>(.*?)</code></pre>", section, re.S)
        self.assertIsNotNone(block)
        self.assertEqual([shlex.split(step) for step in block[1].split("&&")], [
            ["sha256sum", "--check", "--ignore-missing", "SHA256SUMS"],
            ["unzip", ARCHIVE],
            ["cd", FOLDER],
            ["sha256sum", "--check", "SHA256SUMS"],
            ["python3", "-IB", LAUNCHER, "$HOME/stateport-layer9", "--port", "21780"],
        ])

    def test_service_lifecycle(self):
        section = self.html.split('id="pause-restart"', 1)[1].split("</ul>", 1)[0]
        for action in ("stop", "start"):
            self.assertIn(f'<code>"$HOME/stateport-layer9/stateport" {action}</code>', section)
        self.assertNotIn("Ctrl+C", section)

    @unittest.skipUnless(shutil.which("sha256sum") and shutil.which("unzip"), "Linux setup tools required")
    def test_linux_download_alone_and_corruption(self):
        # Use fixed arguments and a synthetic archive. Never execute commands from HTML.
        for fault in (None, "outer", "inner"):
            with self.subTest(fault=fault), TemporaryDirectory() as tmp:
                root = Path(tmp)
                release(root, fault)
                outer = subprocess.run(
                    ["sha256sum", "--check", "--ignore-missing", "SHA256SUMS"],
                    cwd=root, capture_output=True,
                )
                self.assertEqual(outer.returncode == 0, fault != "outer")
                if outer.returncode:
                    continue
                subprocess.run(["unzip", "-q", ARCHIVE], cwd=root, check=True)
                self.assertTrue((root / FOLDER / LAUNCHER).is_file())
                inner = subprocess.run(
                    ["sha256sum", "--check", "SHA256SUMS"], cwd=root / FOLDER, capture_output=True,
                )
                self.assertEqual(inner.returncode == 0, fault != "inner")
