// Exports the lessons already in the app (text, Japanese narration, quiz) to lessons-src/_export/<section>.json,
// in the lessons-src shape, so the fact-checkers can check them like new lessons.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const APP = path.resolve(__dirname, '..'), DBG = path.join(APP, '_export.html');
const { execSync } = require('child_process');
const key = t => execSync(`python3 -c "import sys;sys.path.insert(0,'${APP}/narration');from build_narr import narr_key;import json;print(json.dumps([narr_key(x) for x in json.load(sys.stdin)]))"`, { input: JSON.stringify(t) }).toString();
(async () => {
  let s = fs.readFileSync(path.join(APP, 'index.html'), 'utf8');
  const i = s.indexOf('var TEACHER_SECTIONS = ['), j = s.indexOf('})();\n</script>', i);
  s = s.slice(0, j) + 'window.__dbg={TEACHER_SECTIONS:TEACHER_SECTIONS,getLesson:function(){return TUTOR_LESSON;},SUBJECTS:SUBJECTS};\n' + s.slice(j);
  fs.writeFileSync(DBG, s);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + DBG); await p.waitForTimeout(1500);
  const r = await p.evaluate(async () => {
    const D = window.__dbg, sleep = ms => new Promise(r => setTimeout(r, ms)), out = {};
    for (const S of D.TEACHER_SECTIONS) {
      let mods = []; try { mods = S.modules(); } catch (e) { continue; }
      for (const M of mods) {
        const before = D.getLesson(); try { M.start(); } catch (e) { continue; } await sleep(5);
        const L = D.getLesson(); if (L === before || !L) continue;
        let quiz = [];
        if (M.quiz && D.SUBJECTS[M.quiz.key]) quiz = D.SUBJECTS[M.quiz.key].questions.filter(q => q.cat === M.quiz.cat).map(q => [q.q || q.question, q.c || q.choices, q.a, q.x || q.explain || '']);
        (out[S.id] = out[S.id] || []).push({ id: (M.quiz && M.quiz.cat) || (S.id + '_' + M.title), title: M.title, beats: L.filter(bt => bt && bt.text).map(bt => ({ text: bt.text })), quiz });
      }
    }
    return out;
  });
  await b.close(); fs.unlinkSync(DBG);
  const ja = {};
  for (const f of fs.readdirSync(path.join(APP, 'narration', 'ja'))) for (const l of fs.readFileSync(path.join(APP, 'narration', 'ja', f), 'utf8').split('\n')) { const t = l.split('\t'); if (t.length > 1) ja[t[0]] = t[1]; }
  let n = 0;
  for (const [sec, lessons] of Object.entries(r)) {
    const texts = lessons.flatMap(L => L.beats.map(b => b.text)), keys = JSON.parse(key(texts)); let k = 0;
    lessons.forEach(L => L.beats.forEach(b => { b.ja = ja[keys[k++]] || ''; }));
    fs.writeFileSync(path.join(__dirname, '_export', sec + '.json'), JSON.stringify({ section: sec, existing: true, lessons }, null, 1));
    n += lessons.length;
  }
  console.log('exported', Object.keys(r).length, 'sections,', n, 'modules');
})();
