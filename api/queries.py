"""Toutes les requêtes Cypher du projet, regroupées au même endroit."""

EXISTE_UTILISATEUR = "MATCH (u:Utilisateur {id: $uid}) RETURN u.id AS id"
EXISTE_PRODUIT = "MATCH (p:Produit {id: $pid}) RETURN p.id AS id"

UTILISATEURS = """MATCH (u:Utilisateur)
RETURN u.id AS id, u.nom AS nom, u.ville AS ville
ORDER BY u.id SKIP $skip LIMIT $limit"""

PRODUITS = """MATCH (p:Produit)-[:APPARTIENT_A]->(c:Categorie)
WHERE $categorie IS NULL OR c.nom = $categorie
RETURN p.id AS id, p.nom AS nom, p.prix AS prix, c.nom AS categorie
ORDER BY p.id SKIP $skip LIMIT $limit"""

# Q1 - filtrage collaboratif : produits achetés par les utilisateurs qui ont des achats en commun avec moi
RECOMMANDATIONS = """MATCH (u:Utilisateur {id: $uid})-[:A_ACHETE]->(:Produit)<-[:A_ACHETE]-(v:Utilisateur)
WHERE v <> u
MATCH (v)-[:A_ACHETE]->(reco:Produit)
WHERE NOT (u)-[:A_ACHETE]->(reco)
WITH reco, count(DISTINCT v) AS score
ORDER BY score DESC, reco.nom
LIMIT $limit
MATCH (reco)-[:APPARTIENT_A]->(c:Categorie)
RETURN reco.id AS id, reco.nom AS nom, reco.prix AS prix, c.nom AS categorie, score
ORDER BY score DESC, nom"""

# Q2 - similarité de Jaccard entre utilisateurs : communs / (nu + nv - communs)
SIMILAIRES = """MATCH (u:Utilisateur {id: $uid})-[:A_ACHETE]->(p:Produit)<-[:A_ACHETE]-(v:Utilisateur)
WITH u, v, count(p) AS communs
MATCH (u)-[:A_ACHETE]->(pu:Produit)
WITH u, v, communs, count(pu) AS nu
MATCH (v)-[:A_ACHETE]->(pv:Produit)
WITH v, communs, nu, count(pv) AS nv
RETURN v.id AS id, v.nom AS nom, communs, round(1.0 * communs / (nu + nv - communs), 2) AS jaccard
ORDER BY jaccard DESC, nom LIMIT $limit"""

# Q3 - recommandation par catégorie (produits des catégories que j'achète déjà)
PAR_CATEGORIE = """MATCH (u:Utilisateur {id: $uid})-[:A_ACHETE]->(:Produit)-[:APPARTIENT_A]->(c:Categorie)<-[:APPARTIENT_A]-(p:Produit)
WHERE NOT (u)-[:A_ACHETE]->(p)
RETURN p.id AS id, p.nom AS nom, c.nom AS categorie, count(*) AS affinite
ORDER BY affinite DESC, nom LIMIT $limit"""

# Q4 - produits achetés ensemble
ASSOCIES = """MATCH (p:Produit {id: $pid})<-[:A_ACHETE]-(u:Utilisateur)-[:A_ACHETE]->(autre:Produit)
WHERE autre <> p
RETURN autre.id AS id, autre.nom AS nom, count(u) AS frequence
ORDER BY frequence DESC, nom LIMIT $limit"""

# Q5 - produits les plus vendus
POPULAIRES = """MATCH (:Utilisateur)-[a:A_ACHETE]->(p:Produit)
RETURN p.id AS id, p.nom AS nom, count(a) AS ventes
ORDER BY ventes DESC, nom LIMIT $limit"""

# Q6 - chemin le plus court entre deux utilisateurs
CHEMIN = """MATCH (a:Utilisateur {id: $u1}), (b:Utilisateur {id: $u2})
MATCH path = shortestPath((a)-[:A_ACHETE*..6]-(b))
RETURN [n IN nodes(path) | n.nom] AS noeuds, length(path) AS longueur"""

# CRUD sur la relation A_ACHETE
CREER_ACHAT = """MATCH (u:Utilisateur {id: $uid}), (p:Produit {id: $pid})
MERGE (u)-[r:A_ACHETE]->(p)
SET r.date = date($date), r.quantite = $quantite
RETURN u.id AS user_id, p.id AS produit_id, toString(r.date) AS date, r.quantite AS quantite"""

LIRE_ACHATS = """MATCH (:Utilisateur {id: $uid})-[r:A_ACHETE]->(p:Produit)
RETURN p.id AS produit_id, p.nom AS produit, toString(r.date) AS date, r.quantite AS quantite
ORDER BY r.date DESC"""

MODIFIER_ACHAT = """MATCH (:Utilisateur {id: $uid})-[r:A_ACHETE]->(:Produit {id: $pid})
SET r.quantite = $quantite
RETURN r.quantite AS quantite"""

SUPPRIMER_ACHAT = """MATCH (:Utilisateur {id: $uid})-[r:A_ACHETE]->(:Produit {id: $pid})
DELETE r
RETURN count(*) AS supprimes"""
