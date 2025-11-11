CREATE OR REPLACE PROCEDURE update_population()
LANGUAGE plpgsql
AS $$
BEGIN
    -- Active temporairement les droits d'écriture
    PERFORM set_config('pg_temp.allow_modif', 'true', true);

    -- Mise à jour des départements
    UPDATE departement d SET population = sub.total
    FROM (
        SELECT c.id_departement, SUM(dp.valeur)::INTEGER as total
        FROM commune c
        JOIN donnee_pop dp ON c.id_commune = dp.id_commune
        JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
        WHERE sp.code_stat = 'P21_POP'
        GROUP BY c.id_departement
        HAVING COUNT(*) = (
        SELECT COUNT(*) FROM commune WHERE id_departement = c.id_departement
    )
    ) AS sub
    WHERE d.id_departement = sub.id_departement;

    -- Mise à jour des régions
    UPDATE region r SET population = sub.total
    FROM (
        SELECT d.id_region, SUM(d.population) as total
        FROM departement d
        GROUP BY d.id_region
        HAVING COUNT(*) = (
        SELECT COUNT(*) FROM departement d2 WHERE d2.id_region = d.id_region
    )
    ) AS sub
    WHERE r.id_region = sub.id_region;
    
    -- Mise à jour des communes 
    UPDATE commune c SET population = sub.total
    FROM (
        SELECT id_commune, valeur::INTEGER as total
        FROM donnee_pop dp
        JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
        WHERE sp.code_stat = 'P21_POP'
    ) AS sub
    WHERE c.id_commune = sub.id_commune;


END;
$$;






