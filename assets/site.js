(() => {
  "use strict";

  const root = document.documentElement;
  root.classList.add("js");
  const currentScript = document.currentScript;
  const siteRoot = currentScript ? new URL("../", currentScript.src) : new URL("./", window.location.href);
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const qs = (s, c = document) => c.querySelector(s);
  const qsa = (s, c = document) => [...c.querySelectorAll(s)];
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  };

  const routeLabels = {
    "catalog/": "Starter catalog",
    "papers/": "Papers",
    "papers/stateware-whitepaper-public-v2.0.html": "Stateware paper (v2.0)",
    "papers/stateport-local-implementation-v1.0.html": "Local implementation paper (v1.0)",
    "download/": "Download",
    "download/technical-release-files.html": "Technical release files",
    "releases/": "Release status",
    "404.html": "Page not found",
  };

  const documentationSequence = [
    ["", "Documentation home"],
    ["getting-started.html", "Install and open"],
    ["everyday-work.html", "Your first session"],
    ["templates.html", "Use a template"],
    ["project-state.html", "ProjectState"],
    ["study-state.html", "StudyState"],
    ["models.html", "Models and keeping up"],
    ["updates.html", "Updates, backup, and recovery"],
    ["security-and-privacy.html", "Security and privacy"],
    ["limitations.html", "Current limitations"],
    ["troubleshooting.html", "Troubleshooting"],
    ["faq.html", "FAQ"],
    ["reference.html", "Glossary and concepts"],
    ["layer9-preview.html", "Interface history"],
  ].map(([p, l]) => [`docs/${p}`, l]);

  Object.assign(routeLabels, Object.fromEntries(documentationSequence));

  function relativePath(url = window.location.href) {
    const pathname = new URL(url, window.location.href).pathname;
    const rootPath = siteRoot.pathname;
    if (!pathname.startsWith(rootPath)) return pathname.replace(/^\/+/, "");
    const route = pathname.slice(rootPath.length).replace(/^\/+/, "").replace(/index\.html$/, "");
    try { return decodeURIComponent(route); } catch { return route; }
  }

  function initSiteNavigation() {
    const shortcuts = qs(".lvh-eco-menu");
    if (shortcuts) initDisclosure(shortcuts);
    const nav = qs(".site-nav");
    if (!nav) return;
    if (!qs('a[href$="demos/"]', nav)) {
      const demos = el("a", "", "Demos");
      demos.href = new URL("demos/", siteRoot).href;
      nav.firstElementChild.after(demos);
    }

    // Keep Docs and Download one tap away. Reuse the same links at either width.
    const compact = window.matchMedia("(max-width: 720px)");
    const middle = qsa("a", nav).slice(1, -1);
    const active = middle.find((a) => a.hasAttribute("aria-current"));
    const menu = el("details", "local-menu");
    const summary = el("summary", "", active?.textContent || "More");
    summary.append(el("span", "sr-only", " · StatePort sections"));
    const list = el("div", "local-sections");
    menu.append(summary, list);
    initDisclosure(menu);
    function layout() {
      if (compact.matches) {
        middle[0].before(menu);
        list.append(...middle);
      } else if (menu.isConnected) {
        menu.open = false;
        menu.replaceWith(...middle);
      }
    }
    layout();
    compact.addEventListener("change", layout);
  }

  function initDisclosure(menu) {
    document.addEventListener("pointerdown", (e) => {
      if (!menu.contains(e.target)) menu.open = false;
    });
    document.addEventListener("focusin", (e) => {
      if (!menu.contains(e.target)) menu.open = false;
    });
    menu.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menu.open) {
        menu.open = false;
        qs("summary", menu).focus();
      }
    });
  }

  function initReveals() {
    const elements = qsa(".reveal");
    if (reducedMotion.matches || !("IntersectionObserver" in window)) {
      elements.forEach((e) => e.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries, obs) => entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          obs.unobserve(entry.target);
        }
      }),
      { rootMargin: "0px 0px -6%", threshold: 0.08 },
    );
    elements.forEach((e) => observer.observe(e));
    root.classList.add("reveal-ready");
  }

  const focusableSelector =
    "a[href],area[href],button:not(:disabled),input:not(:disabled):not([type=hidden]),select:not(:disabled),textarea:not(:disabled),iframe,object,embed,[contenteditable=true],[tabindex]";

  function trapDialogFocus(dialog, event) {
    if (event.key !== "Tab" || !dialog.open || event.defaultPrevented) return;
    const controls = qsa(focusableSelector, dialog).filter((c) => {
      if (c.matches(":disabled") || c.tabIndex < 0 || c.closest("[hidden],[inert],[aria-hidden=true]")) return false;
      const st = window.getComputedStyle(c);
      return st.display !== "none" && st.visibility !== "hidden";
    });
    if (!controls.length) return;
    const i = controls.indexOf(document.activeElement);
    if ((event.shiftKey && i <= 0) || (!event.shiftKey && i === controls.length - 1) || i < 0) {
      event.preventDefault();
      controls[event.shiftKey ? controls.length - 1 : 0].focus();
    }
  }

  function initPrototypeGallery() {
    const gallery = document.getElementById("prototype-gallery");
    const items = qsa("[data-prototype-gallery-item]");
    if (!gallery || items.length !== 4 || typeof gallery.showModal !== "function") return;

    const image = qs("[data-prototype-gallery-image]", gallery);
    const counter = qs("[data-prototype-gallery-counter]", gallery);
    const label = qs("[data-prototype-gallery-label]", gallery);
    const summary = qs("[data-prototype-gallery-summary]", gallery);
    const status = qs("[data-prototype-gallery-status]", gallery);
    const closeButton = qs("[data-prototype-gallery-close]", gallery);
    const previousButton = qs("[data-prototype-gallery-previous]", gallery);
    const nextButton = qs("[data-prototype-gallery-next]", gallery);
    if (!image || !counter || !label || !summary || !status || !closeButton || !previousButton || !nextButton) return;

    let currentIndex = 0;
    const zoom = qs(".gallery-zoom", gallery);
    const frame = qs(".gallery-frame", gallery);
    function setZoom(enlarged) {
      frame.classList.toggle("enlarged", enlarged);
      frame.tabIndex = enlarged ? 0 : -1;
      zoom.setAttribute("aria-pressed", String(enlarged));
      zoom.textContent = enlarged ? "Fit image" : "Zoom in";
      // The receipt is in a right-hand drawer. Other screens start at the main pane.
      const offset = Number(items[currentIndex].dataset.zoomStart || .25);
      frame.scrollLeft = enlarged ? image.width * offset : 0;
      frame.scrollTop = 0;
    }
    zoom?.addEventListener("click", () => setZoom(!frame.classList.contains("enlarged")));
    frame?.addEventListener("keydown", (event) => {
      if (frame.classList.contains("enlarged") && event.key.startsWith("Arrow")) event.stopPropagation();
    });
    let returnFocus = null;

    const setSlide = (index) => {
      currentIndex = (index + items.length) % items.length;
      const item = items[currentIndex];
      const source = qs("img", item);
      const figure = item.closest("figure");
      const title = item.dataset.galleryLabel || qs("figcaption strong", figure)?.textContent?.trim() || source?.alt || "Prototype screen";
      const description = item.dataset.gallerySummary || qs("figcaption p", figure)?.textContent?.trim() || "";
      if (!source) return;

      if (zoom && frame) setZoom(false);
      image.src = item.href;
      image.alt = source.alt;
      image.width = Number(source.getAttribute("width")) || 1920;
      image.height = Number(source.getAttribute("height")) || 1200;
      counter.textContent = `${String(currentIndex + 1).padStart(2, "0")} / ${String(items.length).padStart(2, "0")}`;
      label.textContent = title;
      summary.textContent = description;
      status.textContent = `Screenshot ${currentIndex + 1} of ${items.length}: ${title}.`;
      previousButton.setAttribute("aria-label", `Show previous screenshot before ${title}`);
      nextButton.setAttribute("aria-label", `Show next screenshot after ${title}`);
    };

    const move = (offset) => setSlide(currentIndex + offset);

    items.forEach((item, index) => item.addEventListener("click", (e) => {
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      returnFocus = item;
      setSlide(index);
      gallery.showModal();
      closeButton.focus();
    }));

    previousButton.addEventListener("click", () => move(-1));
    nextButton.addEventListener("click", () => move(1));
    closeButton.addEventListener("click", () => gallery.close());
    gallery.addEventListener("click", (e) => { if (e.target === gallery) gallery.close(); });
    gallery.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") { e.preventDefault(); move(-1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); move(1); }
    });
    gallery.addEventListener("close", () => {
      if (returnFocus?.isConnected) returnFocus.focus();
      returnFocus = null;
    });
  }

  function initBreadcrumbs() {
    const path = relativePath();
    const heroInner = qs(".article-hero-inner, .error-hero-inner");
    if (!path || path.endsWith("/") || !heroInner || qs(".breadcrumbs", heroInner)) return;

    // Walkthroughs already link back to the series above the title.
    if (qs("#demo-title, .error-code", heroInner)) return;
    const label = routeLabels[path] || qs("h1")?.textContent?.trim() || "Current page";
    const crumbs = [["", "StatePort"]];
    if (path.startsWith("docs/") && path !== "docs/") crumbs.push(["docs/", "Documentation"]);
    else if (path.startsWith("papers/") && path !== "papers/") crumbs.push(["papers/", "Papers"]);
    else if (path.startsWith("demos/")) crumbs.push(["demos/", "Walkthroughs"]);
    else if (path.startsWith("download/") && path !== "download/") crumbs.push(["download/", "Download"]);
    crumbs.push([path, label]);

    const nav = el("nav", "breadcrumbs");
    nav.setAttribute("aria-label", "Breadcrumb");
    const list = el("ol");
    crumbs.forEach(([route, text], i) => {
      const item = el("li");
      if (i === crumbs.length - 1) {
        const current = el("span", "", text);
        current.setAttribute("aria-current", "page");
        item.append(current);
      } else {
        const link = el("a", "", text);
        link.href = new URL(route, siteRoot).href;
        item.append(link);
      }
      list.append(item);
    });
    nav.append(list);
    heroInner.prepend(nav);
  }

  function classifyDocumentationLink(path) {
    const groups = [
      ["History", ["docs/layer9-preview.html"]],
      ["Start", ["docs/", "docs/getting-started.html", "docs/everyday-work.html", "catalog/"]],
      ["Set up", ["templates", "project-state", "study-state", "models"].map((n) => `docs/${n}.html`)],
      ["Operate", ["updates", "security-and-privacy", "limitations", "troubleshooting"].map((n) => `docs/${n}.html`)],
      ["Reference", ["docs/faq.html", "docs/reference.html", "papers/", "papers/stateware-whitepaper-public-v2.0.html", "papers/stateport-local-implementation-v1.0.html", "releases/"]],
    ];
    return groups.find(([, paths]) => paths.includes(path))?.[0] || "More";
  }

  function initDocumentationNavigation() {
    const aside = qs(".doc-sidebar:not(.doc-sidebar--wide-only)");
    const nav = aside ? qs("nav", aside) : null;
    if (!aside || !nav) return;

    const anchors = qsa(":scope > a", nav);
    const docs = aside.getAttribute("aria-label") === "Documentation sections";
    if (docs && anchors.length > 7) {
      const orderedGroups = ["Start", "Set up", "Operate", "Reference", "History", "More"];
      const linksByGroup = new Map(orderedGroups.map((g) => [g, []]));
      anchors.forEach((a) => linksByGroup.get(classifyDocumentationLink(relativePath(a.href))).push(a));

      const fragment = document.createDocumentFragment();
      orderedGroups.forEach((group) => {
        const groupLinks = linksByGroup.get(group);
        if (!groupLinks.length) return;
        const wrapper = el("div", "doc-nav-group");
        const links = el("div", "doc-nav-group-links");
        groupLinks.forEach((link) => links.append(link));
        wrapper.append(el("p", "doc-nav-group-label", group), links);
        fragment.append(wrapper);
      });
      nav.replaceChildren(fragment);
    }

    if (aside.hasAttribute("data-track-sections")) trackSections(anchors);
    if (anchors.length < 4) return;

    aside.classList.add("doc-nav-enhanced");
    if (!nav.id) nav.id = "documentation-navigation";
    const navLabel = docs ? "Browse documentation" : aside.getAttribute("aria-label");
    const toggle = el("button", "doc-nav-toggle", navLabel);
    toggle.type = "button";
    toggle.setAttribute("aria-controls", nav.id);
    toggle.setAttribute("aria-expanded", "false");
    nav.dataset.open = "false";
    aside.insertBefore(toggle, nav);
    const setOpen = (open, restoreFocus = false) => {
      nav.dataset.open = String(open);
      toggle.setAttribute("aria-expanded", String(open));
      if (restoreFocus) toggle.focus();
    };
    toggle.addEventListener("click", () => setOpen(nav.dataset.open !== "true"));
    nav.addEventListener("click", (e) => {
      if (e.target.closest('a[href^="#"]')) setOpen(false);
    });
    aside.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && nav.dataset.open === "true" && window.matchMedia("(max-width: 800px)").matches) {
        setOpen(false, true);
      }
    });
  }

  function trackSections(links) {
    const sections = links.filter((link) => link.getAttribute("href").startsWith("#"))
      .map((link) => ({ link, target: document.getElementById(link.hash.slice(1)) }))
      .filter(({ target }) => target);
    let current = sections.find(({ link }) => link.hasAttribute("aria-current"));
    let scheduled = false;
    function update() {
      scheduled = false;
      const line = Math.max(110, window.innerHeight * 0.25);
      let nearest = -Infinity;
      let active;
      for (const section of sections) {
        const top = section.target.getBoundingClientRect().top;
        if (top <= line && top > nearest) {
          active = section;
          nearest = top;
        }
      }
      if (current === active) return;
      current?.link.removeAttribute("aria-current");
      active?.link.setAttribute("aria-current", "location");
      current = active;
    }
    function schedule() {
      if (!scheduled) requestAnimationFrame(update);
      scheduled = true;
    }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    update();
  }

  function initVideoControls() {
    for (const video of qsa(".media-player video, .prototype-stage video")) {
      const transcript = qs(".video-transcript", video.parentElement);
      if (!transcript) continue;
      const controls = el("div", "video-actions");
      video.after(controls);
      if ((document.fullscreenEnabled && video.requestFullscreen) || video.webkitEnterFullscreen) {
        const expand = el("button", "video-fullscreen", "Full screen");
        expand.type = "button";
        expand.addEventListener("click", async () => {
          try {
            if (document.fullscreenEnabled && video.requestFullscreen) await video.requestFullscreen();
            else video.webkitEnterFullscreen();
          } catch {
            const fallback = el("a", "", "Open video");
            fallback.href = video.currentSrc || qs("source", video).src;
            expand.replaceWith(fallback);
            fallback.focus();
          }
        });
        controls.append(expand);
      }
      // Use the native disclosure for both the mobile action and the no-script path.
      controls.append(transcript);
      function revealTranscript() {
        if (location.hash === "#" + transcript.id) transcript.open = true;
      }
      window.addEventListener("hashchange", revealTranscript);
      revealTranscript();
    }
  }

  function uniqueHeadingId(heading) {
    if (heading.id) return heading.id;
    const base = heading.textContent.toLowerCase().trim().replace(/[^a-z0-9\s-]/g, "").replace(/\s+/g, "-").replace(/-+/g, "-") || "section";
    let candidate = base;
    let suffix = 2;
    while (document.getElementById(candidate)) {
      candidate = `${base}-${suffix}`;
      suffix += 1;
    }
    heading.id = candidate;
    return candidate;
  }

  function initPageTableOfContents() {
    const article = qs(".prose:not([data-no-toc])");
    if (!article) return;
    const existing = qs(".page-toc", article);
    if (existing) {
      existing.open = window.matchMedia("(min-width: 801px)").matches;
      return;
    }

    const headings = qsa(":scope > h2, :scope > h3", article);
    if (headings.length < 3) return;

    const details = el("details", "page-toc");
    details.open = window.matchMedia("(min-width: 801px)").matches;
    const list = el("ol");
    const linksById = new Map();

    headings.forEach((heading) => {
      const id = uniqueHeadingId(heading);
      const item = el("li");
      item.dataset.level = heading.tagName.slice(1);
      const link = el("a", "", heading.textContent.trim());
      link.href = `#${id}`;
      link.addEventListener("click", () => { if (window.matchMedia("(max-width: 800px)").matches) details.open = false; });
      item.append(link);
      list.append(item);
      linksById.set(id, link);
    });

    details.append(el("summary", "", "On this page"), list);
    const notice = qs(":scope > .notice--quiet", article);
    if (notice) notice.insertAdjacentElement("afterend", details);
    else article.prepend(details);

    if (!("IntersectionObserver" in window)) return;
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
        if (!visible) return;
        linksById.forEach((link) => link.removeAttribute("aria-current"));
        linksById.get(visible.target.id)?.setAttribute("aria-current", "location");
      },
      { rootMargin: "-15% 0px -72% 0px", threshold: [0, 1] },
    );
    headings.forEach((h) => observer.observe(h));
  }

  function initPagination() {
    const article = qs(".prose");
    if (!article || qs(".doc-pagination", article)) return;

    const path = relativePath();
    if (!path.startsWith("docs/")) return;
    const sequence = documentationSequence;
    const index = sequence.findIndex(([route]) => route === path);
    if (index <= 0) return;

    const pagination = el("nav", "doc-pagination");
    pagination.setAttribute("aria-label", "Previous and next pages");
    const createLink = (entry, direction) => {
      if (!entry) {
        const spacer = el("span");
        spacer.setAttribute("aria-hidden", "true");
        return spacer;
      }
      const link = el("a");
      link.href = new URL(entry[0], siteRoot).href;
      link.append(el("small", "", direction), el("strong", "", entry[1]));
      return link;
    };
    pagination.append(createLink(sequence[index - 1], "Previous"), createLink(sequence[index + 1], "Next"));
    article.append(pagination);
  }

  async function copyText(text) {
    if (navigator.clipboard?.writeText && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const textarea = el("textarea", "sr-only");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    document.body.append(textarea);
    textarea.select();
    const copied = document.execCommand("copy");
    textarea.remove();
    if (!copied) throw new Error("Copy command was rejected");
  }

  function initCodeCopy() {
    const blocks = qsa(".prose pre, .code-panel");
    if (!blocks.length) return;

    const status = el("p", "copy-status");
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    status.hidden = true;
    document.body.append(status);
    let statusTimer = 0;
    let lastButton;

    blocks.forEach((block) => {
      if (qs(":scope > .copy-button", block)) return;
      const text = (qs("code", block) || block).textContent;
      const button = el("button", "copy-button", "Copy");
      button.type = "button";
      button.setAttribute("aria-label", "Copy code to clipboard");
      button.addEventListener("click", async () => {
        try {
          await copyText(text);
          button.textContent = "Copied";
          status.className = "copy-status sr-only";
          status.textContent = "Code copied to the clipboard.";
        } catch {
          button.textContent = "Select";
          status.className = "copy-status";
          status.textContent = "Copy was unavailable. Select the code manually.";
        }
        status.hidden = false;
        if (lastButton && lastButton !== button) lastButton.textContent = "Copy";
        lastButton = button;
        window.clearTimeout(statusTimer);
        statusTimer = window.setTimeout(() => {
          button.textContent = "Copy";
          status.hidden = true;
        }, 2200);
      });
      block.append(button);
    });
  }

  function initDocumentationFilter() {
    const input = qs("[data-doc-filter]");
    const catalogue = qs("[data-doc-catalogue]");
    if (!input || !catalogue) return;

    const entries = qsa("[data-doc-entry]", catalogue);
    const groups = qsa(".docs-group", catalogue);
    const status = document.getElementById("documentation-filter-status");
    const empty = qs("[data-doc-filter-empty]");

    const applyFilter = () => {
      const query = input.value.trim().toLowerCase();
      let visibleCount = 0;
      entries.forEach((entry) => {
        const visible = !query || `${entry.textContent} ${entry.dataset.keywords || ""}`.toLowerCase().includes(query);
        entry.hidden = !visible;
        if (visible) visibleCount += 1;
      });
      groups.forEach((g) => { g.hidden = !qs("[data-doc-entry]:not([hidden])", g); });
      if (status) status.textContent = query ? `${visibleCount} topic${visibleCount === 1 ? "" : "s"} shown.` : "";
      if (empty) empty.hidden = visibleCount !== 0;
    };

    input.addEventListener("input", applyFilter);
    input.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && input.value) {
        input.value = "";
        applyFilter();
      }
    });
  }

  function setCurrentYear() {
    qsa("[data-current-year]").forEach((e) => { e.textContent = String(new Date().getFullYear()); });
  }

  try {
    initSiteNavigation();
    initReveals();
    initPrototypeGallery();
    initVideoControls();
    qsa("dialog").forEach((dialog) => dialog.addEventListener("keydown", (e) => trapDialogFocus(dialog, e)));
    initBreadcrumbs();
    initDocumentationNavigation();
    initPageTableOfContents();
    initPagination();
    initCodeCopy();
    initDocumentationFilter();
    setCurrentYear();
  } catch (error) {
    qsa(".reveal").forEach((e) => e.classList.add("is-visible"));
    console.error("StatePort progressive enhancements failed.", error);
  }
})();
