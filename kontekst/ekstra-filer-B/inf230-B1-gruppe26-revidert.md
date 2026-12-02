---
title: "INF230 oppgave B.1: Kravanalyse"
subtitle: "Gruppe 26 | Domene: explainability and explanations"
date: "30. september 2026"
lang: nb
---

# Scenario

En automatisk kredittvurderingsplattform som bruker en modell til å ta
lånebeslutninger, og som har en semantisk forklaringstjeneste bygget på en
kunnskapsgraf. Forklaringstjenesten produserer forklaringer av de enkelte
beslutningene til ulike interessenter.

# 1. Visjon

En fysisk person som har levert en lånesøknad, og der utfallet ble avslag
produsert av et dataprogram og ikke av et menneske, skal på forespørsel motta:

1. en liste med navngitte søknadsfaktorer som inngikk i avslaget
2. et tall per faktor som sier hvor mye den dro mot avslag, på samme skala, slik
   at listen kan sorteres
3. minst ett utsagn på formen "hadde faktor F hatt verdien V, ville utfallet vært
   innvilgelse"
4. navnet på et menneske som leste forklaringen før den ble vist henne, og
   klokkeslettet vedkommende gjorde det

Dette skal være mulig i minst fem år etter at avslaget ble gitt, også hvis
modellen som tok avgjørelsen er erstattet i mellomtiden.

Femårsfristen og de fire punktene er våre valg. De kunne vært satt annerledes.
Poenget er at visjonen skal kunne etterprøves: enten kommer de fire tingene ut av
systemet, eller så gjør de det ikke.

# 2. Avgrensninger

**Utenfor scope:** hvordan modellen er bygget innvendig, hvordan plattformen
driftes, og datasettene modellen er trent på.

**Innenfor scope:** hvilken modell som tok avgjørelsen og hvilken type den er,
forklaringen og hva den består av, faktorene den navngir og hvor mye hver av dem
telte, hvilken metode som produserte forklaringen og hvilke modelltyper metoden
er egnet for, og hvem som kvalitetssjekket forklaringen og når.

To presiseringer følger av visjonen og er verdt å nevne, siden de trekker
grensen et litt annet sted enn en løs lesning ville gjort.

Datasettene er utenfor, men faktornavnene er innenfor. Punkt 1 i visjonen krever
at søkeren får navngitte faktorer, så faktorene må finnes i ontologien selv om
dataene de er hentet fra ikke gjør det.

Modellens interne oppbygning er utenfor, men modellens identitet og type er
innenfor. Femårskravet gjør at vi må kunne si hvilken modell som tok
avgjørelsen selv etter at den er byttet ut, og modelltypen avgjør hvilke
forklaringsmetoder som var lovlige å bruke.

# 3. Personas

## Kari Bakke, lånesøker

34 år, sykepleier. Søkte om boliglån gjennom nettsøknaden og fikk avslag etter
halvannet minutt, uten å ha snakket med noen. Hun kan ingenting om maskinlæring
og har ingen interesse av å lære det. Hun vet at hun tjener greit og har betalt
regningene sine, og skjønner ikke hva som gikk galt.

**Mål:** å forstå hva som veide tyngst i avslaget, og hva hun konkret må endre
for å få ja neste gang.

**Frustrert av:** standardbrev som sier at det er gjort en samlet vurdering.

*Kompetansespørsmål:*

1. Hvilke faktorer bidro mest til beslutningen som ble tatt om søknaden min?
2. Hvilke endringer i søknaden min ville gitt et annet utfall?

## Ola Vik, dataforsker

29 år, dataforsker i banken. Vedlikeholder både skåringsmodellen og
forklaringstjenesten. Får eskalerte saker fra kunderådgiverne når en forklaring
ikke holder mål, og må finne ut hva som gikk galt.

**Mål:** å se hvilken forklaringsmetode som faktisk ble kjørt på en konkret sak,
og om den i det hele tatt egner seg for modelltypen den ble brukt på.

**Frustrert av:** å måtte grave i logger for å finne ut hvilken metode som kjørte,
og å oppdage at en metode har blitt brukt på en modelltype den ikke passer for.

*Kompetansespørsmål:*

1. Hvilken forklaringsmetode ble brukt for å generere forklaringen for en gitt
   beslutning?
2. Hvilke modelltyper er en gitt forklaringsmetode egnet for?

## Siri Haugen, kunderådgiver

47 år, kunderådgiver på en filial. Møter kunden ansikt til ansikt etter avslaget
og skal forklare hva som skjedde. Hun er den siste kontrollen før en forklaring
blir gitt til et menneske, og hun må kunne stå for det hun sier.

**Mål:** å vurdere om forklaringen er forståelig nok til å legges fram, og å
sende de som ikke er det videre til dataforskeren.

**Frustrert av:** forklaringer full av tekniske uttrykk hun ikke kan gjenta uten
å bli spurt om noe hun ikke kan svare på.

*Kompetansespørsmål:*

1. Er forklaringen forståelig nok til å kunne presenteres?
2. Hvilke beslutninger forklares dårlig, og skal eskaleres til modellutvikler?

# 4. Er kravene oppfylt?

Fylles ut etter B.2 og B.3. Se eget dokument for B.2 og TTL-fila for B.3.

| CQ | Hva i ontologien som svarer | Oppfylt |
|---|---|---|
| 1 | `explains`, `hasFactorStatement`, positivt og negativt bidrag, `concernsFactor`, `contributionWeight`, `factorName` | Ja. Vekten gjør at faktorene kan sorteres, som er det "mest" krever |
| 2 | kontrafaktisk forklaring, `nødvendig endring`, `requiredValue`, `counterfactualOutcome` | Ja, men utfallet er lagret som en streng |
| 3 | `producedByMethod`, `producedIn`, `appliesMethod`, iboende mot etterfølgende metode | Ja |
| 4 | `suitableForModelType`, modelltype med gjennomsiktig og ugjennomsiktig | Ja |
| 5 | `hasAssessment`, forståelighetsvurdering, `comprehensibilityScore`, `approvedForPresentation` | Ja |
| 6 | `flaggedForEscalation`, `escalatedTo`, og fraværet av vurdering | Ja på spørringsnivå, ikke på slutningsnivå |

Spørsmål 6 dekker to tilfeller. Enten er forklaringen vurdert og funnet for
dårlig, og da er `flaggedForEscalation` satt. Eller så er den aldri vurdert. Det
andre tilfellet er et negativt spørsmål, og OWL hviler på den åpne
verdensantakelsen: at ingen vurdering er registrert, innebærer ikke at ingen
finnes. Ingen resonnerer vil derfor svare kunderådgiveren. SPARQL med
`FILTER NOT EXISTS` vil, fordi en spørring behandler grafen den kjører mot som
hele verden.
