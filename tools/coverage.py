"""Compares our commands with the feature list of the Rust WordCraft: coverage.py CATALOG.rs"""
import re, subprocess, sys, collections
have = {l.split('\t')[0] for l in subprocess.run(['./build/wordcraft', 'commands'], capture_output=True, text=True).stdout.splitlines()}
have |= set(re.findall(r'^([a-z]+\.\w+)\|', open('app/ribbon.blood').read(), re.M))
text = open(sys.argv[1]).read()
rows = [l.split('|') for l in text[text.index('CATALOG'):].splitlines() if l.count('|') == 3 and re.match(r'^[A-Z]', l)]
by = collections.defaultdict(lambda: [0, 0, []])
for tab, group, name, cid in rows:
    b = by[tab]; b[1] += 1
    if cid in have: b[0] += 1
    else: b[2].append(cid)
for t, b in by.items(): print(f'{t}: {b[0]}/{b[1]}  missing: {" ".join(b[2])}')
print('total', sum(b[0] for b in by.values()), 'of', len(rows))
