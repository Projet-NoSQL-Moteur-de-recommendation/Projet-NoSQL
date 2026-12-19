import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()
_driver = None


def get_driver():
    global _driver
    if _driver is None:
        mot_de_passe = os.getenv("NEO4J_PASSWORD")
        if not mot_de_passe:
            raise RuntimeError("NEO4J_PASSWORD manquant : créez le fichier .env")
        _driver = GraphDatabase.driver(os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                                       auth=(os.getenv("NEO4J_USER", "neo4j"), mot_de_passe))
    return _driver


def run_query(query, **params):
    with get_driver().session() as session:
        return [record.data() for record in session.run(query, **params)]
