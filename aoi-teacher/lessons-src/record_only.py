#!/usr/bin/env python3
"""Record only the clips whose Japanese is in the given narration/ja/*.tsv files (e.g. fact-checked ones),
leaving other unrecorded lines (not yet fact-checked) for later. Usage: record_only.py 51_factfix.tsv [...]"""
import json, os, subprocess, sys
NAR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'narration')
want = set()
for t in sys.argv[1:]:
    for r in open(os.path.join(NAR, 'ja', t), encoding='utf-8').read().splitlines():
        if '\t' in r: want.add(r.split('\t', 1)[1])
cp = os.path.join(NAR, 'clips.json'); allc = open(cp, encoding='utf-8').read()
sel = [c for c in json.loads(allc) if c['tts'] in want]
open(cp, 'w', encoding='utf-8').write(json.dumps(sel, ensure_ascii=False))
try:
    subprocess.run([sys.executable, os.path.join(NAR, 'gen_narr.py')], check=True, cwd=NAR)
finally:
    open(cp, 'w', encoding='utf-8').write(allc)
print('recorded from', len(sel), 'selected clips')
