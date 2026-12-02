-- Participants: Karl Jonas Alfredsen, Jonas Lillo Stenberg, Iver Rannug Fossan. Group 26.
--
-- The database that stores the loan data. There is one table for each class in
-- creditsystem.ttl, and each link in the ontology is a foreign key here.
--
-- PRIMARY KEY: a unique ID, so each row can be found and never mixed up with another.
-- REFERENCES: a foreign key. The value must be the ID of a row in another table.
-- UNIQUE: no two rows can have the same value in this column.
-- CHECK: only the listed values are allowed.

-- Makes SQLite check that every foreign key points to a row that exists.
PRAGMA foreign_keys = ON;

-- The program that makes the decision.
-- Needed so we know which program decided.
CREATE TABLE model (
    -- Unique ID for each model.
    model_id            TEXT PRIMARY KEY,
    -- The model's name (hasName).
    name                TEXT NOT NULL
);

-- The person who checks the explanation when the uncertainty score is 1.
-- Needed so a human looks at unsure cases before the loan applicant gets the explanation.
CREATE TABLE data_scientist (
    -- Unique ID for each data scientist.
    data_scientist_id   TEXT PRIMARY KEY,
    -- The data scientist's name (hasName).
    name                TEXT NOT NULL
);

-- The person applying for the loan.
-- Needed so debt, income and the decision can be tied to the right person.
CREATE TABLE loan_applicant (
    -- Unique ID for each loan applicant.
    applicant_id        TEXT PRIMARY KEY,
    -- The applicant's name (hasName).
    name                TEXT NOT NULL
);

-- The total debt the loan applicant already has, in NOK.
-- Needed to calculate the debt ratio, and to show what counted against the loan.
CREATE TABLE debt (
    -- Unique ID for each debt.
    debt_id             TEXT PRIMARY KEY,
    -- Whose debt it is (hasDebt).
    applicant_id        TEXT NOT NULL REFERENCES loan_applicant(applicant_id),
    -- The amount in NOK (hasAmount). Debt cannot be negative.
    amount_nok          NUMERIC NOT NULL CHECK (amount_nok >= 0)
);

-- The total income the loan applicant already has, in NOK.
-- Needed to calculate the debt ratio, and to show what counted in favour of the loan.
CREATE TABLE income (
    -- Unique ID for each income.
    income_id           TEXT PRIMARY KEY,
    -- Whose income it is (hasIncome).
    applicant_id        TEXT NOT NULL REFERENCES loan_applicant(applicant_id),
    -- The amount in NOK (hasAmount). Must be above 0, because the debt ratio divides by income.
    amount_nok          NUMERIC NOT NULL CHECK (amount_nok > 0)
);

-- Debt divided by income.
-- Needed because both the decision and the uncertainty score are based on it.
CREATE TABLE debt_ratio (
    -- Unique ID for each debt ratio.
    debt_ratio_id       TEXT PRIMARY KEY,
    -- Whose debt ratio it is (hasDebtRatio). UNIQUE, since an applicant has only one.
    applicant_id        TEXT NOT NULL UNIQUE REFERENCES loan_applicant(applicant_id),
    -- The data scientist who checks it (assessesDebtRatio). Empty when nobody does.
    assessed_by         TEXT REFERENCES data_scientist(data_scientist_id),
    -- Debt ÷ income (hasValue). Cannot be negative.
    value               NUMERIC NOT NULL CHECK (value >= 0)
);

-- A number that is 1 when the debt ratio is between 4 and 5, otherwise 0.
-- Needed to decide whether the explanation goes to the data scientist first.
CREATE TABLE uncertainty_score (
    -- Unique ID for each uncertainty score.
    score_id            TEXT PRIMARY KEY,
    -- 1 or 0 (hasValue).
    value               INTEGER NOT NULL CHECK (value IN (0, 1))
);

-- The answer the loan applicant gets: loan or rejection.
-- Needed to answer whether the applicant got the loan.
-- An applicant can have more than one decision: first the loan model decides, then the
-- review model decides after the data scientist has looked at the case. That is why Kari
-- has two rows here (kari-decision and kari-review-decision). The model_id column tells
-- them apart, so we can see which model decided what.
CREATE TABLE decision (
    -- Unique ID for each decision.
    decision_id         TEXT PRIMARY KEY,
    -- Whose application the decision is about (concernsApplicant).
    applicant_id        TEXT NOT NULL REFERENCES loan_applicant(applicant_id),
    -- Which model made the decision (madeBy).
    model_id            TEXT NOT NULL REFERENCES model(model_id),
    -- Whether the model was unsure (hasUncertaintyScore).
    score_id            TEXT NOT NULL REFERENCES uncertainty_score(score_id),
    -- 1 if the applicant got the loan, 0 if not (gotLoan). 1 when debt ratio < 4.5.
    got_loan            INTEGER NOT NULL CHECK (got_loan IN (0, 1))
);

-- The text telling the loan applicant that debt counted against the loan and income for it.
-- Needed so the applicant knows why they did or did not get the loan.
CREATE TABLE explanation (
    -- Unique ID for each explanation.
    explanation_id      TEXT PRIMARY KEY,
    -- The decision it explains (explains). UNIQUE, since each decision has one explanation.
    decision_id         TEXT NOT NULL UNIQUE REFERENCES decision(decision_id),
    -- The debt that counted most against the loan (countedMostAgainst).
    against_debt_id     TEXT NOT NULL REFERENCES debt(debt_id),
    -- The income that counted most in favour of the loan (countedMostFor).
    for_income_id       TEXT NOT NULL REFERENCES income(income_id),
    -- The explanation as the applicant reads it.
    text                TEXT NOT NULL
);

-- The check that sends the explanation to the data scientist when the uncertainty score is 1.
-- Needed so unsure explanations are stopped before they reach the loan applicant.
CREATE TABLE assessment (
    -- Unique ID for each assessment.
    assessment_id       TEXT PRIMARY KEY,
    -- The explanation being checked (assesses). UNIQUE, since each explanation is checked once.
    explanation_id      TEXT NOT NULL UNIQUE REFERENCES explanation(explanation_id),
    -- The uncertainty score the check is based on (basedOn).
    score_id            TEXT NOT NULL REFERENCES uncertainty_score(score_id),
    -- The data scientist it is sent to (sentTo). Empty when it is not sent.
    data_scientist_id   TEXT REFERENCES data_scientist(data_scientist_id),
    -- 1 if sent to the data scientist, 0 if not (sentToDataScientist).
    sent_to_data_scientist INTEGER NOT NULL CHECK (sent_to_data_scientist IN (0, 1)),
    -- The case counts as sent only when a data scientist is named, and the other way round.
    -- This stops a row that says "sent" with nobody to send it to, or a name with "not sent".
    CHECK ((sent_to_data_scientist = 1) = (data_scientist_id IS NOT NULL))
);
