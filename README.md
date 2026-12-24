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
