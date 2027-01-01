#!/usr/bin/env python3
"""Checks the published v8 files themselves (run from the repository root).

Exits non-zero on any violation:
  order     numbers ascend and never repeat; every hadith has a كتاب
  names     every narrator span lies on whole words of its own hadith, spans
            do not overlap, every id exists
  glosses   every meaning lies inside its own hadith
  sharh     every commentary belongs to an existing number; no text is stored
            under two numbers; a self-label («301 - …») agrees with its key;
            a cross-reference points to an explained hadith of the same كتاب
  manifest  sizes and SHA-256 agree
"""
import collections, glob, gzip, hashlib, json, os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'v9'
PEOPLE = 8965
AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
LET = re.compile(r'[\u0621-\u0652\u0670\u0671]')
err = collections.Counter(); ex = {}
def bad(k, *a):
    err[k] += 1; ex.setdefault(k, []).append(a)
tot = collections.Counter()
man = json.load(open(f'{ROOT}/manifest.json'))
for f, m in man.items():
    d = open(f'{ROOT}/{f}', 'rb').read()
    if len(d) != m['bytes'] or hashlib.sha256(d).hexdigest() != m['sha256']: bad('manifest', f)
for f in sorted(glob.glob(f'{ROOT}/*.json.gz')):
    b = os.path.basename(f)[:-8]
    if b.startswith('sharh_'): continue
    d = json.loads(gzip.open(f).read()); H = {}; prev = 0
    kit = {c['id']: c['arabic'] for c in d['chapters']}
    for h in d['hadiths']:
        n, t = h['idInBook'], h['arabic']
        if n <= prev: bad('order', b, n)
        prev = n; H[n] = h
        if not kit.get(h['chapterId']): bad('kitab', b, n)
        end = 0
        for s, l, i in h.get('n', []):
            e = s + l
            if s < end or l <= 0 or e > len(t): bad('name-span', b, n, s, l)
            elif (s and LET.match(t[s-1]) and LET.match(t[s]) and not re.search(r'(?<![\u0621-\u064a])[وفبلك][\u064b-\u0652]*$', t[:s])) or (e < len(t) and LET.match(t[e])): bad('name-word', b, n, t[max(0, s-8):e+8])
            if not -1 <= i < PEOPLE: bad('name-id', b, n, i)
            tot[b, 'linked' if i >= 0 else 'unresolved'] += 1; end = e
    tot[b, 'hadiths'] = len(H)
    s = json.loads(gzip.open(f'{ROOT}/sharh_{b}.json.gz').read()); seen = {}; S = {e['num']: e for e in s['entries']}
    if len(S) != len(s['entries']): bad('sharh-dup-number', b)
    for n, e in S.items():
        if n not in H: bad('sharh-number', b, n); continue
        t = H[n]['arabic']
        for a, l, g, src in e.get('g', []):
            if a < 0 or l <= 0 or a + l > len(t) or not g.strip(): bad('gloss', b, n, a, l)
            tot[b, 'meanings'] += 1
        if 'ref' in e:
            r = S.get(e['ref'], {})
            if 'sharh' not in r or 'sharh' in e: bad('ref', b, n, e['ref'])
            elif H[e['ref']]['chapterId'] != H[n]['chapterId']: bad('ref-kitab', b, n, e['ref'])
            tot[b, 'refs'] += 1
        if 'sharh' in e:
            x = e['sharh']; tot[b, 'sharh'] += 1
            m = re.match(r'^\s*[\[(]?\s*(\d{1,4})\s*[\])]?\s*[-–—]\s', x.translate(AR))
            if m and int(m.group(1)) != n: bad('sharh-label', b, n, x[:60])
            if len(x) > 80:
                if x in seen: bad('sharh-twice', b, n, seen[x])
                seen[x] = n
    print(b, {k[1]: v for k, v in tot.items() if k[0] == b})
for k, v in err.items(): print('FAIL', k, v, ex[k][:5])
sys.exit(1 if err else 0)
