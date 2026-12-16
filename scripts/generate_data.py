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
SEUIL_ARTICLE_CHER = 3000                         # MAD

# catégorie : (marques fictives, [(type de produit, prix min, prix max en MAD), ...]).
# Chaque type a sa propre fourchette de prix et chaque catégorie ses propres marques, pour des données cohérentes.
# 10 types x 2 marques = 20 produits par catégorie.
CATEGORIES = {
    "Électronique": (["Nexa", "Voltix", "Zentek", "Technova", "Pixelo", "Sonique"], [
        ("Smartphone", 1200, 9000), ("Écouteurs", 80, 2500), ("Chargeur USB", 60, 400), ("Tablette tactile", 1500, 8000),
        ("Haut-parleur Bluetooth", 150, 3000), ("Montre connectée", 300, 4000), ("Casque audio", 150, 3500), ("Powerbank", 120, 800),
        ("Télévision", 2000, 12000), ("Caméra de surveillance", 250, 2500)]),
    "Informatique": (["Compuline", "Datatek", "Logix", "Byteo", "Cybex", "Techsys"], [
        ("Ordinateur portable", 4000, 18000), ("Clavier", 80, 1200), ("Souris sans fil", 40, 800), ("Écran", 1000, 6000),
        ("Disque dur", 400, 2500), ("Clé USB", 50, 400), ("Imprimante", 600, 4000), ("Webcam", 150, 1200),
        ("Routeur Wi-Fi", 200, 1800), ("Carte mémoire", 50, 500)]),
    "Maison": (["Domus", "Casalia", "Habitis", "Maisonia", "Decorix", "Cozyn"], [
        ("Lampe", 80, 1200), ("Tapis", 300, 6000), ("Coussin", 40, 300), ("Rideau", 100, 1200),
        ("Miroir", 150, 2500), ("Étagère", 200, 2500), ("Horloge", 80, 1000), ("Cadre", 30, 400),
        ("Vase", 40, 800), ("Plaid", 80, 600)]),
    "Cuisine": (["Cuisinova", "Gastrelle", "Ustensia", "Saveurio", "Chefora", "Ménagia"], [
        ("Mixeur", 150, 1500), ("Bouilloire", 100, 700), ("Poêle", 60, 600), ("Casserole", 80, 900),
        ("Couteau", 30, 500), ("Théière", 60, 600), ("Cafetière", 150, 2500), ("Robot de cuisine", 400, 3500),
        ("Planche à découper", 30, 300), ("Set d'assiettes", 100, 900)]),
    "Sport": (["Sportiva", "Kinetix", "Athlon", "Fitora", "Actifa", "Velocia"], [
        ("Ballon de football", 60, 400), ("Tapis de yoga", 80, 500), ("Haltères", 100, 1200), ("Corde à sauter", 30, 200),
        ("Gourde", 40, 300), ("Sac de sport", 100, 800), ("Chaussures de course", 250, 1800),
        ("Montre de sport", 200, 3000), ("Raquette de tennis", 150, 2000), ("Vélo d'appartement", 1500, 6000)]),
    "Mode": (["Modalia", "Stylia", "Vestora", "Elegancia", "Trendo", "Chicora"], [
        ("T-shirt", 50, 400), ("Jean", 150, 800), ("Veste", 250, 2000), ("Robe", 150, 1500),
        ("Sneakers", 250, 1800), ("Sac à main", 150, 2500), ("Ceinture", 60, 500), ("Écharpe", 50, 400),
        ("Montre", 200, 3000), ("Lunettes de soleil", 100, 1500)]),
    "Beauté": (["Belvia", "Lumina", "Aurelle", "Dermia", "Floréa", "Naturis"], [
        ("Parfum", 150, 1500), ("Crème visage", 60, 500), ("Shampoing", 30, 200), ("Rouge à lèvres", 40, 300),
        ("Fond de teint", 80, 500), ("Huile d'argan", 50, 300), ("Savon", 15, 120), ("Masque visage", 30, 250),
        ("Sérum visage", 100, 700), ("Vernis à ongles", 20, 120)]),
    "Jouets": (["Jouetix", "Ludika", "Playora", "Kidora", "Toymo", "Ludora"], [
        ("Puzzle", 30, 250), ("Poupée", 60, 500), ("Voiture télécommandée", 100, 800), ("Jeu de société", 80, 500),
        ("Jeu de construction", 150, 1500), ("Peluche", 40, 400), ("Robot jouet", 150, 1200),
        ("Tableau magnétique", 60, 400), ("Jeu de cartes", 15, 100), ("Trottinette", 250, 1500)]),
    "Librairie": (["Libris", "Scriptor", "Plumia", "Papyra", "Encrea", "Lectura"], [
        ("Roman", 40, 200), ("Dictionnaire", 80, 400), ("Cahier", 10, 60), ("Stylo", 5, 80),
        ("Agenda", 30, 200), ("Livre de cuisine", 80, 300), ("Bande dessinée", 40, 200),
        ("Manuel scolaire", 60, 300), ("Carnet", 15, 120), ("Calculatrice", 60, 500)]),
    "Jardin": (["Jardinova", "Verdalia", "Florima", "Agrilux", "Sylvia", "Terrano"], [
        ("Arrosoir", 30, 200), ("Tondeuse à gazon", 800, 6000), ("Pot de fleurs", 20, 300), ("Sécateur", 40, 300),
        ("Sachet de graines", 10, 100), ("Gants de jardinage", 20, 150), ("Brouette", 250, 1200), ("Tuyau d'arrosage", 60, 500),
        ("Parasol", 200, 2000), ("Lanterne", 40, 500)]),
}
PRENOMS = ["Youssef", "Fatima", "Mohamed", "Salma", "Ayoub", "Khadija", "Omar", "Imane", "Hamza", "Sara",
           "Yassine", "Meryem", "Anas", "Nadia", "Karim", "Hajar", "Reda", "Zineb", "Mehdi", "Aya"]
