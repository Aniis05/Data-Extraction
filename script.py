import psycopg2
import getpass
import pandas as pd
import os
import re

# Load and merge data
df = pd.read_csv('data/v_commune_2024.csv')
garder = df[["COM", "REG", "DEP", "LIBELLE"]]
dfP = pd.read_csv('data/base-cc-serie-historique-2021.CSV', delimiter=';', low_memory=False)


cache_id_codgeo = {}

# Insertion des régions
def insert_regions(cursor, data):
    regions = data[['REG', 'LIBELLE']].drop_duplicates()
    with open('regions.csv', 'w') as f:
        for _, row in regions.iterrows():
            if not pd.isna(row['REG']):
                f.write(f"{int(row['REG'])},{row['LIBELLE']}\n")
    with open('regions.csv', 'r') as f:
        cursor.copy_expert("COPY region (id_region, nom_region) FROM STDIN WITH (FORMAT CSV)", f)
    os.remove('regions.csv')

# Insertion des départements
def insert_departments(cursor, data):
    departments = data[['DEP', 'REG', 'LIBELLE']].drop_duplicates()
    with open('departments.csv', 'w') as f:
        for _, row in departments.iterrows():
            if not pd.isna(row['DEP']):
                f.write(f"{int(row['DEP'], 16)},{int(row['REG'])},{row['LIBELLE']}\n")
    with open('departments.csv', 'r') as f:
        cursor.copy_expert("COPY departement (id_departement, id_region, nom_departement) FROM STDIN WITH (FORMAT CSV)", f)
    os.remove('departments.csv')

# Insertion des communes
# Remplace l'existante insert_communes() par celle-ci :

cache_code_to_id = {}

def insert_communes(cursor, data):
    global cache_code_to_id  # pour qu’on puisse l’utiliser ailleurs
    communes = data[['COM', 'DEP', 'LIBELLE']].drop_duplicates()

    for _, row in communes.iterrows():
        if not pd.isna(row['DEP']):
            nom_commune = row['LIBELLE'].replace(',', '').strip()
            id_departement = int(row['DEP'], 16)

            cursor.execute("""
                INSERT INTO commune (nom_commune, id_departement)
                VALUES (%s, %s)
                RETURNING id_commune
            """, (nom_commune, id_departement))

            id_commune = cursor.fetchone()[0]
            code_insee = row['COM']
            cache_code_to_id[code_insee] = id_commune


def insert_lieux(cursor):
    insert_regions(cursor, pd.read_csv("data/v_region_2024.csv", delimiter=','))
    insert_departments(cursor, pd.read_csv("data/v_departement_2024.csv", delimiter=','))
    insert_communes(cursor, pd.read_csv("data/v_commune_2024.csv", delimiter=','))

# Insertion des libellés statistiques
def insert_labels_pop(cursor, labels):
    cursor.execute("SELECT COALESCE(MAX(id_libelle), 0) FROM libelle_stat_pop")
    max_id = cursor.fetchone()[0]
    labelList = labels.drop_duplicates()
    with open('labels.csv', 'w') as f:
        for _, row in labelList.iterrows():
            if row['COD_VAR'] != 'CODGEO':
                max_id += 1
                f.write(f"{max_id},{row['COD_VAR']},{row['LIB_VAR']}\n")
    with open('labels.csv', 'r') as f:
        cursor.copy_expert("COPY libelle_stat_pop (id_libelle, code_stat, libelle_stat) FROM STDIN WITH (FORMAT CSV)", f)
    os.remove('labels.csv')

# Insertion des statistiques
def insert_stat_codes(cursor, data):
    cursor.execute("SELECT COALESCE(MAX(id_stat_pop), 0) FROM stat_pop")
    max_id = cursor.fetchone()[0]
    with open('codes.csv', 'w') as f:
        for _, col in data.items():
            if col.name != 'CODGEO':
                max_id += 1
                year_start, year_end = date_from_code(col.name)
                f.write(f"{max_id},{col.name},{year_start or ''},{year_end or ''}\n")
    with open('codes.csv', 'r') as f:
        cursor.copy_expert("COPY stat_pop (id_stat_pop, code_stat, annee, annee_fin) FROM STDIN WITH (FORMAT CSV)", f)
    os.remove('codes.csv')

# Insertion des données de population
def insert_donnee_pop(cursor, data):
    with open('donnees_pop.csv', 'w') as f:
        for _, row in data.iterrows():
            code_insee = row['CODGEO']
            id_commune = cache_code_to_id.get(code_insee)

            if id_commune:
                for col_name, value in row.items():
                    if col_name != 'CODGEO' and pd.notna(value):
                        id_stat_pop = get_id_for_codgeo(cursor, col_name)
                        f.write(f"{id_commune},{id_stat_pop},{value}\n")

    with open('donnees_pop.csv', 'r') as f:
        cursor.copy_expert("COPY donnee_pop (id_commune, id_stat_pop, valeur) FROM STDIN WITH (FORMAT CSV)", f)
    os.remove('donnees_pop.csv')


def insert_data_pop(cursor, data):
    insert_stat_codes(cursor, data)
    insert_donnee_pop(cursor, data)

def get_id_for_codgeo(cursor, codgeo):
    if cache_id_codgeo == {}:
        cursor.execute("SELECT id_stat_pop, code_stat FROM stat_pop")
        for row in cursor.fetchall():
            cache_id_codgeo[row[1]] = row[0]
    return cache_id_codgeo[codgeo]

# Utilitaires

def date_from_code(code):
    year = ''.join(re.findall(r'\d+', code))
    if len(year) == 2:
        return (complete_year(year), None)
    if len(year) == 4:
        return (complete_year(year[:2]), complete_year(year[2:]))
    return (None, None)

def complete_year(year):
    return '20' + year if int(year) <= 50 else '19' + year

# Chargement des données
def load_labels_pop():
    return pd.read_csv("data/meta_base-cc-serie-historique-2021.CSV", delimiter=';', usecols=['COD_VAR', 'LIB_VAR'])

def load_data_historique():
    return pd.read_csv("data/base-cc-serie-historique-2021.CSV", delimiter=';', low_memory=False)

# MAIN
def main():
    USERNAME = input("Enter your username: ")
    PASS = getpass.getpass("Enter your password: ")

    try:
        conn = psycopg2.connect(f"host=localhost dbname={USERNAME} user={USERNAME} password={PASS}")
        conn.autocommit = True
        cur = conn.cursor()

        insert_lieux(cur)
        labels_pop = load_labels_pop()
        data_historique = load_data_historique()

        insert_labels_pop(cur, labels_pop)
        insert_data_pop(cur, data_historique)

        print(" Données insérées avec succès.")

    except psycopg2.Error as e:
        print(f" Erreur de connexion ou d'exécution : {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    main()
