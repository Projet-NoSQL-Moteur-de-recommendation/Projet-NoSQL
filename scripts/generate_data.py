"""Génère des données FICTIVES : 100 utilisateurs, 200 produits, 1 000 achats.
Usage : python scripts/generate_data.py
Graine fixe (seed) : on obtient toujours les mêmes données, donc une démo reproductible.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
NB_UTILISATEURS, NB_ACHATS = 100, 1000

# catégorie : (prix min, prix max, 10 types) -> 10 types x 2 marques = 20 produits par catégorie
CATEGORIES = {
    "Électronique": (150, 3000, ["Smartphone", "Écouteurs", "Chargeur", "Tablette", "Enceinte", "Montre connectée", "Casque", "Powerbank", "Télévision", "Caméra"]),
    "Informatique": (80, 9000, ["Ordinateur portable", "Clavier", "Souris", "Écran", "Disque dur", "Clé USB", "Imprimante", "Webcam", "Routeur", "Carte mémoire"]),
    "Maison": (40, 1500, ["Lampe", "Tapis", "Coussin", "Rideau", "Miroir", "Étagère", "Horloge", "Cadre", "Vase", "Plaid"]),
    "Cuisine": (30, 1200, ["Mixeur", "Bouilloire", "Poêle", "Casserole", "Couteau", "Théière", "Cafetière", "Robot", "Planche", "Set d'assiettes"]),
    "Sport": (50, 1500, ["Ballon", "Tapis de yoga", "Haltères", "Corde à sauter", "Gourde", "Sac de sport", "Chaussures de course", "Montre sport", "Raquette", "Vélo d'appartement"]),
    "Mode": (60, 1200, ["T-shirt", "Jean", "Veste", "Robe", "Sneakers", "Sac à main", "Ceinture", "Écharpe", "Montre", "Lunettes"]),
    "Beauté": (20, 700, ["Parfum", "Crème visage", "Shampoing", "Rouge à lèvres", "Fond de teint", "Huile d'argan", "Savon", "Masque", "Sérum", "Vernis"]),
    "Jouets": (25, 900, ["Puzzle", "Poupée", "Voiture télécommandée", "Jeu de société", "Lego", "Peluche", "Robot jouet", "Tableau magnétique", "Jeu de cartes", "Trottinette"]),
    "Librairie": (15, 400, ["Roman", "Dictionnaire", "Cahier", "Stylo", "Agenda", "Livre de cuisine", "Bande dessinée", "Manuel scolaire", "Carnet", "Calculatrice"]),
    "Jardin": (30, 1500, ["Arrosoir", "Tondeuse", "Pot de fleurs", "Sécateur", "Graines", "Gants", "Brouette", "Tuyau", "Parasol", "Lanterne"]),
}
MARQUES = ["Atlas", "Nova", "Zenith", "Orion", "Sahara", "Medina", "Argan", "Rif", "Atlantis", "Oasis", "Kasbah", "Sirocco"]
PRENOMS = ["Youssef", "Fatima", "Mohamed", "Salma", "Ayoub", "Khadija", "Omar", "Imane", "Hamza", "Sara",
           "Yassine", "Meryem", "Anas", "Nadia", "Karim", "Hajar", "Reda", "Zineb", "Mehdi", "Aya"]
NOMS = ["Alaoui", "Bennani", "Idrissi", "Tazi", "Amrani", "Chraibi", "Berrada", "Lahlou", "Fassi", "Naciri"]
VILLES = ["Khouribga", "Casablanca", "Rabat", "Marrakech", "Fès", "Tanger", "Béni Mellal", "Agadir", "Oujda", "Meknès"]


def main():
    DATA_DIR.mkdir(exist_ok=True)
    noms = random.sample([f"{p} {n}" for p in PRENOMS for n in NOMS], NB_UTILISATEURS)
    utilisateurs = [{"id": i + 1, "nom": noms[i], "ville": random.choice(VILLES)} for i in range(NB_UTILISATEURS)]
    produits, par_categorie = [], {c: [] for c in CATEGORIES}
    for cat, (pmin, pmax, types) in CATEGORIES.items():
        for t in types:
            for marque in random.sample(MARQUES, 2):
                p = {"id": len(produits) + 1, "nom": f"{t} {marque}", "prix": round(random.uniform(pmin, pmax), 2),
                     "marque": marque, "categorie": cat}
                produits.append(p)
                par_categorie[cat].append(p["id"])
    # Chaque utilisateur a 2 catégories favorites (70 % de ses achats) : les profils se ressemblent,
    # ce qui rend les recommandations significatives.
    favorites = {u["id"]: random.sample(list(CATEGORIES), 2) for u in utilisateurs}
    paires = set()

    def ajouter(uid):
        cat = random.choice(favorites[uid]) if random.random() < 0.7 else random.choice(list(CATEGORIES))
        paires.add((uid, random.choice(par_categorie[cat])))

    for u in utilisateurs:                       # au moins 5 achats par utilisateur
        while sum(1 for p in paires if p[0] == u["id"]) < 5:
            ajouter(u["id"])
    while len(paires) < NB_ACHATS:
        ajouter(random.choice(utilisateurs)["id"])
    debut = date(2026, 1, 1)
    achats = [{"user_id": u, "produit_id": p, "date": (debut + timedelta(days=random.randint(0, 300))).isoformat(),
               "quantite": random.randint(1, 3)} for u, p in sorted(paires)]
    for nom, lignes in (("utilisateurs", utilisateurs), ("produits", produits), ("achats", achats)):
        with open(DATA_DIR / f"{nom}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]))
            w.writeheader()
            w.writerows(lignes)
        print(f"{nom}.csv : {len(lignes)} lignes")


if __name__ == "__main__":
    main()
