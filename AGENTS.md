# Regler for agenter i dette repoet

INF230 sluttoppgave, gruppe 26. Ontologi (`creditsystem.ttl`), SQL-skjema (`schema.sql`), og senere CSV-filer, Python-skript og JSON-LD.

## Kommentarer

All kode skal kommenteres slik at en person uten fagbakgrunn forstår hva den gjør og hvorfor den er der.

- Skriv på vanlig, enkelt språk. Forklar fagord kort første gang de brukes.
- Si **hvorfor** noe er der, ikke bare hva det heter.
- Knytt koden til historien om Kari: hun søker lån, modellen regner ut gjeldsgraden (gjeld ÷ inntekt), gir svar (lån hvis under 4,5), lager en forklaring (gjeld talte mot, inntekt talte for), og sender saken til dataforskeren hvis modellen er usikker (4 < gjeldsgrad < 5).
- Hver tabell, klasse, relasjon og funksjon skal ha en kommentar.
- Når du legger til eller endrer kode, kommenter den etter disse reglene i samme endring.

Eksempel:

```sql
-- Gjeld: hvor mye Kari skylder fra før, i kroner.
-- Brukes sammen med inntekt for å regne ut gjeldsgraden (gjeld ÷ inntekt).
CREATE TABLE debt (
    debt_id TEXT PRIMARY KEY,   -- en unik ID for hver gjeldspost
```

## Grenser fra oppgaven

- Maks 10 begreper i ontologien.
- 8–12 individer og 15–30 relasjoner i dataene.
- Hver tabell har primærnøkkel, og fremmednøkler der det passer.

## Kontekst fra faget

Mappen `kontekst/` er en kopi av hele INF230-mappen: tidligere oppgaver (B, C, D, E og jernbane), notater, ordliste og ressurser. Den er bakgrunn for hele faget.

- Ta utgangspunkt i tidligere oppgaver når du jobber, særlig `kontekst/Oppgavemappen/Oppgave-D` (SQL) og `kontekst/Oppgavemappen/Oppgave-E` (Python til JSON-LD).
- Sluttoppgaven er en forenklet versjon av Oppgave B og C, med færre begreper.
- Ikke endre filene i `kontekst/`. De er bare til å lese.
