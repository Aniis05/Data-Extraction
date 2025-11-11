-- Fonction qui bloque les modifications
CREATE OR REPLACE FUNCTION prevent_modifications()
RETURNS trigger AS $$
BEGIN
    IF current_setting('pg_temp.allow_modif', true) = 'true' THEN
        RETURN NULL;
    END IF;

    RAISE EXCEPTION 'Modification interdite sur cette table.';
END;
$$ LANGUAGE plpgsql;

-- Triggers
CREATE TRIGGER prevent_region_modif
BEFORE INSERT OR UPDATE OR DELETE ON region
FOR EACH STATEMENT
EXECUTE FUNCTION prevent_modifications();

CREATE TRIGGER prevent_departement_modif
BEFORE INSERT OR UPDATE OR DELETE ON departement
FOR EACH STATEMENT
EXECUTE FUNCTION prevent_modifications();

-- Fonction appelée après insert/update dans donnee_pop
CREATE OR REPLACE FUNCTION trigger_update_population()
RETURNS trigger AS $$
BEGIN
    CALL update_population();  
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Création du trigger
CREATE TRIGGER update_pop_trigger
AFTER INSERT OR UPDATE ON donnee_pop
FOR EACH STATEMENT
EXECUTE FUNCTION trigger_update_population();
