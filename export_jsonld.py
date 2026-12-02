import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

BASE = Path(__file__).resolve().parent
ONTOLOGY = "http://example.org/inf230-term-project#"

# Insert referenced rows first so SQLite can verify the links.
TABLES = {
    "model": "Model",
    "data_scientist": "DataScientist",
    "loan_applicant": "LoanApplicant",
    "debt": "Debt",
    "income": "Income",
    "debt_ratio": "DebtRatio",
    "uncertainty_score": "UncertaintyScore",
    "decision": "Decision",
    "explanation": "Explanation",
    "assessment": "Assessment",
}

# Map stored values such as Kari's debt, income, and loan outcome.
VALUES = {
    "model": {"name": "hasName"},
    "data_scientist": {"name": "hasName"},
    "loan_applicant": {"name": "hasName"},
    "debt": {"amount_nok": "hasAmount"},
    "income": {"amount_nok": "hasAmount"},
    "debt_ratio": {"value": "hasValue"},
    "uncertainty_score": {"value": "hasValue"},
    "decision": {"got_loan": "gotLoan"},
    "assessment": {"sent_to_data_scientist": "sentToDataScientist"},
}

# Link records, such as Kari's decision to the model that made it.
LINKS = {
    "decision": {
        "applicant_id": "concernsApplicant",
        "model_id": "madeBy",
        "score_id": "hasUncertaintyScore",
    },
    "explanation": {
        "decision_id": "explains",
        "against_debt_id": "countedMostAgainst",
        "for_income_id": "countedMostFor",
    },
    "assessment": {
        "explanation_id": "assesses",
        "score_id": "basedOn",
        "data_scientist_id": "sentTo",
    },
}

# Reverse links to match the ontology. For example, Kari points to her debt.
REVERSE_LINKS = {
    "debt": {"applicant_id": "hasDebt"},
    "income": {"applicant_id": "hasIncome"},
    "debt_ratio": {"applicant_id": "hasDebtRatio", "assessed_by": "assessesDebtRatio"},
}


def load_data(db):
    """Load CSV rows into SQLite and check their references."""
    db.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))
    with db:
        for table in TABLES:
            columns = [column[1] for column in db.execute(f"PRAGMA table_info({table})")]
            placeholders = ", ".join("?" for _ in columns)
            with (BASE / "data" / f"{table}.csv").open(encoding="utf-8-sig", newline="") as file:
                rows = csv.DictReader(file)
                db.executemany(
                    f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})",
                    (tuple(row[column] or None for column in columns) for row in rows),
                )


def export_graph(db):
    """Map SQL query results to ontology classes and properties."""
    graph = {}
    for table, class_name in TABLES.items():
        for row in db.execute(f"SELECT * FROM {table} ORDER BY 1"):
            node_id = row[0]
            node = graph.setdefault(node_id, {"@id": f"data:{node_id}"})
            node["@type"] = class_name

            for column, property_name in VALUES.get(table, {}).items():
                value = row[column]
                if property_name in ("hasAmount", "hasValue"):
                    value = {"@value": str(value), "@type": "xsd:decimal"}
                elif property_name in ("gotLoan", "sentToDataScientist"):
                    value = bool(value)
                node[property_name] = value

            for column, property_name in LINKS.get(table, {}).items():
                if row[column] is not None:
                    node[property_name] = {"@id": f"data:{row[column]}"}

            for column, property_name in REVERSE_LINKS.get(table, {}).items():
                target_id = row[column]
                if target_id is not None:
                    target = graph.setdefault(target_id, {"@id": f"data:{target_id}"})
                    target.setdefault(property_name, []).append({"@id": f"data:{node_id}"})

    return {
        "@context": {
            "@vocab": ONTOLOGY,
            "data": "http://example.org/inf230-term-project/data/",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
        },
        "@graph": list(graph.values()),
    }


if __name__ == "__main__":
    # Rebuild the database in memory on each run.
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        load_data(db)
        document = export_graph(db)

    # The graph explains the decision through links to Kari's debt and income.
    (BASE / "creditsystem.jsonld").write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
