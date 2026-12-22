#!/usr/bin/env python3
"""Fact-check consensus for one lessons-src file (or _export file).

  python3 consensus.py todo <base>    after the three checks: writes _checks/<base>.<role>.todo.json,
                                      the other two checkers' flags for each checker to cross-check
  python3 consensus.py merge <base>   after the three cross-checks: writes _checks/<base>.consensus.json

A flag is "agreed" only when all three checkers say the claim is wrong: the one who raised it,
plus both others (agree or fix-wrong, or they raised the same spot themselves). Agreed flags are
fixed before Aoi records anything; the rest are listed as disputed and left as they are.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CK = os.path.join(HERE, '_checks')
ROLES = ['reference', 'official', 'scholarly']


def load(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def flags(base):
    out = []
    for r in ROLES:
        d = load(os.path.join(CK, '%s.%s.json' % (base, r)))
        if not d:
            continue
        for lid, L in d.get('lessons', {}).items():
            for n, f in enumerate(L.get('flags', [])):
                g = dict(f, id='%s:%s:%d' % (r, lid, n), role=r, lesson=lid)
                out.append(g)
    return out


def norm_where(w):
    return (w or '').lower().replace('visual', 'beat').strip()


def main(cmd, base):
    F = flags(base)
    if cmd == 'todo':
        for r in ROLES:
            mine = [f for f in F if f['role'] != r]
            json.dump({'file': base, 'role': r, 'flags': mine}, open(os.path.join(CK, '%s.%s.todo.json' % (base, r)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s: %d flags to cross-check' % (base, len(F)))
        return
    votes = {}
    for r in ROLES:
        d = load(os.path.join(CK, '%s.%s.cross.json' % (base, r))) or {'answers': []}
        for a in d['answers']:
            votes.setdefault(a['id'], {})[r] = a
    agreed, disputed = [], []
    for f in F:
        v = {f['role']: {'vote': 'raised', 'fix': f.get('fix', ''), 'fix_ja': f.get('fix_ja', '')}}
        for g in F:  # another checker flagging the same spot counts as agreement
            if g['role'] != f['role'] and g['lesson'] == f['lesson'] and norm_where(g['where']) == norm_where(f['where']):
                v.setdefault(g['role'], {'vote': 'agree', 'fix': g.get('fix', ''), 'fix_ja': g.get('fix_ja', '')})
        for r, a in votes.get(f['id'], {}).items():
            v.setdefault(r, a)
        wrong = all(r in v and v[r]['vote'] in ('raised', 'agree', 'fix-wrong') for r in ROLES)
        rec = {'id': f['id'], 'lesson': f['lesson'], 'where': f['where'], 'claim': f.get('claim', ''), 'why': f.get('why', ''),
               'verdict': f.get('verdict'), 'fixes': [{'role': r, 'vote': v[r]['vote'], 'fix': v[r].get('fix', ''), 'fix_ja': v[r].get('fix_ja', ''), 'why': v[r].get('why', '')} for r in ROLES if r in v]}
        (agreed if wrong else disputed).append(rec)
    json.dump({'file': base, 'agreed': agreed, 'disputed': disputed}, open(os.path.join(CK, '%s.consensus.json' % base), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%s: %d flags, %d agreed by all three, %d disputed' % (base, len(F), len(agreed), len(disputed)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
