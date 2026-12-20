<p align="center">
  <a href="https://stinis.be"><img src="skills/stinis-ai-youtube/assets/stinis.svg" width="72" alt="Stinis AI"></a>
</p>

<h1 align="center">Stinis AI · YouTube</h1>

<p align="center">
  Van een losse kijkersvraag naar een video die je kunt opnemen.<br>
  Eén Nederlandstalige skill voor Claude Code en Codex.
</p>

<p align="center">
  <a href="https://github.com/Safix94/stinis-ai-youtube/releases/latest/download/stinis-ai-youtube.zip"><strong>Download de skill (.zip)</strong></a>
  · <a href="#installeren">Installeren</a>
  · <a href="#elf-taken">Voorbeeldvragen</a>
  · <a href="https://stinis.be">Stinis AI</a>
</p>

---

Je hebt drie uur om een video te maken. Je weet al wat je wilt tonen, maar je zit nog met een leeg document. Geef de skill je onderwerp, je publiek en de tijd die je hebt.

> Werk mijn YouTube-week uit. Ik heb drie uur en een schermopname van een offerte waar de verplaatsingskosten ontbreken. Mijn kijkers zijn zelfstandigen. Geef me een script, een titel en een thumbnail.

Je krijgt een haalbaar schema, tekst die je hardop kunt zeggen en aanwijzingen voor wat er op het scherm komt. Zo kan het begin eruitzien.

| Onderdeel | Voorbeeld |
| --- | --- |
| Titel | Zo controleer je een offerte voor je ze verstuurt |
| Thumbnail | Een uitvergrote, lege rij onder de werkuren. Ernaast staat **En de rit?** |
| Eerste zin | “Ik heb hier elk werkuur aangerekend. Toch zou ik een deel van deze opdracht gratis doen.” |
| Eerste beeld | Toon de fictieve offerte. Wijs de lege rij aan en vul de ritprijs in. Laat het totaal veranderen. |

## Installeren

Kies één van de volgende manieren. De skill maakt concepten. Je houdt zelf de controle over wat je op YouTube zet.

### Met het ZIP-bestand

1. [Download de ZIP](https://github.com/Safix94/stinis-ai-youtube/releases/latest/download/stinis-ai-youtube.zip) en pak die uit.
2. Kopieer de map `stinis-ai-youtube` met `SKILL.md` direct erin naar `~/.claude/skills/` voor Claude Code of `~/.agents/skills/` voor Codex. Op Windows is `~` je gebruikersmap. Maak de mappen aan als ze ontbreken.
3. Start een nieuwe sessie. Gebruik `/stinis-ai-youtube` in Claude Code of `$stinis-ai-youtube` in Codex, gevolgd door je vraag.

Alleen voor één project? Plaats dezelfde map in `.claude/skills/` of `.agents/skills/` binnen dat project.

### Met Claude Code als plugin

Voer deze twee opdrachten apart in Claude Code uit.

```text
/plugin marketplace add Safix94/stinis-ai-youtube
/plugin install stinis-ai-youtube@stinis-ai
```

Na de installatie herken je de plugin aan `/stinis-ai-youtube:stinis-ai-youtube`. Je kunt je vraag ook gewoon stellen.

### Met een codingagent

Kopieer dit verzoek naar je agent met bestandstoegang.

```text
Installeer uit https://github.com/Safix94/stinis-ai-youtube alleen de map
skills/stinis-ai-youtube als persoonlijke skill voor deze agent.
Controleer of SKILL.md direct in de skillmap staat.
Test daarna de hookcontrole met de zin “Hoe check je 3 offertes zonder iets te missen?”
```

## Elf taken

| Wat wil je doen? | Probeer dit |
| --- | --- |
| Ideeën vinden | Welke video's van deze drie kanalen halen minstens dubbel zoveel views als gewoonlijk? |
| Je week plannen | Ik heb woensdag twee uur en vrijdag een uur. Wat krijg ik af? |
| Een script schrijven | Schrijf een demo van vier minuten in de stijl van mijn twee transcripties. |
| Titel en thumbnail kiezen | Geef drie combinaties en toon wat er op een klein scherm overblijft. |
| Sneller monteren | Haal mogelijke herstarts, stopwoorden en pauzes uit mijn SRT. |
| Shorts selecteren | Welke fragmenten zijn zonder de rest van mijn video te begrijpen? |
| Hoofdstukken maken | Maak hoofdstukken van deze ondertitels. De video duurt 08:42. |
| Je beschrijving schrijven | Maak deze video vindbaar voor mensen die hun eerste offerte opstellen. |
| Reacties beantwoorden | Schrijf korte antwoorden op deze vragen. Welke vraag komt vaker terug? |
| Kijkersloyaliteit onderzoeken | Leg mijn Studio-export naast de ondertitels. Bij welke zin daalt de grafiek? |
| Je kanaal doorlichten | Bekijk mijn laatste uploads. Welk experiment zou je deze week doen? |

## Wat je nodig hebt

Voor teksten volstaat de briefing. Voor de berekeningen gebruik je Python 3.10 of hoger, zonder extra pakketten. De openbare kanaalzoeker en videofeeds vragen internet en werken zonder YouTube-API-sleutel. Als YouTube geen data teruggeeft, kun je ook [een lokale lijst met video's in JSON](skills/stinis-ai-youtube/references/kanaal.md) gebruiken.

De scripts lezen transcripties en exports lokaal. Alleen `zoek`, `feed` en `uitschieters` met kanaalnamen doen netwerkverzoeken. Wat je met je AI-agent deelt, valt onder de instellingen van die agent. Verwijder klantgegevens en gebruik fictieve voorbeelden bij een demo. De skill publiceert geen video's en verstuurt geen reacties.

De score voor een openingszin is een redactionele controle. De vergelijking van video's gebruikt de mediaan per kanaal en per formaat. Beide helpen om een volgende test te kiezen. Je kunt er geen bereik mee voorspellen.

## Zelf testen

Vanuit de hoofdmap van deze repository, met `python3` of `py -3` als je systeem dat gebruikt.

```sh
python skills/stinis-ai-youtube/scripts/youtube.py hook "Hoe controleer je 3 offertes zonder rekenfouten?"
python skills/stinis-ai-youtube/scripts/youtube.py hoofdstukken voorbeelden/offerte.srt --duur 01:00
python skills/stinis-ai-youtube/scripts/youtube.py retentie voorbeelden/retentie.csv --duur 01:00 --transcript voorbeelden/offerte.srt
python -m unittest discover -s tests -v
```

De [voorbeeldgegevens](voorbeelden) zijn fictief. Gebruik `--help` bij een opdracht voor alle opties.

## Herkomst

Nederlandstalige bewerking door [Stinis AI](https://stinis.be) van [YouTube Agent Skill](https://github.com/maverickmaltin/youtube-agent-skill/tree/42a7d373fe24dd7102678cc9618623edf81f5716) van Maverick Maltin en Jake Schincariol. De elf opdrachten zijn samengebracht in één skill. De instructies, voorbeelden en analyses zijn herwerkt voor Nederlandstalige makers. De transcriptlezer en kanaalzoeker bouwen voort op de oorspronkelijke code.

De broncode en instructies vallen onder de [MIT-licentie](LICENSE). Het Stinis-beeldmerk komt van [stinis.be](https://stinis.be/icon.svg).
