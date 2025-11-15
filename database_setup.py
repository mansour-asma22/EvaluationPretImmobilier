#AUTHOR : MANSOUR ASMA 
import sqlite3

# Chemin de la base de données (modifiable)
db_path = "BD_Banque.db"

def setup_database():
    # Connexion à la base de données
    with sqlite3.connect(db_path) as connection:
        cursor = connection.cursor()

        # Création de la table Client
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Client (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT,
                dettes_en_cours REAL,
                paiements_en_retard INTEGER,
                faillite INTEGER
            );
        """)

        # Création de la table DemandePret
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS DemandePret (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT,
                adresse TEXT,
                montantPret REAL,
                descriptionProp TEXT,
                revenuMensuel REAL,
                depensesMensuel REAL
            );
        """)

        # Création de la table VentesRecentesBien
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS VentesRecentesBien (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT,
                prix REAL
            );
        """)

        # Sauvegarder les changements
        connection.commit()
        print("Tables créées avec succès.")

# Appel de la fonction pour créer la base de données
setup_database()
