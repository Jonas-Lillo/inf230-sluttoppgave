---
title: "INF230 oppgåve B.2: Ontologidesign og -utvikling"
subtitle: "Gruppe 26 | Domene: explainability and explanations"
date: "30. september 2026"
lang: nb
---

# Utgangspunkt

B.2 bygger på scenarioet og dei seks kompetansespørsmåla frå B.1: ei automatisk
kredittvurderingsplattform som tek lånebeslutningar med ein modell, og ei
semantisk forklaringsteneste som lagar forklaringar til ulike interessentar.

Avgrensinga frå B.1 gjeld: den interne oppbygginga av modellen, drifta av
plattforma og dataa som blir brukte, ligg utanfor. Oppbygginga av systemet,
relasjonane som trengst, og korleis forklaringane blir produserte, ligg innanfor.

B.2 krev fire ting. Ei liste over omgrep og relasjonstypar. Ei innretting av kvart
omgrep mot DOLCE. Minst fem genus-differentia-definisjonar der genus proximus
sjølv er med i ontologien. Og ein taksonomi med nøyaktig tre nivå, strukturert som
eit tre utan diamantar. Definisjonane skal liggje i TTL-fila som
`skos:definition`, og det gjer dei: sjå `kredittforklaring-g26.ttl`.

# 1. Omgrep og relasjonstypar

## 1.1 Omgrep

| Rotklasse | Omgrep under rota |
|---|---|
| informasjonsobjekt | kredittbeslutning, innvilging, avslag, henvising til manuell behandling, forklaring, faktorattribusjonsforklaring, kontrafaktisk forklaring, regelbasert forklaring, faktorutsagn, positivt bidrag, negativt bidrag, nødvendig endring, søknadsfaktor, økonomifaktor, kreditthistorikkfaktor, lånevilkårsfaktor, forklaringsmetode, iboande metode, etterfølgjande metode, modelltype, gjennomsiktig modelltype, ugjennomsiktig modelltype, vurderingsnotat, forståelegheitsvurdering, truskapsvurdering |
| aktør | menneskeleg aktør, lånesøkjar, kunderådgjevar, dataforskar, organisasjonsaktør, långjevar, tilsynsmakt |
| programvarekomponent | skåringskomponent, kredittskåringsmodell, regelmotor, forklaringskomponent, forklaringsgenerator, forklaringslager |
| forklaringsprosess | forklaringsgenerering, attribusjonsberekning, kontrafaktisk søk, forklaringsvurdering, automatisk vurdering, rådgjevarvurdering |

48 klassar i alt: 4 på øvste nivå, 13 på andre, 31 på tredje.

## 1.2 Relasjonstypar

19 objektegenskapar: `explains` med inversen `hasExplanation`,
`hasFactorStatement`, `concernsFactor`, `producedByMethod`, `producedIn`,
`appliesMethod`, `suitableForModelType`, `hasModelType`, `decidedBy`,
`concernsApplicant`, `hasAssessment`, `documentedBy`, `assessedBy`,
`escalatedTo`, `intendedFor`, `storedIn`, `performedBy`, `operatedBy`.

12 dataeigenskapar: `contributionWeight`, `requiredValue`,
`counterfactualOutcome`, `factorName`, `methodName`, `modelTypeName`,
`comprehensibilityScore`, `fidelityScore`, `approvedForPresentation`,
`flaggedForEscalation`, `generatedAt`, `decidedAt`.

# 2. Top-down: innretting mot DOLCE

Innrettinga er brukt til å sortere omgrepslista. Ho er ikkje asserert i TTL-fila,
som B.2 lèt vere eit fritt val.

## 2.1 Omgrep

| Våre omgrep | Subsumert under, i DOLCE Lite |
|---|---|
| informasjonsobjekt og alt under rota | `non-agentive-social-object` (endurant, ikkje-fysisk, sosialt objekt) |
| forklaringsmetode | `non-agentive-social-object`; han er ein plan, og ville vore ein `description` i DnS-utvidinga |
| menneskeleg aktør og alt under | `agentive-physical-object` |
| organisasjonsaktør og alt under | `agentive-social-object` |
| programvarekomponent og alt under | `non-agentive-social-object` for komponenten slik han er utforma; ein køyrande kopi ville vore `non-agentive-physical-object` |
| forklaringsprosess og alt under | `accomplishment` (perdurant, hending, avgrensa, med eit produkt) |

