-- Ajout de la colonne population 
ALTER TABLE region ADD COLUMN population INTEGER;
ALTER TABLE departement ADD COLUMN population INTEGER;
ALTER TABLE commune ADD COLUMN population INTEGER;

