import psycopg2
import getpass

def list_departments_in_region(cursor, region_id):
    cursor.execute("""
        SELECT d.nom_departement, r.nom_region
        FROM departement d
        JOIN region r ON d.id_region = r.id_region
        WHERE r.id_region = %s
    """, (region_id,))
    results = cursor.fetchall()
    if results:
        print(f"\nDépartements dans la région {results[0][1]} :")
        for dep in results:
            print(f"- {dep[0]}")
    else:
        print("Aucun département trouvé pour cette région.")

def most_and_least_populated_regions(cursor):
    cursor.execute("""
        SELECT r.nom_region, SUM(dp.valeur) as total_population
        FROM region r
        JOIN departement d ON r.id_region = d.id_region
        JOIN commune c ON d.id_departement = c.id_departement
        JOIN donnee_pop dp ON c.id_commune = dp.id_commune
        JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
        WHERE sp.code_stat = 'P21_POP'
        GROUP BY r.nom_region
        ORDER BY total_population DESC
    """)
    results = cursor.fetchall()
    if results:
        print(f"\n Région la plus peuplée : {results[0][0]} ({int(results[0][1])} habitants)")
        print(f" Région la moins peuplée : {results[-1][0]} ({int(results[-1][1])} habitants)")
    else:
        print("Aucune donnée de population trouvée.")

def communes_above_population(cursor, dept_id, threshold):
    cursor.execute("""
        SELECT c.nom_commune, dp.valeur
        FROM commune c
        JOIN donnee_pop dp ON c.id_commune = dp.id_commune
        JOIN stat_pop sp ON dp.id_stat_pop = sp.id_stat_pop
        WHERE c.id_departement = %s AND sp.code_stat = 'P21_POP' AND dp.valeur > %s
        ORDER BY dp.valeur DESC
    """, (dept_id, threshold))
    results = cursor.fetchall()
    if results:
        print(f"\nCommunes avec plus de {threshold} habitants dans le département {dept_id} :")
        for nom, val in results:
            print(f"- {nom} : {int(val)} habitants")
    else:
        print("Aucune commune ne dépasse ce seuil dans ce département.")

def main():
    USERNAME = input("Nom d'utilisateur PostgreSQL : ")
    PASS = getpass.getpass("Mot de passe PostgreSQL : ")

    try:
        conn = psycopg2.connect(f"host=localhost dbname={USERNAME} user={USERNAME} password={PASS}")
        cursor = conn.cursor()

        while True:
            print("\n--- MENU ---")
            print("1. Départements d'une région")
            print("2. Région la plus et la moins peuplée")
            print("3. Communes avec plus de X habitants (dans un département)")
            print("4. Quitter")
            choice = input("Votre choix : ")

            if choice == '1':
                reg_id = input("ID de la région : ")
                list_departments_in_region(cursor, reg_id)
            elif choice == '2':
                most_and_least_populated_regions(cursor)
            elif choice == '3':
                dep_id = input("ID du département : ")
                seuil = input("Seuil minimum d'habitants : ")
                communes_above_population(cursor, dep_id, seuil)
            elif choice == '4':
                print("Au revoir !")
                break
            else:
                print("Choix invalide.")
    except Exception as e:
        print("Erreur :", e)
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()
