"""Charge les CSV dans Neo4j. Usage : python scripts/load_data.py [--reset]
--reset : vide d'abord la base (pratique pour recommencer).
"""
import csv
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

RACINE = Path(__file__).resolve().parent.parent
load_dotenv(RACINE / ".env")

# UNWIND transforme la liste $rows en lignes ; MERGE crée seulement si l'élément n'existe pas.
Q_UTILISATEURS = """UNWIND $rows AS row
MERGE (u:Utilisateur {id: row.id})
SET u.nom = row.nom, u.ville = row.ville"""
Q_PRODUITS = """UNWIND $rows AS row
MERGE (p:Produit {id: row.id})
SET p.nom = row.nom, p.prix = row.prix, p.marque = row.marque
MERGE (c:Categorie {nom: row.categorie})
MERGE (p)-[:APPARTIENT_A]->(c)"""
Q_ACHATS = """UNWIND $rows AS a
MATCH (u:Utilisateur {id: a.user_id})
MATCH (p:Produit {id: a.produit_id})
MERGE (u)-[r:A_ACHETE]->(p)
SET r.date = date(a.date), r.quantite = a.quantite"""


def lire(nom, convertisseurs):
    with open(RACINE / "data" / nom, encoding="utf-8", newline="") as f:
        return [{k: convertisseurs.get(k, str)(v) for k, v in ligne.items()} for ligne in csv.DictReader(f)]


def par_lots(session, requete, lignes, taille=500):
    for i in range(0, len(lignes), taille):
        session.run(requete, rows=lignes[i:i + taille]).consume()


def main():
    mot_de_passe = os.getenv("NEO4J_PASSWORD")
    if not mot_de_passe:
        sys.exit("NEO4J_PASSWORD manquant : créez le fichier .env (voir .env.example)")
    driver = GraphDatabase.driver(os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                                  auth=(os.getenv("NEO4J_USER", "neo4j"), mot_de_passe))
    with driver, driver.session() as s:
        if "--reset" in sys.argv:
            s.run("MATCH (n) DETACH DELETE n").consume()
            print("Base vidée.")
        for instruction in (RACINE / "scripts" / "schema.cypher").read_text(encoding="utf-8").split(";"):
            utiles = [l for l in instruction.splitlines() if l.strip() and not l.strip().startswith("//")]
            if utiles:
                s.run("\n".join(utiles)).consume()
        par_lots(s, Q_UTILISATEURS, lire("utilisateurs.csv", {"id": int}))
        par_lots(s, Q_PRODUITS, lire("produits.csv", {"id": int, "prix": float}))
        par_lots(s, Q_ACHATS, lire("achats.csv", {"user_id": int, "produit_id": int, "quantite": int}))
        for r in s.run("MATCH (n) RETURN labels(n)[0] AS type, count(n) AS total ORDER BY type"):
            print(f"{r['type']:12} {r['total']}")
        print("A_ACHETE    ", s.run("MATCH ()-[r:A_ACHETE]->() RETURN count(r) AS n").single()["n"])


if __name__ == "__main__":
    main()
