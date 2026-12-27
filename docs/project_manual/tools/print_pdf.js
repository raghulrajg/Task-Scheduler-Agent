// Print an HTML file to PDF with Chromium, using the page size and margins of its CSS (@page).
//
//   node tools/print_pdf.js IN.html OUT.pdf
//
// Used by tools/build_manual.py. Needs Node 18+ and Playwright with Chromium.
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const [input, output] = process.argv.slice(2);
  if (!input || !output) {
    console.error('usage: node tools/print_pdf.js IN.html OUT.pdf');
    process.exit(2);
  }
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(input), { waitUntil: 'load', timeout: 0 });
  await page.evaluate(() => document.fonts.ready);
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: output, preferCSSPageSize: true, printBackground: true, displayHeaderFooter: false });
  await browser.close();
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
