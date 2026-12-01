CREATE TABLE IF NOT EXISTS logement (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    adresse VARCHAR(255) NOT NULL,
    ville VARCHAR(100) NOT NULL,
    code_postal VARCHAR(10) NOT NULL,
    type VARCHAR(50) NOT NULL,
    surface DECIMAL(6,2),
    loyer DECIMAL(10,2) NOT NULL,
    proprietaire_id INTEGER
);

INSERT INTO logement (adresse, ville, code_postal, type, surface, loyer)
VALUES ('12 rue de Paris', 'Paris', '75001', 'Appartement', 65.50, 1250.00),
       ('34 avenue de Lyon', 'Lyon', '69002', 'Appartement', 85.00, 1850.00),
       ('56 boulevard de Marseille', 'Marseille', '13003', 'Maison', 120.00, 2500.00),
       ('78 rue de Lille', 'Lille', '59000', 'Appartement', 45.00, 950.00),
       ('90 avenue de Bordeaux', 'Bordeaux', '33000', 'Maison', 100.00, 2000.00),
       ('23 rue de Strasbourg', 'Strasbourg', '67000', 'Appartement', 55.00, 780.00),
       ('45 avenue de Nantes', 'Nantes', '44000', 'Maison', 110.00, 2200.00),
       ('67 boulevard de Toulouse', 'Toulouse', '31000', 'Appartement', 75.00, 1450.00);

CREATE TABLE if NOT EXISTS proprietaire (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    telephone VARCHAR(20)
);

INSERT INTO proprietaire (nom, prenom, email, telephone)
VALUES
    ('Martin', 'Sophie', 'sophie.martin@email.com', '0612345678'),
    ('Bernard', 'Thomas', 'thomas.bernard@email.com', '0623456789'),
    ('Dubois', 'Claire', 'claire.dubois@email.com', '0634567890');

ALTER TABLE logement
  ADD CONSTRAINT fk_logement_proprietaire
  FOREIGN KEY (proprietaire_id) REFERENCES proprietaire(id);

UPDATE logement SET proprietaire_id = 1 WHERE id = 1;
UPDATE logement SET proprietaire_id = 2 WHERE id = 2;
UPDATE logement SET proprietaire_id = 3 WHERE id = 3;
update logement SET proprietaire_id = 1 WHERE id = 4;
update logement SET proprietaire_id = 2 WHERE id = 5;
update logement SET proprietaire_id = 3 WHERE id = 6;
update logement SET proprietaire_id = 1 WHERE id = 7;
update logement SET proprietaire_id = 2 WHERE id = 8;

--Créer la table locataire

CREATE TABLE IF NOT EXISTS locataire (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    telephone VARCHAR(20)
);

--Insérer quelques locataires

INSERT INTO locataire (nom, prenom, email, telephone) VALUES ('Lefevre', 'Paul', 'paul.lefevre@email.fr', '0611111111'), ('Morel', 'Julie', 'julie.morel@email.fr', '0622222222'), ('Roux', 'Thomas', 'thomas.roux@email.fr', '0633333333'), ('Fontaine', 'Sarah', 'sarah.fontaine@email.fr', '0644444444'), ('Girard', 'Lucas', 'lucas.girard@email.fr', '0655555555'), ('Bonnet', 'Emma', 'emma.bonnet@email.fr', '0666666666');


--Créer la table location

CREATE TABLE IF NOT EXISTS location (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    logement_id INTEGER NOT NULL,
    locataire_id INTEGER NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE,
    loyer DECIMAL(10,2) NOT NULL,

    FOREIGN KEY (logement_id)
        REFERENCES logement(id),

    FOREIGN KEY (locataire_id)
        REFERENCES locataire(id)
);

--Insertion des données de locations
INSERT INTO location (
    logement_id,
    locataire_id,
    date_debut,
    date_fin,
    loyer
)
VALUES
(1, 1, '2025-01-01', '2025-12-31', 1250.00),
(2, 2, '2025-03-01', NULL, 1850.00),
(3, 3, '2025-06-01', '2026-05-31', 850.00),
(4, 4, '2025-09-01', NULL, 950.00),
(5, 5, '2026-01-01', NULL, 1200.00),
(6, 1, '2026-02-01', NULL, 780.00),
(8, 6, '2026-01-01', NULL, 1450.00);




