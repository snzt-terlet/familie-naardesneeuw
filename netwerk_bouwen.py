#!/usr/bin/env python3
"""Bouwt netwerk.json (pistes en liften van Paradiski als routenetwerk) uit openbare gegevens.
Gebruik: python3 netwerk_bouwen.py <map met osm.json, statics.json, arcs.html (sneeuwbulletin Les Arcs) en hoogte/*.png (terrarium z13)> netwerk.json"""
import html, json, math, pathlib, re, sys, unicodedata
from collections import defaultdict
from PIL import Image
R = pathlib.Path(sys.argv[1])
E = json.load(open(R/'osm.json'))['elements']; S = json.load(open(R/'statics.json'))
def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).upper()
    s = ' '.join(re.sub(r'[^A-Z0-9]+', ' ', s).split())
    s = re.sub(r'^(TKE|TK|TSD|TS|TC) ', '', s); return re.sub(r'^(LES|LE|LA|L|1ER) ', '', s)
ALIAS = {'BOUQUETIN': 'BOUQUETINS', 'RAVINES': 'RAVINE', 'MONT SAINT SAUVEUR': 'MONT ST SAUVEUR', 'BOIS CROZELIN': 'BOIS CROIZELIN', 'ROSSA HAUT': 'ROSSA', 'ROSSA BAS': 'ROSSA',
         'VARIANTE MONT DE LA GUERRE LIAISON LES BOIS': 'MONT DE LA GUERRE', 'VARIANTE EMILE ALLAIS': 'EMILE ALLAIS', 'AIGLON BERGERIE': 'BERGERIE'}
WEG = re.compile(r'^(STADE|FUN SLOPE|SUPERSLALOM|SKI DE BOSSES|ACCES STADE|BOARDER|SNOWPARK)')   # wedstrijdpistes en funparken
LALIAS = {'1800': 'PLAGNE 1800', 'BORSELIERS 3': 'BORSELIERS III', 'GLACIERS 1': 'GLACIERS 1 VERS LIVE3000', 'GLACIERS': 'GLACIERS 1 VERS LIVE3000'}
KL = dict(GREEN=0, BLUE=1, RED=2, BLACK=3); OK = dict(novice=0, easy=1, intermediate=2, advanced=3, expert=3)
T = {}
for p in S['poi']:
    for t in p.get('trails', []):
        if t['trailType'] == 'DOWNHILL_SKIING': T[norm(t['name'])] = t
L = {}
for p in S['poi']:
    for l in p.get('lifts', []): L.setdefault(norm(l['name']), []).append(l)
# Les Arcs: namen uit het bulletin; de sleutel is 'gebied|soort|naam', net als in de uurlijkse status
AP, AL = defaultdict(list), defaultdict(list); nu = None
for stuk in re.split(r'(?=<div class="sector )|(?=<div class="col-lg-6 col-12 prl_group)', re.sub(r'\s+', ' ', (R/'arcs.html').read_text(encoding='utf-8'))):
    m = re.match(r'<div class="sector [^>]*>([^<]*)<', stuk)
    if m: nu = html.unescape(m[1]).strip()
    ty = re.search(r'image/type/([^"]+)\.svg', stuk); n = re.search(r'prl_name"> <div class="text">(.*?)</div>', stuk)
    if 'prl_group' not in stuk[:60] or not ty or not n or nu not in ('ARC 1600', 'ARC 1800', 'ARC 2000', 'PEISEY-VALLANDRY', 'VILLAROGER'): continue
    ruw = html.unescape(n[1]).strip(); sl = f'{nu}|{ty[1]}|{ruw}'; k = norm(re.sub(r'^ST ', 'SAINT ', ruw))
    if ty[1].startswith('A-'): AP[re.sub(r' \d$', '', k) if k != 'BELLE' else k].append((k, 'VBRN'.index(ty[1][2]), sl))
    else: AL[k].append((ty[1], sl))