## 2.2 Relasjonstypar

DOLCE Lite har få relasjonar, og dei fleste av våre er spesialiseringar av
`about`, som først finst i DnS-utvidinga. Vi noterer det heller enn å skjule det.

| Vår relasjon | Nærmaste DOLCE-motstykke |
|---|---|
| `hasFactorStatement` | `part`: eit faktorutsagn er ein eigendel av forklaringa |
| `performedBy` | `participant`: ein aktør deltek i ein perdurant |
| `producedIn` | `participant`, men dårleg: DOLCE Lite skil ikkje deltakar frå produkt |
| `explains`, `concernsFactor`, `intendedFor` | `about` i DnS; ingen motstykke i DOLCE Lite |
| `hasModelType`, `suitableForModelType` | `classifies` i DnS |
| `decidedBy`, `storedIn`, `operatedBy` | ingen; reint domenespesifikke |

## 2.3 Tre stader der innrettinga ikkje går opp

Dette er punkta vi faktisk måtte ta stilling til, og dei er verdt å nemne.

**Rotklassen vår `aktør` har ingen einskild DOLCE-forelder.** Menneskelege
aktørar er agentive fysiske objekt, organisasjonsaktørar er agentive sosiale
objekt, og DOLCE skil dei høgt oppe. Rota vår går på tvers av det skiljet. Vi
heldt på henne fordi alle kompetansespørsmåla som nemner ein aktør er likeglade
med kva slag aktør det er: det som skal kunne namngjevast er kven som vurderte
forklaringa, og det kan vere ein person eller eit organ. Ei streng innretting
ville delt taksonomien vår utan at nokon spørjing blei betre.

**Er ei kredittbeslutning ei hending eller eit notat?** Sjølve avgjerda er ein
perdurant, altså noko som skjer. Det som blir lagra og forklart er notatet om
henne, som er eit sosialt objekt. Vi valde notatet, fordi det er det
forklaringstenesta faktisk har tilgang til, og fordi ingen av dei seks
spørsmåla spør om når eller korleis avgjerda gjekk føre seg utover tidspunktet,
som vi fangar med `decidedAt`. Prisen er at vi ikkje kan skilje to avgjerder som
gav same utfall på same søknad til ulik tid.

**Vi har ingen kvalitetar og ingen abstrakte i taksonomien.** I DOLCE ville
forståelegheit vere ein `quality` som inherer i forklaringa, med ein verdi i ein
`abstract-region`. Vi vurderte ei eiga kvalitetsgrein og forkasta henne: med
seks kompetansespørsmål ville ho vere overbygg. Skåra ligg i staden som literalar
på vurderingsnotatet. Det held for spørsmåla vi har, men det gjer at vi ikkje kan
seie at same forklaring er forståeleg for rådgjevaren og ikkje for søkjaren utan
å lage to notat.

# 3. Bottom-up: genus-differentia-definisjonar

Oppgåva krev minst fem. Vi har tolv der genus proximus sjølv er ein klasse i
ontologien og ligg innanfor domenet, slik at definisjonen kan løysast opp utan å
gå ut av han. Alle ligg i TTL-fila som `skos:definition`.

| Art | Genus proximus | Differentia |
|---|---|---|
| innvilging | kredittbeslutning | ho gjev lånet det er søkt om på dei vilkåra det er søkt om |
| avslag | kredittbeslutning | ho nektar lånet det er søkt om |
| henvising til manuell behandling | kredittbeslutning | ho korkje gjev eller nektar lånet, men sender søknaden til ein rådgjevar |
| faktorattribusjonsforklaring | forklaring | ho gjer greie for avgjerda ved å fordele henne over søknadsfaktorane, og seier for kvar faktor kor mykje og i kva retning han talde |
| kontrafaktisk forklaring | forklaring | ho gjer greie for avgjerda ved å seie kva endringar i søknadsfaktorane som ville gjeve eit anna utfall |
| regelbasert forklaring | forklaring | ho gjer greie for avgjerda ved å vise til dei reglane søknaden blei funnen å oppfylle eller bryte |
| positivt bidrag | faktorutsagn | det melder faktoren sin som å ha talt for utfallet som blei nådd, med vekta han gjorde det med |
| negativt bidrag | faktorutsagn | det melder faktoren sin som å ha talt mot utfallet som blei nådd, med vekta han gjorde det med |
| nødvendig endring | faktorutsagn | det melder kva verdi faktoren måtte ha hatt for at eit anna utfall skulle vore nådd |
| etterfølgjande forklaringsmetode | forklaringsmetode | han hentar forklaringa ut av ein alt tilpassa modell ved å prøve han utanfrå, utan å endre han |
| ugjennomsiktig modelltype | modelltype | avbildinga frå inndata til utdata kan ikkje overskodast av ein kompetent person i den forma modellen er tilpassa i |
| kunderådgjevar | menneskeleg aktør | han eller ho legg avgjerda og forklaringa fram for søkjaren, og vurderer på førehand om forklaringa er eigna til å leggjast fram |

