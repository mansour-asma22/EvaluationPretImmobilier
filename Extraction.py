#AUTHOR : MANSOUR ASMA
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re
import sqlite3

app = FastAPI()
db_path = "BD_Banque.db"

class DemandePret(BaseModel):
    content: str

class ServiceExtraction:
    def __init__(self, db_path="BD_Banque.db"):
        self.db_path = db_path
        print(f"Chemin de la base de données utilisé : {self.db_path}")
        self.create_table()

    def create_table(self):
        try:
            with sqlite3.connect(self.db_path) as connection:
                cursor = connection.cursor()

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS DemandePret (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nom TEXT,
                        adresse TEXT,
                        montantPret REAL,
                        DescriptionProp TEXT,
                        RevenuMensuel REAL,
                        DepensesMensuel REAL
                    );
                """)

                connection.commit()
                print("Table créée avec succès.")
        except Exception as e:
            print(f"Erreur lors de la création de la table : {e}")

    
    def convert_to_float(self, value):
        try:
            # Enlever "EUR" et tout espace supplémentaire pour la conversion
            return float(re.sub(r"[^\d.]", "", value))
        except ValueError:
            raise ValueError(f"Could not convert {value} to float")
        

    def extract_info_from_content(self, content):
        try:
            print("Extraction en cours...")
            identifiant = self.extract_value(content, "Identifiant du Client")
            nom = self.extract_value(content, "Nom du Client")
            adresse = self.extract_value(content, "Adresse")
            montant_pret = self.extract_value(content, "Montant du Pret Demande")
            description_prop = self.extract_value(content, "Description de la Propriete")
            revenu_mensuel = self.extract_value(content, "Revenu Mensuel")
            depenses_mensuelles = self.extract_value(content, "Depenses Mensuelles")

            print(f"Valeurs extraites : {identifiant}, {nom}, {adresse}, {montant_pret}, {description_prop}, {revenu_mensuel}, {depenses_mensuelles}")
            # Ensure that montant_pret, revenu_mensuel, and depenses_mensuelles are not empty and are properly formatted
            if not montant_pret or not revenu_mensuel or not depenses_mensuelles:
                raise ValueError("One or more financial values are missing.")

            # Convert to float (strip any "EUR" suffix)
            montant_pret_float = self.convert_to_float(montant_pret)
            revenu_mensuel_float = self.convert_to_float(revenu_mensuel)
            depenses_mensuelles_float = self.convert_to_float(depenses_mensuelles)

            return {
            "identifiant": identifiant,
            "nom": nom,
            "adresse": adresse,
            "montant_pret": montant_pret_float,
            "description_prop": description_prop,
            "revenu_mensuel": revenu_mensuel_float,
            "depenses_mensuelles": depenses_mensuelles_float
        }
        except ValueError as ve:
            raise ValueError(f"Erreur lors de l'extraction des informations : {ve}")

    def extract_value(self, content, keyword):
    # Utiliser une expression régulière plus flexible pour gérer les espaces et les lignes supplémentaires
       pattern = rf"{re.escape(keyword)}\s*:\s*(.+?)(?:\n|$)"
       match = re.search(pattern, content)
       value = match.group(1).strip() if match else ""
       print(f"Extraction pour '{keyword}' : {value}")
       return value



    def add_to_database(self, identifiant, nom, adresse, montant_pret, description_prop, revenu_mensuel, depenses_mensuelles):
        try:
            with sqlite3.connect(self.db_path) as connection:
                cursor = connection.cursor()

                query = """
                    INSERT INTO DemandePret (nom, adresse, montantPret, DescriptionProp, RevenuMensuel, DepensesMensuel)
                    VALUES (?, ?, ?, ?, ?, ?);
                """
                 
                cursor.execute(query, (nom, adresse, montant_pret, description_prop, revenu_mensuel, depenses_mensuelles))
                
                connection.commit()
                print("Enregistrement ajouté avec succès à la base de données.")
        except Exception as e:
            print(f"Erreur lors de l'ajout à la base de données : {e}")

@app.post("/extract_and_add_to_db/")
async def extract_and_add_to_db(request: DemandePret):
    extraction_service = ServiceExtraction()
    try:
        # Extraire les informations
        extracted_data = extraction_service.extract_info_from_content(request.content)
        
        # Extraire les valeurs du dictionnaire renvoyé par extract_info_from_content
        identifiant = extracted_data["identifiant"]
        nom = extracted_data["nom"]
        adresse = extracted_data["adresse"]
        montant_pret = extracted_data["montant_pret"]
        description_prop = extracted_data["description_prop"]
        revenu_mensuel = extracted_data["revenu_mensuel"]
        depenses_mensuelles = extracted_data["depenses_mensuelles"]

        # Ajouter les informations dans la base de données
        extraction_service.add_to_database(identifiant, nom, adresse, montant_pret, description_prop, revenu_mensuel, depenses_mensuelles)
        
        return {"message": "Informations extraites et ajoutées à la base de données avec succès."}
        pass 
    except Exception as e:
        print(f"Erreur : {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'extraction et de l'ajout à la base de données : {e}")
