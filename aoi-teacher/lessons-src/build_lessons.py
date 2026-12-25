#!/usr/bin/env python3
"""Turn lessons-src/*.json into app lessons inside index.html, plus Aoi's narration lists.

Idempotent: run it on a fresh index.html (the regen copies one in first). It
  - adds the new icons, each section's lesson array, quiz subject, Teacher section and group;
  - appends lessons to existing arrays for files with "append_to";
  - writes narration/ja/50_<file>.tsv (key TAB Japanese) and adds the English lines to
    narration/lines_en.json, and adds tap-to-hear Japanese words to narration/words.tsv.
See SPEC.md for the format.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(APP, 'narration'))
from build_narr import narr_key  # noqa: E402

P = os.path.join(APP, 'index.html')
s = open(P, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:90])
    s = s.replace(a, b)


def js(v):
    return json.dumps(v, ensure_ascii=False)


ICONS = {
    'scalpel': '<path d="M14.5 3.5l6 6-9.5 9.5-3.5-.5-.5-3.5z"/><path d="M7.5 15L3 21"/><path d="M12 7l5 5"/>',
    'ballot': '<rect x="4" y="11" width="16" height="9" rx="1.5"/><path d="M8 11V5.5a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1V11"/><path d="M10 8l1.5 1.5L14.5 6"/><path d="M8 15h8"/>',
    'coin': '<ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7"/><path d="M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>',
    'leaf': '<path d="M5 19c0-8 5-14 15-15-1 10-7 15-15 15z"/><path d="M5 19l8-8"/>',
    'dragon': '<path d="M4 16c3-1 4-4 7-4s4 3 7 2c1.5-.5 2.5-2 2.5-3.5"/><path d="M20.5 10.5l-2-1 .5-2"/><path d="M9 12.5L7.5 7l4 3 2-4.5 1 5.5"/><path d="M4 16l-1 3 3-1.5"/>',
    'paw': '<ellipse cx="12" cy="16" rx="4.5" ry="3.8"/><circle cx="6" cy="10.5" r="1.8"/><circle cx="9.5" cy="6.5" r="1.8"/><circle cx="14.5" cy="6.5" r="1.8"/><circle cx="18" cy="10.5" r="1.8"/>',
    'scales': '<path d="M12 3v18"/><path d="M7 21h10"/><path d="M4 7h16"/><path d="M6 7l-3 7a3 3 0 0 0 6 0z"/><path d="M18 7l-3 7a3 3 0 0 0 6 0z"/>',
    'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M12 8l1.2 2.5 2.8.4-2 2 .5 2.8-2.5-1.3-2.5 1.3.5-2.8-2-2 2.8-.4z"/>',
    'steth': '<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13v3a4 4 0 0 0 8 0v-2"/><circle cx="18" cy="12" r="2"/>',
}

COLORS = {'#5cc8ff', '#ff9ecf', '#ffd166', '#06d6a0', '#ef476f', '#b9a4ff', '#8d98b3', '#eef3ff', '#8ecae6'}


def visual(v):
    if not v:
        return None
    t = v['type']
    if t == 'stat':
        return 'anStat(%s, %s, %s, %s, %s)' % (js(v['big']), js(v['label']), js(v.get('sub', '')), js(v.get('emo', '')), js(v.get('col', '#5cc8ff')))
    if t == 'steps':
        return 'anSteps(%s, %s)' % (js(v['title']), js(v['rows']))
    if t == 'vs':
        return 'anVs(%s, %s, %s, %s)' % (js(v['t1']), js(v['l1']), js(v['t2']), js(v['l2']))
    if t == 'time':
        return 'anTime(%s)' % js(v['rows'])
    if t == 'bars':
        return 'anBars(%s, %s, %s)' % (js(v['title']), js(v['rows']), js(v.get('foot', '')))
    if t == 'words':
        return 'r5Words(%s)' % js(v['list'])
    if t == 'cards':
        return 'crRow(%s)' % js(v['list'])
    if t == 'term':
        return 'termWin(%s, %s)' % (js(v['title']), js(v['lines']))
    raise ValueError('unknown visual ' + t)


def lesson_js(L):
    beats = []
    for b in L['beats']:
        vx = visual(b.get('visual'))
        beats.append('{text:%s%s}' % (js(b['text']), (', visual:function(){ return ' + vx + '; }') if vx else ''))
    return ('{id:%s, ch:%s, title:%s, icon:%s, blurb:%s,\n  beats:[\n   %s],\n  quiz:%s}' %
            (js(L['id']), js(L.get('ch', '')), js(L['title']), js(L.get('icon', 'book')), js(L['blurb']),
             ',\n   '.join(beats), js(L['quiz'])))


files = sorted(glob.glob(os.path.join(HERE, '*.json')))
files = [f for f in files if not os.path.basename(f).startswith('_')]
# Only files whose fact-check is finished (all three checkers + agreed fixes applied) go into the app.
_pp = os.path.join(HERE, '_checks', '_passed.txt')
_passed = set(open(_pp).read().split()) if os.path.exists(_pp) else set()
for f in files:
    b = os.path.basename(f)[:-5]
    if b not in _passed:
        print('build_lessons: waiting for fact-check:', b)
        t = os.path.join(APP, 'narration', 'ja', '50_%s.tsv' % b)
        if t and os.path.exists(t): os.remove(t)
files = [f for f in files if os.path.basename(f)[:-5] in _passed]
sections, appends, lines, tsv_rows, words = [], {}, [], {}, {}

for f in files:
    D = json.load(open(f, encoding='utf-8'))
    base = os.path.splitext(os.path.basename(f))[0]
    rows = []
    sec = D.get('section')
    secid = sec['id'] if sec else D.get('append_sec', base)
    for L in D['lessons']:
        assert 7 <= len(L['beats']) <= 14 or D.get('short_ok'), (L['id'], len(L['beats']))
        for q in L['quiz']:
            assert len(q) == 4 and 0 <= q[2] < len(q[1]), (L['id'], q[0])
        pairs = [(L['blurb'], L['blurb_ja'])] + [(b['text'], b['ja']) for b in L['beats']]
        for en, ja in pairs:
            k = narr_key(en)
            rows.append((k, ja.replace('\t', ' ').replace('\n', ' ')))
            lines.append({'key': k, 'sec': secid, 'mod': L['title'], 'text': en})
        for b in L['beats']:
            v = b.get('visual') or {}
            if v.get('type') == 'words':
                for w in v['list']:
                    words[w[0]] = w[3] if len(w) > 3 else w[0]
            if v.get('type') == 'cards':
                for c in v['list']:
                    if c.get('jp'):
                        words[c['jp']] = c.get('kana') or c['jp']
    tsv_rows[base] = rows
    if sec:
        sections.append((sec, D['lessons'], D.get('group')))
    else:
        appends.setdefault(D['append_to'], []).extend(D['lessons'])

# icons, before ico() is defined
rep('function ico(name){', 'Object.assign(ICON_PATHS, ' + js(ICONS) + ');\nfunction ico(name){')

# extra lessons for existing arrays: pushed straight after the array is closed
# extra lessons for sections built from lessons-src: join them to that section's own list
for sec, Ls0, group in sections:
    Ls0.extend(appends.pop('SEC_' + sec['key'].upper(), []))

for arr, Ls in appends.items():
    i = s.index('var %s = [' % arr)
    j = s.index('\n];', i) + 3
    s = s[:j] + '\n/* Round 33: more lessons (lessons-src) */\n%s.push(%s);' % (arr, ',\n'.join(lesson_js(L) for L in Ls)) + s[j:]

# new sections: arrays + quiz subjects before TEACHER_SECTIONS, entries before General Knowledge
decl, entries = [], []
GROUP = {}
for sec, Ls, group in sections:
    arr = 'SEC_' + sec['key'].upper()
    decl.append('var %s = [\n%s\n];\ninfoSubject(%s, %s, %s);' % (arr, ',\n'.join(lesson_js(L) for L in Ls), js(sec['key']), js(sec['title']), arr))
    entries.append('  {id:%s, title:%s, icon:%s, blurb:%s,\n   modules:function(){ return chModules(%s, %s, %s); }},' %
                   (js(sec['id']), js(sec['title']), js(sec['icon']), js(sec['blurb']), arr, js(sec['key']), js(sec.get('tag', sec['title']))))
    GROUP.setdefault(group or 'Callings', []).append(sec['id'])
if decl:
    rep('var TEACHER_SECTIONS = [', '/* ---------- Round 33: study sections from lessons-src ---------- */\n' + '\n'.join(decl) + '\nvar TEACHER_SECTIONS = [')
    rep('  {id:"gk", title:"General Knowledge"', '\n'.join(entries) + '\n  {id:"gk", title:"General Knowledge"')
    for g, ids in GROUP.items():
        m = re.search(r'\["' + re.escape(g) + r'", \[([^\]]*)\]', s)
        if m:
            s = s[:m.end(1)] + ', ' + ', '.join(js(x) for x in ids) + s[m.end(1):]
        else:
            rep('  ["Life, Home & Work",', '  [%s, %s, "fly", "person"],\n  ["Life, Home & Work",' % (js(g), js(ids)))

open(P, 'w', encoding='utf-8').write(s)

# narration lists
NAR = os.path.join(APP, 'narration')
for base, rows in tsv_rows.items():
    with open(os.path.join(NAR, 'ja', '50_' + base + '.tsv'), 'w', encoding='utf-8') as fh:
        fh.write(''.join('%s\t%s\n' % r for r in rows))
LP = os.path.join(NAR, 'lines_en.json')
L0 = json.load(open(LP, encoding='utf-8'))
have = {x['key'] for x in L0}
for x in lines:
    if x['key'] not in have:
        L0.append(x)
        have.add(x['key'])
open(LP, 'w', encoding='utf-8').write(json.dumps(L0, ensure_ascii=False, indent=0))
WP = os.path.join(NAR, 'words.tsv')
wt = open(WP, encoding='utf-8').read()
known = {l.split('\t')[0] for l in wt.splitlines() if l and not l.startswith('#')}
add = [w for w in words if w not in known]
if add:
    with open(WP, 'a', encoding='utf-8') as fh:
        fh.write(''.join('%s\t%s\n' % (w, words[w]) for w in add))
print('lessons-src: %d files, %d sections, %d appended lessons, %d lines, %d new words' %
      (len(files), len(sections), sum(len(v) for v in appends.values()), len(lines), len(add)))
