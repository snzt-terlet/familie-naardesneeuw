#!/usr/bin/env python3
"""Maakt plekken.json (eten, wc en picknick bij de pistes) uit OpenStreetMap.
Gebruik: python3 plekken_maken.py poi.json netwerk.json plekken.json"""
import json, math, sys
E = json.load(open(sys.argv[1]))['elements']; N = json.load(open(sys.argv[2])); P = N['p']
K = {i for p in N['pistes'] for i in p[4]} | {l[4][k] for l in N['liften'] for k in (0, -1)}
def d(a, b): return math.hypot((a[0]-b[0])*111195, (a[1]-b[1])*77940)
S = dict(restaurant='restaurant', cafe='café', bar='bar', pub='bar', fast_food='snackbar', alpine_hut='berghut', biergarten='bar', ice_cream='snackbar')
uit = []
for e in E:
    t = e['tags']; c = e.get('center', e); p = [round(c['lat'], 5), round(c['lon'], 5)]
    a, k = min((d(p, P[i]), i) for i in K)
    if a > 250 or t.get('access') in ('private', 'no') or t.get('disused') == 'yes': continue
    s = t.get('amenity') or t.get('tourism') or t.get('leisure'); naam = (t.get('name') or '').strip()
    if s in S:
        if naam and 'scolaire' not in naam.lower(): uit.append(['eten', naam, *p, P[k][2], S[s], t.get('phone') or t.get('contact:phone') or t.get('mobile') or ''])
    elif s == 'toilets': uit.append(['wc', naam, *p, P[k][2], 'klanten' if t.get('access') == 'customers' else 'rolstoel' if t.get('wheelchair') == 'yes' else '', ''])
    elif s in ('picnic_table', 'picnic_site') and not any(q[0] == 'picknick' and d(q[2:4], p) < 60 for q in uit): uit.append(['picknick', naam, *p, P[k][2], '', ''])
json.dump(uit, open(sys.argv[3], 'w'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter; print(Counter(q[0] for q in uit))
