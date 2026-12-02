/* D.2: Her lager vi tabellene vi satte opp i D.1. */
/*Deltagere: Karl Jonas Alfredsen, Jonas Lillo Stenberg, Iver Rannug Fossan. Gruppe 26. */

/* Lånesøker og Dataforsker var to klasser i oppgave C. Her samler vi dem i en tabell,
   og personType viser hvem som er hva. Kari og Ola blir dermed to rader her. */
CREATE TABLE Person (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    harNavn VARCHAR(100) NOT NULL,
    personType VARCHAR(30) NOT NULL CHECK (personType IN ('Lånesøker', 'Dataforsker'))
);

/* Åpen og lukket modell var underklasser i C. Her holder det med en kolonne,
   og CHECK gjør at det ikke kan stå noe annet enn de to verdiene. */
CREATE TABLE Modelltype (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    modelltype VARCHAR(30) NOT NULL CHECK (modelltype IN ('ÅpenModell', 'LukketModell'))
);

/* Flere modeller kan ha samme modelltype, så fremmednøkkelen ligger i denne tabellen. */
CREATE TABLE Scoringsmodell (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    harVersjon VARCHAR(20) NOT NULL,
    modelltypeId VARCHAR(50),
    FOREIGN KEY (modelltypeId) REFERENCES Modelltype(harId)
);

/* Hver avgjørelse gjelder en lånesøker og er tatt av en modell, derfor NOT NULL på begge.
   Fremmednøkkelen peker på Person, så databasen sjekker ikke at personen faktisk er en lånesøker. */
CREATE TABLE Avgjørelse (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    tattAutomatisk BOOLEAN NOT NULL,
    avgjørelsestype VARCHAR(30) NOT NULL CHECK (avgjørelsestype IN ('Godkjent', 'Avslag', 'ManuellBehandling')),
    lånesøkerId VARCHAR(50) NOT NULL,
    scoringsmodellId VARCHAR(50) NOT NULL,
    FOREIGN KEY (lånesøkerId) REFERENCES Person(harId),
    FOREIGN KEY (scoringsmodellId) REFERENCES Scoringsmodell(harId)
);

/* Denne står før Forklaring fordi Forklaring peker hit.
   Tabellen må finnes før en annen tabell kan vise til den. */
CREATE TABLE Forklaringsmetode (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    metodeType VARCHAR(30) NOT NULL CHECK (metodeType IN ('SerInnIModellen', 'TesterUtenfra'))
);

/* En forklaring handler om en avgjørelse og er laget med en metode.
   Samme avgjørelse kan likevel få flere forklaringer. */
CREATE TABLE Forklaring (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    avgjørelseId VARCHAR(50) NOT NULL,
    metodeId VARCHAR(50) NOT NULL,
    FOREIGN KEY (avgjørelseId) REFERENCES Avgjørelse(harId),
    FOREIGN KEY (metodeId) REFERENCES Forklaringsmetode(harId)
);

/* Det modellen ser på i en søknad, for eksempel gjeldsgrad. */
CREATE TABLE Søknadsfaktor (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100)
);

/* I C hadde vi både bestårAvFaktorutsagn og erDelAvForklaring, men de sier det samme
   motsatt vei. Derfor holder det med forklaringId her.
   CHECK passer på at hvert tall ligger mellom 0 og 1. At summen for en forklaring blir 1,
   klarer ikke denne tabellen å sjekke alene. */
CREATE TABLE Faktorutsagn (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    utsagnType VARCHAR(30) NOT NULL CHECK (utsagnType IN ('TaltFor', 'TaltMot')),
    harBidragsverdi DECIMAL(4,2) NOT NULL CHECK (harBidragsverdi BETWEEN 0 AND 1),
    forklaringId VARCHAR(50) NOT NULL,
    søknadsfaktorId VARCHAR(50) NOT NULL,
    FOREIGN KEY (forklaringId) REFERENCES Forklaring(harId),
    FOREIGN KEY (søknadsfaktorId) REFERENCES Søknadsfaktor(harId)
);

/* UNIQUE fordi hver forklaring bare får en vurdering.
   dataforskerId kan stå tom, siden vurderingen bare sendes videre når tallet er under grensen. */
CREATE TABLE Vurdering (
    harId VARCHAR(50) PRIMARY KEY,
    navn VARCHAR(100),
    harForståelighetstall DECIMAL(4,2) NOT NULL CHECK (harForståelighetstall BETWEEN 0 AND 1),
    forklaringId VARCHAR(50) NOT NULL UNIQUE,
    dataforskerId VARCHAR(50),
    FOREIGN KEY (forklaringId) REFERENCES Forklaring(harId),
    FOREIGN KEY (dataforskerId) REFERENCES Person(harId)
);

/* En metode kan passe flere modelltyper, og en modelltype kan passe flere metoder.
   Da trenger vi en egen koblingstabell, og primærnøkkelen består av begge kolonnene. */
CREATE TABLE MetodeModelltype (
    metodeId VARCHAR(50),
    modelltypeId VARCHAR(50),
    PRIMARY KEY (metodeId, modelltypeId),
    FOREIGN KEY (metodeId) REFERENCES Forklaringsmetode(harId),
    FOREIGN KEY (modelltypeId) REFERENCES Modelltype(harId)
);

/* Samme tanke her: En metode bruker flere faktorer, og en faktor kan brukes av flere metoder. */
CREATE TABLE MetodeSøknadsfaktor (
    metodeId VARCHAR(50),
    søknadsfaktorId VARCHAR(50),
    PRIMARY KEY (metodeId, søknadsfaktorId),
    FOREIGN KEY (metodeId) REFERENCES Forklaringsmetode(harId),
    FOREIGN KEY (søknadsfaktorId) REFERENCES Søknadsfaktor(harId)
);
