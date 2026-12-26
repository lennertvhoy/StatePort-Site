(() => {
  "use strict";

  const figures = document.querySelectorAll("figure.diagram-figure, figure.paper-diagram");
  if (!figures.length || !window.HTMLDialogElement?.prototype.showModal) return;

  const make = (tag, name, text) => {
    const node = document.createElement(tag);
    node.className = "diagram-spotlight" + (name ? "-" + name : "");
    if (text) node.textContent = text;
    return node;
  };
  const button = (name, text, label) => {
    const node = make("button", name, text);
    node.type = "button";
    if (label) node.setAttribute("aria-label", label);
    return node;
  };

  const dialog = make("dialog");
  const shell = make("div", "shell");
  const header = make("header", "header");
  const title = make("h2", "title");
  title.id = "diagram-spotlight-title";
  dialog.setAttribute("aria-labelledby", title.id);
  const close = button("close", "×", "Close viewer");
  header.append(title, close);

  const tools = make("div", "tools");
  const hint = make("span", "hint");
  const minus = button("minus", "−", "Zoom out");
  const plus = button("plus", "+", "Zoom in");
  const scale = make("output", "scale");
  scale.setAttribute("aria-label", "Zoom relative to fit");
  const fit = button("fit", "Fit");
  tools.append(hint, minus, scale, plus, fit);

  const view = make("div", "viewport");
  view.tabIndex = 0;
  view.setAttribute("role", "region");
  view.setAttribute("aria-label", "Image view. Use arrow keys to pan.");
  const image = make("img", "image");
  image.draggable = false;

  const footer = make("footer", "footer");
  const map = button("map", "", "Tap the overview to move, or press Enter to centre");
  map.title = "Jump to this part of the image";
  const thumbnail = make("img", "thumbnail");
  thumbnail.alt = "";
  thumbnail.draggable = false;
  const frame = make("span", "frame");
  map.append(frame);
  const caption = make("p", "caption");
  footer.append(map, caption);
  shell.append(header, tools, view, footer);
  dialog.append(shell);
  document.body.append(dialog);

  let opener, detailWidth, fitWidth, maxWidth, initialTop;

  // The rectangle shows the visible fraction of the full image, including at the edges.
  function locate() {
    if (!dialog.open) return;
    const { scrollLeft, scrollTop, scrollWidth, scrollHeight, clientWidth, clientHeight } = view;
    frame.style.left = 100 * scrollLeft / scrollWidth + "%";
    frame.style.top = 100 * scrollTop / scrollHeight + "%";
    frame.style.width = 100 * clientWidth / scrollWidth + "%";
    frame.style.height = 100 * clientHeight / scrollHeight + "%";
  }

  function centre(x, y) {
    view.scrollLeft = x * image.width - view.clientWidth / 2;
    view.scrollTop = y * image.height - view.clientHeight / 2;
    locate();
  }

  function zoom(width, start = false) {
    const x = (view.scrollLeft + view.clientWidth / 2) / view.scrollWidth;
    const y = (view.scrollTop + view.clientHeight / 2) / view.scrollHeight;
    image.width = Math.min(maxWidth, Math.max(fitWidth, Math.round(width)));
    const fitted = image.width === fitWidth;
    minus.disabled = fitted;
    plus.disabled = image.width === maxWidth;
    fit.textContent = fitted ? "Detail" : "Fit";
    scale.textContent = Math.round(100 * image.width / fitWidth) + "%";
    const touch = matchMedia("(pointer: coarse)").matches;
    hint.textContent = fitted ? "Tap + to zoom" : touch ? "Swipe to pan" : "Drag to pan";
    view.classList.toggle("is-pannable", !fitted);
    if (start) {
      // Open on the first plot, below the chart's title margin.
      view.scrollTo(0, image.height * initialTop);
      locate();
    } else {
      centre(x, y);
    }
  }

  function measure(start = false) {
    if (!dialog.open || !image.naturalWidth) return;
    const fitted = image.width === fitWidth;
    fitWidth = Math.floor(Math.min(view.clientWidth, (view.clientHeight - 1) * image.width / image.height));
    maxWidth = Math.max(detailWidth, fitWidth) * 2;
    zoom(start ? Math.max(detailWidth, fitWidth) : fitted ? fitWidth : image.width, start);
  }

  close.onclick = () => dialog.close();
  dialog.onclick = (event) => { if (event.target === dialog) dialog.close(); };
  dialog.onclose = () => opener?.focus({ preventScroll: true });
  minus.onclick = () => zoom(image.width / 1.4);
  plus.onclick = () => zoom(image.width * 1.4);
  fit.onclick = () => {
    if (image.width === fitWidth) zoom(Math.max(detailWidth, fitWidth * 1.5), true);
    else zoom(fitWidth);
  };
  image.onload = () => measure(true);
  if (window.ResizeObserver) new ResizeObserver(() => measure()).observe(view);
  else window.addEventListener("resize", () => measure());
  view.addEventListener("scroll", locate, { passive: true });
  map.onclick = (event) => {
    const rect = map.getBoundingClientRect();
    if (image.width === fitWidth) fit.click();
    if (!event.detail) centre(0.5, 0.5);
    else centre((event.clientX - rect.left) / rect.width, (event.clientY - rect.top) / rect.height);
  };

  // Native overflow handles swipes and keyboard scrolling. Mouse users can drag too.
  view.onpointerdown = (event) => {
    if (event.pointerType !== "mouse" || event.button !== 0 || event.target !== image) return;
    view.setPointerCapture(event.pointerId);
    const x = view.scrollLeft + event.clientX;
    const y = view.scrollTop + event.clientY;
    view.onpointermove = (move) => view.scrollTo(x - move.clientX, y - move.clientY);
  };
  view.onlostpointercapture = () => { view.onpointermove = null; };

  for (const figure of figures) {
    const source = figure.querySelector("img");
    if (!source) continue;
    const labelId = figure.getAttribute("aria-labelledby");
    const label = labelId && document.getElementById(labelId);
    const strong = figure.querySelector("figcaption strong");
    const chart = !!figure.closest(".paper-charts");
    const heading = label?.textContent || strong?.textContent || figure.getAttribute("aria-label") || source.alt;
    const description = strong ? source.alt : figure.querySelector("figcaption")?.textContent;
    const kind = chart ? "chart" : "diagram";
    const trigger = button("trigger", `Zoom ${kind} ↗`, `Zoom ${kind} · ${heading}`);
    trigger.className = "diagram-zoom-btn";
    trigger.setAttribute("aria-haspopup", "dialog");
    figure.insertBefore(trigger, figure.querySelector("figcaption"));

    function open() {
      opener = trigger;
      title.textContent = heading;
      caption.textContent = description || "";
      const wide = figure.classList.contains("diagram-figure");
      dialog.classList.toggle("is-wide", wide);
      // Scale the 200 dpi chart dimensions to keep 8 pt ticks near 14 CSS pixels.
      const width = Number(source.getAttribute("width")) || source.naturalWidth;
      detailWidth = Math.round(width * (chart ? 130 / 200 : wide ? 0.48 : 1.2));
      initialTop = Number(figure.dataset.zoomTop) || 0;
      image.alt = source.alt;
      image.width = detailWidth;
      // A lazy picture may still have an empty currentSrc when the button is tapped.
      const vector = figure.querySelector('source[type="image/svg+xml"]')?.srcset;
      image.src = thumbnail.src = vector || source.currentSrc || source.src;
      view.append(image);
      map.prepend(thumbnail);
      trigger.focus({ preventScroll: true });
      dialog.showModal();
      measure(true);
      close.focus();
    }
    trigger.onclick = source.onclick = open;
  }
})();
