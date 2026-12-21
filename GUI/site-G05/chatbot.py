import unicodedata
import streamlit as st

# (mots-clés, réponse). Ajoutez vos questions ici.
FAQ = [
    ("evapor vaporis ebullition tabkhir", "La vaporisation fait passer l'eau à l'état vapeur. Q = m·λ. Sous vide, la saumure bout plus bas."),
    ("cristal nuclea croissance sursatur", "La cristallisation demande une sursaturation, puis nucléation et croissance des cristaux."),
    ("effet multi economie", "En multi-effets, la vapeur d'un effet chauffe le suivant. Économie = eau évaporée / vapeur vive."),
    ("epe elevation", "L'EPE est la hausse du point d'ébullition due au sel dissous. Elle réduit le ΔT utile."),
    ("mvr compress", "La MVR recomprime la vapeur pour la réutiliser comme vapeur de chauffe."),
    ("dwsim", "Page « Simulation et comparaison » : mêmes données dans DWSIM, puis saisissez ses résultats."),
    ("aspen hysys", "La comparaison du site se fait avec DWSIM, page « Simulation et comparaison »."),
    ("3d interieur", "Page « 3D : intérieur des appareils » : choisissez une étape de 1 à 10."),
    ("cours pdf", "Page « Cours » : bouton de téléchargement du PDF."),
    ("modifier valeur donnee parametre", "Modifiez les valeurs dans la barre de gauche, sous « Paramètres »."),
    ("salam bonjour salut hello", "Salam ! Posez une question : évaporation, cristallisation, débit, DWSIM..."),
]


def repondre(q, P, res):
    q = unicodedata.normalize("NFKD", q.lower()).encode("ascii", "ignore").decode()
    if any(m in q for m in ("resultat", "debit", "combien", "ch7al", "vapeur vive")):
        return (f"Avec F = {P.F:g} kg/s et {P.n_effets} effets : eau évaporée {res['V_total_kg_s']:.2f} kg/s, "
                f"vapeur vive {res['vapeur_vive_kg_s']:.2f} kg/s, économie {res['economie_vapeur']:.2f}.")
    score, rep = max((sum(m in q for m in mots.split()), r) for mots, r in FAQ)
    return rep if score else "Je ne connais pas cette question. Essayez : évaporation, cristallisation, EPE, MVR, DWSIM, débit, cours."


def afficher_chat(P, res):
    st.subheader("Assistant NaCrys")
    st.caption("Assistant à réponses préparées (mots-clés), pas une intelligence artificielle.")
    h = st.session_state.setdefault("chat", [])
    q = st.chat_input("Votre question")
    if q:
        h += [("user", q), ("assistant", repondre(q, P, res) if res else "Corrigez d'abord les paramètres.")]
    for role, texte in h:
        st.chat_message(role).write(texte)
