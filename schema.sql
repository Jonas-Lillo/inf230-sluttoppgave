-- Participants: Karl Jonas Alfredsen, Jonas Lillo Stenberg, Iver Rannug Fossan. Group 26.
-- One table per class in kredittforklaring.ttl.
-- Each foreign key stores one object property from the ontology (named in the comment).

PRAGMA foreign_keys = ON;

CREATE TABLE model (
    model_id            TEXT PRIMARY KEY,
    name                TEXT NOT NULL                                   -- hasName
);

CREATE TABLE data_scientist (
    data_scientist_id   TEXT PRIMARY KEY,
    name                TEXT NOT NULL                                   -- hasName
);

CREATE TABLE loan_applicant (
    applicant_id        TEXT PRIMARY KEY,
    name                TEXT NOT NULL                                   -- hasName
);

CREATE TABLE debt (
    debt_id             TEXT PRIMARY KEY,
    applicant_id        TEXT NOT NULL REFERENCES loan_applicant(applicant_id),   -- hasDebt
    amount_nok          NUMERIC NOT NULL                                -- hasAmount
);

CREATE TABLE income (
    income_id           TEXT PRIMARY KEY,
    applicant_id        TEXT NOT NULL REFERENCES loan_applicant(applicant_id),   -- hasIncome
    amount_nok          NUMERIC NOT NULL                                -- hasAmount
);

CREATE TABLE debt_ratio (
    debt_ratio_id       TEXT PRIMARY KEY,
    applicant_id        TEXT NOT NULL UNIQUE REFERENCES loan_applicant(applicant_id),   -- hasDebtRatio
    assessed_by         TEXT REFERENCES data_scientist(data_scientist_id),              -- assessesDebtRatio (empty when not assessed)
    value               NUMERIC NOT NULL                                -- hasValue: debt ÷ income
);

CREATE TABLE uncertainty_score (
    score_id            TEXT PRIMARY KEY,
    value               INTEGER NOT NULL CHECK (value IN (0, 1))        -- hasValue: 1 when 4 < debt ratio < 5
);

CREATE TABLE decision (
    decision_id         TEXT PRIMARY KEY,
    applicant_id        TEXT NOT NULL REFERENCES loan_applicant(applicant_id),     -- concernsApplicant
    model_id            TEXT NOT NULL REFERENCES model(model_id),                  -- madeBy
    score_id            TEXT NOT NULL REFERENCES uncertainty_score(score_id),      -- hasUncertaintyScore
    got_loan            INTEGER NOT NULL CHECK (got_loan IN (0, 1))     -- gotLoan: 1 when debt ratio < 4.5
);

CREATE TABLE explanation (
    explanation_id      TEXT PRIMARY KEY,
    decision_id         TEXT NOT NULL UNIQUE REFERENCES decision(decision_id),     -- explains
    against_debt_id     TEXT NOT NULL REFERENCES debt(debt_id),                    -- countedMostAgainst
    for_income_id       TEXT NOT NULL REFERENCES income(income_id),                -- countedMostFor
    text                TEXT NOT NULL
);

CREATE TABLE assessment (
    assessment_id       TEXT PRIMARY KEY,
    explanation_id      TEXT NOT NULL UNIQUE REFERENCES explanation(explanation_id),  -- assesses
    score_id            TEXT NOT NULL REFERENCES uncertainty_score(score_id),         -- basedOn
    data_scientist_id   TEXT REFERENCES data_scientist(data_scientist_id),            -- sentTo (empty when not sent)
    sent_to_data_scientist INTEGER NOT NULL CHECK (sent_to_data_scientist IN (0, 1))  -- sentToDataScientist
);
