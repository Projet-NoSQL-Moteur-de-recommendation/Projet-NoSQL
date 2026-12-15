"""Connexion à Neo4j. Les identifiants viennent du fichier .env (jamais écrits dans le code)."""
import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()
_driver = None


def get_driver():
    """Crée le driver une seule fois (il gère lui-même un pool de connexions)."""
    global _driver
    if _driver is None:
        mot_de_passe = os.getenv("NEO4J_PASSWORD")
        if not mot_de_passe:
            raise RuntimeError("NEO4J_PASSWORD manquant : créez le fichier .env")
        _driver = GraphDatabase.driver(os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                                       auth=(os.getenv("NEO4J_USER", "neo4j"), mot_de_passe))
    return _driver


def run_query(query, **params):
    """Exécute une requête Cypher PARAMÉTRÉE et renvoie une liste de dictionnaires.
    Les paramètres ($uid, $limit...) évitent l'injection Cypher."""
    with get_driver().session() as session:
        return [record.data() for record in session.run(query, **params)]
