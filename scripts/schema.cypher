// Contraintes d'unicité : garantissent l'intégrité et créent automatiquement un index.
CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:Utilisateur) REQUIRE u.id IS UNIQUE;
CREATE CONSTRAINT produit_id IF NOT EXISTS FOR (p:Produit) REQUIRE p.id IS UNIQUE;
CREATE CONSTRAINT cat_nom IF NOT EXISTS FOR (c:Categorie) REQUIRE c.nom IS UNIQUE;
