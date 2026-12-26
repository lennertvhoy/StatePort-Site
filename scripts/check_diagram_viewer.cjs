// Run with Playwright and a local site server, as for check_paper_diagrams.cjs.
const assert = require("node:assert/strict");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.env.PAPER_BASE || "http://127.0.0.1:4194";

async function swipe(session, x, y, dx, dy) {
  for (let step = 0; step <= 10; step++) {
    await session.send("Input.dispatchTouchEvent", {
      type: step ? "touchMove" : "touchStart",
      touchPoints: [{ x: x + dx * step / 10, y: y + dy * step / 10 }],
    });
    await new Promise(resolve => setTimeout(resolve, 20));
  }
  // Pause the finger before lifting so inertial scrolling does not consume the next tap.
  await new Promise(resolve => setTimeout(resolve, 150));
  await session.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
}

async function testViewer(page, session, path, title, minWidth) {
  await page.goto(base + path);
  const charts = page.locator(".paper-charts");
  if (await charts.count()) await charts.locator("summary").tap();
  const opener = page.locator(".diagram-zoom-btn").first();
  await opener.tap();
  const dialog = page.getByRole("dialog", { name: title });
  const image = dialog.locator(".diagram-spotlight-image");
  const viewport = dialog.locator(".diagram-spotlight-viewport");
  await dialog.getByText("Swipe to pan").waitFor();
  await image.evaluate(img => img.decode());
  await dialog.evaluate(el => Promise.all(el.getAnimations().map(anim => anim.finished)));
  const width = (await image.boundingBox()).width;
  assert.ok(width >= minWidth, `Image opens at only ${width}px`);
  assert.match(await image.getAttribute("src"), /\.svg$/);
  const box = await viewport.boundingBox();
  await swipe(session, box.x + box.width - 30, box.y + box.height / 2, -230, 0);
  await page.waitForFunction(() => document.querySelector(".diagram-spotlight-viewport").scrollLeft > 100);
  if (await charts.count()) {
    const top = await viewport.evaluate(el => el.scrollTop);
    await swipe(session, 180, box.y + box.height - 30, 0, -235);
    await page.waitForFunction(y => document.querySelector(".diagram-spotlight-viewport").scrollTop > y + 100, top);
  }
  const button = name => dialog.getByRole("button", { name, exact: true });
  await button("Zoom in").tap();
  assert.ok((await image.boundingBox()).width > width);
  await button("Zoom out").tap();
  assert.ok(Math.abs((await image.boundingBox()).width - width) <= 1);
  await button("Fit").tap();
  assert.ok(await viewport.evaluate(el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight));
  await button("Detail").tap();
  const map = await dialog.locator(".diagram-spotlight-map").boundingBox();
  await page.touchscreen.tap(map.x + map.width - 3, map.y + map.height / 2);
  assert.ok(await viewport.evaluate(el => el.scrollLeft + el.clientWidth >= el.scrollWidth - 1));
  await button("Close viewer").tap();
  await dialog.waitFor({ state: "hidden" });
  assert.ok(await opener.evaluate(el => el === document.activeElement));
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_BIN, headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
    const session = await page.context().newCDPSession(page);
    await testViewer(page, session, "/papers/stateport-empirical-benchmark-v1.0.html", /Scores by template/, 1500);
    await testViewer(page, session, "/", /How StatePort reviews changes/, 720);
    assert.deepEqual(errors, []);
    console.log("Mobile chart and diagram controls passed at 390 × 844.");
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
