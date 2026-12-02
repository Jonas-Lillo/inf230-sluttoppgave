# Participants: Karl Jonas Alfredsen, Jonas Lillo Stenberg, Iver Rannug Fossan. Group 26.
#
# Reads the CSV files in data/, puts them into a SQLite database built from schema.sql,
# reads them back out with SELECT, and writes creditsystem.jsonld.
# The JSON-LD uses the same names as creditsystem.ttl, so the data matches the ontology.

import csv
import json
import sqlite3
from pathlib import Path

# Used at the end to check that the JSON-LD file can be read back.
from rdflib import Graph

# The folder this script is in. All other files are found from here.
FOLDER = Path(__file__).parent


# Step 1: read the CSV files into the database

# Builds the empty tables from schema.sql.
# The database only lives in memory, so it starts fresh every time the script runs.
db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.executescript((FOLDER / "schema.sql").read_text(encoding="utf-8"))


# Reads one CSV file and inserts every row into the table with the same name.
# Empty cells become NULL, which is how SQL says "no value".
def load_csv(table):
    with open(FOLDER / "data" / f"{table}.csv", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            columns = ", ".join(row.keys())
            question_marks = ", ".join("?" for _ in row)
            values = [value or None for value in row.values()]
            db.execute(f"INSERT INTO {table} ({columns}) VALUES ({question_marks})", values)


# The order matters. A row can only point to rows that already exist,
# so the tables that others point to are loaded first.
load_csv("model")
load_csv("data_scientist")
load_csv("loan_applicant")
load_csv("debt")
load_csv("income")
load_csv("debt_ratio")
load_csv("uncertainty_score")
load_csv("decision")
load_csv("explanation")
load_csv("assessment")
db.commit()

# Step 2: ask the six competency questions

# The six questions from the top of creditsystem.ttl, each written as a SELECT query.
# This shows that the database can really answer what the ontology promises.
# Kari has two decisions (the loan model and the review model), so question 2 gives two rows.
questions = [
    ("CQ1: What is Kari's debt ratio?",
     """SELECT a.name, r.value
        FROM debt_ratio r JOIN loan_applicant a ON a.applicant_id = r.applicant_id
        WHERE a.name = 'Kari'"""),
    ("CQ2: Did Kari get the loan? (1 = yes)",
     """SELECT d.decision_id, m.name, d.got_loan
        FROM decision d
        JOIN loan_applicant a ON a.applicant_id = d.applicant_id
        JOIN model m ON m.model_id = d.model_id
        WHERE a.name = 'Kari'"""),
    ("CQ3: What counted most against the loan? (debt in NOK)",
     """SELECT d.amount_nok
        FROM explanation e JOIN debt d ON d.debt_id = e.against_debt_id"""),
    ("CQ4: What counted most in favour of the loan? (income in NOK)",
     """SELECT i.amount_nok
        FROM explanation e JOIN income i ON i.income_id = e.for_income_id"""),
    ("CQ5: Is the model uncertain? (1 = yes)",
     """SELECT d.decision_id, u.value
        FROM decision d JOIN uncertainty_score u ON u.score_id = d.score_id"""),
    ("CQ6: Does the explanation go to the data scientist? (1 = yes)",
     """SELECT a.assessment_id, a.sent_to_data_scientist, s.name
        FROM assessment a LEFT JOIN data_scientist s
             ON s.data_scientist_id = a.data_scientist_id"""),
]

# Asks each question and prints the answer, one row per line.
for question, query in questions:
    print(question)
    for row in db.execute(query):
        print("   ", tuple(row))


# Step 3: check that the stored numbers follow the rules

# The debt ratio, the loan answer, the uncertainty score and "sent" are all worked out
# from Kari's debt and income, but they are stored as separate numbers. Nothing else stops
# someone from changing one in a CSV file and forgetting the others, so each check below
# looks for rows that break a rule. A good check finds zero rows.
checks = [
    ("Debt ratio = debt / income",
     """SELECT r.debt_ratio_id
        FROM debt_ratio r
        JOIN debt d   ON d.applicant_id = r.applicant_id
        JOIN income i ON i.applicant_id = r.applicant_id
        WHERE ABS(r.value - d.amount_nok * 1.0 / i.amount_nok) > 0.01"""),
    ("Loan (got_loan) = debt ratio below 4.5",
     """SELECT d.decision_id
        FROM decision d JOIN debt_ratio r ON r.applicant_id = d.applicant_id
        WHERE d.got_loan != (r.value < 4.5)"""),
    ("Uncertainty = debt ratio between 4 and 5",
     """SELECT d.decision_id
        FROM decision d
        JOIN debt_ratio r        ON r.applicant_id = d.applicant_id
        JOIN uncertainty_score u ON u.score_id = d.score_id
        WHERE u.value != (r.value > 4 AND r.value < 5)"""),
    ("Sent to data scientist = uncertainty 1",
     """SELECT a.assessment_id
        FROM assessment a JOIN uncertainty_score u ON u.score_id = a.score_id
        WHERE a.sent_to_data_scientist != u.value"""),
]

# Runs each check. If a rule is broken, the script stops here with a message,
# so a JSON-LD file with wrong data is never written.
for name, query in checks:
    broken = [row[0] for row in db.execute(query)]
    print("OK    " + name if not broken else "FAIL  " + name, broken if broken else "")
    if broken:
        raise SystemExit(f"Check failed: {name}")


# Step 4: read the data back out and turn it into JSON-LD

# Every thing in the data gets one entry here, found by its ID.
things = {}


# Gets the entry for an ID, and makes it if it does not exist yet.
# "data:" in front turns the ID into a full address, as set in the context at the bottom.
def thing(id):
    if id not in things:
        things[id] = {"@id": f"data:{id}"}
    return things[id]


# A link to another thing is written as {"@id": ...} in JSON-LD.
def link(id):
    return {"@id": f"data:{id}"}


# Numbers are marked as decimals, so they match xsd:decimal in the ontology.
def number(value):
    return {"@value": str(value), "@type": "xsd:decimal"}


# Models: the programs that make decisions.
for row in db.execute("SELECT model_id, name FROM model"):
    model = thing(row["model_id"])
    model["@type"] = "Model"
    model["hasName"] = row["name"]

# Data scientists: the people who check unsure cases.
for row in db.execute("SELECT data_scientist_id, name FROM data_scientist"):
    scientist = thing(row["data_scientist_id"])
    scientist["@type"] = "DataScientist"
    scientist["hasName"] = row["name"]

# Loan applicants: Kari.
for row in db.execute("SELECT applicant_id, name FROM loan_applicant"):
    applicant = thing(row["applicant_id"])
    applicant["@type"] = "LoanApplicant"
    applicant["hasName"] = row["name"]

# Debt. In the table the debt points to Kari, but in the ontology Kari points to her
# debt (hasDebt), so the link is added to Kari.
for row in db.execute("SELECT debt_id, applicant_id, amount_nok FROM debt"):
    debt = thing(row["debt_id"])
    debt["@type"] = "Debt"
    debt["hasAmount"] = number(row["amount_nok"])
    thing(row["applicant_id"]).setdefault("hasDebt", []).append(link(row["debt_id"]))

# Income. Same as debt: the link is added to Kari (hasIncome).
for row in db.execute("SELECT income_id, applicant_id, amount_nok FROM income"):
    income = thing(row["income_id"])
    income["@type"] = "Income"
    income["hasAmount"] = number(row["amount_nok"])
    thing(row["applicant_id"]).setdefault("hasIncome", []).append(link(row["income_id"]))

# Debt ratio. The link goes on Kari (hasDebtRatio), and on the data scientist who
# checks it (assessesDebtRatio), if there is one.
for row in db.execute("SELECT debt_ratio_id, applicant_id, assessed_by, value FROM debt_ratio"):
    ratio = thing(row["debt_ratio_id"])
    ratio["@type"] = "DebtRatio"
    ratio["hasValue"] = number(row["value"])
    thing(row["applicant_id"]).setdefault("hasDebtRatio", []).append(link(row["debt_ratio_id"]))
    if row["assessed_by"]:
        thing(row["assessed_by"]).setdefault("assessesDebtRatio", []).append(link(row["debt_ratio_id"]))

# Uncertainty scores: 1 if the model was unsure, 0 if not.
for row in db.execute("SELECT score_id, value FROM uncertainty_score"):
    score = thing(row["score_id"])
    score["@type"] = "UncertaintyScore"
    score["hasValue"] = number(row["value"])

# Decisions: did Kari get the loan, who decided, and was the model unsure.
for row in db.execute("SELECT decision_id, applicant_id, model_id, score_id, got_loan FROM decision"):
    decision = thing(row["decision_id"])
    decision["@type"] = "Decision"
    decision["gotLoan"] = bool(row["got_loan"])
    decision["concernsApplicant"] = link(row["applicant_id"])
    decision["madeBy"] = link(row["model_id"])
    decision["hasUncertaintyScore"] = link(row["score_id"])

# Explanations: which decision they explain, and what counted most against and for the loan.
for row in db.execute("SELECT explanation_id, decision_id, against_debt_id, for_income_id FROM explanation"):
    explanation = thing(row["explanation_id"])
    explanation["@type"] = "Explanation"
    explanation["explains"] = link(row["decision_id"])
    explanation["countedMostAgainst"] = link(row["against_debt_id"])
    explanation["countedMostFor"] = link(row["for_income_id"])

# Assessments: which explanation is checked, and whether it goes to the data scientist.
for row in db.execute("SELECT assessment_id, explanation_id, score_id, data_scientist_id, sent_to_data_scientist FROM assessment"):
    assessment = thing(row["assessment_id"])
    assessment["@type"] = "Assessment"
    assessment["sentToDataScientist"] = bool(row["sent_to_data_scientist"])
    assessment["assesses"] = link(row["explanation_id"])
    assessment["basedOn"] = link(row["score_id"])
    if row["data_scientist_id"]:
        assessment["sentTo"] = link(row["data_scientist_id"])

db.close()


# Step 5: write the JSON-LD file

# The context tells a reader what the short names mean.
# "@vocab" is the same address as ":" in creditsystem.ttl, so "Debt" here means :Debt there.
document = {
    "@context": {
        "@vocab": "http://example.org/inf230-term-project#",
        "data": "http://example.org/inf230-term-project/data/",
        "xsd": "http://www.w3.org/2001/XMLSchema#",
    },
    "@graph": list(things.values()),
}

with open(FOLDER / "creditsystem.jsonld", "w", encoding="utf-8") as file:
    json.dump(document, file, ensure_ascii=False, indent=2)
    file.write("\n")


# Step 6: test the file

# Reads the file back in as an RDF graph. If this works without errors, the file is
# valid JSON-LD. The number of triples (one fact each, like "Kari has debt kari-debt")
# shows how much information the graph holds.
graph = Graph()
graph.parse(FOLDER / "creditsystem.jsonld", format="json-ld")
print("Number of RDF triples:", len(graph))
