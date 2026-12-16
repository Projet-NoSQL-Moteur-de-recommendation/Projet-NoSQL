"""Tests automatiques de l'API. La base est remplacée par une fausse fonction (monkeypatch),
donc ces tests s'exécutent SANS Neo4j : pytest -q"""
from fastapi.testclient import TestClient

import api.main as main
from api import queries as Q

client = TestClient(main.app)


def test_recommandation_utilisateur_inconnu(monkeypatch):
    monkeypatch.setattr(main, "run_query", lambda q, **p: [])
    r = client.get("/recommandations/9999")
    assert r.status_code == 404


def test_recommandation_ok(monkeypatch):
    def faux(q, **p):
        if q == Q.EXISTE_UTILISATEUR:
            return [{"id": 1}]
        return [{"id": i, "nom": f"P{i}", "prix": 10.0, "categorie": "C", "score": 5 - i} for i in range(5)]
    monkeypatch.setattr(main, "run_query", faux)
    r = client.get("/recommandations/1?limit=5")
    assert r.status_code == 200 and len(r.json()) == 5


def test_limite_invalide():
    assert client.get("/recommandations/1?limit=0").status_code == 422


def test_achat_quantite_negative():
    r = client.post("/achats", json={"user_id": 1, "produit_id": 1, "quantite": -1})
    assert r.status_code == 422


def test_achat_ok(monkeypatch):
    def faux(q, **p):
        if q == Q.CREER_ACHAT:
            return [{"user_id": 1, "produit_id": 2, "date": "2026-11-16", "quantite": 2}]
        return [{"id": 1}]
    monkeypatch.setattr(main, "run_query", faux)
    r = client.post("/achats", json={"user_id": 1, "produit_id": 2, "quantite": 2})
    assert r.status_code == 201 and r.json()["quantite"] == 2


def test_chemin_meme_utilisateur():
    assert client.get("/chemin/3/3").status_code == 400