DELETE FROM donnee_pop;
DELETE FROM stat_pop;
DELETE FROM libelle_stat_pop;
DELETE FROM chef_lieu;
DELETE FROM commune;
DELETE FROM departement;
DELETE FROM region;


DROP TABLE IF EXISTS Donnee_pop CASCADE;
DROP TABLE IF EXISTS Stat_pop CASCADE;
DROP TABLE IF EXISTS Libelle_stat_pop CASCADE;
DROP TABLE IF EXISTS Chef_lieu CASCADE;
DROP TABLE IF EXISTS Commune CASCADE;
DROP TABLE IF EXISTS Departement CASCADE;
DROP TABLE IF EXISTS Region CASCADE;



DROP VIEW Population_departement;
DROP VIEW Population_region;

DROP TRIGGER IF EXISTS prevent_region_modif ON region;
DROP TRIGGER IF EXISTS prevent_departement_modif ON departement;
DROP FUNCTION IF EXISTS prevent_modifications() CASCADE;