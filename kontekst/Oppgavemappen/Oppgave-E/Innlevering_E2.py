import sqlite3
from pathlib import Path
import json 
from rdflib import Graph, graph

# finner databasen i samme mappe som denne filen
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "oppgaveB.db"

# Kobler til SQLite-databasen
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# henter data fra tabellen Person
cursor.execute("SELECT * FROM Person")
personer = cursor.fetchall()

# Skriv ut resultatene
print(personer)

#Gjør om personene til JSON-LD
person_data = []


for person in personer:
    person_id, navn, har_navn, person_type = person

    person_data.append({
        "@id": "data:" + person_id,
        "@type": person_type,
        "harId": person_id,
        "harNavn": har_navn,
    }) 

# henter scoringsmodeller fra databasen
cursor.execute("SELECT * FROM Scoringsmodell")
modeller = cursor.fetchall()

# gjør om scoringsmodellene til JSON-LD
modell_data = []

for modell in modeller:
    modell_id, navn, versjon, modelltype_id = modell

    modell_data.append({
        "@id": "data:" + modell_id,
        "@type": "Scoringsmodell",
        "harId": modell_id,
        "harVersjon": versjon,
        "harModelltype": {"@id": "data:" + modelltype_id},
    })

# henter avgjørelser fra databasen
cursor.execute("SELECT * FROM Avgjørelse")
avgjorelser = cursor.fetchall()

# skriver ut avgjørelsene for å sjekke at de er hentet riktig
print(avgjorelser)

# gjør om avgjørelsene til JSON-LD
avgjorelser_data = []

for avgjorelse in avgjorelser:
    avg_id, navn, automatisk, avg_type, person_id, modell_id = avgjorelse

    avgjorelser_data.append({
        "@id": "data:" + avg_id,
        "@type": "Avgjørelse",
        "harId": avg_id,
        "tattAutomatisk": bool(automatisk),
        "gjelderLånesøker": {"@id": "data:" + person_id},
        "tattAv": {"@id": "data:" + modell_id},
    })

# henter data fra tabellen Forklaring
cursor.execute("SELECT * FROM Forklaring")
forklaringer = cursor.fetchall()

# skriver ut forklaringene for å sjekke at de er hentet riktig
print(forklaringer)

# gjør om forklaringene til JSON-LD
forklaring_data = []

for forklaring in forklaringer:
    forklaring_id, navn, avgjorelse_id, metode_id = forklaring

    forklaring_data.append({
        "@id": "data:" + forklaring_id,
        "@type": "Forklaring",
        "harId": forklaring_id,
        "harNavn": navn,
        "forklarer": {"@id": "data:" + avgjorelse_id},
        "lagetMed": {"@id": "data:" + metode_id},
    })

# henter forklaringsmetoder fra databasen
cursor.execute("SELECT * FROM Forklaringsmetode")
metoder = cursor.fetchall()

# skriver ut forklaringsmetodene for å sjekke at de er hentet riktig
print(metoder)

# gjør om forklaringsmetodene til JSON-LD
metode_data = []

for metode in metoder:
    metode_id, navn, metode_type = metode

    metode_data.append({
        "@id": "data:" + metode_id,
        "@type": metode_type,
        "harId": metode_id,
        "harNavn": navn,
    })

# henter søknadsfaktorer fra databasen
cursor.execute("SELECT * FROM Søknadsfaktor")
faktorer = cursor.fetchall()

# gjør om søknadsfaktorene til JSON-LD
faktor_data = []

for faktor in faktorer:
    faktor_id, navn, = faktor

    faktor_data.append({
        "@id": "data:" + faktor_id,
        "@type": "Søknadsfaktor",
        "harId": faktor_id,
        "harNavn": navn,
    })

# Henter faktorutsagn fra databasen
cursor.execute("SELECT * FROM Faktorutsagn")
utsagn = cursor.fetchall()