AAL = {'PISTE A STEPH': 'PISTE A STEF', 'DOU DE L HOMME': 'DOU DE HOMME', 'BAS KL': '1ERS VIRAGES BAS KL', 'PREMIERS VIRAGES': '1ERS VIRAGES VALLANDRY', 'FONTAINE FROIDE': 'FROIDE FONTAINE',
       'TRANSARC I': 'TRANSARC 1', 'TRANSARC II': 'TRANSARC 2', 'PRE SAINT ESPRIT': 'PRE ST ESPRIT', 'SNOW PARK': 'SNOWPARK', 'FUNICULAIRE LES ARCS EXPRESS': 'FUNICULAIRE', 'VIRAGES 1800': '1ERS VIRAGES 1800',
       'BELVEDERE': 'BELVEDERE', 'SAINT JACQUES': 'SAINT JACQUES'}
def arcs(p): return p[0] > 45.52 and p[1] > 6.752
def arcs_piste(naam, kleur):
    n = AAL.get(norm(naam), norm(naam)); l = AP.get(re.sub(r' \d$', '', n), [])
    precies = [q for q in l if q[0] == n]
    if precies: l = precies
    l = [q for q in l if q[1] == kleur] or l
    return l
Z = 13; tegels = {}
def px(lat, lon):
    n = 2**Z*256; r = math.radians(lat); return (lon+180)/360*n, (1-math.asinh(math.tan(r))/math.pi)/2*n
