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
    "papers/": "Reading room",
    "download/": "Download and installation status",
    "tutorials/site-orientation.html": "Video field guide",
    "tutorials/": "Tutorials",
    "tutorials/first-application.html": "First application",
    "tutorials/reading-a-receipt.html": "Read a receipt",
    "papers/stateware-whitepaper-public-v1.1.html": "Stateware paper",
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
    ["troubleshooting.html", "Troubleshooting"],
    ["faq.html", "FAQ"],
    ["lifecycle.html", "Lifecycle"],
    ["updates.html", "Updates and removal"],
    ["governance.html", "Governed change"],
    ["hosts-and-portability.html", "Hosts and portability"],
    ["security-and-privacy.html", "Security and privacy"],
    ["platform-support.html", "Platform support"],
    ["limitations.html", "Current limitations"],
    ["foundations.html", "Why StatePort exists"],
    ["model.html", "Core model"],
    ["deployments.html", "Container deployments"],
    ["reference.html", "Glossary and concepts"],
    ["evidence-and-roadmap.html", "Roadmap"],
    ["agent-kits.html", "Agent Kits roadmap"],
    ["prototype-walkthrough.html", "Product walkthrough"],
  ].map(([p, l]) => [`docs/${p}`, l]);

  Object.assign(routeLabels, Object.fromEntries(documentationSequence));

  const tutorialSequence = [
    ["tutorials/", "Tutorials home"],
    ["tutorials/first-application.html", "Design a first application"],
    ["tutorials/reading-a-receipt.html", "Read a governed receipt"],
  ];

  function relativePath(url = window.location.href) {
    const pathname = new URL(url, window.location.href).pathname;
    const rootPath = siteRoot.pathname;
    if (!pathname.startsWith(rootPath)) return pathname.replace(/^\/+/, "");
    return decodeURIComponent(pathname.slice(rootPath.length)).replace(/^\/+/, "");
  }

  function setNavigationFocusability(nav, links, focusable) {
    if ("inert" in nav) nav.inert = !focusable;
    links.forEach((link) => {
      if (focusable) link.removeAttribute("tabindex");
      else link.tabIndex = -1;
    });
  }

  function initPrimaryNavigation() {
    const navToggle = qs(".nav-toggle");
    const nav = qs(".site-nav");
    if (!navToggle || !nav) return;

    const mobileViewport = window.matchMedia("(max-width: 800px)");
    const links = qsa("a", nav);
    const label = qs(".sr-only", navToggle);

    const setMenu = (open, { focusFirst = false, restoreFocus = false } = {}) => {
      nav.dataset.open = String(open);
      navToggle.setAttribute("aria-expanded", String(open));
      if (label) label.textContent = open ? "Close navigation" : "Open navigation";
      if (mobileViewport.matches) {
        nav.setAttribute("aria-hidden", String(!open));
        setNavigationFocusability(nav, links, open);
      } else {
        nav.removeAttribute("aria-hidden");
        setNavigationFocusability(nav, links, true);
      }
      if (focusFirst && links[0]) links[0].focus();
      if (restoreFocus) navToggle.focus();
    };

    const syncViewport = () => setMenu(false);
    syncViewport();

    navToggle.addEventListener("click", () => {
      const open = nav.dataset.open !== "true";
      setMenu(open, { focusFirst: open });
    });
    links.forEach((link) => link.addEventListener("click", () => { if (mobileViewport.matches) setMenu(false); }));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && nav.dataset.open === "true" && mobileViewport.matches) setMenu(false, { restoreFocus: true });
    });
    document.addEventListener("pointerdown", (e) => {
      if (mobileViewport.matches && nav.dataset.open === "true" && !nav.contains(e.target) && !navToggle.contains(e.target)) {
        setMenu(false, { restoreFocus: true });
      }
    });
    if (typeof mobileViewport.addEventListener === "function") mobileViewport.addEventListener("change", syncViewport);
    else mobileViewport.addListener(syncViewport);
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
    let returnFocus = null;

    const setSlide = (index) => {
      currentIndex = (index + items.length) % items.length;
      const item = items[currentIndex];
      const source = qs("img", item);
      const figure = item.closest("figure");
      const title = item.dataset.galleryLabel || qs("figcaption strong", figure)?.textContent?.trim() || source?.alt || "Prototype screen";
      const description = item.dataset.gallerySummary || qs("figcaption p", figure)?.textContent?.trim() || "";
      if (!source) return;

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
      if (e.key === "Tab") trapDialogFocus(gallery, e);
      else if (e.key === "ArrowLeft") { e.preventDefault(); move(-1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); move(1); }
    });
    gallery.addEventListener("close", () => {
      if (returnFocus?.isConnected) returnFocus.focus();
      returnFocus = null;
    });
  }

  function initDiagramSpotlight() {
    const images = qsa("figure.diagram-figure img, figure.paper-diagram img");
    if (!images.length || typeof HTMLDialogElement === "undefined") return;

    let dialog, titleEl, imgEl, viewEl, footerEl, capEl, closeBtn, returnFocus;

    const ensureDialog = () => {
      if (dialog) return dialog;
      dialog = el("dialog", "diagram-spotlight");
      dialog.setAttribute("aria-labelledby", "diagram-spotlight-title");

      const shell = el("div", "diagram-spotlight-shell");
      const header = el("header", "diagram-spotlight-header");
      titleEl = el("h2", "diagram-spotlight-title");
      titleEl.id = "diagram-spotlight-title";

      closeBtn = el("button", "diagram-spotlight-close");
      closeBtn.type = "button";
      closeBtn.setAttribute("aria-label", "Close enlarged diagram");
      const x = el("span", "", "×");
      x.setAttribute("aria-hidden", "true");
      closeBtn.append(x);
      header.append(titleEl, closeBtn);

      viewEl = el("div", "diagram-spotlight-viewport");
      viewEl.tabIndex = 0;
      imgEl = el("img", "diagram-spotlight-image");
      viewEl.append(imgEl);

      footerEl = el("footer", "diagram-spotlight-footer");
      capEl = el("p", "diagram-spotlight-caption");
      footerEl.append(capEl);

      shell.append(header, viewEl, footerEl);
      dialog.append(shell);
      document.body.append(dialog);

      closeBtn.addEventListener("click", () => dialog.close());
      dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
      dialog.addEventListener("keydown", (e) => trapDialogFocus(dialog, e));
      dialog.addEventListener("close", () => {
        if (returnFocus?.isConnected) returnFocus.focus();
        returnFocus = null;
      });
      return dialog;
    };

    images.forEach((img) => {
      const figure = img.closest("figure");
      if (!figure || qs(".diagram-zoom-btn", figure)) return;

      const captionEl = qs("figcaption", figure);
      const strong = captionEl ? qs("strong", captionEl) : null;
      const titleText = strong?.textContent?.trim() || "Architecture diagram";
      let captionText = "";
      if (strong) {
        captionText = img.alt || "";
      } else if (captionEl) {
        const clone = captionEl.cloneNode(true);
        qsa(".paper-diagram-links,.diagram-zoom-btn", clone).forEach((n) => n.remove());
        captionText = clone.textContent.trim();
      }

      const btn = el("button", "diagram-zoom-btn");
      btn.type = "button";
      btn.setAttribute("aria-label", `Zoom diagram: ${titleText}`);
      const arrow = el("span", "", "↗");
      arrow.setAttribute("aria-hidden", "true");
      btn.append("Zoom diagram ", arrow);
      if (captionEl) figure.insertBefore(btn, captionEl);
      else figure.append(btn);

      const openSpotlight = (trigger) => {
        const modal = ensureDialog();
        if (typeof modal.showModal !== "function") return;
        const w = Number(img.getAttribute("width")) || img.naturalWidth || 0;
        const h = Number(img.getAttribute("height")) || img.naturalHeight || 0;
        titleEl.textContent = titleText;
        imgEl.src = img.currentSrc || img.src;
        imgEl.alt = img.alt || titleText;
        imgEl.classList.toggle("diagram-spotlight-image--wide", figure.classList.contains("diagram-figure") || (w > 0 && h > 0 && w / h > 2));
        capEl.textContent = captionText;
        footerEl.hidden = !captionText;
        returnFocus = trigger;
        trigger.focus({ preventScroll: true });
        modal.showModal();
        viewEl.scrollLeft = viewEl.scrollTop = 0;
        closeBtn.focus();
      };

      img.addEventListener("click", () => openSpotlight(btn));
      btn.addEventListener("click", () => openSpotlight(btn));
    });
  }

  function initBreadcrumbs() {
    const path = relativePath();
    const heroInner = qs(".article-hero-inner, .error-hero-inner");
    if (!path || !heroInner || qs(".breadcrumbs", heroInner)) return;

    const label = routeLabels[path] || qs("h1")?.textContent?.trim() || "Current page";
    const crumbs = [["", "Home"]];
    if (path.startsWith("docs/") && path !== "docs/") crumbs.push(["docs/", "Documentation"]);
    else if (path.startsWith("tutorials/") && path !== "tutorials/") crumbs.push(["tutorials/", "Tutorials"]);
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
      ["Start", ["faq", "everyday-work", "project-state", "", "getting-started", "templates", "study-state", "foundations", "prototype-walkthrough"].map((n) => `docs/${n}${n ? ".html" : ""}`)],
      ["Design", ["docs/model.html", "tutorials/", "tutorials/first-application.html", "tutorials/reading-a-receipt.html"]],
      ["Operate", ["troubleshooting", "updates", "deployments", "limitations", "lifecycle", "governance", "security-and-privacy", "hosts-and-portability", "platform-support"].map((n) => `docs/${n}.html`)],
      ["Evidence", ["docs/evidence-and-roadmap.html", "docs/reference.html", "docs/agent-kits.html", "papers/stateware-whitepaper-public-v1.1.html", "releases/"]],
    ];
    return groups.find(([, paths]) => paths.includes(path))?.[0] || "More";
  }

  function initDocumentationNavigation() {
    const aside = qs('.doc-sidebar[aria-label="Documentation sections"]');
    const nav = aside ? qs("nav", aside) : null;
    if (!aside || !nav) return;

    const anchors = qsa(":scope > a", nav);
    if (anchors.length > 7) {
      const orderedGroups = ["Start", "Design", "Operate", "Evidence", "More"];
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

    if (qsa("a", nav).length < 6) return;

    aside.classList.add("doc-nav-enhanced");
    if (!nav.id) nav.id = "documentation-navigation";
    const toggle = el("button", "doc-nav-toggle", "Browse documentation");
    toggle.type = "button";
    toggle.setAttribute("aria-controls", nav.id);
    toggle.setAttribute("aria-expanded", "false");
    nav.dataset.open = "false";
    aside.insertBefore(toggle, nav);
    toggle.addEventListener("click", () => {
      const open = nav.dataset.open !== "true";
      nav.dataset.open = String(open);
      toggle.setAttribute("aria-expanded", String(open));
    });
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
    const sequence = path.startsWith("docs/") ? documentationSequence : path.startsWith("tutorials/") ? tutorialSequence : null;
    if (!sequence) return;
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
          status.textContent = "Code copied to the clipboard.";
        } catch {
          button.textContent = "Select";
          status.textContent = "Copy was unavailable. Select the code manually.";
        }
        status.hidden = false;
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
    initPrimaryNavigation();
    initReveals();
    initPrototypeGallery();
    initDiagramSpotlight();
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
