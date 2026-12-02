/* D.3: Her legger vi inn dataene fra kunnskapsgrafen i oppgave C. */
/* Deltagere: Karl Jonas Alfredsen, Jonas Lillo Stenberg, Iver Rannug Fossan. Gruppe 26. */

/* Kari er lånesøkeren, og Ola er dataforskeren som får saken hvis forklaringen er for vanskelig. */
INSERT INTO Person (harId, navn, harNavn, personType) VALUES
('LS-1001', 'Kari', 'Kari Nordmann', 'Lånesøker'),
('DF-2001', 'Ola', 'Ola Dahl', 'Dataforsker');

/* Modelltypen må inn før scoringsmodellen, siden scoringsmodellen peker på den. */
INSERT INTO Modelltype (harId, navn, modelltype) VALUES
('MT-LUKKET', 'Lukket modelltype', 'LukketModell');

INSERT INTO Scoringsmodell (harId, navn, harVersjon, modelltypeId) VALUES
('SM-004', 'Scoringsmodell v4', '4.2.1', 'MT-LUKKET');

INSERT INTO Forklaringsmetode (harId, navn, metodeType) VALUES
('FM-ADDITIV', 'Additiv faktorfordeling', 'TesterUtenfra');

INSERT INTO Søknadsfaktor (harId, navn) VALUES
('SF-GJELDSGRAD', 'Gjeldsgrad'),
('SF-BETANM', 'Betalingsanmerkninger');

/* Karis søknad fikk automatisk avslag fra scoringsmodellen. */
INSERT INTO Avgjørelse (harId, navn, tattAutomatisk, avgjørelsestype, lånesøkerId, scoringsmodellId) VALUES
('AV-8817', 'Sak 8817', TRUE, 'Avslag', 'LS-1001', 'SM-004');

INSERT INTO Forklaring (harId, navn, avgjørelseId, metodeId) VALUES
('FK-8817a', 'Forklaring 8817a', 'AV-8817', 'FM-ADDITIV');

/* Bidragsverdiene blir 1 til sammen: 0.12 + 0.88. */
INSERT INTO Faktorutsagn (harId, navn, utsagnType, harBidragsverdi, forklaringId, søknadsfaktorId) VALUES
('FU-8817a-1', 'Gjeldsgrad talte for', 'TaltFor', 0.12, 'FK-8817a', 'SF-GJELDSGRAD'),
('FU-8817a-2', 'Betalingsanmerkninger talte mot', 'TaltMot', 0.88, 'FK-8817a', 'SF-BETANM');

/* Tallet 0.46 er under grensen på 0.60, så vurderingen sendes til Ola. */
INSERT INTO Vurdering (harId, navn, harForståelighetstall, forklaringId, dataforskerId) VALUES
('VU-8817a', 'Vurdering av forklaring 8817a', 0.46, 'FK-8817a', 'DF-2001');

INSERT INTO MetodeModelltype (metodeId, modelltypeId) VALUES
('FM-ADDITIV', 'MT-LUKKET');

INSERT INTO MetodeSøknadsfaktor (metodeId, søknadsfaktorId) VALUES
('FM-ADDITIV', 'SF-GJELDSGRAD'),
('FM-ADDITIV', 'SF-BETANM');
