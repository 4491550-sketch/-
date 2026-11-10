const { chromium } = require('playwright');
const [,, html, outDir, fps, dur, only] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + html);
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(async () => { for (const f of ['Rubik','Secular','Heebo','Noto Color Emoji']) await document.fonts.load(`40px "${f}"`, 'אב🧸🎨✏️🎒🧩🪁🚂🦖🎲⚽🚗🖍️📏📓🖊️📐✂️🖌️🧶🌈✨🧮📚🍎🎈📍🎁🎉'); });
  await p.waitForTimeout(800);
  const times = only ? only.split(',').map(Number) : [...Array(Math.round(dur * fps)).keys()].map(i => i / fps);
  let i = 0;
  for (const t of times) {
    await p.evaluate(ms => window.seek(ms), t * 1000);
    await p.screenshot({ path: `${outDir}/f${String(i++).padStart(5, '0')}.${only ? 'png' : 'jpg'}`, ...(only ? {} : { type: 'jpeg', quality: 92 }) });
  }
  await b.close();
})();
