1.
select count(*) as total_logement from logement;

2.
select count(*) as total_logement_paris from logement where ville = 'Paris';

3.
select avg(loyer) as moyenne_loyer from logement;

4.
select max(loyer) as loyer_max from logement;

5.
select * from logement order by loyer desc limit 5;

6.
select ville, count(*) as total_logement_par_ville from logement group by ville order by total_logement_par_ville desc;

7.
select ville, avg(loyer) as moyenne_loyer_par_ville from logement group by ville;

8.
select ville, count(*) as nbre_logement from logement group by ville order by nbre_logement desc limit 1;

9.
select ville, count(*) as nbre_logement from logement group by ville order by nbre_logement asc having count(*) > 2;

10.
select * from logement where ville = 'Lyon' order by loyer asc limit 3;