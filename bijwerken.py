#!/usr/bin/env python3
"""Werkt data.json bij met de stand van https://ouvertures.la-plagne.com/

Gebruik: python3 bijwerken.py < stand.json

stand.json, alleen de NIET-open liften staan erin (Fermé, Arrêté, Hors période, ...):
{"sneeuw": {"berg": 162, "midden": 90, "dal": 15}, "lawine": 3,
 "pistes": {"groen": [9,9], "blauw": [76,78], "rood": [21,33], "zwart": [8,19]},
 "liften_open": 68, "liften_totaal": 77,
 "dicht": {"Grangette|sleeplift": "Te weinig sneeuw", "Carella|stoeltjeslift": "Tijdelijk stilgelegd"}}

De sleutel is naam|type zoals in data.json; `python3 bijwerken.py --liften` toont ze allemaal.
Er wordt niets opgeslagen als de aantallen niet kloppen.
"""
import json, sys, datetime, zoneinfo, pathlib
P = pathlib.Path(__file__).with_name('data.json')
D = json.loads(P.read_text(encoding='utf-8'))
L = {f"{l['naam']}|{l['type']}": l for s in D['sectoren'] for l in s['liften']}
if '--liften' in sys.argv:
    print('\n'.join(L)); sys.exit()
S = json.load(sys.stdin)
def eis(ok, tekst):
    if not ok: sys.exit('NIET OPGESLAGEN: ' + tekst)
onbekend = set(S['dicht']) - set(L)
eis(not onbekend, f'onbekende liften: {sorted(onbekend)}')
eis(S['liften_totaal'] == len(L), f"site telt {S['liften_totaal']} liften, data.json {len(L)}")
eis(len(S['dicht']) == S['liften_totaal'] - S['liften_open'], f"{len(S['dicht'])} dichte liften opgegeven, verwacht {S['liften_totaal'] - S['liften_open']}")
for k in ('berg', 'midden', 'dal'):
    v = S['sneeuw'][k]; eis(v is None or (isinstance(v, int) and 0 <= v <= 800), f'sneeuwhoogte {k}: {v}')
eis(S['lawine'] in (None, 1, 2, 3, 4, 5), f"lawinegevaar {S['lawine']}")
for k in ('groen', 'blauw', 'rood', 'zwart'):
    a, b = S['pistes'][k]; eis(0 <= a <= b <= 200, f'pistes {k}')
nu = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Paris')); dag = nu.date().isoformat()
for k, l in L.items():
    l['open'] = k not in S['dicht']
    if l['open']: l['opm'] = l['opm'] if l['opm'].startswith('Pauze') else ''
    else: l['opm'] = str(S['dicht'][k])[:80]
for k, u in S.get('uren', {}).items(): L[k]['uren'] = str(u)[:40]
D['hoogte']['nu'] = [r for r in D['hoogte']['nu'] if not r['v'] and r['d'] < dag] + [dict(d=dag, **{k: S['sneeuw'][k] for k in ('berg', 'midden', 'dal')}, v=False)]
D['lawine'] = S['lawine']; D['pistes'] = {k: S['pistes'][k] for k in ('groen', 'blauw', 'rood', 'zwart')}
if S.get('status'): D['status'] = S['status']
D['bijgewerkt'] = nu.isoformat(timespec='seconds')
P.write_text(json.dumps(D, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(f"Opgeslagen: {dag}, {S['liften_open']}/{len(L)} liften open, sneeuw {S['sneeuw']}")
