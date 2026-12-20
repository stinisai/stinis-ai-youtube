# Kanaalonderzoek

## Uitschieters

Kies de kanalen van de gebruiker. Zo nodig geeft `zoek "boekhouden voor zelfstandigen"` kandidaten. Kies vergelijkbare kijkers, taal en soort video. Leg uit waarom je een kanaal meeneemt. Voor één kanaal volstaat één handle.

- `feed "@kanaal"` geeft recente openbare uploads. Kanaallinks en UC-ID's werken ook. Met `--shorts` vraag je de Shorts-feed op.
- `uitschieters "@kanaal" "@ander" --min 2 --top 5` haalt de feeds zelf op en rangschikt de resultaten. Vraag Shorts apart op met `--shorts`.
- `uitschieters --bestand videos.json` werkt offline met de uitvoer van `feed` of een lijst als hieronder. Gebruik hele weergaveaantallen. Zonder type geldt een gewone video, behalve bij een Shorts-link. Zonder datum is de leeftijd onbekend.

```json
[
  {"channel":"Demo","title":"Mijn eerste offerte","views":90,"type":"video"},
  {"channel":"Demo","title":"Btw berekenen","views":110,"type":"video"},
  {"channel":"Demo","title":"Klantgegevens invullen","views":100,"type":"video"},
  {"channel":"Demo","title":"Een fout in mijn offerte","views":420,"type":"video"}
]
```

De factor is het aantal weergaven gedeeld door de mediaan van dit kanaal voor dit formaat. De basis vereist minstens vier uploads. Video’s jonger dan zeven dagen kunnen in de ranglijst staan, maar tellen niet mee voor de mediaan. Onbekende datums tellen wel mee. Benoem die onzekerheid. Een klein archief, ongelijke ouderdom en betaalde promotie kunnen de vergelijking vertekenen.

Geef kanaal, gelinkte titel indien beschikbaar, publicatiedatum, views, mediaan, basisgrootte en factor. Noem uitgevallen kanalen. Vertaal een gevonden patroon naar aantallen in de top en in de volledige vergelijking. Trek geen oorzakelijk besluit uit een titel. Kies één nieuw idee met eigen invalshoek, controleerbare belofte en een [eerste zin en titel](opname.md). Bewaar op verzoek een gedateerde selectie in de werkmap.

Bij een geblokkeerde feed of gewijzigde zoekpagina kun je openbare kanaalpagina's lezen met beschikbare tools of een aangeleverde export gebruiken. Vermeld afgeronde cijfers als zodanig. Blijf bij een kwalitatieve analyse als een betrouwbare vergelijking ontbreekt.

## Audit

1. Gebruik `uitschieters "@kanaal" --min 0 --top 15` en `feed` voor een overzicht van het publicatieritme en de recente titels. Vergelijk inhoudelijk verwante video's met vergelijkbare leeftijd.
2. Bekijk, als beschikbaar, de tien recentste titels en thumbnails op klein formaat. Beoordeel drie openingen uit transcripties met [opname](opname.md). Controleer per video of de kijker meteen het beloofde te zien krijgt.
3. Gebruik aangeleverde Studio-cijfers voor doorklikratio, verkeersbron en [retentie](montage.md#retentie). Publieke views vertellen je deze waarden niet.
4. Geef één ingreep voor deze week, met een specifiek voor-en-navoorbeeld en een meetmoment. Noem wat je zou behouden en welke conclusie je nog niet kunt trekken. Laat zien welk bewijs je keuze draagt.