Dei fire rotklassane har `rdfs:comment` i staden for `skos:definition`. Det er
med vilje: genus proximus for dei måtte ha vore ein DOLCE-universal, og DOLCE er
ikkje importert på dette steget. Alle 44 klassane under rotnivået har definisjon.

# 4. Taksonomi

Fire tre, nøyaktig tre nivå, ingen klasse med meir enn éin superklasse.

```
informasjonsobjekt
 |- kredittbeslutning        -> innvilging | avslag | henvising til manuell behandling
 |- forklaring               -> faktorattribusjon | kontrafaktisk | regelbasert
 |- faktorutsagn             -> positivt bidrag | negativt bidrag | nødvendig endring
 |- søknadsfaktor            -> økonomi | kreditthistorikk | lånevilkår
 |- forklaringsmetode        -> iboande | etterfølgjande
 |- modelltype               -> gjennomsiktig | ugjennomsiktig
 |- vurderingsnotat          -> forståelegheit | truskap

aktør
 |- menneskeleg aktør        -> lånesøkjar | kunderådgjevar | dataforskar
 |- organisasjonsaktør       -> långjevar | tilsynsmakt

programvarekomponent
 |- skåringskomponent        -> kredittskåringsmodell | regelmotor
 |- forklaringskomponent     -> forklaringsgenerator | forklaringslager

forklaringsprosess
 |- forklaringsgenerering    -> attribusjonsberekning | kontrafaktisk søk
 |- forklaringsvurdering     -> automatisk vurdering | rådgjevarvurdering
```

## 4.1 Om disjunktheit

Vi erklærte disjunktheit der vi er budde på å forsvare henne: dei tre utfalla av
ei avgjerd, dei tre slaga faktorutsagn, dei tre slaga søknadsfaktor, dei fire
rotklassane, dei to metodeslaga, dei to modelltypane, dei to notatslaga, dei to
komponentslaga og prosesslaga.

To stader lét vi det vere, med vilje.

Dei tre slaga forklaring er ikkje erklærte disjunkte. Ei forklaring som faktisk
blir levert til ein søkjar ber gjerne både attribusjonar og kontrafaktiske
utsagn. Erklærte vi dei disjunkte, ville vi gjort ontologien feil for det
vanlegaste tilfellet.

Dei tre slaga menneskeleg aktør er ikkje erklærte disjunkte. Ein kunderådgjevar
kan sjølv søkje om lån i sin eigen bank.

# 5. Designval som er verdt å kunne gjere greie for

**Vekta høyrer korkje til forklaringa eller til faktoren.** CQ1 spør kva faktorar
som bidrog *mest*. Ei vekt er ein eigenskap ved paret av forklaring og faktor, og
kan difor ikkje leggjast på nokon av dei. Vi reifiserte relasjonen som klassen
`faktorutsagn`. Det er grunnen til at han finst, og det er det same grepet som
gjer CQ2 mogleg: ei nødvendig endring er eit faktorutsagn av eit anna slag.
Tre-nivå-kravet er halde, fordi faktorutsagn ligg på nivå to.

**Modelltype er ein klasse, ikkje ei klasse av klassar.** CQ4 spør kva
modelltypar ein metode er eigna for. I OWL kan du ikkje setje ein klasse i
objektposisjonen til ein eigenskap utan å bruke punning. Vi laga difor
`modelltype` som ein vanleg klasse, og lét dei einskilde typane, som
gradientforsterka tre og logistisk regresjon, vere individ av han. Då blir
`suitableForModelType` ein heilt vanleg objektegenskap.

