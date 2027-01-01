# Familie Naardesneeuw 27

Sneeuw-app voor La Plagne.

- **Bij elk bezoek opgehaald:** temperatuur en verse sneeuw, van Open-Meteo (gratis voor niet-commercieel gebruik, geen sleutel nodig).
- **Uit `data.json`:** gemeten sneeuwhoogte, liften, pistes en lawinegevaar. Die veranderen alleen als dit bestand wordt bijgewerkt.

## Online zetten

1. Maak op GitHub een nieuwe openbare repository `familie-naardesneeuw`.
2. Upload alle bestanden uit deze map.
3. Ga naar **Settings > Pages**, kies **Deploy from a branch**, branch `main`, map `/ (root)`.
4. De app staat daarna op `https://GEBRUIKERSNAAM.github.io/familie-naardesneeuw/`.

De taak in `.github/workflows/stand.yml` werkt `data.json` van december tot en met april overdag elk uur bij, met `ophalen.py` en `bijwerken.py`. Kloppen de aantallen niet, dan verandert er niets en stuurt GitHub een foutmelding. Na 60 dagen zonder activiteit zet GitHub zo'n taak uit; zet hem dan aan het begin van het seizoen weer aan onder **Actions**.

Op de iPhone: open de link in Safari en kies **Deel > Zet op beginscherm**.

## Route naar huis

`route.html` zoekt de snelste route over open pistes en liften van heel Paradiski. De status van Les Arcs komt uit `data.json` van de app Tiaraski 2027. `netwerk.json` is het netwerk van pistes en liften, gemaakt met `netwerk_bouwen.py` uit OpenStreetMap (© OpenStreetMap-bijdragers, ODbL), de lijsten van La Plagne en Les Arcs en Terrain Tiles (Mapzen/AWS) voor de hoogte. De plek van je huisje wordt alleen in je eigen browser bewaard. De kaart gebruikt Leaflet (map `leaflet`).

`plekken.json` bevat restaurants, wc’s en picknickplekken binnen 250 m van de pistes (OpenStreetMap, gemaakt met `plekken_maken.py` in `familie-naardesneeuw`). De snelheden van de Technische en de Snelle groep staan bovenin `route.js` (`TEMPO`).

## Zonder internet

`sw.js` en `offline.js` (in beide apps gelijk) bewaren na het openen de pagina's, de laatste standen, het weer, de lettertypes en de bekeken stukken kaart op het toestel. Bij geen of traag internet toont de app die kopie, met een melding erbij. De routezoeker gebruikt alleen een bewaarde stand van vandaag. De live pistekaart en de webcams werken alleen met internet. Komt er een bestand bij dat zonder internet nodig is, zet het dan in `PAGINA` of `VAST` in `sw.js` en verhoog `V`.
