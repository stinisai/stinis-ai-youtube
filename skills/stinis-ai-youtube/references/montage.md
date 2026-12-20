# Na de opname

Gebruik SRT, WebVTT, SBV, Whisper-JSON of geplakte YouTube-tekst met tijdcodes. Haal indien mogelijk de transcriptie uit de meegegeven video met beschikbare leesfuncties. Vraag anders om ondertitels. Is er alleen gewone tekst, markeer passages met de eerste en laatste woorden. Maak dan geen tijdcodes.

## Kniplijst

Voer `montage opname.srt --adem 0.45` uit. Toon per voorstel begin, einde, reden en wat hoorbaar moet blijven. Controleer herstarts op betekenisverschil en laat functionele pauzes voor een demonstratie staan. Gaten tussen ondertitels kunnen ook beeld zonder dialoog zijn. Een stopwoord kan een echt antwoord zijn. Bij onbekende eindtijden zijn grenzen geschat en kun je geen stiltes meten. Geef tijdswinst alleen voor gecontroleerde, niet-overlappende intervallen. Verander de bronvideo niet.

## Shorts

Lees het transcript zelf. Zoek maximaal vijf fragmenten die zonder de voorgaande minuut te begrijpen zijn. Probeer eerst 20 tot 55 seconden. Geef voorkeur aan een herkenbare vraag, zichtbare proef en concreet antwoord. Neem geen zinnen uit hun context.

Geef per fragment bronbegin, broneinde, duur, de letterlijke eerste en laatste woorden en een nieuw in te spreken openingszinnetje. Controleer dat met `hook`. Schrijf aparte schermtekst voor de eerste twee seconden. Beschrijf waar een verticale uitsnede van 9 bij 16 een knop, gezicht of bedrag kan afsnijden. Markeer dit als controlepunt wanneer je alleen ondertitels zag. Geef aan of het slot vanzelf terugloopt naar de eerste zin.

## Hoofdstukken

Gebruik `hoofdstukken opname.srt --duur 08:42`, optioneel met `--aantal 5`. De trefwoorden zijn aanwijzingen. Lees de passage bij elke overgang en schrijf een concrete handeling of vraag als titel. Verschuif een grens bij een onderwerpwissel en controleer daarna alle afstanden opnieuw.

Lever een kopieerbaar blok met gewone regels zoals `00:00 De fout in de offerte vinden`. Volgens [YouTube](https://support.google.com/youtube/answer/9884579?hl=nl) begint de lijst bij 00:00, bevat ze minimaal drie oplopende tijdstempels en duurt elk hoofdstuk minstens tien seconden, ook het laatste. Gebruik de werkelijke videoduur om het einde te controleren. Is die onbekend, label de lijst als voorlopig. Als er geen drie zinvolle delen passen, geef enkel een inhoudsindeling.

## Retentie

Gebruik `retentie export.zip --duur 08:42 --transcript opname.srt`. CSV werkt ook. Positie en resterende kijkers moeten de eerste twee kolommen zijn. Gebruik bij meerdere reeksen de juiste losse CSV. Getallen mogen decimale komma's gebruiken in een puntkomma-bestand. Controleer de gedetecteerde eenheden. Gebruik zo nodig `--as seconden`, `--as procent` of `--as fractie` en `--eenheid procent` of `--eenheid fractie`. Bij fracties staat 1 voor 100%. Tijdcodes zijn ook geldig. Geef bij een procentuele positie zonder videoduur alleen percentages.

Rapporteer van het eerste beschikbare punt tot de laatste meting binnen de opening het verschil in **procentpunten**. Het venster is maximaal 30 seconden of een vijfde van de duur, zonder tijdas de eerste 10%. Bij onvoldoende metingen is de daling onbekend. Het programma groepeert opeenvolgende sterke dalingen en schat de geleidelijke verandering buiten die intervallen en het slot. Vergelijk bij ongelijke meetafstanden ook de lengte van elk interval.

Koppel de grootste daling aan de gesproken passage als die beschikbaar is. Benoem één plausibele verklaring en één alternatieve verklaring. Stel een concrete hermontage of vervangende zin voor met een test voor de volgende upload. Een piek kan ook herhaald afspelen betekenen.
