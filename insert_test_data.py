#AUTHOR : MANSOUR ASMA
import sqlite3
# Chemin vers la base de données
db_path = "BD_Banque.db"

def insert_test_data():
    with sqlite3.connect(db_path) as connection:
        cursor = connection.cursor()

        # Insérer des données test dans la table Client
        cursor.execute("""
            INSERT INTO Client (nom, dettes_en_cours, paiements_en_retard, faillite)
            VALUES ('Jean Dupont', 2000, 3, 0),
                   ('Marie Curie', 0, 0, 0),
                   ('Paul Martin', 500, 1, 1);
        """)

        # Insérer des données test dans la table DemandePret
        cursor.execute("""
            INSERT INTO DemandePret (nom, adresse, montantPret, descriptionProp, revenuMensuel, depensesMensuel)
            VALUES ('Jean Dupont', '123 Rue de Paris', 200000, 'Appartement avec balcon', 5000, 2500),
                   ('Marie Curie', '456 Avenue de Lyon', 150000, 'Maison avec jardin', 4000, 1500),
                   ('Paul Martin', '789 Boulevard de Lille', 300000, 'Villa avec piscine', 6000, 3500);
        """)

        # Insérer des données test dans la table VentesRecentesBien
        cursor.execute("""
            INSERT INTO VentesRecentesBien (description, prix)
            VALUES ('Appartement avec balcon', 210000),
                   ('Maison avec jardin', 160000),
                   ('Villa avec piscine', 320000);
        """)

        # Confirmer les changements
        connection.commit()
        print("Données de test insérées avec succès.")

# Appel de la fonction pour insérer les données de test
insert_test_data()