# Skriver ut faktorutsagnene for å sjekke at de er hentet riktig
print(utsagn)

# Gjør om faktorutsagnene til JSON-LD
utsagn_data = []

for rad in utsagn:
    utsagn_id, navn, utsagn_type, bidragsverdi, forklaring_id, faktor_id = rad

    utsagn_data.append({
        "@id": "data:" + utsagn_id,
        "@type": utsagn_type,
        "harId": utsagn_id,
        "harNavn": navn,
        "harBidragsverdi": float(bidragsverdi),
        "erDelAvForklaring": {"@id": "data:" + forklaring_id},
        "gjelderSøknadsfaktor": {"@id": "data:" + faktor_id},
    })

# Henter vurderinger fra databasen
cursor.execute("SELECT * FROM Vurdering")
vurderinger = cursor.fetchall()

# Gjør om vurderingene til JSON-LD
vurdering_data = []

for vurdering in vurderinger:
    vurdering_id, navn, tall, forklaring_id, forsker_id = vurdering

    vurdering_data.append({
        "@id": "data:" + vurdering_id,
        "@type": "Vurdering",
        "harId": vurdering_id,
        "harForståelighetstall": float(tall),
        "vurdererForklaring": {"@id": "data:" + forklaring_id},
    })
    if forsker_id:
        vurdering_data[-1]["sendesTil"] = {"@id": "data:" + forsker_id}

# Henter modelltyper fra databasen
cursor.execute("SELECT * FROM Modelltype")
modelltyper = cursor.fetchall()

# Gjør om modelltypene til JSON-LD
modelltype_data = []

for modelltype in modelltyper:
    modelltype_id, navn, type_navn = modelltype

    modelltype_data.append({
        "@id": "data:" + modelltype_id,
        "@type": type_navn,
        "harId": modelltype_id,
        "harNavn": navn,
    })

# Henter koblinger mellom metoder og modelltyper fra databasen
cursor.execute("SELECT * FROM MetodeModelltype")
metode_modelltyper = cursor.fetchall()

# Legger til koblingene til forklaringsmetodene i JSON-LD
for metode_id, modelltype_id in metode_modelltyper:
    for metode in metode_data:
        if metode["@id"] == "data:" + metode_id:
            metode.setdefault("passerModelltype", []).append({
                "@id": "data:" + modelltype_id
            })

# Henter koblinger mellom modeller og modelltyper fra databasen
cursor.execute("SELECT * FROM MetodeSøknadsfaktor")
metode_faktorer = cursor.fetchall()

# Legger til søknadsfaktorene til forklaringsmetodene i JSON-LD
for metode_id, faktor_id in metode_faktorer:
    for metode in metode_data:
        if metode["@id"] == "data:" + metode_id:
            metode.setdefault("bestårAvSøknadsfaktor", []).append({
                "@id": "data:" + faktor_id
            })



# definerer JSON-LD_strukturen
jsonld_data = {
    "@context": { 
        "@vocab": "http://example.org/inf230-oppgaveB#",
        "data": "http://example.org/inf230-oppgaveB/data/"
    },
    "@graph": ( 
        person_data + modell_data + avgjorelser_data + 
        forklaring_data + metode_data + faktor_data + 
        utsagn_data + vurdering_data + modelltype_data
    )    
}


# skriver ut resultatet
print(json.dumps(jsonld_data, indent=4, ensure_ascii=False))

# Lagrer JSON-LD-dataene til en egen fil
OUTPUT_PATH = BASE_DIR / "eksport.jsonld"

with open(OUTPUT_PATH, "w", encoding="utf-8") as fil:
    json.dump(jsonld_data, fil, indent=4, ensure_ascii=False)

#lukker databasetilkoblingen
conn.close()

# Tester at JSON-LD-dataene kan leses inn i et RDF-grafobjekt
graf = Graph()
graf.parse(OUTPUT_PATH, format="json-ld")

print("Antall RDF-trippel:", len(graf))