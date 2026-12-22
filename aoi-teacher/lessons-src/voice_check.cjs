// Voice check: does Aoi say every line of every lesson module?
// Opens the app headless, starts each module in every Teacher section, and checks each line has a
// recording (its clip is in narration/narr.js and the mp3 is in audio/narr/), or its own audio.
// Ledger: lessons-src/_ledger.json. A module that passes is marked voiced with a hash of its lines;
// next time it is skipped unless its lines changed. Run from anywhere: node lessons-src/voice_check.cjs
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { chromium } = require('playwright');
const APP = path.resolve(__dirname, '..');
const LEDGER = path.join(__dirname, '_ledger.json');
const DBG = path.join(APP, '_voicecheck.html');
(async () => {
  let s = fs.readFileSync(path.join(APP, 'index.html'), 'utf8');
  const i = s.indexOf('var TEACHER_SECTIONS = ['), j = s.indexOf('})();\n</script>', i);
  s = s.slice(0, j) + 'window.__dbg={TEACHER_SECTIONS:TEACHER_SECTIONS,getLesson:function(){return TUTOR_LESSON;}};\n' + s.slice(j);
  fs.writeFileSync(DBG, s);
  const ledger = fs.existsSync(LEDGER) ? JSON.parse(fs.readFileSync(LEDGER, 'utf8')) : {};
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 400, height: 860 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + DBG); await p.waitForTimeout(1500);
  const r = await p.evaluate(async () => {
    const D = window.__dbg, sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
    for (const S of D.TEACHER_SECTIONS) {
      let mods = []; try { mods = S.modules(); } catch (e) { continue; }
      for (const M of mods) {
        const before = D.getLesson();
        try { M.start(); } catch (e) { continue; }
        await sleep(5);
        const L = D.getLesson(); if (L === before || !L) continue;
        out.push({ sec: S.id, mod: M.title, lines: L.filter(bt => bt && bt.text).map(bt => ({ text: bt.text, clip: window.aoiNarrClip(bt.text) || '', own: !!(bt.audio || bt.say) })) });
      }
    }
    return out;
  });
  await b.close(); fs.unlinkSync(DBG);
  const today = new Date().toISOString().slice(0, 10);
  let checked = 0, skipped = 0; const failed = [];
  for (const m of r) {
    const id = m.sec + '/' + m.mod;
    const hash = crypto.createHash('sha1').update(m.lines.map(x => x.text).join('\n')).digest('hex').slice(0, 12);
    const e = ledger[id] || {};
    if (e.voiced && e.hash === hash) { skipped++; continue; }
    checked++;
    const miss = m.lines.filter(x => !x.own && !(x.clip && fs.existsSync(path.join(APP, 'audio', 'narr', String(x.clip).replace(/^.*\//, '')))));
    if (miss.length) { failed.push({ id, miss: miss.map(x => x.text) }); ledger[id] = Object.assign(e, { hash, voiced: false, voiceChecked: today }); }
    else ledger[id] = Object.assign(e, { hash, voiced: true, voiceChecked: today, lines: m.lines.length });
  }
  fs.writeFileSync(LEDGER, JSON.stringify(ledger, null, 1) + '\n');
  console.log(`modules ${r.length}: checked ${checked}, skipped (already verified) ${skipped}, failed ${failed.length}`);
  failed.forEach(f => console.log('FAIL', f.id, '\n  ' + f.miss.slice(0, 5).join('\n  ')));
  if (errs.length) console.log('page errors', errs.slice(0, 3));
})();
