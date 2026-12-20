/** Render the 1200 by 630 sharing card from the same screenshot used on the site.
 * Run with Node.js and Playwright installed, with Chromium available to Playwright.
 */
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright')
const { resolve } = require('node:path')
const { readFileSync } = require('node:fs')
const assert = require('node:assert/strict')
const assets = resolve(__dirname, '../assets')
const local = (name, type) => 'data:image/' + type + ';base64,' + readFileSync(resolve(assets, name)).toString('base64')

async function render() {
  const browser = await chromium.launch({ headless: true })
  try {
    const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, offline: true })
    await page.setContent(`<!doctype html><html lang="en"><title>StatePort</title>
      <style>
        * { box-sizing: border-box }
        body { margin: 0; background: #faf6ef; color: #141d32; font: 26px/1.35 Arial, sans-serif }
        main { width: 1200px; height: 630px; position: relative; overflow: hidden; padding: 58px 0 0 66px }
        header { display: flex; align-items: center; gap: 14px; font-size: 41px; font-weight: 700; letter-spacing: -1.6px }
        header img { width: 55px; height: 55px }
        h1 { font: 65px/1.02 Georgia, serif; margin: 47px 0 24px; letter-spacing: -2.7px }
        h1 span { color: #1d59b7 }
        p { color: #3a4860; margin: 0; width: 485px; font-size: 28px }
        .scene { position: absolute; left: 570px; inset-block: 0; right: 0; background: #e6edf9; display: grid; place-items: center }
        .window { width: 567px; background: white; border-radius: 14px; box-shadow: 0 18px 36px #17254428, 0 0 0 1px #1c49892b; overflow: hidden; }
        .sample { display: block; width: 100%; }
        .cap { display: flex; height: 36px; align-items: center; padding-inline: 14px; background: #f7f9fd; border-bottom: 1px solid #dfe4ea; gap: 7px }
        .cap i { width: 9px; height: 9px; background: #a4b5cb; border-radius: 9px }
        .cap b { font: 13px monospace; color: #546683; margin-left: 32px }
        footer { position: absolute; left: 66px; bottom: 56px; padding-top: 21px; width: 442px; border-top: 1px solid #b1b8c5; font-weight: 600; font-size: 21px }
      </style>
      <main>
        <header><img src="${local('favicon.svg','svg+xml')}" alt="">StatePort</header>
        <h1>Keep your AI<br>work in files<br><span>you control.</span></h1>
        <p>Run small apps locally. Review changes before saving them.</p>
        <footer>Linux and Windows 11 with Ubuntu</footer>
        <div class="scene"><div class="window"><div class="cap"><i></i><i></i><i></i><b>127.0.0.1:21780</b></div>
        <img class="sample" alt="The study sample running in StatePort" src="${local('media/stateport-hero-preview.png','png')}"></div></div>
      </main></html>`)
    await page.evaluate(() => Promise.all(Array.from(document.images, image => image.decode())))
    const fits = await page.evaluate(() => {
      const box = selector => document.querySelector(selector).getBoundingClientRect()
      return box('p').bottom < box('footer').top && box('.sample').right < innerWidth && box('.sample').bottom < innerHeight
    })
    assert(fits, 'The sharing card contents must fit')
    await page.screenshot({path:resolve(assets,'media/stateport-social-card.png')})
  } finally { await browser.close() }
}
render().catch(error => { console.error(error.message); process.exitCode = 1 })
