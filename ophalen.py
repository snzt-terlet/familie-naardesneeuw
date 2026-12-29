#!/usr/bin/env python3
"""Leest de openbare stand van La Plagne en print stand.json voor bijwerken.py.

Gebruik: python3 ophalen.py > /tmp/stand.json && python3 bijwerken.py < /tmp/stand.json
"""
import json, re, sys, unicodedata, urllib.request, pathlib
BASIS = 'https://ouvertures.la-plagne.com/datas_'
TYPES = dict(SURFACE_LIFT='sleeplift', CHAIRLIFT='stoeltjeslift', DETACHABLE_CHAIRLIFT='stoeltjeslift', GONDOLA='gondel',
             TRAM='kabelbaan', MAGIC_CARPET='loopband', ROPE_TOW='touwlift', FUNITEL='funitel')
NAMEN = {'GLACIERS 1 - RETOUR ROCHE DE MIO': 'GLACIERS 1, TERUG NAAR ROCHE DE MIO', 'GLACIERS 1 - VERS LIVE3000': 'GLACIERS 1, NAAR LIVE 3000'}
KLEUR = dict(GREEN='groen', BLUE='blauw', RED='rood', BLACK='zwart')
LAWINE = dict(LOW=1, MODERATE=2, CONSIDERABLE=3, HIGH=4, VERY_HIGH=5)
NIVEAU = {'514': 'berg', '512': 'midden', '513': 'dal'}

def haal(naam):
    v = urllib.request.Request(BASIS + naam + '.json', headers={'User-Agent': 'familie-naardesneeuw (+https://github.com/snzt-terlet/familie-naardesneeuw)'})
    with urllib.request.urlopen(v, timeout=30) as r:
        return json.load(r)

def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).upper()
    s = s.strip(' .'); return NAMEN.get(s, s)

def reden(l):
    t = norm((l.get('message') or {}).get('fr_FR') or ''); uit = []
    for pat, nl in ((r'MANQUE DE NEIGE|FAIBLE ENNEIGEMENT', 'Te weinig sneeuw'), (r'\bVENT', 'Harde wind'), (r'AVALANCHE', 'Lawinegevaar'),
                    (r'TECHNIQUE|PANNE|MAINTENANCE', 'Technische storing of onderhoud'), (r'POUR LA JOURNEE', 'Dicht voor vandaag')):
        if re.search(pat, t): uit.append(nl)
    m = re.search(r"OUVERTURE VERS (\d+) ?H ?(\d\d)?", t)
    if m: uit.append(f"Verwacht open rond {m[1]}{':' + m[2] if m[2] else ''} uur")
    if not uit and l['openingStatus'] == 'STOPPED': uit.append('Tijdelijk stilgelegd')
    return ', '.join([uit[0]] + [u[0].lower() + u[1:] for u in uit[1:]]) if uit else ''

def main(stat, dyn):
    D = json.loads(pathlib.Path(__file__).with_name('data.json').read_text(encoding='utf-8'))
    sleutel = {(norm(l['naam']), l['type']): f"{l['naam']}|{l['type']}" for s in D['sectoren'] for l in s['liften']}
    nu = {q['id']: q for q in dyn['poi']}
    dicht, uren, n, op = {}, {}, 0, 0
    status = {}   # per piste en lift, voor de routezoeker: '1 09:05 - 16:30' is open, '0 ...' is dicht
    for q in dyn['poi']:
        for x in q.get('lifts', []) + q.get('trails', []):
            status[x['id']] = f"{int(x['openingStatus'] == 'OPEN')} {' / '.join(x.get('openings') or [])}".strip()
    pistes = {k: [0, 0] for k in KLEUR.values()}
    for p in stat['poi']:
        q = nu.get(p['id'], {}); ls = {l['id']: l for l in q.get('lifts', [])}; ts = {t['id']: t for t in q.get('trails', [])}
        for l in p.get('lifts', []):
            k = sleutel.get((norm(l['name']), TYPES.get(l['liftType'], l['liftType'])))
            if not k: sys.exit(f"Onbekende lift: {l['name']} ({l['liftType']})")
            if l['id'] not in ls: sys.exit(f"Geen status voor {l['name']}")
            s = ls[l['id']]; n += 1
            if s['openingStatus'] == 'OPEN': op += 1
            else: dicht[k] = reden(s)
            u = [x.replace(' - ', '–') for x in s.get('openings') or []]
            if len(u) == 1: uren[k] = u[0]
        for t in p.get('trails', []):
            if t['trailType'] == 'DOWNHILL_SKIING' and t['trailLevel'] in KLEUR:
                c = pistes[KLEUR[t['trailLevel']]]; c[1] += 1; c[0] += ts.get(t['id'], {}).get('openingStatus') == 'OPEN'
    sneeuw = dict(berg=None, midden=None, dal=None); gevaar = []
    for s in dyn.get('snow', []):
        if s['id'] in NIVEAU: sneeuw[NIVEAU[s['id']]] = s.get('snowTotal')
        if s.get('avalanche') in LAWINE: gevaar.append(LAWINE[s['avalanche']])
    return dict(sneeuw=sneeuw, lawine=max(gevaar, default=None), pistes=pistes, liften_open=op, liften_totaal=n, dicht=dicht, uren=uren, status=status)

if __name__ == '__main__':
    print(json.dumps(main(haal('statics'), haal('dynamics')), ensure_ascii=False))
