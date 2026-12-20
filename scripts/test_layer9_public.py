#!/usr/bin/env python3
"""Unit and fault-injection tests for scripts/verify_layer9_site.py."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

SCRIPTS = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import verify_layer9_site as v


def _make_html(
    *,
    title: str,
    body: str,
    rel_prefix: str = "",
    canonical: str,
    extra_head: str = "",
    csp: str = "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'",
) -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="{csp}">
    <meta name="description" content="Synthetic StatePort test page for offline contract checks.">
    <link rel="canonical" href="{canonical}">
    <link rel="stylesheet" href="{rel_prefix}assets/site.css">
    <link rel="stylesheet" href="{rel_prefix}assets/site-enhancements.css">
    {extra_head}
    <title>{title}</title>
  </head>
  <body>
    <a class="skip-link" href="#main">Skip to content</a>
    <header>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-navigation">Menu</button>
      <nav class="site-nav" id="site-navigation" aria-label="Primary navigation">
        <a href="{rel_prefix}docs/">Docs</a>
        <a href="{rel_prefix}download/">Download</a>
        <a href="{rel_prefix}releases/">Releases</a>
        <a href="{rel_prefix}papers/">Papers</a>
      </nav>
    </header>
    <main id="main">
      {body}
    </main>
  </body>
</html>
"""


