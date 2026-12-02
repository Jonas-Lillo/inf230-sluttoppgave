# Participants: Karl Jonas Alfredsen, Jonas Lillo Stenberg, Iver Rannug Fossan. Group 26.
#
# Reads the CSV files in data/, puts them into a SQLite database built from schema.sql,
# reads them back out with SELECT, and writes creditsystem.jsonld.
# The JSON-LD uses the same names as creditsystem.ttl, so the data matches the ontology.

import csv
import json
import sqlite3
from pathlib import Path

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


# Step 2: read the data back out and turn it into JSON-LD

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


# Step 3: write the JSON-LD file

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
