
-- 1. Plan d'exécution sans index sur donnee_pop.valeur
EXPLAIN ANALYZE
SELECT * FROM commune c
JOIN donnee_pop dp ON c.id_commune = dp.id_commune
JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
WHERE sp.code_stat = 'P21_POP' AND dp.valeur < 5000;

-- 2. Création d'un index
CREATE INDEX idx_valeur ON donnee_pop(valeur);

-- 3. Plan d'exécution après création de l'index
EXPLAIN ANALYZE
SELECT * FROM commune c
JOIN donnee_pop dp ON c.id_commune = dp.id_commune
JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
WHERE sp.code_stat = 'P21_POP' AND dp.valeur < 5000;

-- 4. Comparaison petite table vs grande table
EXPLAIN ANALYZE
SELECT r.nom_region, AVG(dp.valeur)
FROM region r
JOIN departement d ON r.id_region = d.id_region
JOIN commune c ON d.id_departement = c.id_departement
JOIN donnee_pop dp ON c.id_commune = dp.id_commune
JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
WHERE sp.code_stat = 'P21_POP'
GROUP BY r.nom_region;

-- 5. Filtrage avant jointure
EXPLAIN ANALYZE
SELECT *
FROM donnee_pop dp
JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
WHERE sp.code_stat = 'P21_POP' AND dp.valeur > 10000;

-- 6. Requête lourde
EXPLAIN ANALYZE
SELECT r.nom_region, d.nom_departement, c.nom_commune, dp.valeur
FROM region r
JOIN departement d ON r.id_region = d.id_region
JOIN commune c ON d.id_departement = c.id_departement
JOIN donnee_pop dp ON c.id_commune = dp.id_commune
JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
WHERE dp.valeur BETWEEN 0 AND 100000000
AND sp.code_stat LIKE '%POP'
ORDER BY dp.valeur DESC, c.nom_commune;