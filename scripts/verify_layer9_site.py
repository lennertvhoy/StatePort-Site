#!/usr/bin/env python3
"""Independent offline and optional Playwright verification for StatePort-Site.

Checks the static site against the GitHub Pages project subpath, anchors,
internal HTML/CSS/Markdown links, papers (HTML + Markdown), archive boundaries,
absence of remote runtime dependencies, separate immutable Alpha.26 downloads,
Layer 9 Preview 1.1 direct release contract, and CSS no-JS usability.

Rendered Playwright checks are optional and run only with an existing
Playwright installation (Python ``playwright`` or Node ``PLAYWRIGHT_MODULE``)
and an existing Chromium binary (``CHROMIUM_BIN`` or system ``PATH``).
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
from functools import partial
import hashlib
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from typing import Any
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


REPO_ROOT = Path(__file__).resolve().parents[1]
PROJECT_SUBPATH = "/StatePort-Site/"
PUBLIC_ORIGIN = "https://lennertvhoy.github.io"
PUBLIC_BASE_URL = f"{PUBLIC_ORIGIN}{PROJECT_SUBPATH}"

LAYER9_TAG = "layer9-preview-1.1"
LAYER9_RELEASE_PREFIX = (
    f"https://github.com/lennertvhoy/StatePort-Site/releases/download/{LAYER9_TAG}/"
)
LAYER9_REQUIRED_URLS = (
    f"{LAYER9_RELEASE_PREFIX}StatePort-Layer9-Linux.zip",
    f"{LAYER9_RELEASE_PREFIX}StatePort-Layer9-Windows.zip",
    f"{LAYER9_RELEASE_PREFIX}SHA256SUMS",
    f"{LAYER9_RELEASE_PREFIX}StatePort-Layer9-Source.bundle",
)
CATALOG_REPO_URL = "https://github.com/lennertvhoy/StatePort-Catalog"
CATALOG_RELEASE_TAG = "v1.0.0"

SOURCE_REPO_URL = "https://github.com/lennertvhoy/StatePort-Source"
SITE_ISSUES_URL = "https://github.com/lennertvhoy/StatePort-Site/issues"
SITE_SECURITY_URL = "https://github.com/lennertvhoy/StatePort-Site/security/advisories/new"

IMMUTABLE_ALPHA_DIRS = (
    "download/0.1.0-alpha.2",
    "download/0.1.0-alpha.3",
    "download/0.1.0-alpha.5",
    "download/0.1.0-alpha.6",
    "download/0.1.0-alpha.7",
    "download/0.1.0-alpha.10",
    "download/0.1.0-alpha.11",
    "download/0.1.0-alpha.12",
    "download/0.1.0-alpha.13",
    "download/0.1.0-alpha.15",
    "download/0.1.0-alpha.16",
    "download/0.1.0-alpha.17",
    "download/0.1.0-alpha.20",
    "download/0.1.0-alpha.21",
    "download/0.1.0-alpha.22",
    "download/0.1.0-alpha.23",
    "download/0.1.0-alpha.24",
    "download/0.1.0-alpha.25",
    "download/0.1.0-alpha.26",
)
ALPHA26_REQUIRED_FILES = (
    "download/install.sh",
    "download/0.1.0-alpha.26/bootstrap.sh",
    "download/0.1.0-alpha.26/release-index.json",
    "download/0.1.0-alpha.26/release-index.sigstore.json",
    "download/0.1.0-alpha.26/stateport-alpha-2026-08-cosign.pub",
    "download/0.1.0-alpha.26/stateport-installer",
    "download/0.1.0-alpha.26/stateport-updater",
    "download/0.1.0-alpha.26/stateport-source.tar",
    "download/0.1.0-alpha.26/stateport-podman-package-bundle.tar",
    "download/0.1.0-alpha.26/release-notes.md",
    "download/0.1.0-alpha.26/known-limitations.md",
)

LOCAL_BUILD_SOURCE_ROOTS = (
    Path("media-src/stateport-overview"),
    Path("output/ux-mission/source/stateport-overview"),
)
DEFAULT_VIEWPORTS = ((320, 800), (390, 844), (768, 1024), (1366, 900))
DEFAULT_RENDER_PAGES = (
    "index.html",
    "download/index.html",
    "releases/index.html",
    "docs/index.html",
    "docs/getting-started.html",
    "papers/index.html",
    "papers/stateware-whitepaper-public-v2.0.html",
    "papers/stateport-local-implementation-v1.0.html",
    "catalog/index.html",
    "docs/layer9-preview.html",
)

REMOTE_RUNTIME_RELS = {
    "stylesheet",
    "icon",
    "shortcut",
    "apple-touch-icon",
    "preload",
    "modulepreload",
    "manifest",
    "font",
}
TRACKING_AND_CDN_MARKERS = (
    "googletagmanager.com",
    "google-analytics.com",
    "gtag(",
    "plausible.io/js/",
    "posthog.com",
    "cdn.segment.com",
    "api.segment.io",
    "mixpanel.com",
    "clarity.ms",
    "connect.facebook.net",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "cdn.jsdelivr.net",
    "unpkg.com",
    "cdnjs.cloudflare.com",
)
DOWNLOAD_EXTENSIONS = (".zip", ".bundle", ".tar", ".tar.gz", ".tgz", ".sha256")
VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
PRIVATE_LEAK_PATTERNS = (
    ("local home path", re.compile(r"/home/[a-zA-Z0-9._-]+")),
    ("Windows user path", re.compile(r"C:\\Users\\[a-zA-Z0-9._-]+", re.IGNORECASE)),
    ("file URI", re.compile(r"file://", re.IGNORECASE)),
    ("headless desktop token", re.compile(r"\bHEADLESS-\d+\b")),
)
FORBIDDEN_ARCHIVE_URLS = re.compile(
    r"https?://github\.com/lennertvhoy/StatePort-Source/"
    r"(?:issues|pulls|discussions|security/advisories)(?:[/?#]|$)",
    re.IGNORECASE,
)
DRAFT_OR_UNAVAILABLE_URL = re.compile(
    r"(?:/releases/tag/untagged-|[?&]draft=true\b|/releases/edit/)",
    re.IGNORECASE,
)
FALSE_ALPHA26_PARITY = re.compile(
    r"(?:alpha\.?26|signed\s+windows\s+alpha\.?26)[^.!?\n]{0,120}"
    r"\b(?:all\s+features\s+of\s+layer\s*9|includes?\s+layer\s*9\s+preview|same\s+as\s+layer\s*9)",
    re.IGNORECASE,
)
FALSE_LAYER9_SIGNED = re.compile(
    r"layer\s*9(?:\s+preview\s*1(?:\.\d+)?)?[^.!?\n]{0,80}?\b(?P<neg>not\s+|never\s+|un)?signed(?:\s+(?:release|preview|download|installer|zip))?\b",
    re.IGNORECASE,
)
NEGATED_ALPHA26_PARITY = re.compile(
    r"\b(?:does\s+not|doesn't|do\s+not|not|separate\s+from|distinct\s+from|never)\b",
    re.IGNORECASE,
)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)([^'\"()]+)\1\s*\)", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(
    r"@import\s+(?:url\(\s*(['\"]?)([^'\"()]+)\1\s*\)|(['\"])([^'\"]+)\3)",
    re.IGNORECASE,
)
JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
JS_LINE_COMMENT_RE = re.compile(r"(?<!:)//[^\n]*")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


@dataclass
class Finding:
    check: str
    severity: str  # "error" | "gap" | "skip" | "info"
    path: str
    message: str


@dataclass
class PageFacts:
    rel_path: Path
    raw_html: str
    visible_text: str = ""
    lang: str | None = None
    title: str = ""
    description: str = ""
    viewport: str = ""
    csp: str = ""
    canonical: str | None = None
    manifest: str | None = None
    social: dict[str, str] = field(default_factory=dict)
    ids: set[str] = field(default_factory=set)
    duplicate_ids: set[str] = field(default_factory=set)
    anchors: set[str] = field(default_factory=set)
    main_count: int = 0
    main_ids: set[str] = field(default_factory=set)
    h1_count: int = 0
    headings: list[int] = field(default_factory=list)
    skip_links: list[str] = field(default_factory=list)
    links: list[dict[str, str]] = field(default_factory=list)
    refs: list[tuple[str, str, str, dict[str, str]]] = field(default_factory=list)
    images: list[dict[str, str]] = field(default_factory=list)
    nav_toggles: list[dict[str, str]] = field(default_factory=list)
    labels_for: set[str] = field(default_factory=set)
    controls: list[dict[str, str]] = field(default_factory=list)
    inline_scripts: list[str] = field(default_factory=list)
    inline_styles: list[str] = field(default_factory=list)
    stylesheets: list[str] = field(default_factory=list)


class SiteHTMLParser(HTMLParser):
    def __init__(self, rel_path: Path, raw_html: str) -> None:
        super().__init__(convert_charrefs=True)
        self.facts = PageFacts(rel_path=rel_path, raw_html=raw_html)
        self._in_title = False
        self._title_parts: list[str] = []
        self._script_type: str | None = None
        self._script_has_src = False
        self._script_parts: list[str] = []
        self._in_style = False
        self._style_parts: list[str] = []
        self._suppress_text_depth = 0
        self._text_parts: list[str] = []

    @staticmethod
    def _attrs_map(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        return {key.lower(): (val or "") for key, val in attrs}

    @staticmethod
    def _parse_srcset(value: str) -> list[str]:
        entries: list[str] = []
        for item in value.split(","):
            candidate = item.strip().split(None, 1)
            if candidate and candidate[0]:
                entries.append(candidate[0])
        return entries

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        values = self._attrs_map(attrs)
        elem_id = values.get("id")
        if elem_id:
            if elem_id in self.facts.ids:
                self.facts.duplicate_ids.add(elem_id)
            self.facts.ids.add(elem_id)
            self.facts.anchors.add(elem_id)

        if tag == "a":
            if values.get("name"):
                self.facts.anchors.add(values["name"])
            self.facts.links.append(values)
            classes = set(values.get("class", "").split())
            if "skip-link" in classes:
                self.facts.skip_links.append(values.get("href", ""))
            if values.get("href"):
                self.facts.refs.append((tag, "href", values["href"], values))
        elif tag == "html":
            self.facts.lang = values.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = values.get("name", "").lower()
            prop = values.get("property", "").lower()
            http_equiv = values.get("http-equiv", "").lower()
            content = values.get("content", "").strip()
            if name == "description":
                self.facts.description = content
            elif name == "viewport":
                self.facts.viewport = content
            elif http_equiv == "content-security-policy":
                self.facts.csp = content
            if prop:
                self.facts.social[prop] = content
            if name.startswith("twitter:"):
                self.facts.social[name] = content
        elif tag == "link":
            rel_tokens = {tok.lower() for tok in values.get("rel", "").split()}
            href = values.get("href", "").strip()
            if "canonical" in rel_tokens and href:
                self.facts.canonical = href
            if "manifest" in rel_tokens and href:
                self.facts.manifest = href
            if "stylesheet" in rel_tokens and href:
                self.facts.stylesheets.append(href)
            if href:
                self.facts.refs.append((tag, "href", href, values))
        elif tag == "main":
            self.facts.main_count += 1
            if elem_id:
                self.facts.main_ids.add(elem_id)
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            level = int(tag[1])
            self.facts.headings.append(level)
            if level == 1:
                self.facts.h1_count += 1
        elif tag == "img":
            self.facts.images.append(values)
            if values.get("src"):
                self.facts.refs.append((tag, "src", values["src"], values))
            if values.get("srcset"):
                for candidate in self._parse_srcset(values["srcset"]):
                    self.facts.refs.append((tag, "srcset", candidate, values))
        elif tag == "script":
            self._script_type = values.get("type", "").lower()
            self._script_has_src = bool(values.get("src"))
            self._script_parts = []
            if values.get("src"):
                self.facts.refs.append((tag, "src", values["src"], values))
        elif tag == "style":
            self._in_style = True
            self._style_parts = []
        elif tag == "area" and values.get("href"):
            self.facts.refs.append((tag, "href", values["href"], values))
        elif tag == "source":
            if values.get("src"):
                self.facts.refs.append((tag, "src", values["src"], values))
            if values.get("srcset"):
                for candidate in self._parse_srcset(values["srcset"]):
                    self.facts.refs.append((tag, "srcset", candidate, values))
        elif tag == "video":
            if values.get("src"):
                self.facts.refs.append((tag, "src", values["src"], values))
            if values.get("poster"):
                self.facts.refs.append((tag, "poster", values["poster"], values))
        elif tag in {"audio", "track", "iframe", "embed"} and values.get("src"):
            self.facts.refs.append((tag, "src", values["src"], values))
        elif tag == "object" and values.get("data"):
            self.facts.refs.append((tag, "data", values["data"], values))
        elif tag == "button" and "nav-toggle" in set(values.get("class", "").split()):
            self.facts.nav_toggles.append(values)
        elif tag == "label" and values.get("for"):
            self.facts.labels_for.add(values["for"])
        elif tag in {"input", "select", "textarea"} and values.get("type", "").lower() != "hidden":
            self.facts.controls.append(values)

        if values.get("data-chapters-src"):
            self.facts.refs.append((tag, "data-chapters-src", values["data-chapters-src"], values))

        if tag in {"script", "style"} and tag not in VOID_TAGS:
            self._suppress_text_depth += 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        elif tag == "script":
            if not self._script_has_src and self._script_type != "application/ld+json":
                joined = "".join(self._script_parts).strip()
                if joined:
                    self.facts.inline_scripts.append(joined)
            self._script_type = None
            self._script_has_src = False
            self._script_parts = []
        elif tag == "style" and self._in_style:
            joined = "".join(self._style_parts).strip()
            if joined:
                self.facts.inline_styles.append(joined)
            self._in_style = False
            self._style_parts = []
        if tag in {"script", "style"} and self._suppress_text_depth > 0:
            self._suppress_text_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)
        if self._script_type is not None and not self._script_has_src:
            self._script_parts.append(data)
        if self._in_style:
            self._style_parts.append(data)
        if self._suppress_text_depth == 0:
            self._text_parts.append(data)

    def finish(self) -> PageFacts:
        self.close()
        self.facts.title = " ".join("".join(self._title_parts).split())
        self.facts.visible_text = " ".join("".join(self._text_parts).split())
        return self.facts


def is_ignored_path(rel_path: Path) -> bool:
    if ".git" in rel_path.parts:
        return True
    return any(rel_path == root or root in rel_path.parents for root in LOCAL_BUILD_SOURCE_ROOTS)


def is_immutable_alpha_path(rel_path: Path) -> bool:
    text = rel_path.as_posix()
    return text.startswith("download/0.1.0-alpha.")


def is_external_scheme(value: str) -> bool:
    lowered = value.strip().lower()
    if lowered.startswith("//"):
        return True
    parsed = urlsplit(value.strip())
    return bool(parsed.scheme)


def resolve_local_ref(
    root: Path,
    source_rel: Path,
    ref_path: str,
) -> tuple[Path | None, str | None]:
    """Resolve a local path under the GitHub Pages project subpath.

    Returns ``(resolved_path, error_reason)``.
    """
    decoded = unquote(ref_path)
    root_resolved = root.resolve()
    if decoded.startswith("/"):
        if not decoded.startswith(PROJECT_SUBPATH) and decoded != PROJECT_SUBPATH.rstrip("/"):
            return None, f"root-absolute path missing {PROJECT_SUBPATH!r} prefix: {ref_path}"
        remainder = decoded[len(PROJECT_SUBPATH) :] if decoded.startswith(PROJECT_SUBPATH) else ""
        candidate = (root_resolved / remainder).resolve()
    else:
        candidate = (root_resolved / source_rel.parent / decoded).resolve()

    if candidate != root_resolved and root_resolved not in candidate.parents:
        return None, f"local reference escapes repository root: {ref_path}"
    if decoded.endswith("/") or (candidate.is_dir() and (candidate / "index.html").is_file()):
        candidate = candidate / "index.html"
    return candidate, None


def strip_css_comments(css: str) -> str:
    return CSS_COMMENT_RE.sub("", css)


def strip_js_comments(js: str) -> str:
    no_blocks = JS_BLOCK_COMMENT_RE.sub("", js)
    return JS_LINE_COMMENT_RE.sub("", no_blocks)


def collect_pages(root: Path) -> dict[Path, PageFacts]:
    pages: dict[Path, PageFacts] = {}
    root_resolved = root.resolve()
    for path in sorted(root_resolved.rglob("*.html")):
        rel = path.relative_to(root_resolved)
        if is_ignored_path(rel):
            continue
        raw = path.read_text(encoding="utf-8")
        parser = SiteHTMLParser(rel, raw)
        parser.feed(raw)
        pages[rel] = parser.finish()
    return pages


def _target_exists(path: Path) -> bool:
    return path.is_file() or path.is_dir()


def check_html_links_subpath_and_anchors(
    root: Path,
    pages: dict[Path, PageFacts],
) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()

    for rel, facts in pages.items():
        if facts.duplicate_ids:
            findings.append(
                Finding(
                    "anchors",
                    "error",
                    rel.as_posix(),
                    f"duplicate id attribute(s): {', '.join(sorted(facts.duplicate_ids))}",
                )
            )

        for tag, attr, raw_value, _attrs in facts.refs:
            value = raw_value.strip()
            if not value:
                continue
            if value.lower().startswith("javascript:"):
                findings.append(
                    Finding(
                        "links",
                        "error",
                        rel.as_posix(),
                        f"javascript: URL disallowed on <{tag} {attr}>: {value}",
                    )
                )
                continue
            if value.lower().startswith(("mailto:", "tel:", "data:", "blob:")):
                continue

            parsed = urlsplit(value)
            if parsed.scheme or value.startswith("//"):
                continue

            if not parsed.path:
                if parsed.fragment:
                    frag = unquote(parsed.fragment)
                    if frag not in facts.anchors:
                        findings.append(
                            Finding(
                                "anchors",
                                "error",
                                rel.as_posix(),
                                f"broken same-page anchor #{frag} on <{tag} {attr}>",
                            )
                        )
                continue

            target, err = resolve_local_ref(root_resolved, rel, parsed.path)
            if err:
                findings.append(Finding("subpath", "error", rel.as_posix(), err))
                continue
            assert target is not None

            if not _target_exists(target):
                findings.append(
                    Finding(
                        "links",
                        "error",
                        rel.as_posix(),
                        f"broken internal reference on <{tag} {attr}>: {value}",
                    )
                )
                continue

            try:
                target_rel = target.relative_to(root_resolved)
            except ValueError:
                continue

            if target.is_file() and (
                target_rel.as_posix().startswith("download/")
                or target.name == "SHA256SUMS"
                or target.name.endswith(DOWNLOAD_EXTENSIONS)
            ):
                if target.stat().st_size == 0:
                    findings.append(
                        Finding(
                            "downloads",
                            "error",
                            rel.as_posix(),
                            f"referenced download artifact is empty: {value}",
                        )
                    )

            if parsed.fragment and target_rel in pages:
                frag = unquote(parsed.fragment)
                if frag not in pages[target_rel].anchors:
                    findings.append(
                        Finding(
                            "anchors",
                            "error",
                            rel.as_posix(),
                            f"broken anchor #{frag} in {target_rel.as_posix()} (from {value})",
                        )
                    )

    return findings


def _extract_css_blocks(css: str) -> list[tuple[str, str, str]]:
    """Return list of ``(media_condition, selector, declarations)`` tuples."""
    blocks: list[tuple[str, str, str]] = []

    def walk(text: str, media: str) -> None:
        idx = 0
        length = len(text)
        while idx < length:
            brace = text.find("{", idx)
            if brace == -1:
                break
            header = text[idx:brace].strip()
            depth = 1
            cursor = brace + 1
            while cursor < length and depth > 0:
                ch = text[cursor]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                cursor += 1
            body = text[brace + 1 : cursor - 1]
            # Strip trailing declarations before a nested at-rule header.
            if ";" in header:
                header = header.rsplit(";", 1)[1].strip()
            if header.lower().startswith("@media"):
                cond = header[6:].strip()
                combined = f"{media} and {cond}" if media else cond
                walk(body, combined)
            elif header.startswith("@"):
                # Skip @keyframes/@supports details unless needed.
                if header.lower().startswith("@supports"):
                    walk(body, media)
            else:
                blocks.append((media, header, body))
            idx = cursor

    walk(css, "")
    return blocks


def _css_prop_values(declarations: str, prop: str) -> list[str]:
    pattern = re.compile(rf"(?:^|;)\s*{re.escape(prop)}\s*:\s*([^;]+)", re.IGNORECASE)
    return [m.group(1).strip().lower() for m in pattern.finditer(declarations)]


def check_css_references_and_nojs(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()
    css_files = [
        p.relative_to(root_resolved)
        for p in sorted(root_resolved.rglob("*.css"))
        if not is_ignored_path(p.relative_to(root_resolved))
    ]
    if not css_files:
        findings.append(Finding("css", "error", ".", "no CSS stylesheets found"))
        return findings

    has_media_query = False
    has_focus_rule = False
    mobile_nav_hidden_sources: list[tuple[str, str]] = []
    nojs_nav_overrides: list[tuple[str, str, str]] = []

    for rel in css_files:
        raw = (root_resolved / rel).read_text(encoding="utf-8")
        cleaned = strip_css_comments(raw)

        for match in CSS_IMPORT_RE.finditer(cleaned):
            target_ref = (match.group(2) or match.group(4) or "").strip()
            if not target_ref:
                continue
            if is_external_scheme(target_ref):
                findings.append(
                    Finding(
                        "remote_deps",
                        "error",
                        rel.as_posix(),
                        f"remote CSS @import disallowed: {target_ref}",
                    )
                )
            else:
                resolved, err = resolve_local_ref(root_resolved, rel, urlsplit(target_ref).path)
                if err:
                    findings.append(Finding("subpath", "error", rel.as_posix(), err))
                elif resolved is not None and not resolved.is_file():
                    findings.append(
                        Finding("css", "error", rel.as_posix(), f"missing CSS @import: {target_ref}")
                    )

        for match in CSS_URL_RE.finditer(cleaned):
            target_ref = match.group(2).strip()
            if not target_ref or target_ref.lower().startswith("data:") or target_ref.startswith("#"):
                continue
            if is_external_scheme(target_ref):
                findings.append(
                    Finding(
                        "remote_deps",
                        "error",
                        rel.as_posix(),
                        f"remote CSS url() disallowed: {target_ref}",
                    )
                )
            else:
                resolved, err = resolve_local_ref(root_resolved, rel, urlsplit(target_ref).path)
                if err:
                    findings.append(Finding("subpath", "error", rel.as_posix(), err))
                elif resolved is not None and not resolved.is_file():
                    findings.append(
                        Finding("css", "error", rel.as_posix(), f"missing CSS url() asset: {target_ref}")
                    )

        for media, selector, decls in _extract_css_blocks(cleaned):
            if media and "max-width" in media.lower():
                has_media_query = True
            if ":focus" in selector.lower() and any(
                val not in {"none", "0"} for val in _css_prop_values(decls, "outline")
            ):
                has_focus_rule = True

            norm_sel = " ".join(selector.lower().split())
            if not media and norm_sel in {"body", "main"}:
                if "none" in _css_prop_values(decls, "display"):
                    findings.append(
                        Finding(
                            "no_js",
                            "error",
                            rel.as_posix(),
                            f"global '{norm_sel}' rule sets display: none",
                        )
                    )
                if "0" in _css_prop_values(decls, "opacity"):
                    findings.append(
                        Finding(
                            "no_js",
                            "error",
                            rel.as_posix(),
                            f"global '{norm_sel}' rule sets opacity: 0",
                        )
                    )

            selectors = [s.strip().lower() for s in selector.split(",")]
            if media and "max-width" in media.lower():
                for sel in selectors:
                    if re.search(r"\.site-nav\b", sel) and "data-open" not in sel and ":not(.js)" not in sel and not sel.startswith(".js "):
                        if sel.endswith(".site-nav") or sel == ".site-nav":
                            if "hidden" in _css_prop_values(decls, "visibility"):
                                mobile_nav_hidden_sources.append((rel.as_posix(), media))
                    if ":not(.js)" in sel and re.search(r"\.site-nav\s*$", sel):
                        nojs_nav_overrides.append((rel.as_posix(), media, decls))

    if not has_media_query:
        findings.append(Finding("css", "error", ".", "no responsive @media (max-width: ...) rule found"))
    if not has_focus_rule:
        findings.append(Finding("accessibility", "error", ".", "no visible :focus/:focus-visible outline rule found"))

    if mobile_nav_hidden_sources:
        src_path, src_media = mobile_nav_hidden_sources[0]
        if not nojs_nav_overrides:
            findings.append(
                Finding(
                    "no_js",
                    "error",
                    src_path,
                    f"mobile .site-nav sets visibility: hidden in @media {src_media} with no html:not(.js) override",
                )
            )
        else:
            for ov_path, ov_media, ov_decls in nojs_nav_overrides:
                vis_vals = _css_prop_values(ov_decls, "visibility")
                op_vals = _css_prop_values(ov_decls, "opacity")
                pe_vals = _css_prop_values(ov_decls, "pointer-events")
                if "visible" not in vis_vals:
                    findings.append(
                        Finding(
                            "no_js",
                            "error",
                            ov_path,
                            f"html:not(.js) .site-nav override in @media {ov_media} omits 'visibility: visible' while {src_path} sets visibility: hidden",
                        )
                    )
                if op_vals and op_vals[-1] in {"0", "0.0"}:
                    findings.append(
                        Finding(
                            "no_js",
                            "error",
                            ov_path,
                            f"html:not(.js) .site-nav override in @media {ov_media} leaves opacity: 0",
                        )
                    )
                if pe_vals and pe_vals[-1] == "none":
                    findings.append(
                        Finding(
                            "no_js",
                            "error",
                            ov_path,
                            f"html:not(.js) .site-nav override in @media {ov_media} leaves pointer-events: none",
                        )
                    )

    return findings


def check_html_metadata_and_accessibility(
    root: Path,
    pages: dict[Path, PageFacts],
) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()
    titles: dict[str, Path] = {}

    for rel, facts in pages.items():
        path_str = rel.as_posix()
        if facts.lang != "en":
            findings.append(Finding("metadata", "error", path_str, f"expected lang='en', got {facts.lang!r}"))
        if not facts.title:
            findings.append(Finding("metadata", "error", path_str, "missing <title>"))
        elif facts.title in titles:
            findings.append(
                Finding(
                    "metadata",
                    "error",
                    path_str,
                    f"duplicate <title> matching {titles[facts.title].as_posix()}: {facts.title!r}",
                )
            )
        else:
            titles[facts.title] = rel
        if not facts.description:
            findings.append(Finding("metadata", "error", path_str, "missing meta description"))
        if "width=device-width" not in facts.viewport:
            findings.append(Finding("metadata", "error", path_str, "missing responsive viewport meta"))
        if facts.main_count != 1:
            findings.append(Finding("accessibility", "error", path_str, f"expected 1 <main>, found {facts.main_count}"))
        if facts.h1_count != 1:
            findings.append(Finding("accessibility", "error", path_str, f"expected 1 <h1>, found {facts.h1_count}"))
        if "#main" not in facts.skip_links or "main" not in facts.ids:
            findings.append(Finding("accessibility", "error", path_str, "skip link must target #main"))

        for prev, curr in zip(facts.headings, facts.headings[1:]):
            if curr > prev + 1:
                findings.append(
                    Finding("accessibility", "error", path_str, f"heading level skips from h{prev} to h{curr}")
                )

        for img in facts.images:
            if "alt" not in img:
                findings.append(
                    Finding("accessibility", "error", path_str, f"<img> missing alt attribute: {img.get('src', '')}")
                )

        for link in facts.links:
            if link.get("target") == "_blank" and "noopener" not in set(link.get("rel", "").split()):
                findings.append(
                    Finding(
                        "accessibility",
                        "error",
                        path_str,
                        f"target=_blank link missing rel=noopener: {link.get('href', '')}",
                    )
                )

        for toggle in facts.nav_toggles:
            controls = toggle.get("aria-controls", "")
            if "aria-expanded" not in toggle or not controls or controls not in facts.ids:
                findings.append(
                    Finding("accessibility", "error", path_str, "nav-toggle requires aria-expanded and valid aria-controls")
                )

        for control in facts.controls:
            cid = control.get("id", "")
            if not cid or cid not in facts.labels_for:
                findings.append(
                    Finding("accessibility", "error", path_str, f"form control missing matching <label for>: {cid or '<no id>'}")
                )

        if facts.canonical and not facts.canonical.startswith(PUBLIC_BASE_URL):
            findings.append(
                Finding("metadata", "error", path_str, f"canonical URL outside {PUBLIC_BASE_URL}: {facts.canonical}")
            )
        for key in ("og:url", "og:image", "twitter:image"):
            val = facts.social.get(key)
            if val and not val.startswith(PUBLIC_BASE_URL):
                findings.append(
                    Finding("metadata", "error", path_str, f"{key} outside {PUBLIC_BASE_URL}: {val}")
                )

    manifest_path = root_resolved / "site.webmanifest"
    if not manifest_path.is_file():
        findings.append(Finding("metadata", "error", "site.webmanifest", "missing site.webmanifest"))
    else:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            findings.append(Finding("metadata", "error", "site.webmanifest", f"invalid JSON: {exc}"))
        else:
            for field_name in ("start_url", "scope"):
                val = manifest.get(field_name, "")
                if not val or val.startswith("/") and not val.startswith(PROJECT_SUBPATH):
                    findings.append(
                        Finding(
                            "subpath",
                            "error",
                            "site.webmanifest",
                            f"{field_name} is not subpath-safe: {val!r}",
                        )
                    )
            for icon in manifest.get("icons", []):
                src = icon.get("src", "")
                if is_external_scheme(src):
                    findings.append(
                        Finding("remote_deps", "error", "site.webmanifest", f"remote icon disallowed: {src}")
                    )
                else:
                    resolved, err = resolve_local_ref(root_resolved, Path("site.webmanifest"), urlsplit(src).path)
                    if err:
                        findings.append(Finding("subpath", "error", "site.webmanifest", err))
                    elif resolved is not None and not resolved.is_file():
                        findings.append(Finding("links", "error", "site.webmanifest", f"missing icon: {src}"))

    sitemap_path = root_resolved / "sitemap.xml"
    if not sitemap_path.is_file():
        findings.append(Finding("metadata", "error", "sitemap.xml", "missing sitemap.xml"))
    else:
        try:
            xml_root = ET.parse(sitemap_path).getroot()
        except ET.ParseError as exc:
            findings.append(Finding("metadata", "error", "sitemap.xml", f"invalid XML: {exc}"))
        else:
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = {
                el.text.strip()
                for el in xml_root.findall("s:url/s:loc", ns)
                if el.text and el.text.strip()
            }
            expected = set()
            for rel in pages:
                if rel == Path("404.html"):
                    continue
                if rel.name == "index.html":
                    parent = rel.parent.as_posix()
                    expected.add(PUBLIC_BASE_URL if parent == "." else f"{PUBLIC_BASE_URL}{parent}/")
                else:
                    expected.add(f"{PUBLIC_BASE_URL}{rel.as_posix()}")
            for missing in sorted(expected - locs):
                findings.append(Finding("metadata", "error", "sitemap.xml", f"missing sitemap entry: {missing}"))
            for extra in sorted(locs - expected):
                findings.append(Finding("metadata", "error", "sitemap.xml", f"unknown or invalid sitemap entry: {extra}"))

    return findings


def _check_csp(path_str: str, csp: str) -> list[Finding]:
    findings: list[Finding] = []
    if not csp:
        findings.append(Finding("remote_deps", "error", path_str, "missing Content-Security-Policy meta tag"))
        return findings
    directives: dict[str, list[str]] = {}
    for chunk in csp.split(";"):
        parts = chunk.strip().split()
        if parts:
            directives[parts[0].lower()] = parts[1:]
    for name in ("default-src", "script-src", "style-src"):
        tokens = directives.get(name, [])
        for tok in tokens:
            low = tok.lower()
            if low == "*" or low.startswith(("http:", "https:", "//")):
                findings.append(
                    Finding(
                        "remote_deps",
                        "error",
                        path_str,
                        f"CSP directive {name} allows remote source: {tok}",
                    )
                )
    return findings


def check_no_remote_runtime_deps(
    root: Path,
    pages: dict[Path, PageFacts],
) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()
    remote_call_re = re.compile(
        r"\b(?:fetch|import)\s*\(\s*['\"](?:https?:)?//|\bXMLHttpRequest\b",
        re.IGNORECASE,
    )

    for rel, facts in pages.items():
        path_str = rel.as_posix()
        findings.extend(_check_csp(path_str, facts.csp))

        for tag, attr, raw_value, attrs in facts.refs:
            value = raw_value.strip()
            if not is_external_scheme(value):
                continue
            if value.lower().startswith(("mailto:", "tel:", "data:", "blob:")):
                continue
            if tag == "a" or tag == "area":
                continue
            if tag == "link":
                rel_tokens = {tok.lower() for tok in attrs.get("rel", "").split()}
                if not (rel_tokens & REMOTE_RUNTIME_RELS):
                    continue
            findings.append(
                Finding(
                    "remote_deps",
                    "error",
                    path_str,
                    f"remote runtime dependency on <{tag} {attr}>: {value}",
                )
            )

        for style_body in facts.inline_styles:
            cleaned_css = strip_css_comments(style_body)
            for match in CSS_IMPORT_RE.finditer(cleaned_css):
                target_ref = (match.group(2) or match.group(4) or "").strip()
                if target_ref and is_external_scheme(target_ref):
                    findings.append(
                        Finding("remote_deps", "error", path_str, f"remote CSS @import in inline <style>: {target_ref}")
                    )
            for match in CSS_URL_RE.finditer(cleaned_css):
                target_ref = match.group(2).strip()
                if target_ref and not target_ref.lower().startswith("data:") and is_external_scheme(target_ref):
                    findings.append(
                        Finding("remote_deps", "error", path_str, f"remote CSS url() in inline <style>: {target_ref}")
                    )

        for script_body in facts.inline_scripts:
            cleaned = strip_js_comments(script_body)
            lowered = cleaned.lower()
            for marker in TRACKING_AND_CDN_MARKERS:
                if marker in lowered:
                    findings.append(
                        Finding("remote_deps", "error", path_str, f"tracking/CDN marker in inline script: {marker}")
                    )
            if remote_call_re.search(cleaned):
                findings.append(
                    Finding("remote_deps", "error", path_str, "inline script initiates remote runtime request")
                )

    for js_path in sorted(root_resolved.rglob("*.js")):
        rel = js_path.relative_to(root_resolved)
        if is_ignored_path(rel):
            continue
        cleaned = strip_js_comments(js_path.read_text(encoding="utf-8", errors="replace"))
        lowered = cleaned.lower()
        for marker in TRACKING_AND_CDN_MARKERS:
            if marker in lowered:
                findings.append(
                    Finding("remote_deps", "error", rel.as_posix(), f"tracking/CDN marker in JS: {marker}")
                )
        if remote_call_re.search(cleaned):
            findings.append(
                Finding("remote_deps", "error", rel.as_posix(), "JS file initiates remote runtime request")
            )

    return findings


def check_papers_html_and_markdown(
    root: Path,
    pages: dict[Path, PageFacts],
) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()
    papers_dir = root_resolved / "papers"
    if not papers_dir.is_dir():
        findings.append(Finding("papers", "error", "papers/", "missing papers directory"))
        return findings

    index_rel = Path("papers/index.html")
    if index_rel not in pages:
        findings.append(Finding("papers", "error", "papers/index.html", "missing papers index page"))
        return findings

    html_papers = sorted(
        p.relative_to(root_resolved)
        for p in papers_dir.glob("*.html")
        if p.name != "index.html"
    )
    md_papers = sorted(p.relative_to(root_resolved) for p in papers_dir.glob("*.md"))

    if not html_papers:
        findings.append(Finding("papers", "error", "papers/", "no HTML paper found"))
    if not md_papers:
        findings.append(Finding("papers", "error", "papers/", "no Markdown paper found"))

    html_stems = {p.stem: p for p in html_papers}
    md_stems = {p.stem: p for p in md_papers}
    for stem, hp in sorted(html_stems.items()):
        if stem not in md_stems:
            findings.append(
                Finding("papers", "error", hp.as_posix(), f"HTML paper lacks matching Markdown source: papers/{stem}.md")
            )
    for stem, mp in sorted(md_stems.items()):
        if stem not in html_stems:
            findings.append(
                Finding("papers", "error", mp.as_posix(), f"Markdown paper lacks matching HTML page: papers/{stem}.html")
            )
        elif (root_resolved / mp).stat().st_size == 0:
            findings.append(Finding("papers", "error", mp.as_posix(), "Markdown paper is empty"))

    index_targets = {
        resolve_local_ref(root_resolved, index_rel, urlsplit(href).path)[0]
        for tag, _attr, href, _attrs in pages[index_rel].refs
        if tag == "a" and not is_external_scheme(href) and urlsplit(href).path
    }
    for hp in html_papers:
        if (root_resolved / hp).resolve() not in index_targets:
            findings.append(
                Finding("papers", "error", "papers/index.html", f"papers index does not link HTML paper: {hp.name}")
            )
    for mp in md_papers:
        if (root_resolved / mp).resolve() not in index_targets:
            findings.append(
                Finding("papers", "error", "papers/index.html", f"papers index does not link Markdown paper: {mp.name}")
            )

    for mp in md_papers:
        text = (root_resolved / mp).read_text(encoding="utf-8")
        # Skip fenced code blocks when validating Markdown links.
        in_fence = False
        for line in text.splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in MD_LINK_RE.finditer(line):
                href = match.group(1).strip()
                if not href or is_external_scheme(href) or href.lower().startswith(("mailto:", "tel:")):
                    continue
                parsed = urlsplit(href)
                if not parsed.path:
                    continue
                resolved, err = resolve_local_ref(root_resolved, mp, parsed.path)
                if err:
                    findings.append(Finding("subpath", "error", mp.as_posix(), err))
                elif resolved is not None and not _target_exists(resolved):
                    findings.append(
                        Finding("links", "error", mp.as_posix(), f"broken Markdown link: {href}")
                    )

    for nav_page in ("index.html", "docs/index.html", "download/index.html", "releases/index.html"):
        rel = Path(nav_page)
        if rel not in pages:
            continue
        links_to_papers = False
        for tag, _attr, href, _attrs in pages[rel].refs:
            if tag != "a" or is_external_scheme(href):
                continue
            parsed = urlsplit(href)
            if not parsed.path:
                continue
            target, err = resolve_local_ref(root_resolved, rel, parsed.path)
            if err is None and target == (root_resolved / "papers/index.html").resolve():
                links_to_papers = True
                break
        if not links_to_papers:
            findings.append(
                Finding("papers", "error", nav_page, "page does not link to papers/")
            )

    return findings


def check_archive_and_privacy_boundaries(
    root: Path,
    pages: dict[Path, PageFacts],
) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()

    for rel, facts in pages.items():
        if is_immutable_alpha_path(rel):
            continue
        path_str = rel.as_posix()
        no_comments = HTML_COMMENT_RE.sub("", facts.raw_html)

        for tag, _attr, raw_value, _attrs in facts.refs:
            if tag != "a":
                continue
            val = raw_value.strip()
            if FORBIDDEN_ARCHIVE_URLS.search(val):
                findings.append(
                    Finding(
                        "archive",
                        "error",
                        path_str,
                        f"link targets archived StatePort-Source tracker/advisory instead of StatePort-Site: {val}",
                    )
                )
            if DRAFT_OR_UNAVAILABLE_URL.search(val):
                findings.append(
                    Finding(
                        "downloads",
                        "error",
                        path_str,
                        f"link targets draft or unavailable release resource: {val}",
                    )
                )

        if SOURCE_REPO_URL in no_comments and not re.search(r"archiv|read-only", facts.visible_text, re.IGNORECASE):
            findings.append(
                Finding(
                    "archive",
                    "error",
                    path_str,
                    "links StatePort-Source without stating that it is archived read-only",
                )
            )

        for label, pattern in PRIVATE_LEAK_PATTERNS:
            match = pattern.search(no_comments)
            if match:
                findings.append(
                    Finding("privacy", "error", path_str, f"possible {label} leak: {match.group(0)}")
                )

    for required_sec_page in ("index.html", "docs/security-and-privacy.html"):
        rel = Path(required_sec_page)
        if rel in pages and SITE_SECURITY_URL not in pages[rel].raw_html:
            findings.append(
                Finding(
                    "archive",
                    "error",
                    required_sec_page,
                    f"missing StatePort-Site security advisory URL: {SITE_SECURITY_URL}",
                )
            )

    for path in sorted(root_resolved.rglob("*.md")):
        rel = path.relative_to(root_resolved)
        if is_ignored_path(rel) or is_immutable_alpha_path(rel):
            continue
        if rel.parts[0] in {"evidence"} or rel.name in {"AGENTS.md", "PROJECT.md", "SUPPORT_SETUP.md", "NOTICE"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if FORBIDDEN_ARCHIVE_URLS.search(text):
            findings.append(
                Finding("archive", "error", rel.as_posix(), "Markdown references archived StatePort-Source tracker/advisory")
            )
        for label, pattern in PRIVATE_LEAK_PATTERNS:
            match = pattern.search(text)
            if match:
                findings.append(
                    Finding("privacy", "error", rel.as_posix(), f"possible {label} leak in Markdown: {match.group(0)}")
                )

    for ext in ("*.js", "*.css"):
        for path in sorted(root_resolved.rglob(ext)):
            rel = path.relative_to(root_resolved)
            if is_ignored_path(rel):
                continue
            raw = path.read_text(encoding="utf-8", errors="replace")
            cleaned = strip_css_comments(raw) if ext == "*.css" else strip_js_comments(raw)
            for label, pattern in PRIVATE_LEAK_PATTERNS:
                match = pattern.search(cleaned)
                if match:
                    findings.append(
                        Finding("privacy", "error", rel.as_posix(), f"possible {label} leak: {match.group(0)}")
                    )

    return findings


def check_alpha26_and_layer9_downloads(
    root: Path,
    pages: dict[Path, PageFacts],
    *,
    require_layer9: bool = False,
) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()

    for alpha_dir in IMMUTABLE_ALPHA_DIRS:
        if not (root_resolved / alpha_dir).is_dir():
            findings.append(
                Finding("alpha26", "error", alpha_dir, f"missing immutable historical release tree: {alpha_dir}")
            )

    for req_file in ALPHA26_REQUIRED_FILES:
        target = root_resolved / req_file
        if not target.is_file() or target.stat().st_size == 0:
            findings.append(
                Finding("alpha26", "error", req_file, f"missing or empty Alpha.26 artifact: {req_file}")
            )

    install_sh = root_resolved / "download/install.sh"
    bootstrap_sh = root_resolved / "download/0.1.0-alpha.26/bootstrap.sh"
    if install_sh.is_file() and bootstrap_sh.is_file():
        h_install = hashlib.sha256(install_sh.read_bytes()).hexdigest()
        h_boot = hashlib.sha256(bootstrap_sh.read_bytes()).hexdigest()
        if h_install != h_boot:
            findings.append(
                Finding(
                    "alpha26",
                    "error",
                    "download/install.sh",
                    "download/install.sh does not match download/0.1.0-alpha.26/bootstrap.sh",
                )
            )

    download_page = pages.get(Path("download/index.html"))
    if download_page is None:
        findings.append(Finding("alpha26", "error", "download/index.html", "missing download page"))
        return findings

    if "install.sh" not in download_page.raw_html or "Alpha.26" not in download_page.visible_text:
        findings.append(
            Finding(
                "alpha26",
                "error",
                "download/index.html",
                "download page must retain the separate Alpha.26 installer route",
            )
        )

    all_hrefs = {
        raw_value.strip()
        for facts in pages.values()
        for tag, _attr, raw_value, _attrs in facts.refs
        if tag == "a"
    }
    combined_text = "\n".join(facts.visible_text for facts in pages.values())
    layer9_present = (
        LAYER9_TAG in "\n".join(facts.raw_html for facts in pages.values())
        or bool(re.search(r"layer\s*9\s+preview\s*1", combined_text, re.IGNORECASE))
    )

    for rel, facts in pages.items():
        if is_immutable_alpha_path(rel):
            continue
        if FALSE_ALPHA26_PARITY.search(facts.visible_text):
            match = FALSE_ALPHA26_PARITY.search(facts.visible_text)
            assert match is not None
            snippet = match.group(0)
            if not NEGATED_ALPHA26_PARITY.search(snippet):
                findings.append(
                    Finding(
                        "layer9_contract",
                        "error",
                        rel.as_posix(),
                        f"claims Alpha.26 matches Layer 9 Preview 1.1 features: {snippet}",
                    )
                )
        for match in FALSE_LAYER9_SIGNED.finditer(facts.visible_text):
            if match.group("neg"):
                continue
            snippet = match.group(0)
            if re.search(r"\b(?:not|never)\b[^.!?\n]{0,20}\bsigned\b", snippet, re.IGNORECASE):
                continue
            findings.append(
                Finding(
                    "layer9_contract",
                    "error",
                    rel.as_posix(),
                    f"claims Layer 9 Preview 1.1 is signed (it is unsigned): {snippet}",
                )
            )

    gap_severity = "error" if (require_layer9 or layer9_present) else "gap"

    for url in LAYER9_REQUIRED_URLS:
        if url not in all_hrefs:
            findings.append(
                Finding(
                    "layer9_downloads",
                    gap_severity,
                    "download/index.html",
                    f"missing Layer 9 Preview 1.1 direct release link: {url}",
                )
            )

    if not any(href.startswith(CATALOG_REPO_URL) for href in all_hrefs):
        findings.append(
            Finding(
                "layer9_downloads",
                gap_severity,
                "download/index.html",
                f"missing StatePort-Catalog repository link: {CATALOG_REPO_URL}",
            )
        )
    elif not any(CATALOG_RELEASE_TAG in href for href in all_hrefs if href.startswith(CATALOG_REPO_URL)):
        findings.append(
            Finding(
                "layer9_downloads",
                gap_severity,
                "download/index.html",
                f"missing StatePort-Catalog {CATALOG_RELEASE_TAG} release link",
            )
        )

    if require_layer9 or layer9_present:
        if "unsigned" not in combined_text.lower():
            findings.append(
                Finding(
                    "layer9_contract",
                    "error",
                    "download/index.html",
                    "Layer 9 Preview 1.1 must be labeled unsigned",
                )
            )
        if "http://127.0.0.1:21780" not in combined_text:
            findings.append(
                Finding(
                    "layer9_contract",
                    "error",
                    "download/index.html",
                    "Layer 9 Preview 1.1 documentation must specify loopback UI http://127.0.0.1:21780",
                )
            )
        for port in ("21790", "21791"):
            if port not in combined_text:
                findings.append(
                    Finding(
                        "layer9_contract",
                        "error",
                        "download/index.html",
                        f"Layer 9 Preview 1.1 documentation must mention loopback service port {port}",
                    )
                )
        if not (re.search(r"linux.*(?:x86[-_ ]?64|amd64)", combined_text, re.IGNORECASE)
                and re.search(r"windows\s*11.*wsl\s*2.*ubuntu\s*24\.04.*systemd", combined_text, re.IGNORECASE)):
            findings.append(
                Finding(
                    "layer9_contract",
                    "error",
                    "download/index.html",
                    "Layer 9 Preview 1.1 must disclose Linux x86-64 native and Windows 11 WSL2 Ubuntu 24.04 systemd targets",
                )
            )
    else:
        findings.append(
            Finding(
                "layer9_contract",
                "gap",
                "download/index.html",
                "Layer 9 Preview 1.1 release section not yet present (unsigned, 127.0.0.1:21780, ports 21790/21791, Linux x86-64 & Windows 11 WSL2 Ubuntu 24.04 systemd)",
            )
        )

    return findings


def detect_chromium_binary() -> str | None:
    env_bin = os.environ.get("CHROMIUM_BIN")
    if env_bin and Path(env_bin).is_file():
        return env_bin
    for name in ("chromium", "chromium-browser", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def detect_playwright_backend() -> tuple[str | None, str | None]:
    chromium = detect_chromium_binary()
    if not chromium:
        return None, None
    if importlib.util.find_spec("playwright") is not None:
        return "python", chromium
    node = shutil.which("node")
    if node:
        pw_mod = os.environ.get("PLAYWRIGHT_MODULE", "playwright")
        probe = subprocess.run(
            [node, "-e", f"require.resolve({json.dumps(pw_mod)})"],
            capture_output=True,
            text=True,
            check=False,
        )
        if probe.returncode == 0:
            return f"node:{pw_mod}", chromium
    return None, chromium


class _SubpathHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, site_root: Path, **kwargs: Any) -> None:
        self._site_root = site_root.resolve()
        super().__init__(*args, directory=str(self._site_root), **kwargs)

    def translate_path(self, path: str) -> str:
        parsed = urlsplit(path)
        req_path = unquote(parsed.path)
        if req_path == PROJECT_SUBPATH.rstrip("/"):
            return str(self._site_root / "index.html")
        if not req_path.startswith(PROJECT_SUBPATH):
            return str(self._site_root / "__not_under_subpath__")
        relative = req_path[len(PROJECT_SUBPATH) :]
        candidate = (self._site_root / relative).resolve()
        if candidate != self._site_root and self._site_root not in candidate.parents:
            return str(self._site_root / "__forbidden__")
        return str(candidate)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def _start_local_server(root: Path) -> tuple[ThreadingHTTPServer, threading.Thread, str]:
    handler = partial(_SubpathHandler, site_root=root)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{port}{PROJECT_SUBPATH}"


def _build_node_render_script() -> str:
    return r"""
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const cfg = JSON.parse(process.argv[2]);

