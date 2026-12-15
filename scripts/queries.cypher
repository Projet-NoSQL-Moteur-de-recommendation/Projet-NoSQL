// À copier-coller dans Neo4j Browser (un bloc à la fois).
// Q1 Recommandation collaborative pour l'utilisateur 1
MATCH (u:Utilisateur {id: 1})-[:A_ACHETE]->(:Produit)<-[:A_ACHETE]-(v:Utilisateur)
WHERE v <> u
MATCH (v)-[:A_ACHETE]->(reco:Produit)
WHERE NOT (u)-[:A_ACHETE]->(reco)
RETURN reco.nom AS nom, count(DISTINCT v) AS score
ORDER BY score DESC LIMIT 5;

// Visualiser le voisinage d'un utilisateur (affiche le graphe)
MATCH g=(:Utilisateur {id: 1})-[:A_ACHETE]->(:Produit)-[:APPARTIENT_A]->(:Categorie) RETURN g;

// Plan d'exécution : PROFILE montre si l'index d'unicité est utilisé
PROFILE MATCH (u:Utilisateur {id: 1})-[:A_ACHETE]->(p) RETURN count(p);