def pix(x, y):
    k = (x//256, y//256)
    if k not in tegels: tegels[k] = Image.open(R/'hoogte'/f'{k[0]}_{k[1]}.png').convert('RGB').load()
    r, g, b = tegels[k][x % 256, y % 256]; return r*256+g+b/256-32768
def hoogte(lat, lon):
    x, y = px(lat, lon); x -= .5; y -= .5; a, b = int(x), int(y); u, v = x-a, y-b
    return (pix(a,b)*(1-u)+pix(a+1,b)*u)*(1-v)+(pix(a,b+1)*(1-u)+pix(a+1,b+1)*u)*v
def afst(a, b): return math.hypot((a[0]-b[0])*111195, (a[1]-b[1])*111195*math.cos(math.radians(45.5)))
def erbij(lat, lon): return 45.45 < lat < 45.612 and 6.58 < lon < 6.88 and not (lon > 6.80 and lat < 45.53)
P, idx = [], {}
def knoop(i, g):
    if i not in idx: idx[i] = len(P); P.append([round(g['lat'],5), round(g['lon'],5), round(hoogte(g['lat'], g['lon']))])
    return idx[i]
pistes, liften, vlakken = [], [], []
onb = defaultdict(float); gebruikt = set(); lgebruikt = set()
for e in E:
    if e['type'] != 'way' or 'geometry' not in e: continue
    t = e['tags']; g = e['geometry']
    funi = t.get('railway') == 'funicular' and 'Les Arcs' in t.get('name', '')
    if not funi and not all(erbij(q['lat'], q['lon']) for q in (g[0], g[-1])): continue
    ar = arcs((g[0]['lat'], g[0]['lon'])); deels = 0
    pt = t.get('piste:type')
    if pt == 'downhill' and t.get('area') == 'yes': vlakken.append([[q['lat'], q['lon']] for q in g]); continue
    if pt in ('downhill', 'connection', 'liaison') and t.get('area') != 'yes':
        naam = (t.get('piste:name') or t.get('name') or '').strip(); n = ALIAS.get(norm(naam), norm(naam)) if naam else ''
        if WEG.match(norm(naam)): continue
        if ar and naam:
            q = arcs_piste(naam, OK.get(t.get('piste:difficulty'), 1)); n = '-'
            kl_a = max([x[1] for x in q], default=None); ids_a = [x[2] for x in q]; deels = int(len(q) > 1)
        ids = [T[n]['id']] if n in T else []; kleur = KL.get(T[n]['trailLevel']) if n in T else None
        h, b = T.get(n+' HAUT') or T.get(n), T.get(n+' BAS')
        if h and b:   # boven- en onderdeel hebben een eigen status: kies op hoogte, bij twijfel moeten beide open zijn
            grens = b['departureAltitude'] or h['arrivalAltitude']
            if grens in (h['departureAltitude'], b['arrivalAltitude']): grens = 0   # opgave zegt niets over de grens
            z = [hoogte(q['lat'], q['lon']) for q in g]
            d = [h] if grens and min(z) > grens-25 else [b] if grens and max(z) < grens+25 else [h, b]
            ids = [q['id'] for q in d]; kleur = max(KL[q['trailLevel']] for q in d)
        elif not ids:
            if h or b: ids = [(h or b)['id']]; kleur = KL[(h or b)['trailLevel']]
        if ar and naam: ids, kleur = ids_a, kl_a
        gebruikt |= set(ids)
        if kleur is None:
            if t.get('piste:difficulty') in ('freeride', 'extreme'): continue
            kleur = OK.get(t.get('piste:difficulty'), 1)
        ns = [knoop(i, q) for i, q in zip(e['nodes'], g)]
        if pt == 'downhill' and P[ns[-1]][2] > P[ns[0]][2]+12 and t.get('oneway') != 'yes': ns.reverse()   # verkeerd om getekend
        if naam and not ids: onb[naam] += sum(afst(P[a], P[b]) for a, b in zip(ns, ns[1:]))
        pistes.append([naam, kleur, ids, int(pt != 'downhill' or t.get('oneway') == 'no'), ns, deels])
    a = 'funicular' if funi else t.get('aerialway')
    if a in ('funicular','chair_lift','magic_carpet','gondola','platter','drag_lift','rope_tow','cable_car','t-bar','mixed_lift'):
        naam = t.get('name', ''); n = LALIAS.get(norm(naam), norm(naam)); k = L.get(n)
        if ar or funi:
            n = AAL.get(norm(naam), norm(naam)); q = AL.get(n) or ([x for x in AL['VIRAGES'] ] if n == 'VIRAGES' else None)
            S2 = dict(magic_carpet=('TR',), platter=('TK', 'TLC'), drag_lift=('TK', 'TLC'), rope_tow=('TLC', 'TK', 'TR'), chair_lift=('TS', 'TSD', 'TSDB'), gondola=('TC', 'TB'), cable_car=('TPH', 'TB', 'TC'), funicular=('FUNI',))
            S2['t-bar'] = ('TK',); q = [x for x in q or [] if x[0] in S2.get(a, ())]
            k = [dict(name=naam, id=q[0][1], liftType='DETACHABLE' if q[0][0].startswith('TSD') else '')] if q else None; n = 'A ' + n
        if 'VANOISE EXPRESS' in norm(naam): k = [x for x in sum(L.values(), []) if x['name'] == 'VANOISE EXPRESS MONTCHAVIN']
        if not k: onb['LIFT '+naam] += 1; continue
        lgebruikt.add(n)
        ns = [knoop(i, q) for i, q in zip(e['nodes'], g)]
        l = k[0]
        if len(k) > 1:
            soort = dict(magic_carpet='MAGIC_CARPET', gondola='GONDOLA', platter='SURFACE_LIFT', drag_lift='SURFACE_LIFT').get(a, 'CHAIRLIFT')
            l = next((q for q in k if soort in q['liftType']), l)
        if P[ns[-1]][2] < P[ns[0]][2]-3: ns.reverse()
        m = sum(afst(P[i], P[j]) for i, j in zip(ns, ns[1:]))
        v = {'chair_lift': 5 if 'DETACH' in l['liftType'] else 2.4, 'gondola': 5, 'cable_car': 8, 'magic_carpet': .7, 'funicular': 8}.get(a, 3)
        d = t.get('aerialway:duration', ''); d = float(d)*60 if re.fullmatch(r'\d+(\.\d+)?', d) else 0
        sec = max(d, m/v) if d < 3600 else m/v
        soort = {'chair_lift':'stoeltjeslift','gondola':'gondel','cable_car':'kabelbaan','magic_carpet':'loopband','funicular':'kabelspoor'}.get(a,'sleeplift')
        lid = [l['id']]
        liften.append([re.sub(r'(Vanoise Express) \d', r'\1', naam or l['name'].title()).strip(' .'), soort, lid, round(sec), ns, l['liftType'], int(a == 'funicular' or bool(re.search('VANOISE EXPRESS|CABRIOLET|DAHU|VILLARDS|TELEVILLAGE|TELEMETRO|TELEBUS|TELEBUFFETTE', norm(naam).replace('TELE ', 'TELE'))))])
print('knopen', len(P), 'pistes', len(pistes), 'liften', len(liften), 'vlakken', len(vlakken))
print('LIJST zonder kaart:', [t['name'] for t in T.values() if t['id'] not in gebruikt], [n for n in L if n not in lgebruikt])
print('KAART zonder lijst (m):', {k: round(v) for k, v in sorted(onb.items(), key=lambda q: -q[1])})
# --- kunstmatige verbindingen: gaten tussen pistes, liftstations en pleinen
opv = defaultdict(set); knopen_piste = set()
for i, p in enumerate(pistes):
    for n in p[4]: opv[n].add(i); knopen_piste.add(n)
uit = defaultdict(int)
for p in pistes:
    for n in p[4][:-1]: uit[n] += 1
    if p[3]: uit[p[4][-1]] += 1
rooster = defaultdict(list)
for n in knopen_piste: rooster[int(P[n][0]*400), int(P[n][1]*300)].append(n)
def buren(n, r):
    a, b = int(P[n][0]*400), int(P[n][1]*300)
    for x in range(a-2, a+3):
        for y in range(b-2, b+3):
            for m in rooster[x, y]:
                d = afst(P[n], P[m])
                if m != n and d <= r: yield d, m
def in_vlak(q, v):
    c = False; j = v[-1]
    for i in v:
        if (i[0] > q[0]) != (j[0] > q[0]) and q[1] < (j[1]-i[1])*(q[0]-i[0])/(j[0]-i[0])+i[1]: c = not c
        j = i
    return c
VL = [(min(q[0] for q in v), max(q[0] for q in v), min(q[1] for q in v), max(q[1] for q in v), v) for v in vlakken]
def zelfde_vlak(a, b):
    return any(x0 <= a[0] <= x1 and y0 <= a[1] <= y1 and x0 <= b[0] <= x1 and y0 <= b[1] <= y1 and in_vlak(a, v) and in_vlak(b, v) for x0, x1, y0, y1, v in VL)
links = {}
def link(a, b, d):
    links[a, b] = round(d)
def verbind(n, r, eigen=()):
    per = {}
    for d, m in buren(n, 200):
        stijg = P[m][2]-P[n][2]
        if d > r and not (zelfde_vlak(P[n], P[m]) and stijg < 0): continue
        if stijg > 6 or stijg > .12*d+3: continue
        for w in opv[m]:
            if w not in eigen and (w not in per or d < per[w][0]): per[w] = (d, m)
    for d, m in per.values(): link(n, m, d)
for i, p in enumerate(pistes):
    if not uit[p[4][-1]]: verbind(p[4][-1], 60, {i})
for l in liften:
    b, t = l[4][0], l[4][-1]
    verbind(t, 90)
    per = {}
    for d, m in buren(b, 200):
        stijg = P[b][2]-P[m][2]
        if d > 90 and not (zelfde_vlak(P[b], P[m]) and stijg < 0): continue
        if stijg > 8 or stijg > .12*d+4: continue
        for w in opv[m]:
            if w not in per or d < per[w][0]: per[w] = (d, m)
    for d, m in per.values(): link(m, b, d)
    if l[1] in ('gondel', 'kabelbaan', 'kabelspoor'): verbind(b, 90)   # ook naar beneden te nemen
    for q in liften:                                       # overstap van lift op lift
        for x in (t, b):
            d = afst(P[x], P[q[4][0]])
            if q is not l and d < 150 and P[q[4][0]][2]-P[x][2] < 8: link(x, q[4][0], d)
json.dump(dict(p=P, pistes=pistes, liften=[l[:5]+[l[6]] for l in liften], links=[[a, b, d] for (a, b), d in links.items()]), open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print('ARCS pistes zonder kaart:', sorted({q[2] for l in AP.values() for q in l} - gebruikt)); al = {i for l in liften for i in l[2]}; print('ARCS liften zonder kaart:', sorted({q[1] for l in AL.values() for q in l} - al))
print('verbindingen', len(links), 'bytes', pathlib.Path(sys.argv[2]).stat().st_size)