**Éin stad løyste vi ikkje det same problemet.** `counterfactualOutcome` er ein
streng. Han skulle peika på ein av underklassane av kredittbeslutning, og det er
same problemet ein gong til. Vi vurderte tre utvegar: punning etter OWL 2 DL,
altså å la `cx:Approval` vere både `owl:Class` og `owl:NamedIndividual`; eit lite
SKOS-omgrepssystem med tre `skos:Concept`; eller hypotetiske
beslutningsindivid. Vi valde strengen for ein første arbeidsversjon og skriv
her at det er det svakaste punktet i ontologien. SKOS-varianten er den vi ville
gå for neste gong, sidan SKOS alt er importert.

**Avgrensinga frå B.1 mot CQ1.** B.1 seier at dataa som blir brukte ligg utanfor
scopet, men CQ1 krev at vi namngjev søknadsfaktorar. Vi les avgrensinga som at
datasetta og forvaltninga av dei ligg utanfor, ikkje dei faktorane ei forklaring
faktisk nemner. Utan den lesinga er CQ1 ikkje mogleg å svare på.

# 6. Dekning av kompetansespørsmåla

Denne tabellen er det B.1 ber om under "a note on whether the ontology fulfills
the respective requirement", og kan limast rett inn i B.1-dokumentet.

| CQ | Persona | Kva i ontologien som svarer | Oppfylt |
|---|---|---|---|
| 1. Kva faktorar bidrog mest? | lånesøkjar | `explains`, `hasFactorStatement`, positivt og negativt bidrag, `concernsFactor`, `contributionWeight`, `factorName` | Ja. Vekta gjer at faktorane kan sorterast, som er det "mest" krev |
| 2. Kva endringar ville gjeve eit anna utfall? | lånesøkjar | kontrafaktisk forklaring, `nødvendig endring`, `requiredValue`, `counterfactualOutcome` | Ja, men utfallet er ein streng. Sjå punkt 5 |
| 3. Kva forklaringsmetode blei brukt? | dataforskar | `producedByMethod`, `producedIn`, `appliesMethod`, iboande mot etterfølgjande metode | Ja |
| 4. Kva modelltypar er metoden eigna for? | dataforskar | `suitableForModelType`, `modelltype` med gjennomsiktig og ugjennomsiktig | Ja |
| 5. Er forklaringa forståeleg nok til å leggjast fram? | kunderådgjevar | `hasAssessment`, forståelegheitsvurdering, `comprehensibilityScore`, `approvedForPresentation` | Ja |
| 6. Kva avgjerder blir dårleg forklart og skal eskalerast? | kunderådgjevar | `flaggedForEscalation`, `escalatedTo`, og fråværet av vurdering | Ja på spørjingsnivå, ikkje på slutningsnivå. Sjå under |

CQ6 dekkjer to tilfelle. Anten er forklaringa vurdert og funnen for dårleg, og då
er `flaggedForEscalation` sett. Eller så er ho aldri vurdert. Det andre tilfellet
er eit negativt spørsmål, og OWL kviler på den opne verdsantakinga: at inga
vurdering er registrert, inneber ikkje at inga finst. Ingen resonnerar vil difor
svare kunderådgjevaren. SPARQL med `FILTER NOT EXISTS` vil, fordi ei spørjing
handsamar grafen ho køyrer mot som heile verda. Dette er ei grense ved
formalismen, ikkje ved ontologien vår. Skulle lukkinga asserterast i staden for
å føresetjast, er SHACL det rette verktøyet.

# 7. Kontrollar som er gjorde

- TTL-fila parsar som Turtle.
- Ingen klasse har meir enn éin namngjeven superklasse, so taksonomien er eit tre
  og inneheld ingen diamantar.
- Største djupn er tre: 4 klassar på nivå éin, 13 på nivå to, 31 på nivå tre.
- Ingen andre namespace enn RDF, RDFS, XML Schema, OWL og SKOS er refererte.
- Alle seks kompetansespørsmåla er skrivne som SPARQL og køyrde mot ein liten
  ABoks i fila. Kvart av dei gjev venta svar. CQ1 sorterer faktorane etter vekt,
  og CQ6 finn både avgjerda med dårleg vurdert forklaring og avgjerda som aldri
  blei vurdert. Spørjingane ligg i `kompetansesporsmaal.rq`. B.1 krev dei ikkje,
  men dei avdekte to feil som elles hadde blitt ståande.