def _write_synthetic_site(root: Path, *, include_layer9: bool = True, fix_nojs_css: bool = True) -> None:
    (root / "assets").mkdir(parents=True, exist_ok=True)
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "download").mkdir(parents=True, exist_ok=True)
    (root / "releases").mkdir(parents=True, exist_ok=True)
    (root / "papers").mkdir(parents=True, exist_ok=True)

    (root / "assets/site.css").write_text(
        """
:focus-visible { outline: 2px solid #0b132b; }
@media (max-width: 800px) {
  .site-nav { opacity: 0; visibility: hidden; pointer-events: none; }
}
""",
        encoding="utf-8",
    )
    vis_line = "  visibility: visible;\n" if fix_nojs_css else ""
    (root / "assets/site-enhancements.css").write_text(
        f"""
@media (max-width: 800px) {{
  html:not(.js) .site-nav {{
    opacity: 1;
{vis_line}    pointer-events: auto;
  }}
}}
""",
        encoding="utf-8",
    )
    (root / "assets/site.js").write_text(
        "// Offline fallback note: file:// is only a comment.\ndocument.documentElement.classList.add('js');\n",
        encoding="utf-8",
    )
    (root / "assets/icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")

    (root / "site.webmanifest").write_text(
        json.dumps(
            {
                "name": "StatePort",
                "short_name": "StatePort",
                "start_url": "./",
                "scope": "./",
                "icons": [{"src": "assets/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
            }
        ),
        encoding="utf-8",
    )

    for alpha_dir in v.IMMUTABLE_ALPHA_DIRS:
        (root / alpha_dir).mkdir(parents=True, exist_ok=True)
    for req_file in v.ALPHA26_REQUIRED_FILES:
        target = root / req_file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("fixture-bytes\n", encoding="utf-8")

    layer9_html = ""
    if include_layer9:
        links = "\n".join(f'<li><a href="{url}">{url.rsplit("/", 1)[-1]}</a></li>' for url in v.LAYER9_REQUIRED_URLS)
        layer9_html = f"""
      <section id="layer9-preview-1.1">
        <h2>Layer 9 Preview 1.1 (unsigned)</h2>
        <p>This unsigned preview supports Linux x86-64 native and Windows 11 x64 via WSL2 with Ubuntu 24.04 and systemd.</p>
        <p>Browser interface: http://127.0.0.1:21780 with loopback service ports 21790 and 21791.</p>
        <p>Signed Windows Alpha.26 is separate and does not include all features of Layer 9 Preview 1.1.</p>
        <ul>
          {links}
          <li><a href="{v.CATALOG_REPO_URL}/releases/tag/{v.CATALOG_RELEASE_TAG}">StatePort-Catalog {v.CATALOG_RELEASE_TAG}</a></li>
        </ul>
      </section>
"""

    (root / "index.html").write_text(
        _make_html(
            title="Home — StatePort",
            canonical=f"{v.PUBLIC_BASE_URL}",
            body=(
                '<h1 id="top">StatePort</h1>'
                f'<p><a href="{v.SOURCE_REPO_URL}">StatePort-Source</a> is archived read-only.</p>'
                f'<p><a href="{v.SITE_SECURITY_URL}">Report vulnerability</a></p>'
                '<p><a href="docs/#guide">Jump to docs guide</a></p>'
                '<img src="assets/icon.svg" alt="StatePort mark">'
            ),
        ),
        encoding="utf-8",
    )
    (root / "docs/index.html").write_text(
        _make_html(
            title="Docs — StatePort",
            rel_prefix="../",
            canonical=f"{v.PUBLIC_BASE_URL}docs/",
            body='<h1 id="guide">Docs</h1><p><a href="security-and-privacy.html">Security</a></p>',
        ),
        encoding="utf-8",
    )
    (root / "docs/security-and-privacy.html").write_text(
        _make_html(
            title="Security — StatePort",
            rel_prefix="../",
            canonical=f"{v.PUBLIC_BASE_URL}docs/security-and-privacy.html",
            body=f'<h1>Security</h1><p><a href="{v.SITE_SECURITY_URL}">Private advisory</a></p>',
        ),
        encoding="utf-8",
    )
    (root / "download/index.html").write_text(
        _make_html(
            title="Download — StatePort",
            rel_prefix="../",
            canonical=f"{v.PUBLIC_BASE_URL}download/",
            body=(
                '<h1>Download</h1>'
                '<section id="alpha26"><h2>Alpha.26 (signed)</h2>'
                '<p><a href="install.sh">Alpha.26 install.sh</a></p></section>'
                + layer9_html
            ),
        ),
        encoding="utf-8",
    )
    (root / "releases/index.html").write_text(
        _make_html(
            title="Releases — StatePort",
            rel_prefix="../",
            canonical=f"{v.PUBLIC_BASE_URL}releases/",
            body='<h1>Releases</h1><p>Separate Alpha.26 status.</p>',
        ),
        encoding="utf-8",
    )
    (root / "papers/index.html").write_text(
        _make_html(
            title="Papers — StatePort",
            rel_prefix="../",
            canonical=f"{v.PUBLIC_BASE_URL}papers/",
            body=(
                '<h1>Papers</h1>'
                '<p><a href="stateware-sample.html">Read paper</a> '
                '<a href="stateware-sample.md">Markdown source</a></p>'
            ),
        ),
        encoding="utf-8",
    )
    (root / "papers/stateware-sample.html").write_text(
        _make_html(
            title="Stateware Sample — StatePort",
            rel_prefix="../",
            canonical=f"{v.PUBLIC_BASE_URL}papers/stateware-sample.html",
            body='<h1>Stateware Sample</h1><p><a href="./stateware-sample.md">Markdown</a></p>',
        ),
        encoding="utf-8",
    )
    (root / "papers/stateware-sample.md").write_text(
        "# Stateware Sample\n\nSee [release status](../releases/).\n",
        encoding="utf-8",
    )
    (root / "404.html").write_text(
        _make_html(
            title="404 — StatePort",
            rel_prefix="/StatePort-Site/",
            canonical=f"{v.PUBLIC_BASE_URL}404.html",
            body='<h1>Not found</h1><p><a href="/StatePort-Site/">Home</a></p>',
        ),
        encoding="utf-8",
    )

    urls = [
        f"{v.PUBLIC_BASE_URL}",
        f"{v.PUBLIC_BASE_URL}docs/",
        f"{v.PUBLIC_BASE_URL}docs/security-and-privacy.html",
        f"{v.PUBLIC_BASE_URL}download/",
        f"{v.PUBLIC_BASE_URL}releases/",
        f"{v.PUBLIC_BASE_URL}papers/",
        f"{v.PUBLIC_BASE_URL}papers/stateware-sample.html",
    ]
    sitemap_entries = "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
    (root / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap_entries}</urlset>\n',
        encoding="utf-8",
    )


def _error_keys(report: dict) -> set[tuple[str, str]]:
    return {(f["check"], f["path"]) for f in report["findings"] if f["severity"] == "error"}


class Layer9VerifierFaultTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        _write_synthetic_site(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_clean_synthetic_site_passes_with_require_layer9(self) -> None:
        report = v.verify_site(self.root, require_layer9=True)
        self.assertTrue(report["ok"], report["findings"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["gaps"], 0)

    def test_root_absolute_subpath_missing_prefix_fails(self) -> None:
        p = self.root / "index.html"
        p.write_text(p.read_text().replace('href="docs/#guide"', 'href="/docs/#guide"'), encoding="utf-8")
        report = v.verify_site(self.root, require_layer9=True)
        self.assertIn(("subpath", "index.html"), _error_keys(report))

    def test_escaping_relative_link_fails(self) -> None:
        p = self.root / "index.html"
        p.write_text(p.read_text().replace('href="docs/#guide"', 'href="../../etc/passwd"'), encoding="utf-8")
        report = v.verify_site(self.root, require_layer9=True)
        self.assertIn(("subpath", "index.html"), _error_keys(report))

    def test_broken_internal_link_and_anchor_and_duplicate_id_fail(self) -> None:
        p = self.root / "index.html"
        text = p.read_text(encoding="utf-8")
        text = text.replace('href="docs/#guide"', 'href="docs/#missing-section"')
        text = text.replace('id="top">StatePort</h1>', 'id="top">StatePort</h1><p id="top">dup</p><a href="missing.html">x</a>')
        p.write_text(text, encoding="utf-8")
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("broken anchor #missing-section", msgs)
        self.assertIn("duplicate id attribute(s): top", msgs)
        self.assertIn("missing.html", msgs)

    def test_alpha26_missing_artifact_and_install_sh_drift_fail(self) -> None:
        (self.root / "download/0.1.0-alpha.26/release-index.json").unlink()
        (self.root / "download/install.sh").write_text("drifted\n", encoding="utf-8")
        shutil.rmtree(self.root / "download/0.1.0-alpha.16")
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("release-index.json", msgs)
        self.assertIn("does not match", msgs)
        self.assertIn("download/0.1.0-alpha.16", msgs)

    def test_missing_layer9_links_gap_vs_error(self) -> None:
        _write_synthetic_site(self.root, include_layer9=False)
        soft = v.verify_site(self.root, require_layer9=False)
        self.assertTrue(soft["ok"], soft["findings"])
        self.assertGreaterEqual(soft["gaps"], 6)

        strict = v.verify_site(self.root, require_layer9=True)
        self.assertFalse(strict["ok"])
        self.assertGreaterEqual(strict["errors"], 6)

    def test_false_layer9_signed_and_alpha26_parity_claims_fail(self) -> None:
        p = self.root / "download/index.html"
        text = p.read_text(encoding="utf-8")
        text = text.replace(
            "This unsigned preview",
            "Layer 9 Preview 1.1 is a signed release for testing. This preview",
        )
        text = text.replace(
            "Signed Windows Alpha.26 is separate and does not include all features of Layer 9 Preview 1.1.",
            "Signed Windows Alpha.26 works with all features of Layer 9 Preview 1.1.",
        )
        p.write_text(text, encoding="utf-8")
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("claims Layer 9 Preview 1.1 is signed", msgs)
        self.assertIn("claims Alpha.26 matches Layer 9 Preview 1.1 features", msgs)

    def test_papers_html_md_pair_and_md_links_checked(self) -> None:
        (self.root / "papers/stateware-sample.md").write_text(
            "# Stateware Sample\n\nSee [broken](../nope.html).\n",
            encoding="utf-8",
        )
        (self.root / "papers/orphan.html").write_text(
            _make_html(
                title="Orphan — StatePort",
                rel_prefix="../",
                canonical=f"{v.PUBLIC_BASE_URL}papers/orphan.html",
                body="<h1>Orphan</h1>",
            ),
            encoding="utf-8",
        )
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("broken Markdown link: ../nope.html", msgs)
        self.assertIn("lacks matching Markdown source: papers/orphan.md", msgs)
        self.assertIn("does not link HTML paper: orphan.html", msgs)

    def test_archive_boundaries_and_private_leaks_fail(self) -> None:
        p = self.root / "index.html"
        p.write_text(
            p.read_text(encoding="utf-8").replace(
                "is archived read-only.",
                'has <a href="https://github.com/lennertvhoy/StatePort-Source/issues">issues</a> '
                'and <a href="https://github.com/lennertvhoy/StatePort-Site/releases?draft=true">draft</a> '
                "from /home/alice/secret.",
            ),
            encoding="utf-8",
        )
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("archived StatePort-Source tracker/advisory", msgs)
        self.assertIn("draft or unavailable release resource", msgs)
        self.assertIn("local home path leak", msgs)
        self.assertIn("without stating that it is archived read-only", msgs)

    def test_remote_runtime_deps_and_permissive_csp_fail(self) -> None:
        p = self.root / "index.html"
        text = p.read_text(encoding="utf-8").replace(
            "script-src 'self'",
            "script-src 'self' https:",
        ).replace(
            "</head>",
            '<script src="https://cdn.example.invalid/app.js"></script>'
            "<style>@import url('https://fonts.googleapis.com/css2?family=Inter');</style></head>",
        )
        p.write_text(text, encoding="utf-8")
        (self.root / "assets/site.js").write_text(
            "fetch('https://analytics.example.invalid/ping');\n",
            encoding="utf-8",
        )
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("CSP directive script-src allows remote source", msgs)
        self.assertIn("remote runtime dependency on <script src>", msgs)
        self.assertIn("remote CSS @import in inline <style>", msgs)
        self.assertIn("JS file initiates remote runtime request", msgs)

    def test_nojs_mobile_nav_missing_visibility_visible_fails(self) -> None:
        _write_synthetic_site(self.root, include_layer9=True, fix_nojs_css=False)
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("omits 'visibility: visible'", msgs)

    def test_metadata_and_accessibility_faults_fail(self) -> None:
        p = self.root / "docs/index.html"
        p.write_text(
            p.read_text(encoding="utf-8")
            .replace("Docs — StatePort", "Home — StatePort")
            .replace(
                '<h1 id="guide">Docs</h1>',
                '<h1 id="guide">Docs</h1><h3>Skipped</h3><img src="../assets/icon.svg">'
                '<a href="https://example.com" target="_blank">ext</a>',
            ),
            encoding="utf-8",
        )
        report = v.verify_site(self.root, require_layer9=True)
        msgs = " ".join(f["message"] for f in report["findings"] if f["severity"] == "error")
        self.assertIn("duplicate <title>", msgs)
        self.assertIn("heading level skips from h1 to h3", msgs)
        self.assertIn("<img> missing alt attribute", msgs)
        self.assertIn("target=_blank link missing rel=noopener", msgs)

    def test_subpath_http_server_mounts_project_subpath_and_blocks_outside(self) -> None:
        server, _thread, base_url = v._start_local_server(self.root)
        try:
            with urllib.request.urlopen(base_url, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn(b"StatePort", resp.read())
            outside_url = base_url.replace(v.PROJECT_SUBPATH, "/index.html")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(outside_url, timeout=5)
            try:
                self.assertEqual(ctx.exception.code, 404)
            finally:
                ctx.exception.close()
        finally:
            server.shutdown()
            server.server_close()

    def test_render_skip_and_require_render_behavior_when_playwright_missing(self) -> None:
        with patch.object(v, "detect_playwright_backend", return_value=(None, "/usr/bin/chromium")):
            skipped = v.verify_site(self.root, require_layer9=True, render=True)
            self.assertTrue(skipped["ok"])
            self.assertEqual(skipped["skips"], 1)

            required = v.verify_site(self.root, require_layer9=True, require_render=True)
            self.assertFalse(required["ok"])
            self.assertEqual(required["errors"], 1)


class CurrentRepositoryContractTests(unittest.TestCase):
    def test_current_repo_preserves_alpha26_papers_links_and_boundaries(self) -> None:
        report = v.verify_site(REPO_ROOT, require_layer9=False)
        self.assertGreaterEqual(report["pages_checked"], 1)
        unexpected = [
            f
            for f in report["findings"]
            if f["severity"] == "error" and f["check"] != "no_js"
        ]
        self.assertEqual(unexpected, [], unexpected)

    def test_cli_json_output_is_well_formed(self) -> None:
        report = v.verify_site(REPO_ROOT, require_layer9=False)
        payload = json.loads(json.dumps(report))
        for key in ("root", "pages_checked", "errors", "gaps", "skips", "ok", "findings", "render_summary"):
            self.assertIn(key, payload)


if __name__ == "__main__":
    unittest.main()
