// Export the two-page cheat sheet: node export.js <abs path to html> <out basename>
// Writes <out>.pdf (US Letter, two pages) and <out>-1.png, <out>-2.png.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 816, height: 1056 }, deviceScaleFactor: 2 });
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(400);
  const over = await p.$$eval('.page', ps => ps.map((e, i) => {
    const cols = [...e.querySelectorAll('.col')].map(c => c.scrollHeight - c.clientHeight);
    return { page: i + 1, overflow: e.scrollHeight - e.clientHeight, cols };
  }));
  console.log(JSON.stringify(over));
  const pages = await p.$$('.page');
  for (let i = 0; i < pages.length; i++) await pages[i].screenshot({ path: `${process.argv[3]}-${i + 1}.png` });
  await p.pdf({ path: process.argv[3] + '.pdf', width: '8.5in', height: '11in', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await b.close();
})();
