#AUTHOR : MANSOUR ASMA
import tkinter as tk
from tkinter import Label, Entry, Button, messagebox, ttk
import requests
from infosdecision import extraire_montant_pret, get_montant_dettes, get_revenu_mensuel, get_valeur_propriete
from pydantic import BaseModel
import re
from tkinter import PhotoImage


class CreditRequest(BaseModel):
    identifiant_client: int

class DemandePret(BaseModel):
    content: str

def on_submit():
    # Vérification si l'identifiant client est un nombre
    if not id_entry.get().isdigit():
        messagebox.showerror("Erreur", "L'identifiant doit être un nombre.")
        return

    try:
        identifiant_client = int(id_entry.get())

        # Afficher le message "Veuillez patienter..."
        status_label.config(text="Veuillez patienter, traitement en cours...", fg="orange")

        # Barre de progression pendant le traitement
        progress_bar.start()

        
        with open("demandePret.txt", 'r') as file:
            demande_pret_content = file.read()

        # Extraire le contenu après les deux points de "Description de la Propriété :"
        description_prop = extract_description(demande_pret_content)

        # Appeler le serviceExtraction avec le contenu du fichier
        extraction_response = requests.post("http://127.0.0.1:8000/extract_and_add_to_db/", json={"content": demande_pret_content})

        if extraction_response.status_code == 200:
            status_label.config(text="Extraction réussie !", fg="green")
        else:
            raise Exception(extraction_response.text)

        # Appeler le serviceScore avec l'identifiant client
        score_response = requests.post("http://127.0.0.1:8001/calculate_credit_score", json={"identifiant_client": identifiant_client})

        if score_response.status_code == 200:
            credit_score = score_response.json()["credit_score"]
        else:
            raise Exception(score_response.text)

        # Appeler le serviceEstimationBien avec la description extraite
        estimation_response = requests.post("http://127.0.0.1:8002/estimate_price/", json={"description": description_prop})

        if estimation_response.status_code == 200:
            estimated_price = estimation_response.json()["prix_estime"]
        else:
            raise Exception(estimation_response.text)

        # Appeler la fonction pour extraire le montant du prêt
        montant_pret = extraire_montant_pret()

        valeur_propriete = get_valeur_propriete(description_prop)

        # Appeler la fonction get_montant_dettes avec l'identifiant client
        montant_dettes = get_montant_dettes(identifiant_client)

        # Appeler la fonction get_revenu_mensuel avec l'identifiant client
        revenu_mensuel = get_revenu_mensuel(identifiant_client)

        # Appeler le service Decision
        decision_response = requests.post("http://127.0.0.1:8003/make_decision/", json={"credit_score": credit_score, "montant_pret": int(montant_pret), "valeur_propriete": valeur_propriete, "montant_dettes": montant_dettes, "revenu_mensuel": revenu_mensuel})

        if decision_response.status_code == 200:
            response_data = decision_response.json()
            result_label.config(
                text=f"Score de crédit : {credit_score}\nEstimation de prix : {estimated_price} EUR\nMontant du prêt : {montant_pret}\nValeur de propriété : {valeur_propriete}\nMontant des dettes : {montant_dettes} EUR\nRevenu mensuel : {revenu_mensuel} EUR\nDécision prise : {response_data}")
        else:
            raise Exception(decision_response.text)

        # Afficher succès
        status_label.config(text="Décision calculée avec succès !", fg="green")

    except Exception as e:
        messagebox.showerror("Erreur lors de l'appel aux services", f"Erreur lors de l'appel aux services : {e}")
        status_label.config(text="Erreur lors du traitement", fg="red")
    finally:
        progress_bar.stop()

def extract_description(content):
    # Rechercher le contenu après les deux points de "Description de la Propriété :"
    match = re.search(r"Description de la Propriete :(.+?)(?:\n|$)", content)
    return match.group(1).strip() if match else ""

def reset_form():
    # Réinitialiser les champs et les résultats
    id_entry.delete(0, tk.END)
    result_label.config(text="")
    status_label.config(text="")

# Interface utilisateur tkinter
root = tk.Tk()
root.title("Système de Prêt - Évaluation de Décision")
root.geometry("700x600")
root.configure(bg="#F5F5F5")

# Icone et logo
try:
    icon = PhotoImage(file="icon.png")  
    root.iconphoto(False, icon)
except:
    pass

# Style personnalisé
style = ttk.Style()
style.configure("TButton", font=("Helvetica", 12), padding=6)
style.configure("TLabel", background="#F5F5F5", font=("Helvetica", 12))

# Cadre principal
main_frame = tk.Frame(root, bg="#F5F5F5")
main_frame.pack(pady=20)

# Titre avec icon et texte
title_frame = tk.Frame(main_frame, bg="#F5F5F5")
title_frame.grid(row=0, column=0, columnspan=2, pady=10)
title_label = Label(title_frame, text=" Évaluation de Demande de Prêt Immobilier", font=("Helvetica", 18, "bold"), bg="#4E92F7", fg="white", padx=10, pady=10)
title_label.pack()

# Information de l'utilisateur
id_label = Label(main_frame, text="Identifiant du client :", font=("Helvetica", 12), bg="#F5F5F5")
id_label.grid(row=1, column=0, padx=10, pady=5, sticky="e")

id_entry = Entry(main_frame, font=("Helvetica", 12), width=30, bd=2, relief="solid")
id_entry.grid(row=1, column=1, padx=10, pady=5)

# Barre de progression
progress_bar = ttk.Progressbar(main_frame, mode='indeterminate', length=300)
progress_bar.grid(row=2, column=0, columnspan=2, pady=10)

# Bouton de soumission avec style
submit_button = Button(main_frame, text="Soumettre", command=on_submit, bg="#4CAF50", fg="white", font=("Helvetica", 12, "bold"), padx=10, pady=5, relief="groove")
submit_button.grid(row=3, column=0, columnspan=2, pady=10)

# Label de statut
status_label = Label(main_frame, text="", font=("Helvetica", 12), bg="#F5F5F5", fg="blue")
status_label.grid(row=4, column=0, columnspan=2)

# Zone des résultats
result_frame = tk.LabelFrame(main_frame, text="Résultats", font=("Helvetica", 12, "bold"), bg="#F5F5F5", fg="#333", padx=10, pady=10)
result_frame.grid(row=5, column=0, columnspan=2, pady=20, padx=20, sticky="we")

result_label = Label(result_frame, text="", font=("Helvetica", 12), bg="#F5F5F5", wraplength=600, justify="left")
result_label.pack()

# Bouton de réinitialisation
reset_button = Button(main_frame, text="Réinitialiser", command=reset_form, bg="#FF5722", fg="white", font=("Helvetica", 12, "bold"), padx=10, pady=5, relief="groove")
reset_button.grid(row=6, column=0, columnspan=2, pady=10)

root.mainloop()