NOMS = ["Alaoui", "Bennani", "Idrissi", "Tazi", "Amrani", "Chraibi", "Berrada", "Lahlou", "Fassi", "Naciri"]
VILLES = ["Khouribga", "Casablanca", "Rabat", "Marrakech", "Fès", "Tanger", "Béni Mellal", "Agadir", "Oujda", "Meknès"]


def main():
    DATA_DIR.mkdir(exist_ok=True)
    noms = random.sample([f"{p} {n}" for p in PRENOMS for n in NOMS], NB_UTILISATEURS)
    utilisateurs = [{"id": i + 1, "nom": noms[i], "ville": random.choice(VILLES)} for i in range(NB_UTILISATEURS)]
    produits, par_categorie = [], {c: [] for c in CATEGORIES}
    for cat, (marques, types) in CATEGORIES.items():
        for type_produit, pmin, pmax in types:
            for marque in random.sample(marques, 2):
                p = {"id": len(produits) + 1, "nom": f"{type_produit} {marque}", "prix": round(random.uniform(pmin, pmax), 2),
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
    prix = {p["id"]: p["prix"] for p in produits}
    achats = []
    for u, p in sorted(paires):
        jour = (debut + timedelta(days=random.randint(0, 300))).isoformat()
        quantite = random.randint(1, 3)
        if prix[p] >= SEUIL_ARTICLE_CHER:        # un article cher s'achète à l'unité
            quantite = 1
        achats.append({"user_id": u, "produit_id": p, "date": jour, "quantite": quantite})
    for nom, lignes in (("utilisateurs", utilisateurs), ("produits", produits), ("achats", achats)):
        with open(DATA_DIR / f"{nom}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]))
            w.writeheader()
            w.writerows(lignes)
        print(f"{nom}.csv : {len(lignes)} lignes")


if __name__ == "__main__":
    main()
