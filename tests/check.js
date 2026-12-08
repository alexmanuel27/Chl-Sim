// Headless check of index.html. Run: node tests/check.js  (needs Playwright with Chromium)
// Fails if the page logs errors or failed assertions, if the propagation speed changes the
// physics, if the row and column totals (% of the maximum) disagree or fall outside 0-100 %, or if the
// sensor readings and the phenomena switches do not behave as expected.
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 1400 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (['error', 'assert'].includes(m.type())) errors.push(m.text()); });
  await page.goto('file://' + path.resolve(__dirname, '../index.html'));

  const set = (id, v) => page.evaluate(([id, v]) => {
    const el = document.getElementById(id); el.value = v; el.dispatchEvent(new Event('input'));
  }, [id, String(v)]);
  const totals = () => page.evaluate(() => ['rowtotal', 'coltotal'].map(id => parseFloat(document.getElementById(id).textContent)));

  await set('lambda', 430); await set('conc', 3); await page.click('#switch');
  await set('speed', 3); await page.waitForTimeout(3000); const fast = await totals();
  await set('speed', 0.3); await page.waitForTimeout(9000); const slow = await totals();

  const field = await page.$('#field'), box = await field.boundingBox();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2); await page.mouse.down();
  await page.mouse.move(box.x + box.width / 2 + 100, box.y + box.height / 2 + 30, { steps: 5 }); await page.mouse.up();

  // sensors and phenomena switches (3x speed so the readings settle quickly)
  await set('speed', 3); await page.waitForTimeout(2500);
  const sensors = () => page.evaluate(() => ['s90', 's180f', 's180l'].map(id => parseFloat(document.getElementById(id).textContent)));
  const toggle = async k => { await page.click(`[data-ph=${k}]`); await page.waitForTimeout(3000); };
  const base = await sensors();
  await toggle('leak'); const noLeak = await sensors(); await toggle('leak');
  await toggle('reabs'); const noReabs = await sensors(); await toggle('reabs');
  await toggle('absorb'); const noAbs = await sensors(); await toggle('absorb');

  const problems = [...errors];
  if (!(fast[0] > 0 && fast[0] <= 100)) problems.push(`total should be between 0 and 100 % of the maximum (got ${fast[0]})`);
  if (fast[0] !== fast[1]) problems.push(`row total ${fast[0]} != column total ${fast[1]}`);
  if (Math.abs(fast[0] - slow[0]) > 1) problems.push(`speed changed the result: ${fast[0]} at 3x vs ${slow[0]} at 0.3x`);
  if (Math.abs(base[0] - 130.5) > 3) problems.push(`90° sensor should read ~130.5 a.u. at 3 ug/mL and 430 nm (got ${base[0]})`);
  if (!(base[2] > 15 && base[2] < 30)) problems.push(`180° LED leak should be 15-30 a.u. at 3 ug/mL (got ${base[2]})`);
  if (noLeak[2] !== 0 || Math.abs(noLeak[0] - base[0]) > 1) problems.push(`switching the leak off should only zero the leak (got ${noLeak})`);
  if (!(noReabs[0] > base[0] * 1.05)) problems.push(`switching re-absorption off should raise the 90° reading (${base[0]} -> ${noReabs[0]})`);
  if (!(noAbs[0] < 1 && noAbs[1] < 1 && noAbs[2] > base[2])) problems.push(`switching absorption off should remove the fluorescence and raise the leak (${noAbs})`);
  await browser.close();
  console.log(problems.length ? 'FAIL\n- ' + problems.join('\n- ') : `OK (total ${fast[0]} at 3x and ${slow[0]} at 0.3x)`);
  process.exit(problems.length ? 1 : 0);
})();
