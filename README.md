
# P10 – Moteur de recommandation de produits basé sur les graphes (Neo4j)

Module « Bases de données NoSQL » – Faculté Polydisciplinaire de Khouribga.

Données entièrement fictives (100 utilisateurs, 200 produits, 1 000 achats).

## Architecture

`data (CSV) → scripts Python → Neo4j → requêtes Cypher → API FastAPI → interface Streamlit`

## Modèle de graphe

- `(:Utilisateur {id, nom, ville})`
- `(:Produit {id, nom, prix, marque})`
- `(:Categorie {nom})`
- `(:Utilisateur)-[:A_ACHETE {date, quantite}]->(:Produit)`
- `(:Produit)-[:APPARTIENT_A]->(:Categorie)`

## Installation

1. Installer Python 3.11+, Git et Neo4j 5 (Neo4j Desktop ou Docker).

2. Créer et activer l'environnement virtuel :

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Installer les dépendances :

   ```bash
   pip install -r requirements.txt
   ```

4. Copier `.env.example` vers `.env` et renseigner les informations de connexion à Neo4j.

## Exécution

```bash
python scripts/generate_data.py
python scripts/load_data.py --reset
uvicorn api.main:app --reload
streamlit run ui/app.py
pytest -q
```

- API : http://localhost:8000/docs
- Interface : http://localhost:8501
- Neo4j Browser : http://localhost:7474

Consulter également `scripts/queries.cypher`.

## Sécurité et qualité

Requêtes paramétrées, validation Pydantic et gestion des erreurs (404, 422, 503).

Aucun secret n'est enregistré dans le code source (`.env` ignoré par Git). Les données utilisées sont entièrement fictives.
