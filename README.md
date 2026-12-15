# P10 – Moteur de recommandation de produits basé sur les graphes (Neo4j)

Module « Bases de données NoSQL » – Faculté Polydisciplinaire de Khouribga.
Données **entièrement fictives** (100 utilisateurs, 200 produits, 1 000 achats).

## Architecture
`data (CSV) → scripts Python → Neo4j → requêtes Cypher → API FastAPI → interface Streamlit`

## Modèle de graphe
- `(:Utilisateur {id, nom, ville})`, `(:Produit {id, nom, prix, marque})`, `(:Categorie {nom})`
- `(:Utilisateur)-[:A_ACHETE {date, quantite}]->(:Produit)`
- `(:Produit)-[:APPARTIENT_A]->(:Categorie)`

## Installation
1. Installer Python 3.11+, Git et Neo4j 5 (Neo4j Desktop, ou Docker :
   `docker run -p7474:7474 -p7687:7687 -e NEO4J_AUTH=neo4j/VOTRE_MOT_DE_PASSE neo4j:5`).
2. Environnement Python :
   ```
   python -m venv .venv
   .venv\Scripts\activate        (Windows)   |   source .venv/bin/activate   (Linux/Mac)
   pip install -r requirements.txt
   ```
3. Copier `.env.example` en `.env` et y mettre votre mot de passe Neo4j.

## Exécution
```
python scripts/generate_data.py      # (facultatif : les CSV sont déjà fournis)
python scripts/load_data.py --reset  # crée le schéma et charge Neo4j
uvicorn api.main:app --reload        # API : http://localhost:8000/docs
streamlit run ui/app.py              # interface : http://localhost:8501   (dans un 2e terminal)
pytest -q                            # tests automatiques
```
Neo4j Browser : http://localhost:7474 (voir `scripts/queries.cypher`).

## Sécurité et qualité
Requêtes paramétrées, validation Pydantic, gestion d'erreurs (404, 422, 503),
aucun secret dans le code (`.env` ignoré par Git), données fictives uniquement.
