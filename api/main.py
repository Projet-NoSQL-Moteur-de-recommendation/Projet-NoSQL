"""API REST du moteur de recommandation. Lancer : uvicorn api.main:app --reload
Documentation interactive : http://localhost:8000/docs"""
import datetime as dt
from typing import Optional

from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import JSONResponse
from neo4j.exceptions import AuthError, ServiceUnavailable
from pydantic import BaseModel, Field

from api import queries as Q
from api.database import run_query
from fastapi_offline import FastAPIOffline

app = FastAPIOffline(title="Moteur de recommandation Neo4j – P10", version="1.0")


# ---- Gestion des erreurs : l'utilisateur reçoit un message clair, jamais une trace technique
@app.exception_handler(ServiceUnavailable)
@app.exception_handler(AuthError)
async def erreur_base(request, exc):
    return JSONResponse(status_code=503, content={"detail": "Base Neo4j indisponible ou identifiants invalides"})


@app.exception_handler(RuntimeError)
async def erreur_config(request, exc):
    return JSONResponse(status_code=500, content={"detail": str(exc)})


# ---- Validation des données entrantes (Pydantic) : renvoie automatiquement une erreur 422
class AchatIn(BaseModel):
    user_id: int = Field(gt=0)
    produit_id: int = Field(gt=0)
    quantite: int = Field(default=1, ge=1, le=100)
    date_achat: dt.date = Field(default_factory=dt.date.today)


class QuantiteIn(BaseModel):
    quantite: int = Field(ge=1, le=100)


def _exiger_utilisateur(uid: int):
    if not run_query(Q.EXISTE_UTILISATEUR, uid=uid):
        raise HTTPException(404, f"Utilisateur {uid} inconnu")


def _exiger_produit(pid: int):
    if not run_query(Q.EXISTE_PRODUIT, pid=pid):
        raise HTTPException(404, f"Produit {pid} inconnu")


UID = Path(gt=0, description="Identifiant de l'utilisateur")
PID = Path(gt=0, description="Identifiant du produit")
LIMITE = Query(5, ge=1, le=50)


@app.get("/utilisateurs")
def lister_utilisateurs(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500)):
    return run_query(Q.UTILISATEURS, skip=skip, limit=limit)


@app.get("/produits")
def lister_produits(categorie: Optional[str] = None, skip: int = Query(0, ge=0), limit: int = Query(200, ge=1, le=500)):
    return run_query(Q.PRODUITS, categorie=categorie, skip=skip, limit=limit)


@app.get("/recommandations/{uid}")
def recommander(uid: int = UID, limit: int = LIMITE):
    """Top N des produits recommandés (filtrage collaboratif)."""
    _exiger_utilisateur(uid)
    return run_query(Q.RECOMMANDATIONS, uid=uid, limit=limit)


@app.get("/recommandations/{uid}/categorie")
def recommander_par_categorie(uid: int = UID, limit: int = LIMITE):
    _exiger_utilisateur(uid)
    return run_query(Q.PAR_CATEGORIE, uid=uid, limit=limit)


@app.get("/utilisateurs/{uid}/similaires")
def utilisateurs_similaires(uid: int = UID, limit: int = LIMITE):
    _exiger_utilisateur(uid)
    return run_query(Q.SIMILAIRES, uid=uid, limit=limit)


@app.get("/produits/{pid}/associes")
def produits_associes(pid: int = PID, limit: int = LIMITE):
    _exiger_produit(pid)
    return run_query(Q.ASSOCIES, pid=pid, limit=limit)


@app.get("/populaires")
def populaires(limit: int = Query(10, ge=1, le=50)):
    return run_query(Q.POPULAIRES, limit=limit)


@app.get("/chemin/{u1}/{u2}")
def chemin(u1: int = Path(gt=0), u2: int = Path(gt=0)):
    """Chemin le plus court entre deux utilisateurs (via les produits achetés)."""
    if u1 == u2:
        raise HTTPException(400, "Choisissez deux utilisateurs différents")
    _exiger_utilisateur(u1)
    _exiger_utilisateur(u2)
    lignes = run_query(Q.CHEMIN, u1=u1, u2=u2)
    if not lignes:
        raise HTTPException(404, "Aucun chemin trouvé (6 relations maximum)")
    return lignes[0]


# ---- CRUD sur les achats
@app.post("/achats", status_code=201)
def creer_achat(achat: AchatIn):
    _exiger_utilisateur(achat.user_id)
    _exiger_produit(achat.produit_id)
    return run_query(Q.CREER_ACHAT, uid=achat.user_id, pid=achat.produit_id,
                     quantite=achat.quantite, date=achat.date_achat.isoformat())[0]


@app.get("/utilisateurs/{uid}/achats")
def lire_achats(uid: int = UID):
    _exiger_utilisateur(uid)
    return run_query(Q.LIRE_ACHATS, uid=uid)


@app.put("/achats/{uid}/{pid}")
def modifier_achat(corps: QuantiteIn, uid: int = UID, pid: int = PID):
    lignes = run_query(Q.MODIFIER_ACHAT, uid=uid, pid=pid, quantite=corps.quantite)
    if not lignes:
        raise HTTPException(404, "Achat introuvable")
    return lignes[0]


@app.delete("/achats/{uid}/{pid}")
def supprimer_achat(uid: int = UID, pid: int = PID):
    if run_query(Q.SUPPRIMER_ACHAT, uid=uid, pid=pid)[0]["supprimes"] == 0:
        raise HTTPException(404, "Achat introuvable")
    return {"supprime": True}
