# Målskifte og oppgave B, 27. september 2026

Jonas endret målet. Emnet har ingen eksamen, bare mappevurdering, og han vil ikke
bygge opp forståelse av hele pensumet. Han sender inn oppgavetekst og innhold, og
arbeidsrommet produserer leveransen. Leksjonsopplegget fra 15. september er
dermed lagt til side; MISSION.md er skrevet om.

Det som fortsatt gjelder: kollokviet 7.-15. desember er muntlig. Han må kunne
forsvare valgene i leveransene. Derfor skrives hver leveranse med
begrunnelsene inne i dokumentet, ikke bare resultatet. I oppgave B gjelder det
særlig de tre stedene der DOLCE-innrettingen ikke går opp, og de to stedene der
vi bevisst ikke erklærte disjunkthet. Det er der oppfølgingsspørsmålene kommer.

Oppgave B er levert som tre filer i `oppgave-B/`: et PDF-dokument for B.1 og B.2,
TTL-filen for B.3, og SPARQL-spørringene for de seks kompetansespørsmålene.
SPARQL var ikke påkrevd, men å kjøre spørringene avdekket to feil som ellers
hadde stått: ABoxen manglet vurderingsprosessene, og CQ3, CQ4 og CQ6 var skrevet
med `hasExplanation`, som bare finnes som `owl:inverseOf` og derfor ikke svarer
uten resonnerer. Begge rettet.

## Implications
- Verifiser alltid TTL med rdflib-skriptet før levering: parsing, treets dybde,
  én superklasse per klasse, tillatte namespaces.
- Å skrive kompetansespørsmålene som SPARQL er billigere enn å ta feil, selv når
  oppgaven ikke krever det.
- Se [[MISSION.md]] og [[NOTES.md]].