(async () => {
  const browser = await chromium.launch({
    executablePath: cfg.chromium,
    headless: true,
    args: ['--no-sandbox', '--disable-gpu'],
  });
  const findings = [];
  const summary = [];
  try {
    for (const [width, height] of cfg.viewports) {
      const context = await browser.newContext({ viewport: { width, height }, javaScriptEnabled: false });
      const page = await context.newPage();
      const blockedRemote = [];
      const failedLocal = [];
      await page.route('**/*', (route) => {
        const url = route.request().url();
        if (url.startsWith('http://127.0.0.1:') || url.startsWith('data:') || url.startsWith('about:')) {
          route.continue();
        } else {
          blockedRemote.push(url);
          route.abort();
        }
      });
      page.on('response', (res) => {
        if (res.url().startsWith('http://127.0.0.1:') && res.status() >= 400) {
          failedLocal.push(`${res.status()} ${res.url()}`);
        }
      });
      for (const rel of cfg.pages) {
        blockedRemote.length = 0;
        failedLocal.length = 0;
        const url = cfg.baseUrl + (rel === 'index.html' ? '' : rel);
        await page.goto(url, { waitUntil: 'load' });
        const result = await page.evaluate(() => {
          const overflow = document.documentElement.scrollWidth > window.innerWidth + 1;
          const brokenImages = [...document.querySelectorAll('img')]
            .filter((img) => !img.complete || img.naturalWidth === 0)
            .map((img) => img.getAttribute('src') || '<img?>');
          const navLinks = [...document.querySelectorAll('.site-nav a')];
          const hiddenNav = navLinks.filter((el) => {
            const st = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return st.visibility === 'hidden' || st.display === 'none' || Number(st.opacity) === 0 || r.width === 0 || r.height === 0;
          }).length;
          const items = [...document.querySelectorAll('header a, header button, .site-nav a, .inline-actions a, .hero-actions a')].filter((el) => {
            if (el.classList.contains('sr-only')) return false;
            const st = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return st.visibility !== 'hidden' && st.display !== 'none' && Number(st.opacity) > 0 && r.width > 1 && r.height > 1;
          });
          const overlaps = [];
          for (let i = 0; i < items.length; i++) {
            for (let j = i + 1; j < items.length; j++) {
              const a = items[i], b = items[j];
              if (a.contains(b) || b.contains(a)) continue;
              const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
              const ox = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
              const oy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
              if (ox > 2 && oy > 2) overlaps.push(`${a.textContent.trim().slice(0,24)} <-> ${b.textContent.trim().slice(0,24)}`);
            }
          }
          return { overflow, scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth, brokenImages, navCount: navLinks.length, hiddenNav, overlaps };
        });
        let tabFocusVisible = true;
        let navReachedByTab = false;
        let detailsWorks = true;
        await page.keyboard.press('Tab');
        for (let step = 0; step < 16; step++) {
          const info = await page.evaluate(() => {
            const el = document.activeElement;
            if (!el || el === document.body) return null;
            const st = getComputedStyle(el);
            const outlineOk = st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) > 0;
            const shadowOk = st.boxShadow && st.boxShadow !== 'none';
            return { tag: el.tagName, inNav: Boolean(el.closest('.site-nav')), focusVisible: outlineOk || shadowOk };
          });
          if (info && info.inNav) navReachedByTab = true;
          if (info && !info.focusVisible) tabFocusVisible = false;
          await page.keyboard.press('Tab');
        }
        const ecoSummary = page.locator('details.lvh-eco-menu > summary');
        if (await ecoSummary.count() > 0) {
          await ecoSummary.first().focus();
          await page.keyboard.press('Enter');
          detailsWorks = await page.locator('details.lvh-eco-menu').first().evaluate((d) => d.open);
        }
        summary.push({ page: rel, width, height, ...result, navReachedByTab, tabFocusVisible, detailsWorks, blockedRemote: [...blockedRemote], failedLocal: [...failedLocal] });
        if (blockedRemote.length) findings.push({ check: 'render_remote', severity: 'error', path: rel, message: `${width}px blocked remote request(s): ${blockedRemote.join(', ')}` });
        if (failedLocal.length) findings.push({ check: 'render_http', severity: 'error', path: rel, message: `${width}px failed local request(s): ${failedLocal.join(', ')}` });
        if (result.overflow) findings.push({ check: 'render_overflow', severity: 'error', path: rel, message: `${width}px horizontal overflow (${result.scrollWidth} > ${result.innerWidth})` });
        if (result.brokenImages.length) findings.push({ check: 'render_images', severity: 'error', path: rel, message: `${width}px broken image(s): ${result.brokenImages.join(', ')}` });
        if (result.hiddenNav > 0) findings.push({ check: 'render_nojs_nav', severity: 'error', path: rel, message: `${width}px ${result.hiddenNav}/${result.navCount} .site-nav links hidden with JS disabled` });
        if (result.overlaps.length) findings.push({ check: 'render_overlap', severity: 'error', path: rel, message: `${width}px overlapping controls: ${result.overlaps.join('; ')}` });
        if (!navReachedByTab && result.navCount > 0) findings.push({ check: 'render_keyboard', severity: 'error', path: rel, message: `${width}px keyboard Tab did not reach .site-nav links with JS disabled` });
        if (!tabFocusVisible) findings.push({ check: 'render_focus', severity: 'error', path: rel, message: `${width}px focused element lacked visible focus indicator` });
        if (!detailsWorks) findings.push({ check: 'render_nav', severity: 'error', path: rel, message: `${width}px <details> menu failed to open without JS` });
      }
      await context.close();
    }
  } finally {
    await browser.close();
  }
  console.log(JSON.stringify({ findings, summary }));
})().catch((err) => { console.error(err); process.exit(1); });
"""


def run_playwright_checks(
    root: Path,
    pages: list[str],
    viewports: tuple[tuple[int, int], ...] = DEFAULT_VIEWPORTS,
    *,
    require_render: bool = False,
) -> tuple[list[Finding], list[dict[str, Any]]]:
    backend, chromium = detect_playwright_backend()
    if backend is None:
        severity = "error" if require_render else "skip"
        reason = (
            "Chromium binary not found (set CHROMIUM_BIN)"
            if chromium is None
            else "Playwright not installed (Python playwright or Node PLAYWRIGHT_MODULE unavailable)"
        )
        return [Finding("render", severity, ".", f"rendered Playwright checks skipped: {reason}")], []

    existing_pages = [p for p in pages if (root / p).is_file()]
    if not existing_pages:
        return [Finding("render", "error", ".", "no target pages available for rendered checks")], []

    server, _thread, base_url = _start_local_server(root)
    try:
        if backend == "python":
            return _run_python_playwright(chromium, base_url, existing_pages, viewports)
        pw_mod = backend.split(":", 1)[1]
        return _run_node_playwright(pw_mod, chromium, base_url, existing_pages, viewports)
    finally:
        server.shutdown()
        server.server_close()


def _run_node_playwright(
    pw_mod: str,
    chromium: str,
    base_url: str,
    pages: list[str],
    viewports: tuple[tuple[int, int], ...],
) -> tuple[list[Finding], list[dict[str, Any]]]:
    node = shutil.which("node")
    assert node is not None
    payload = json.dumps(
        {
            "chromium": chromium,
            "baseUrl": base_url,
            "pages": pages,
            "viewports": [list(vp) for vp in viewports],
        }
    )
    env = dict(os.environ)
    env["PLAYWRIGHT_MODULE"] = pw_mod
    with tempfile.NamedTemporaryFile("w", suffix=".cjs", delete=False, encoding="utf-8") as handle:
        handle.write(_build_node_render_script())
        script_path = Path(handle.name)
    try:
        completed = subprocess.run(
            [node, str(script_path), payload],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if completed.returncode != 0:
            return [
                Finding(
                    "render",
                    "error",
                    ".",
                    f"Node Playwright runner failed: {completed.stderr.strip() or completed.stdout.strip()}",
                )
            ], []
        data = json.loads(completed.stdout)
        return [Finding(**item) for item in data["findings"]], data["summary"]
    finally:
        script_path.unlink(missing_ok=True)


def _run_python_playwright(
    chromium: str,
    base_url: str,
    pages: list[str],
    viewports: tuple[tuple[int, int], ...],
) -> tuple[list[Finding], list[dict[str, Any]]]:
    from playwright.sync_api import sync_playwright  # type: ignore[import-not-found]

    findings: list[Finding] = []
    summary: list[dict[str, Any]] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=chromium,
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
        try:
            for width, height in viewports:
                context = browser.new_context(
                    viewport={"width": width, "height": height},
                    java_script_enabled=False,
                )
                page = context.new_page()
                blocked_remote: list[str] = []
                failed_local: list[str] = []

                def handle_route(route: Any) -> None:
                    url = route.request.url
                    if url.startswith(("http://127.0.0.1:", "data:", "about:")):
                        route.continue_()
                    else:
                        blocked_remote.append(url)
                        route.abort()

                page.route("**/*", handle_route)
                page.on(
                    "response",
                    lambda res: failed_local.append(f"{res.status} {res.url}")
                    if res.url.startswith("http://127.0.0.1:") and res.status >= 400
                    else None,
                )

                for rel in pages:
                    blocked_remote.clear()
                    failed_local.clear()
                    url = base_url + ("" if rel == "index.html" else rel)
                    page.goto(url, wait_until="load")
                    result = page.evaluate(
                        """() => {
                          const overflow = document.documentElement.scrollWidth > window.innerWidth + 1;
                          const brokenImages = [...document.querySelectorAll('img')]
                            .filter((img) => !img.complete || img.naturalWidth === 0)
                            .map((img) => img.getAttribute('src') || '<img?>');
                          const navLinks = [...document.querySelectorAll('.site-nav a')];
                          const hiddenNav = navLinks.filter((el) => {
                            const st = getComputedStyle(el);
                            const r = el.getBoundingClientRect();
                            return st.visibility === 'hidden' || st.display === 'none' || Number(st.opacity) === 0 || r.width === 0 || r.height === 0;
                          }).length;
                          const items = [...document.querySelectorAll('header a, header button, .site-nav a, .inline-actions a, .hero-actions a')].filter((el) => {
                            if (el.classList.contains('sr-only')) return false;
                            const st = getComputedStyle(el);
                            const r = el.getBoundingClientRect();
                            return st.visibility !== 'hidden' && st.display !== 'none' && Number(st.opacity) > 0 && r.width > 1 && r.height > 1;
                          });
                          const overlaps = [];
                          for (let i = 0; i < items.length; i++) {
                            for (let j = i + 1; j < items.length; j++) {
                              const a = items[i], b = items[j];
                              if (a.contains(b) || b.contains(a)) continue;
                              const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
                              const ox = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
                              const oy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
                              if (ox > 2 && oy > 2) overlaps.push(`${a.textContent.trim().slice(0,24)} <-> ${b.textContent.trim().slice(0,24)}`);
                            }
                          }
                          return { overflow, scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth, brokenImages, navCount: navLinks.length, hiddenNav, overlaps };
                        }"""
                    )
                    tab_focus_visible = True
                    nav_reached = False
                    page.keyboard.press("Tab")
                    for _ in range(16):
                        info = page.evaluate(
                            """() => {
                              const el = document.activeElement;
                              if (!el || el === document.body) return null;
                              const st = getComputedStyle(el);
                              const outlineOk = st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) > 0;
                              const shadowOk = Boolean(st.boxShadow && st.boxShadow !== 'none');
                              return { inNav: Boolean(el.closest('.site-nav')), focusVisible: outlineOk || shadowOk };
                            }"""
                        )
                        if info and info["inNav"]:
                            nav_reached = True
                        if info and not info["focusVisible"]:
                            tab_focus_visible = False
                        page.keyboard.press("Tab")

                    details_ok = True
                    eco_summary = page.locator("details.lvh-eco-menu > summary")
                    if eco_summary.count() > 0:
                        eco_summary.first.focus()
                        page.keyboard.press("Enter")
                        details_ok = page.locator("details.lvh-eco-menu").first.evaluate("d => d.open")

                    summary.append(
                        {
                            "page": rel,
                            "width": width,
                            "height": height,
                            **result,
                            "navReachedByTab": nav_reached,
                            "tabFocusVisible": tab_focus_visible,
                            "detailsWorks": details_ok,
                            "blockedRemote": list(blocked_remote),
                            "failedLocal": list(failed_local),
                        }
                    )
                    if blocked_remote:
                        findings.append(Finding("render_remote", "error", rel, f"{width}px blocked remote request(s): {', '.join(blocked_remote)}"))
                    if failed_local:
                        findings.append(Finding("render_http", "error", rel, f"{width}px failed local request(s): {', '.join(failed_local)}"))
                    if result["overflow"]:
                        findings.append(Finding("render_overflow", "error", rel, f"{width}px horizontal overflow ({result['scrollWidth']} > {result['innerWidth']})"))
                    if result["brokenImages"]:
                        findings.append(Finding("render_images", "error", rel, f"{width}px broken image(s): {', '.join(result['brokenImages'])}"))
                    if result["hiddenNav"] > 0:
                        findings.append(Finding("render_nojs_nav", "error", rel, f"{width}px {result['hiddenNav']}/{result['navCount']} .site-nav links hidden with JS disabled"))
                    if result["overlaps"]:
                        findings.append(Finding("render_overlap", "error", rel, f"{width}px overlapping controls: {'; '.join(result['overlaps'])}"))
                    if not nav_reached and result["navCount"] > 0:
                        findings.append(Finding("render_keyboard", "error", rel, f"{width}px keyboard Tab did not reach .site-nav links with JS disabled"))
                    if not tab_focus_visible:
                        findings.append(Finding("render_focus", "error", rel, f"{width}px focused element lacked visible focus indicator"))
                    if not details_ok:
                        findings.append(Finding("render_nav", "error", rel, f"{width}px <details> menu failed to open without JS"))
                context.close()
        finally:
            browser.close()
    return findings, summary


def verify_site(
    root: Path,
    *,
    require_layer9: bool = False,
    render: bool = False,
    require_render: bool = False,
    render_pages: list[str] | None = None,
) -> dict[str, Any]:
    root_resolved = root.resolve()
    pages = collect_pages(root_resolved)
    findings: list[Finding] = []
    findings.extend(check_html_links_subpath_and_anchors(root_resolved, pages))
    findings.extend(check_css_references_and_nojs(root_resolved))
    findings.extend(check_html_metadata_and_accessibility(root_resolved, pages))
    findings.extend(check_no_remote_runtime_deps(root_resolved, pages))
    findings.extend(check_papers_html_and_markdown(root_resolved, pages))
    findings.extend(check_archive_and_privacy_boundaries(root_resolved, pages))
    findings.extend(
        check_alpha26_and_layer9_downloads(root_resolved, pages, require_layer9=require_layer9)
    )

    render_summary: list[dict[str, Any]] = []
    if render or require_render:
        r_findings, render_summary = run_playwright_checks(
            root_resolved,
            render_pages or list(DEFAULT_RENDER_PAGES),
            require_render=require_render,
        )
        findings.extend(r_findings)

    errors = [f for f in findings if f.severity == "error"]
    gaps = [f for f in findings if f.severity == "gap"]
    skips = [f for f in findings if f.severity == "skip"]

    return {
        "root": str(root_resolved),
        "pages_checked": len(pages),
        "errors": len(errors),
        "gaps": len(gaps),
        "skips": len(skips),
        "ok": len(errors) == 0,
        "findings": [asdict(item) for item in findings],
        "render_summary": render_summary,
    }


def _print_report(report: dict[str, Any]) -> None:
    print(
        f"Layer 9 site verification: {report['pages_checked']} pages | "
        f"errors={report['errors']} gaps={report['gaps']} skips={report['skips']}"
    )
    for item in report["findings"]:
        print(f"  [{item['severity'].upper()}] {item['check']} {item['path']}: {item['message']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify StatePort-Site public contract offline and optionally via Playwright.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Site root directory to verify.")
    parser.add_argument("--require-layer9", action="store_true", help="Treat missing Layer 9 Preview 1.1 release links/contract as errors.")
    parser.add_argument("--render", action="store_true", help="Run optional rendered Playwright checks if available.")
    parser.add_argument("--require-render", action="store_true", help="Fail if Playwright/Chromium is unavailable or rendered checks fail.")
    parser.add_argument("--pages", nargs="*", default=None, help="Override pages for rendered checks (relative paths).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print structured JSON output.")
    args = parser.parse_args(argv)

    report = verify_site(
        args.root,
        require_layer9=args.require_layer9,
        render=args.render,
        require_render=args.require_render,
        render_pages=args.pages,
    )
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        _print_report(report)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
