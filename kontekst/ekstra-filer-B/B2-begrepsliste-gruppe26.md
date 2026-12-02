---
title: "INF230 oppgave B.2: Begreper og relasjonstyper"
subtitle: "Gruppe 26"
lang: nb
---

# Fremgangsmåte

Kravene til ontologien er de seks kompetansespørsmålene fra B.1. Utfordringen er
at man kan trekke uendelig mange relasjoner mellom ting, og dermed finne på
uendelig mange begreper. Vi trengte derfor en fremgangsmåte som avgjør hva som
skal med, og som ikke hviler på skjønn.

Vi valgte å ikke begynne med å liste opp begreper. Et system er data som flyter
gjennom en kjede av årsak, prosess og virkning, og det er aktørene som behandler
dataene. Vi begynner derfor med hvem som handler, går videre til hva de gjør, og
deretter til hva som må være oppfylt for at de skal gjøre det. Begrepene faller
ut til slutt, av seg selv: det som må lagres er det handlingene etterlater seg,
og det kriteriene må lese for å kunne besvares.

Rekkefølgen er altså aktører, handlinger, kriterier, og først da begreper og
relasjonstyper. Fordelen er at den gir to kontroller vi kan gjøre etterpå.
Ingenting mangler, fordi hvert av de seks spørsmålene kan følges fra spørsmål til
svar gjennom det systemet har lagret. Og ingenting er overflødig, fordi et begrep
som ingen handling produserer og intet kriterium leser, ikke har noen grunn til å
finnes.

# 1. Aktørene

- **lånesøkeren**, som spør om en forklaring på sin egen sak
- **systemet**, altså programmet som tar avgjørelsen og lager forklaringen
- **kunderådgiveren**, som vurderer om forklaringen kan legges fram
- **dataforskeren**, som velger metode og retter opp underkjente forklaringer

# 2. Handlingene

Aktørene behandler dataene. Vi bruker CRUD til å finne ut hva de faktisk gjør.

| Aktør | Lager | Leser | Endrer | Sletter |
|---|---|---|---|---|
| systemet | avgjørelsen, forklaringen | søknaden | ingenting | ingenting |
| kunderådgiveren | vurderingen | forklaringen | ingenting | ingenting |
| lånesøkeren | ingenting | forklaringen | ingenting | ingenting |
| dataforskeren | forklaringsmetoden | vurderingen | metoden | ingenting |

Sletting forekommer ikke i dette systemet. Det følger av kravet om at en
forklaring skal kunne hentes fram i fem år etter at avgjørelsen ble tatt. Det
samme gjelder endring: en avgjørelse og en forklaring som først er gitt, står.
Blir en forklaring underkjent, lages en ny ved siden av den gamle. Den gamle
fjernes ikke.

# 3. Kriteriene

Når handlingene er kjent, spør vi hva som utløser dem. Hvert kriterium må kunne
besvares med ja eller nei.

| Kriterium | Utløser |
|---|---|
| Er avgjørelsen tatt av programmet, og ble utfallet avslag? | en forklaring skal lages |
| Er forklaringsmetoden egnet for modelltypen? | metoden kan brukes |
| Har en kunderådgiver godkjent forklaringen? | forklaringen kan vises til søkeren |
| Har en kunderådgiver underkjent den? | den skal eskaleres til dataforskeren |

# 4. Begreper og relasjonstyper

## Begreper

lånesøker, kunderådgiver, dataforsker, skåringsmodell, modelltype, avgjørelse,
forklaring, søknadsfaktor, faktorutsagn, forklaringsmetode, vurdering.

## Relasjonstyper

- avgjørelsen gjelder en søker
- avgjørelsen er tatt av en modell
- modellen har en type
- forklaringen forklarer en avgjørelse
- forklaringen ble laget med en metode
- metoden egner seg for en modelltype
- forklaringen består av faktorutsagn
- faktorutsagnet gjelder én søknadsfaktor
- forklaringen har en vurdering
- vurderingen er gjort av en kunderådgiver
- vurderingen kan være eskalert til en dataforsker

## Verdier som henger på tingene

- faktorutsagnet bærer en vekt mellom 0 og 1
- søknadsfaktoren bærer et navn
- avgjørelsen og forklaringen bærer hvert sitt tidspunkt
- vurderingen bærer en dom, godkjent eller underkjent

# Merknad om faktorutsagnet

Ett begrep i listen står ikke i B.1, og det er verdt å forklare hvorfor det måtte
innføres. Kompetansespørsmål 1 spør hvilke faktorer som bidro *mest*, og det
krever et tall per faktor. Tallet kan ikke henges på forklaringen, for én
forklaring har mange slike tall. Det kan heller ikke henges på søknadsfaktoren,
for den samme faktoren veier ulikt fra sak til sak. Vekten hører til paret av
forklaring og faktor, og i RDF kan en trippel ikke bære en egen verdi. Paret må
derfor gjøres om til et objekt, og det er dette vi kaller et faktorutsagn.
