const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1056, height: 1632 }, deviceScaleFactor: 2 });
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(400);
  await p.screenshot({ path: process.argv[3] + '.png' });
  await p.pdf({ path: process.argv[3] + '.pdf', width: '11in', height: '17in', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
  await b.close();
})();
