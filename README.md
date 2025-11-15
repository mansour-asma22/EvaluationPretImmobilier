# Évaluation de Demande de Prêt Immobilier

## Description
Projet de transformation d’un système SOAP vers une architecture **RESTful** avec **FastAPI**.  
Permet d’évaluer automatiquement les demandes de prêt immobilier via des microservices : extraction des données clients, calcul du score de crédit, estimation de la propriété et décision finale.

## Technologies
- Python 3.x, FastAPI, Uvicorn
- SQLite
- HTTPS / SSL pour sécurisation des échanges

## Installation et Exécution
```bash
cd EvaluationPretImmobilier
pip install -r requirements.txt

# Lancer les microservices
uvicorn Extraction:app --reload --port 8000
uvicorn Score:app --reload --port 8001
uvicorn EstimationBien:app --reload --port 8002
uvicorn Decision:app --reload --port 8003

# Lancer l'interface utilisateur
python main.py

