#!/usr/bin/env python3
"""Apply agreed fact-check edits (lessons-src/_checks/*.edits.json) to lessons already in the app.

Run on a fresh index.html (part of the regen). For each edit, the exact old string is replaced in
index.html (as written, or as it appears JSON-escaped). For spoken lines, the new English line
gets its Japanese in narration/ja/51_factfix.tsv, the old line's Japanese row is removed, and
lines_en.json is updated, so the narration builder records the corrected line.
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(APP, 'narration'))
from build_narr import narr_key
P = os.path.join(APP, 'index.html'); s = open(P, encoding='utf-8').read()
NAR = os.path.join(APP, 'narration'); LP = os.path.join(NAR, 'lines_en.json')
lines = json.load(open(LP, encoding='utf-8'))
ja_new, drop, n, miss = {}, set(), 0, []
ja_all = {}
override = {}
for t in glob.glob(os.path.join(NAR, 'ja', '*.tsv')):
    for r in open(t, encoding='utf-8').read().splitlines():
        if '\t' in r: ja_all.setdefault(r.split('\t', 1)[0], r.split('\t', 1)[1])
def forms(t):
    out = [t, json.dumps(t, ensure_ascii=False)[1:-1], json.dumps(t)[1:-1], t.replace('"', '\\"')]
    out.append(t.replace('\u2014', '\\u2014').replace('"', '\\"'))
    return [x for i, x in enumerate(out) if x and x not in out[:i]]
for f in sorted(glob.glob(os.path.join(HERE, '_checks', '*.edits.json'))):
    for e in json.load(open(f, encoding='utf-8'))['edits']:
        old, new = e['old'], e['new']
        if old == new:  # Japanese-only fix: the English is right, only Aoi's line changes
            if e.get('ja'):  # rewrite the row where it lives, so line collectors that read it still find it
                override[narr_key(old)] = e['ja'].replace('\t', ' ').replace('\n', ' '); n += 1
            continue
        done = False
        for o, nw in zip(forms(old), forms(new)):
            if o in s:
                s = s.replace(o, nw); done = True; break
        if not done:
            miss.append((os.path.basename(f), old[:80])); continue
        n += 1
        ko, kn = narr_key(old), narr_key(new)
        if e.get('ja'):
            ja_new[kn] = e['ja'].replace('\t', ' ').replace('\n', ' ')
            drop.add(ko)
        elif ko in ja_all:  # quiz text is spoken too: keep its Japanese if no new one was given
            ja_new.setdefault(kn, ja_all[ko])
        for x in lines:
            if x['key'] == ko:
                x['key'], x['text'] = kn, new
open(P, 'w', encoding='utf-8').write(s)
json.dump(lines, open(LP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for t in glob.glob(os.path.join(NAR, 'ja', '*.tsv')):
    if t.endswith('51_factfix.tsv'): continue
    rows = open(t, encoding='utf-8').read().splitlines(True)
    keep = [r for r in rows if r.split('\t', 1)[0] not in drop]
    keep = ['%s\t%s\n' % (r.split('\t', 1)[0], override[r.split('\t', 1)[0]]) if r.split('\t', 1)[0] in override else r for r in keep]
    if keep != rows: open(t, 'w', encoding='utf-8').write(''.join(keep))
open(os.path.join(NAR, 'ja', '51_factfix.tsv'), 'w', encoding='utf-8').write(''.join('%s\t%s\n' % kv for kv in sorted(ja_new.items())))
print('apply_edits: %d edits applied, %d spoken lines re-voiced, %d not found' % (n, len(ja_new) + len(override), len(miss)))
for m in miss: print('  NOT FOUND', *m)
