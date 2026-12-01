-- ============================================================
-- ÉVALUATION · BASES DE DONNÉES RELATIONNELLES · JOURNÉE 4
-- Base : mediatheque_db
-- Nom :
-- Prénom :
--
-- Écrivez chaque requête sous le numéro de sa question.
-- Le fichier doit s'exécuter sans erreur sur une base fraîchement chargée :
--   psql -U mon_utilisateur -d mediatheque_db -f NOM_Prenom_reponses.sql
-- Une question sans réponse : laissez un commentaire, pas une requête cassée.
-- ============================================================


-- ------------------------------------------------------------
-- Q1. Relation N:N entre livres et auteurs (réponse dans le .txt)
-- ------------------------------------------------------------


-- ------------------------------------------------------------
-- Q2. Clé étrangère oubliée et emprunts orphelins
-- ------------------------------------------------------------
ALTER TABLE emprunt ADD CONSTRAINT fk_emprunt_adherent FOREIGN KEY (adherent_
id) REFERENCES adherent(id);

select count(id) as nombre_emprunts_orphelins from emprunt where adherent_id = 9030;

-- ------------------------------------------------------------
-- Q3. Retours antérieurs à la date d'emprunt
-- ------------------------------------------------------------
select count(id) from emprunt where date_retour < date_emprunt;

-- ------------------------------------------------------------
-- Q4. E-mails en double
-- ------------------------------------------------------------
select lower(email), count(lower(email)) from adherent group by lower(email) having count(lower(email)) > 1;

-- ------------------------------------------------------------
-- Q5. Livres sans auteur
-- ------------------------------------------------------------
select count(id) from livre l left join livre_auteur la on l.id = la.livre_id where auteur_id is null;

-- ------------------------------------------------------------
-- Q6. Dates de naissance incohérentes
-- ------------------------------------------------------------
select count(id) from adherent where date_naissance > date('31/12/2025');

-- ------------------------------------------------------------
-- Q7. Emprunts par médiathèque
-- ------------------------------------------------------------
select s.nom, count(e.id) as nombre_emprunt from exemplaire e inner join site
 s on e.site_id = s.id where e.etat = 'emprunte' group by s.nom order by nombre_emprunt desc;

-- ------------------------------------------------------------
-- Q8. Adhérents par tranche d'âge
-- ------------------------------------------------------------
with adherent_tranche_age as (
    select nom, prenom, case when date_naissance > date('31/12/2025') then 'Date de naissance incoherente' when EXTRACT(YEAR FROM AGE(DATE '2025-12-31', date_naissance)) >= 60 then 'Senior' when EXTRACT(YEAR FROM AGE(DATE '2025-12-31', date_naissance)) <= 59 and EXTRACT(YEAR FROM AGE(DATE '2025-12-31', date_naissance)) >= 26 then 'Adulte' when EXTRACT(YEAR FROM
 AGE(DATE '2025-12-31', date_naissance)) <= 25 and EXTRACT(YEAR FROM AGE(DATE '2025-12-31', date_naissance)) >= 18 then 'Etudiant' when EXTRACT(YEAR FROM AGE(DATE '2025-12-31', date_naissance)) < 18 then 'Jeune' else 'Non renseigne' end as tranche_age from adherent
)
select tranche_age, count(*) from adherent_tranche_age group by tranche_age order by count(*) desc;
-- ------------------------------------------------------------
-- Q9. Livres jamais empruntés
-- ------------------------------------------------------------
select count(l.id) from livre l left join exemplaire e on l.id = e.livre_id left join emprunt em on e.id = em.exemplaire_id where em.id is null;

-- ------------------------------------------------------------
-- Q10. Emprunts en retard
-- ------------------------------------------------------------
with emprunts_en_retard as (
    select * from emprunt where date_retour > date_retour_prevue or (date_retour is null and date_retour_prevue < date('31/12/2025'))
)
select count(*) from emprunts_en_retard;

with emprunts_en_retard as (
    select * from emprunt where date_retour > date_retour_prevue or (date_retour is null and date_retour_prevue < date('31/12/2025'))
) select count(*) from (
select adherent_id, count(*) from emprunts_en_retard group by adherent_id having count(*) >= 3);
-- ------------------------------------------------------------
-- Q11. Livre le plus emprunté de chaque genre
-- ------------------------------------------------------------
select g.libelle, l.titre, stats.nombre_emprunts from livre l join genre g on l.genre_id = g.id join (
    select e.livre_id, count(*) as nombre_emprunts from exemplaire e join emprunt em on e.id = em.exemplaire_id group by e.livre_id
) as stats on l.id = stats.livre_id where g.libelle in ('Policier', 'Science-fiction') order by stats.nombre_emprunts desc limit 2;

-- ------------------------------------------------------------
-- Q12. Évolution mensuelle des emprunts
-- ------------------------------------------------------------
select extract(month from date_emprunt) as mois, count(*) as nombre_emprunts, count(*) - lag(count(*)) over (order by extract(month from date_emprunt)) as evolution from emprunt where extract(year from date_emprunt) = 2025 group by mois order by mois;

-- ------------------------------------------------------------
-- Q13. Rôle bibliothecaire
-- (écrivez les instructions, mais laissez-les en commentaire
--  pour que le fichier puisse être rejoué plusieurs fois)
-- ------------------------------------------------------------

create role bibliothecaire login password 'biblio2025';
grant select on livre, exemplaire, emprunt to bibliothecaire;
grant insert on emprunt to bibliothecaire;