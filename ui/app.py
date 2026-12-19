import os

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(page_title="Recommandation Neo4j", layout="wide")


def appel(methode, chemin, **kw):
    """Appelle l'API et affiche une erreur lisible en cas de problème."""
    try:
        r = requests.request(methode, f"{API}{chemin}", timeout=10, **kw)
        r.raise_for_status()
        return r.json()
    except requests.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except ValueError:
            detail = str(e)
        st.error(f"Erreur : {detail}")
    except requests.RequestException:
        st.error("API injoignable : vérifiez que uvicorn est lancé.")
    return None


def afficher_tableau(data):
    """Affiche un tableau avec tous les nombres alignés à gauche."""
    df = pd.DataFrame(data)
    for col in df.select_dtypes(include="number").columns:
        if pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].map(lambda x: f"{x:.2f}")   # 0.1 -> 0.10
        else:
            df[col] = df[col].astype(str)
    st.dataframe(df, width="stretch", hide_index=True)


@st.cache_data(ttl=60)
def charger_listes():
    reponses = [requests.get(f"{API}/{route}", params={"limit": 500}, timeout=10) for route in ("utilisateurs", "produits")]
    for r in reponses:
        r.raise_for_status()   # 503 si Neo4j est arrêté : on s'arrête proprement
    return reponses[0].json(), reponses[1].json()


st.title("Moteur de recommandation de produits (Neo4j)")
try:
    utilisateurs, produits = charger_listes()
except requests.RequestException:
    st.error("API ou base Neo4j indisponible : démarrez Neo4j, puis lancez `uvicorn api.main:app --reload`.")
    st.stop()

u_label = {f"{u['id']} – {u['nom']} ({u['ville']})": u["id"] for u in utilisateurs}
p_label = {f"{p['id']} – {p['nom']}": p["id"] for p in produits}
uid = u_label[st.sidebar.selectbox("Utilisateur", list(u_label))]
limite = st.sidebar.slider("Nombre de résultats", 1, 10, 5)

t1, t2, t3, t4, t5 = st.tabs(["Recommandations", "Utilisateurs similaires", "Populaires", "Produits associés", "Gérer les achats"])
with t1:
    st.subheader("Les produits recommandés pour cet utilisateur")
    data = appel("GET", f"/recommandations/{uid}", params={"limit": limite})
    if data is not None:
        if data:
            afficher_tableau(data)
        else:
            st.info("Aucune recommandation.")

    with st.expander("Historique d'achats de l'utilisateur"):
        achats = appel("GET", f"/utilisateurs/{uid}/achats")
        if achats:
            afficher_tableau(achats)
with t2:
    data = appel("GET", f"/utilisateurs/{uid}/similaires", params={"limit": limite})
    if data:
        afficher_tableau(data)
with t3:
    data = appel("GET", "/populaires", params={"limit": 10})
    if data:
        st.bar_chart(pd.DataFrame(data).set_index("nom")["ventes"])
with t4:
    pid = p_label[st.selectbox("Produit", list(p_label))]
    data = appel("GET", f"/produits/{pid}/associes", params={"limit": limite})
    if data:
        afficher_tableau(data)
with t5:
    if "msg" in st.session_state:
        st.success(st.session_state.pop("msg"))
    st.subheader("Ajouter un achat")
    pid2 = p_label[st.selectbox("Produit acheté", list(p_label), key="achat_produit")]
    quantite = st.number_input("Quantité", min_value=1, max_value=100, value=1)
    if st.button("Enregistrer l'achat"):
        if appel("POST", "/achats", json={"user_id": uid, "produit_id": pid2, "quantite": int(quantite)}):
            st.session_state["msg"] = "Achat enregistré. Retournez dans l'onglet Recommandations : la liste a changé."
            st.rerun()

    st.subheader("Modifier ou supprimer un achat")
    achats = appel("GET", f"/utilisateurs/{uid}/achats")
    if achats:
        choix = {f"{a['produit_id']} – {a['produit']} (quantité {a['quantite']})": a for a in achats}
        a = choix[st.selectbox("Achat de l'utilisateur", list(choix), key="achat_modif")]
        nouvelle = st.number_input("Nouvelle quantité", min_value=1, max_value=100,
                                   value=int(a["quantite"]), key="nouvelle_qte")
        c1, c2 = st.columns(2)
        if c1.button("Modifier la quantité"):
            if appel("PUT", f"/achats/{uid}/{a['produit_id']}", json={"quantite": int(nouvelle)}):
                st.session_state["msg"] = "Quantité modifiée."
                st.rerun()
        if c2.button("Supprimer l'achat"):
            if appel("DELETE", f"/achats/{uid}/{a['produit_id']}"):
                st.session_state["msg"] = "Achat supprimé."
                st.rerun()
    elif achats is not None:
        st.info("Aucun achat pour cet utilisateur.")