"""Site web G05 : évaporation multi-effets et cristallisation du NaCl (fichier unique).

Installation :  pip install streamlit numpy pandas fpdf2
Lancement   :  streamlit run app.py
"""
from dataclasses import dataclass, field
from urllib.parse import quote

import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path
import streamlit.components.v1 as components
from procede import page_html, page_interieur
from extras import STYLE, page_cours, page_logiciels, page_galerie, courbes_python, entete
from accueil import afficher_accueil
from page_comparaison import afficher_comparaison
from fpdf import FPDF

DOC_URL = "https://hafsamessaoudi.github.io/EC-2026-G05-Chlorure-Sodium/"
DEPOT_URL = "https://github.com/HAFSAMESSAOUDI/EC-2026-G05-Chlorure-Sodium"
AUTEURS = "ESSARRAR Soukaina · MAJJOUD Majda"


# ============================ MODÈLE ============================
def chaleur_latente(t):
    """Chaleur latente de l'eau (kJ/kg), corrélation linéaire approchée."""
    return 2501.0 - 2.36 * t


def solubilite_nacl(t):
    """Solubilité NaCl (fraction massique) : 0,264 à 20 °C, 0,281 à 100 °C (à vérifier)."""
    return 0.264 + (0.281 - 0.264) * (t - 20.0) / 80.0


def pression_saturation_kpa(t):
    """Pression de saturation de l'eau (kPa), équation d'Antoine (1 à 100 °C)."""
    return 10 ** (8.07131 - 1730.63 / (233.426 + t)) * 0.133322


@dataclass
class Parametres:
    F: float
    xF: float
    xL: float
    TF: float
    T_vapeur: float
    T_dernier: float
    n_effets: int
    epe: list = field(default_factory=list)
    cp: float = 3.6


def temperatures(p):
    n = p.n_effets
    if len(p.epe) != n:
        raise ValueError("Il faut une valeur d'EPE par effet.")
    delta = (p.T_vapeur - p.T_dernier - sum(p.epe[: n - 1])) / n
    if delta <= 0:
        raise ValueError("Écart de température utile négatif : revoir les températures ou les EPE.")
    temps, t = [], p.T_vapeur
    for i in range(n):
        t -= delta
        temps.append(t)
        t -= p.epe[i]
    return temps


def resoudre(p):
    n = p.n_effets
    temps = temperatures(p)
    lam_v = [chaleur_latente(temps[i] - p.epe[i]) for i in range(n)]
    lam_s = chaleur_latente(p.T_vapeur)
    A = np.zeros((n + 1, n + 1))
    b = np.zeros(n + 1)
    A[0, 0], A[0, 1] = lam_s, -lam_v[0]
    b[0] = p.F * p.cp * (temps[0] - p.TF)
    for i in range(1, n):
        dT = temps[i] - temps[i - 1]
        A[i, i] += lam_v[i - 1]
        A[i, i + 1] = -lam_v[i]
        for j in range(1, i + 1):
            A[i, j] += p.cp * dT
        b[i] = p.cp * dT * p.F
    A[n, 1:] = 1.0
    b[n] = p.F * (1.0 - p.xF / p.xL)
    sol = np.linalg.solve(A, b)
    V = sol[1:]
    L = p.F - float(V.sum())
    return {
        "temperatures_C": temps, "lam_v": lam_v, "lam_s": lam_s,
        "vapeur_vive_kg_s": float(sol[0]), "V_kg_s": V.tolist(),
        "V_total_kg_s": float(V.sum()), "L_kg_s": L,
        "economie_vapeur": float(V.sum()) / float(sol[0]),
        "ecart_bilan_sel_kg_s": p.F * p.xF - L * p.xL,
    }


def epe_par_defaut(n):
    return [round(1.0 + 1.0 * i / max(n - 1, 1), 2) for i in range(n)]


def residus_energie(p, r):
    """Résidus des bilans d'énergie (kW) : doivent être proches de 0."""
    V, lv, T = r["V_kg_s"], r["lam_v"], r["temperatures_C"]
    out = [r["vapeur_vive_kg_s"] * r["lam_s"] - V[0] * lv[0] - p.F * p.cp * (T[0] - p.TF)]
    for i in range(1, p.n_effets):
        out.append(V[i - 1] * lv[i - 1] - V[i] * lv[i] - p.cp * (T[i] - T[i - 1]) * (p.F - sum(V[:i])))
    return out


def comparaison_effets(p):
    rows = []
    for k in range(1, 7):
        try:
            r = resoudre(Parametres(p.F, p.xF, p.xL, p.TF, p.T_vapeur, p.T_dernier, k, epe_par_defaut(k)))
            rows.append([k, round(r["vapeur_vive_kg_s"], 4), round(r["economie_vapeur"], 3)])
        except ValueError:
            pass
    return rows


def un_effet(p, r):
    """Valeurs de référence Python pour la mini-simulation DWSIM (1 effet, dernier effet du modèle)."""
    t_ebu = r["temperatures_C"][-1]
    t_vap = t_ebu - p.epe[-1]
    V = p.F * (1 - p.xF / p.xL)
    Q = p.F * p.cp * (t_ebu - p.TF) + V * chaleur_latente(t_vap)
    return {"T_ebu": t_ebu, "T_vap": t_vap, "P_kpa": pression_saturation_kpa(t_vap),
            "V": V, "L": p.F - V, "Q": Q}


# ============================ DOCUMENTS (écran + PDF) ============================
def l1(s):
    rep = {"’": "'", "–": "-", "—": "-", "≈": "~", "→": "->", "≤": "<=", "≥": ">=", "−": "-",
           "…": "...", "•": "-", "Δ": "Delta ", "λ": "lambda", "Σ": "somme", "·": "-", "**": "", "`": ""}
    for a, b in rep.items():
        s = s.replace(a, b)
    return s.encode("latin-1", "replace").decode("latin-1")


def pdf_bytes(titre, blocs):
    pdf = FPDF()
    pdf.set_auto_page_break(True, 15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.multi_cell(0, 10, l1(titre), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, l1(f"Groupe 05 - {AUTEURS} - Evaporation et Cristallisation 2026"),
                   new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    for t, c in blocs:
        if t == "h2":
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(0, 8, l1(c), new_x="LMARGIN", new_y="NEXT")
        elif t == "p":
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(0, 5.5, l1(c), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif t == "li":
            pdf.set_font("Helvetica", "", 10)
            for x in c:
                pdf.multi_cell(0, 5.5, l1("- " + x), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif t == "table":
            entete, lignes = c
            pdf.set_font("Helvetica", "", 9)
            with pdf.table(text_align="LEFT", first_row_as_headings=True) as tab:
                for ligne in [entete] + lignes:
                    row = tab.row()
                    for cell in ligne:
                        row.cell(l1(str(cell)))
            pdf.ln(2)
    return bytes(pdf.output())


def afficher(blocs):
    for t, c in blocs:
        if t == "h2":
            st.subheader(c)
        elif t == "p":
            st.write(c)
        elif t == "li":
            st.markdown("\n".join("- " + x for x in c))
        elif t == "table":
            st.dataframe(pd.DataFrame(c[1], columns=c[0]), hide_index=True, width="stretch")


def tableau_entrees(p):
    return ("table", (["Grandeur", "Valeur", "Unité"], [
        ["Débit d'alimentation F", str(p.F), "kg/s"], ["Fraction NaCl alimentation xF", str(p.xF), "-"],
        ["Fraction NaCl sortie xL", str(p.xL), "-"], ["Température d'alimentation TF", str(p.TF), "°C"],
        ["Température vapeur vive", str(p.T_vapeur), "°C"], ["Température dernier effet", str(p.T_dernier), "°C"],
        ["Nombre d'effets", str(p.n_effets), "-"], ["EPE par effet", ", ".join(str(e) for e in p.epe), "K"]]))


def tableau_effets(p, r):
    return ("table", (["Effet", "T ébullition (°C)", "EPE (K)", "Vapeur produite (kg/s)"],
                      [[i + 1, round(r["temperatures_C"][i], 2), p.epe[i], round(r["V_kg_s"][i], 4)]
                       for i in range(p.n_effets)]))


def guide_doc():
    return [
        ("h2", "1. Ouvrir le site"),
        ("p", "La page d'accueil affiche six boutons. Chaque bouton ouvre une partie du site. "
              "Le bouton « Retour à l'accueil » ramène à la page de garde."),
        ("h2", "2. Saisir les données"),
        ("p", "Les données se saisissent dans la barre latérale (à gauche) dès qu'on quitte l'accueil. "
              "Elles sont conservées quand on change de page."),
        ("table", (["Donnée", "Symbole", "Unité", "Plage"], [
            ["Débit d'alimentation", "F", "kg/s", "0,1 à 1000"],
            ["Fraction massique NaCl, alimentation", "xF", "-", "0,01 à 0,25"],
            ["Fraction massique NaCl, sortie", "xL", "-", "0,02 à 0,27 (xL > xF)"],
            ["Température d'alimentation", "TF", "°C", "5 à 100"],
            ["Température de la vapeur vive", "-", "°C", "80 à 200"],
            ["Température du dernier effet", "-", "°C", "30 à 90"],
            ["Nombre d'effets", "n", "-", "1 à 6"],
            ["Élévation du point d'ébullition", "EPE", "K", "0 à 15 par effet"]])),
        ("p", "Les valeurs par défaut sont des exemples pédagogiques : les remplacer par les données du sujet."),
        ("h2", "3. Lire les résultats"),
        ("li", ["Calcul : équations, valeurs numériques et vérification des bilans (résidus proches de 0).",
                "Simulation Python : simulateur, effet du nombre d'effets, sensibilité au vide, solubilité.",
                "Simulation DWSIM : valeurs à saisir dans DWSIM, puis comparaison avec le modèle Python."]),
        ("h2", "4. Mini-simulation DWSIM"),
        ("li", ["Créer une simulation avec les composants eau et NaCl et choisir un paquet thermodynamique.",
                "Ajouter le courant d'alimentation avec les valeurs données par le site.",
                "Ajouter un échangeur de chaleur, puis un séparateur (flash) à la pression indiquée.",
                "Lancer la simulation et relever la vapeur, la saumure et la puissance thermique.",
                "Saisir ces valeurs dans le site pour obtenir les écarts avec Python."]),
        ("h2", "5. Générer le résumé et le rapport"),
        ("p", "Les pages « Résumé » et « Rapport général » utilisent les données saisies dans la barre latérale. "
              "Régler d'abord les données, puis télécharger le PDF."),
        ("h2", "6. Installer et lancer en local"),
        ("li", ["pip install streamlit numpy pandas fpdf2", "streamlit run app.py"]),
    ]


def resume_doc(p, r):
    e1 = un_effet(p, r)
    return [
        ("h2", "Objet"),
        ("p", "Concentration d'une saumure de NaCl par évaporation sous vide à multiples effets "
              "(alimentation directe), en vue de la cristallisation du sel."),
        ("h2", "Données principales"),
        tableau_entrees(p),
        ("h2", "Résultats clés"),
        ("li", [f"Eau à évaporer : {r['V_total_kg_s']:.3f} kg/s.",
                f"Saumure concentrée : {r['L_kg_s']:.3f} kg/s à xL = {p.xL:.3f}.",
                f"Vapeur vive consommée : {r['vapeur_vive_kg_s']:.3f} kg/s.",
                f"Économie de vapeur : {r['economie_vapeur']:.2f} kg d'eau évaporée par kg de vapeur vive.",
                f"Écart du bilan sur le sel : {r['ecart_bilan_sel_kg_s']:.1e} kg/s."]),
        tableau_effets(p, r),
        ("h2", "Conclusion"),
        ("p", f"Avec {p.n_effets} effet(s), la consommation de vapeur vive est de {r['vapeur_vive_kg_s']:.2f} kg/s "
              f"pour évaporer {r['V_total_kg_s']:.2f} kg/s d'eau. Augmenter le nombre d'effets réduit la vapeur "
              "vive mais augmente l'investissement. Modèle simplifié : résultats à confirmer par DWSIM et "
              "des données industrielles."),
        ("p", f"Référence DWSIM (1 effet) : pression de vide {e1['P_kpa']:.1f} kPa, puissance "
              f"{e1['Q']:.0f} kW (valeurs du modèle Python)."),
    ]


def rapport_doc(p, r, cmp_rows):
    e1 = un_effet(p, r)
    sol = solubilite_nacl(r["temperatures_C"][-1])
    blocs = [
        ("h2", "1. Contexte"),
        ("p", "Le chlorure de sodium (NaCl) est utilisé en alimentation, dans le déglaçage et surtout dans "
              "l'industrie chimique. Le sel d'évaporation est obtenu en évaporant l'eau d'une saumure. "
              "L'évaporation à multiples effets réduit la consommation d'énergie : la vapeur produite dans un "
              "effet chauffe l'effet suivant, qui fonctionne à plus basse pression."),
        ("h2", "2. Procédé"),
        ("li", ["Préchauffage de la saumure d'alimentation.",
                "Évaporation sous vide en plusieurs effets, en alimentation directe.",
                "Condensation de la vapeur du dernier effet.",
                "Cristallisation de la saumure concentrée, puis séparation solide-liquide."]),
        ("h2", "3. Hypothèses"),
        ("li", ["Régime stationnaire, pas de pertes thermiques, capacité calorifique constante (3,6 kJ/(kg K)).",
                "Vapeur d'eau pure, élévation du point d'ébullition (EPE) fournie par effet.",
                "Pas de cristaux dans les évaporateurs ; cristallisation non modélisée en détail."]),
        ("h2", "4. Modèle mathématique"),
        ("li", ["Bilan total : F = L + somme des V_i.", "Bilan sur le sel : F xF = L xL.",
                "Eau évaporée : somme des V_i = F (1 - xF/xL).",
                "Effet 1 : S lambda_S = V1 lambda_V1 + F cp (T1 - TF).",
                "Effet i : V(i-1) lambda(i-1) = V_i lambda_i + cp (T_i - T(i-1)) (F - somme des V_k, k<i)."]),
        ("h2", "5. Données d'entrée"),
        tableau_entrees(p),
        ("h2", "6. Résultats"),
        ("li", [f"Eau à évaporer : {r['V_total_kg_s']:.3f} kg/s ; saumure concentrée : {r['L_kg_s']:.3f} kg/s.",
                f"Vapeur vive : {r['vapeur_vive_kg_s']:.3f} kg/s ; économie de vapeur : {r['economie_vapeur']:.2f}.",
                f"Solubilité estimée au dernier effet : {sol:.3f} ; xL = {p.xL:.3f} "
                + ("(sous la saturation)." if p.xL <= sol else "(supérieur à la saturation : cristaux possibles).")]),
        tableau_effets(p, r),
        ("h2", "7. Effet du nombre d'effets"),
        ("table", (["Nombre d'effets", "Vapeur vive (kg/s)", "Économie de vapeur (-)"], comparaison_effets(p))),
        ("h2", "8. Mini-simulation DWSIM (1 effet)"),
        ("p", f"Valeurs du modèle Python : température d'ébullition {e1['T_ebu']:.1f} °C, pression de vide "
              f"{e1['P_kpa']:.1f} kPa, vapeur {e1['V']:.3f} kg/s, saumure {e1['L']:.3f} kg/s, puissance "
              f"{e1['Q']:.0f} kW."),
    ]
    if cmp_rows:
        blocs.append(("table", (["Grandeur", "Unité", "DWSIM", "Python", "Écart (%)"], cmp_rows)))
    else:
        blocs.append(("p", "Les résultats DWSIM n'ont pas encore été saisis dans le site."))
    blocs += [
        ("h2", "9. Limites et perspectives"),
        ("li", ["Modèle simplifié, non validé sur données industrielles.",
                "Corrélations de chaleur latente et de solubilité approchées.",
                "À ajouter : modèle de cristallisation (nucléation, croissance), optimisation économique."]),
        ("h2", "10. Références"),
        ("li", ["Geankoplis, Transport Processes and Separation Process Principles.",
                "McCabe, Smith, Harriott, Unit Operations of Chemical Engineering.",
                "Perry's Chemical Engineers' Handbook.", "Mullin, Crystallization.",
                "Pitzer et al., J. Phys. Chem. Ref. Data, 13, 1984."]),
    ]
    return blocs


# ============================ SITE WEB ============================
def cristal_svg(taille=48):
    """Cristal cubique de sel (vue isométrique), en SVG."""
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48' width='%d' height='%d'>"
            "<path d='M24 4 42 14 24 24 6 14Z' fill='#ffffff' stroke='#8fb4cf' stroke-width='1'/>"
            "<path d='M6 14 24 24 24 44 6 34Z' fill='#d3e6f3' stroke='#8fb4cf' stroke-width='1'/>"
            "<path d='M42 14 24 24 24 44 42 34Z' fill='#a8cbe3' stroke='#8fb4cf' stroke-width='1'/>"
            "<path d='M24 8 34 13.5 24 19 14 13.5Z' fill='#ffffff' opacity='.7'/></svg>") % (taille, taille)


def motif_svg():
    """Motif discret de petits cristaux pour l'arrière-plan."""
    cube = ("<g id='c'><path d='M24 4 42 14 24 24 6 14Z' fill='#fff'/><path d='M6 14 24 24 24 44 6 34Z' "
            "fill='#cfe2f0'/><path d='M42 14 24 24 24 44 42 34Z' fill='#b4d2e6'/></g>")
    return ("<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><defs>" + cube + "</defs>"
            "<g opacity='.35'><use href='#c' transform='translate(20 30) scale(.55)'/>"
            "<use href='#c' transform='translate(150 90) scale(.4)'/>"
            "<use href='#c' transform='translate(70 170) scale(.3)'/>"
            "<use href='#c' transform='translate(200 200) scale(.5)'/></g></svg>")


def injecter_style():
    logo = "data:image/svg+xml;utf8," + quote(cristal_svg(96))
    motif = "data:image/svg+xml;utf8," + quote(motif_svg())
    css = """
<style>
.stApp{background-image:url("__MOTIF__"),radial-gradient(900px 520px at 8% -5%,#d6ebf8 0%,transparent 60%),
 radial-gradient(800px 480px at 100% 0%,#d9f2ec 0%,transparent 55%),linear-gradient(180deg,#f5f9fc 0%,#e8f0f6 100%);
 background-attachment:fixed}
[data-testid="stHeader"]{height:64px;background:rgba(255,255,255,.55);backdrop-filter:blur(16px) saturate(160%);
 -webkit-backdrop-filter:blur(16px) saturate(160%);border-bottom:1px solid rgba(255,255,255,.75);
 box-shadow:0 6px 24px rgba(15,60,100,.10)}
[data-testid="stHeader"]::after{content:"Groupe 05  ·  Évaporation multi-effets et cristallisation du NaCl";
 position:absolute;left:50%;top:0;transform:translateX(-50%);height:64px;line-height:64px;padding-left:58px;
 background:url("__LOGO__") no-repeat left center/46px;font-weight:600;font-size:1.05rem;letter-spacing:.2px;
 color:#0b3a5b;white-space:nowrap;pointer-events:none}
@media (max-width:1000px){[data-testid="stHeader"]::after{font-size:.78rem;padding-left:44px;background-size:34px}}
[data-testid="stAppDeployButton"],[data-testid="stDeployButton"],.stAppDeployButton,.stDeployButton{display:none!important}
footer{visibility:hidden}
.block-container{padding-top:5.5rem}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{color:#0b3a5b}
[data-testid="stSidebar"]{background:rgba(255,255,255,.62);backdrop-filter:blur(14px);
 border-right:1px solid rgba(255,255,255,.85)}
[data-testid="stMetric"]{background:rgba(255,255,255,.72);border:1px solid rgba(255,255,255,.9);border-radius:14px;
 padding:14px 16px;box-shadow:0 6px 18px rgba(15,60,100,.08)}
.stButton>button,.stDownloadButton>button{border-radius:10px}
.hero{background:rgba(255,255,255,.55);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);
 border:1px solid rgba(255,255,255,.85);border-radius:24px;padding:1.8rem 1rem 1.6rem;text-align:center;
 box-shadow:0 16px 40px rgba(15,60,100,.12);margin-bottom:1.6rem}
.hero-logo{width:84px;height:84px;margin:0 auto .4rem;background:url("__LOGO__") no-repeat center/contain;
 filter:drop-shadow(0 6px 10px rgba(15,60,100,.25))}
.hero h1{margin:.2rem 0 .4rem;font-size:2.2rem;line-height:1.25;color:#0b3a5b}
.hero p{margin:0;color:#35566f;font-size:1.05rem}
.st-key-home button{height:6.5rem;font-size:1.25rem;font-weight:600;border-radius:18px;color:#0b3a5b;
 background:rgba(255,255,255,.62);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
 border:1px solid rgba(255,255,255,.9);box-shadow:0 10px 28px rgba(15,60,100,.12);
 transition:transform .15s ease,box-shadow .15s ease,border-color .15s ease}
.st-key-home button:hover{transform:translateY(-4px);border-color:#4a90c2;color:#0b3a5b;
 box-shadow:0 16px 34px rgba(15,60,100,.20)}
.st-key-home button:active{transform:translateY(-1px)}
.st-key-home button p{font-size:1.3rem;font-weight:600}
</style>
"""
    st.markdown(css.replace("__LOGO__", logo).replace("__MOTIF__", motif), unsafe_allow_html=True)


st.set_page_config(page_title="NaCrys - G05", page_icon="🧂", layout="wide")
injecter_style()
st.session_state.setdefault("page", "home")


def aller(page):
    st.session_state.page = page


PAGES = [
    ("comparaison", "⚖️", "Simulation et comparaison", "Données modifiables, schéma, Python et DWSIM"),
    ("interieur", "🔍", "3D : intérieur des appareils", "Voir dedans, étape par étape"),
    ("cours", "🎓", "Cours", "Vaporisation, cristallisation, courbes, exemple"),
    ("logiciels", "📈", "Aspen, HYSYS, DWSIM", "Saisie des débits et comparaison des courbes"),
    ("galerie", "🖼️", "Photos et références", "Illustrations et bibliographie"),
    ("procede", "🏭", "Procédé 10 étapes", "Flowsheet style DWSIM, simulation 3D et cours"),
    ("calcul", "📐", "Calcul", "Bilans de matière et d'énergie, équations et valeurs"),
    ("simpy", "🐍", "Simulation Python", "Simulateur, nombre d'effets, sensibilité, solubilité"),
    ("dwsim", "🧪", "Simulation DWSIM", "Mini-simulation à 1 effet et comparaison avec Python"),
    ("guide", "📘", "Guide d'utilisation", "Comment saisir les données, guide en PDF"),
    ("resume", "📝", "Résumé", "Résumé des résultats en une page (PDF)"),
    ("rapport", "📄", "Rapport général", "Rapport complet généré automatiquement (PDF)"),
]

# ---- Paramètres (toujours rendus pour conserver les valeurs ; masqués sur l'accueil)
if st.session_state.page in ("home", "interieur", "procede", "cours", "galerie", "guide"):
    st.markdown("<style>[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']"
                "{display:none}</style>", unsafe_allow_html=True)
with st.sidebar:
    st.header("Paramètres du procédé")
    st.caption("Ces valeurs changent les résultats, les courbes et les schémas de cette page.")
    F = st.number_input("Débit d'alimentation F (kg/s)", 0.1, 1000.0, 10.0, key="F")
    xF = st.number_input("Fraction massique NaCl, alimentation xF (-)", 0.01, 0.25, 0.20, format="%.3f", key="xF")
    xL = st.number_input("Fraction massique NaCl, sortie xL (-)", 0.02, 0.27, 0.26, format="%.3f", key="xL")
    TF = st.number_input("Température d'alimentation TF (°C)", 5.0, 100.0, 40.0, key="TF")
    T_vapeur = st.number_input("Température de la vapeur vive (°C)", 80.0, 200.0, 120.0, key="Tv")
    T_dernier = st.number_input("Température du dernier effet (°C)", 30.0, 90.0, 55.0, key="Td")
    n = st.slider("Nombre d'effets", 1, 6, 3, key="n")
    st.markdown("**EPE par effet (K)**")
    defauts = epe_par_defaut(n)
    epe = [st.number_input(f"Effet {i + 1}", 0.0, 15.0, defauts[i], key=f"epe_{n}_{i}") for i in range(n)]
    st.info("Valeurs par défaut pédagogiques : à remplacer par les données du sujet.")

P = Parametres(F, xF, xL, TF, T_vapeur, T_dernier, n, epe)
erreur, res = None, None
if xL <= xF:
    erreur = "xL doit être supérieur à xF."
else:
    try:
        res = resoudre(P)
    except ValueError as e:
        erreur = str(e)

page = st.session_state.page
st.markdown(STYLE, unsafe_allow_html=True)
entete()

# ============================ ACCUEIL ============================
if page == "home":
    st.markdown(f"<div class='hero'><div class='hero-logo'></div>"
                "<h1>Évaporation multi-effets<br>et cristallisation du NaCl</h1>"
                f"<p>Groupe 05 · {AUTEURS}<br>Évaporation et Cristallisation 2026</p></div>",
                unsafe_allow_html=True)
    st.image("fond.jpg")
    afficher_accueil(P, resoudre, pdf_bytes, aller)
    st.subheader("Toutes les parties")
    with st.container(key="home"):
        for ligne in (PAGES[i:i + 3] for i in range(0, len(PAGES), 3)):
            cols = st.columns(3, gap="large")
            for col, (cle, icone, titre, desc) in zip(cols, ligne):
                with col:
                    st.button(f"{icone}  {titre}", key=f"nav_{cle}", on_click=aller, args=(cle,), width="stretch")
                    st.caption(desc)
    st.write("")
    st.markdown(f"<p style='text-align:center'>📘 <a href='{DOC_URL}'>Documentation scientifique</a> · "
                f"💻 <a href='{DEPOT_URL}'>Dépôt GitHub</a></p>", unsafe_allow_html=True)
    st.stop()

# ============================ PAGES INTERNES ============================
titres = {c: f"{i} {t}" for c, i, t, _ in PAGES}
st.button("← Retour à l'accueil", on_click=aller, args=("home",), key="retour")
st.title(titres[page])

if page not in ("guide", "comparaison", "interieur", "procede", "cours", "galerie") and erreur:
    st.error(erreur)
    st.stop()

# ---------------------------------- PROCÉDÉ 10 ÉTAPES
if page == "comparaison":
    afficher_comparaison({"F": F * 3600, "xF": xF, "xL": xL, "TF": TF,
                          "T_evap": un_effet(P, res)["T_ebu"], "EPE": epe[-1]})

elif page == "interieur":
    if hasattr(st, "iframe"):
        st.iframe(page_interieur(), height=900)
    else:
        components.html(page_interieur(), height=900, scrolling=True)

elif page == "procede":
    if hasattr(st, "iframe"):
        st.iframe(page_html(), height=1120)
    else:
        components.html(page_html(), height=1120, scrolling=True)

elif page == "cours":
    st.download_button("📥 Cours complet en PDF, avec schémas en couleur", open("cours_NaCrys.pdf", "rb").read(), "cours_NaCrys.pdf", "application/pdf")
    page_cours(solubilite_nacl, pression_saturation_kpa, chaleur_latente)
    st.subheader("Graphes : vaporisation et cristallisation")
    for k, img in enumerate(sorted(Path("graphes").glob("*.png"))):
        if k % 2 == 0:
            cols = st.columns(2)
        cols[k % 2].image(str(img))
elif page == "logiciels":
    page_logiciels(P, resoudre, un_effet)
elif page == "galerie":
    page_galerie()

# ---------------------------------- CALCUL
elif page == "calcul":
    st.markdown("#### Équations")
    st.latex(r"F = L + \sum_{i=1}^{n} V_i \qquad F\,x_F = L\,x_L \qquad "
             r"\sum V_i = F\left(1-\frac{x_F}{x_L}\right)")
    st.latex(r"S\,\lambda_S = V_1\lambda_{V,1} + F c_p (T_1 - T_F)")
    st.latex(r"V_{i-1}\lambda_{V,i-1} = V_i\lambda_{V,i} + c_p (T_i - T_{i-1})\Big(F - \sum_{k<i}V_k\Big)")
    st.markdown("#### Étape 1 : bilans de matière")
    st.write(f"Eau à évaporer : F (1 - xF/xL) = {F:.2f} × (1 - {xF:.3f}/{xL:.3f}) = **{res['V_total_kg_s']:.3f} kg/s**")
    st.write(f"Saumure concentrée : L = F - ΣV = **{res['L_kg_s']:.3f} kg/s**")
    st.write(f"Vérification sel : F xF - L xL = {res['ecart_bilan_sel_kg_s']:.2e} kg/s")
    st.markdown("#### Étape 2 : températures et chaleurs latentes")
    st.dataframe(pd.DataFrame({
        "Effet": range(1, n + 1), "T ébullition (°C)": [round(t, 2) for t in res["temperatures_C"]],
        "EPE (K)": epe, "T vapeur (°C)": [round(t - e, 2) for t, e in zip(res["temperatures_C"], epe)],
        "λ vapeur (kJ/kg)": [round(x, 1) for x in res["lam_v"]]}), hide_index=True, width="stretch")
    st.markdown("#### Étape 3 : bilans d'énergie")
    c1, c2, c3 = st.columns(3)
    c1.metric("Vapeur vive S (kg/s)", f"{res['vapeur_vive_kg_s']:.3f}")
    c2.metric("Eau évaporée (kg/s)", f"{res['V_total_kg_s']:.3f}")
    c3.metric("Économie de vapeur (-)", f"{res['economie_vapeur']:.2f}")
    st.dataframe(pd.DataFrame({
        "Effet": range(1, n + 1), "Vapeur produite V (kg/s)": [round(v, 4) for v in res["V_kg_s"]],
        "Résidu du bilan d'énergie (kW)": [f"{x:.1e}" for x in residus_energie(P, res)]}),
        hide_index=True, width="stretch")
    st.caption("Les résidus proches de 0 confirment que le système d'équations est bien résolu.")

# ---------------------------------- SIMULATION PYTHON
elif page == "simpy":
    st.subheader("Flowsheet Python : 10 étapes")
    st.image("photos/flowsheet_sel_10_etapes.png")
    st.image("photos/illustration_procede.jpg", caption="Illustration du procédé")
    courbes_python(P, resoudre)
    t1, t2, t3, t4 = st.tabs(["Simulateur", "Nombre d'effets", "Sensibilité", "Solubilité NaCl"])
    with t1:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Vapeur vive (kg/s)", f"{res['vapeur_vive_kg_s']:.3f}")
        c2.metric("Eau évaporée (kg/s)", f"{res['V_total_kg_s']:.3f}")
        c3.metric("Économie de vapeur (-)", f"{res['economie_vapeur']:.2f}")
        c4.metric("Saumure concentrée (kg/s)", f"{res['L_kg_s']:.3f}")
        df = pd.DataFrame(tableau_effets(P, res)[1][1], columns=tableau_effets(P, res)[1][0])
        g1, g2 = st.columns(2)
        g1.dataframe(df, hide_index=True, width="stretch")
        g2.bar_chart(df.set_index("Effet")["Vapeur produite (kg/s)"])
        sol = solubilite_nacl(res["temperatures_C"][-1])
        if xL > sol:
            st.warning(f"xL = {xL:.3f} dépasse la solubilité estimée ({sol:.3f}) : cristaux possibles au dernier effet.")
        else:
            st.success(f"xL = {xL:.3f} reste sous la solubilité estimée ({sol:.3f}) au dernier effet.")
        st.download_button("Télécharger le tableau (CSV)", df.to_csv(index=False).encode("utf-8"),
                           "resultats_effets.csv", "text/csv")
    with t2:
        rows = comparaison_effets(P)
        dfk = pd.DataFrame(rows, columns=["Nombre d'effets", "Vapeur vive (kg/s)", "Économie de vapeur (-)"])
        a, b = st.columns(2)
        a.line_chart(dfk.set_index("Nombre d'effets")["Vapeur vive (kg/s)"])
        b.line_chart(dfk.set_index("Nombre d'effets")["Économie de vapeur (-)"])
        st.dataframe(dfk, hide_index=True, width="stretch")
        st.caption("EPE par défaut (1,0 à 2,0 K). Le gain diminue à chaque effet ajouté.")
    with t3:
        lignes = []
        for t in range(40, 91, 5):
            try:
                r = resoudre(Parametres(F, xF, xL, TF, T_vapeur, float(t), n, epe))
                lignes.append({"T dernier effet (°C)": t, "Vapeur vive (kg/s)": round(r["vapeur_vive_kg_s"], 4)})
            except ValueError:
                pass
        dft = pd.DataFrame(lignes)
        if dft.empty:
            st.error("Paramètres incohérents.")
        else:
            st.line_chart(dft.set_index("T dernier effet (°C)"))
            st.dataframe(dft, hide_index=True, width="stretch")
            st.caption("Les points à écart de température négatif sont omis.")
    with t4:
        temps = list(range(0, 101, 10))
        st.line_chart(pd.DataFrame({"T (°C)": temps, "Solubilité": [solubilite_nacl(t) for t in temps]}).set_index("T (°C)"))
        st.write("La solubilité varie peu avec la température : la cristallisation se fait surtout par évaporation.")
        c = st.number_input("Fraction massique réelle de NaCl", 0.05, 0.40, 0.28, format="%.3f")
        t_s = st.number_input("Température (°C)", 0.0, 100.0, 60.0)
        sr = c / solubilite_nacl(t_s)
        st.metric("Sr = c / c*", f"{sr:.3f}")
        st.write("Sr > 1 : sursaturée, cristaux possibles." if sr > 1 else "Sr ≤ 1 : pas de cristallisation.")
        st.caption("Interpolation linéaire 0,264 (20 °C) à 0,281 (100 °C), à confirmer avec une table.")

# ---------------------------------- SIMULATION DWSIM
elif page == "dwsim":
    e1 = un_effet(P, res)
    st.write("DWSIM est un simulateur de procédés gratuit. Il ne tourne pas dans ce site : ici on prépare les "
             "données de la **mini-simulation à 1 effet**, puis on compare vos résultats DWSIM avec le modèle Python.")
    st.markdown("#### 1. Schéma de la mini-simulation")
    st.graphviz_chart("""digraph G { rankdir=LR; node [shape=box, style=rounded];
        A [label="Alimentation\\nsaumure NaCl"]; H [label="E-101\\nRéchauffeur"];
        V [label="V-101\\nÉvaporateur sous vide (flash)"]; S [label="Vapeur d'eau"]; L [label="Saumure concentrée"];
        A -> H [label="1"]; H -> V [label="2"]; V -> S [label="3"]; V -> L [label="4"]; }""")
    st.markdown("#### 2. Données à saisir dans DWSIM")
    st.dataframe(pd.DataFrame([
        ["Composants", "Eau, chlorure de sodium", ""],
        ["Alimentation : débit", f"{F:.3f}", "kg/s"], ["Alimentation : température", f"{TF:.1f}", "°C"],
        ["Alimentation : pression", "101.325", "kPa"],
        ["Fractions massiques", f"eau {1 - xF:.3f} ; NaCl {xF:.3f}", "-"],
        ["Réchauffeur E-101 : température de sortie", f"{e1['T_ebu']:.1f}", "°C"],
        ["Évaporateur V-101 : pression", f"{e1['P_kpa']:.2f}", "kPa"],
        ["Évaporateur V-101 : température", f"{e1['T_ebu']:.1f}", "°C"]],
        columns=["Paramètre", "Valeur", "Unité"]), hide_index=True, width="stretch")
    st.markdown("#### 3. Étapes dans DWSIM")
    st.markdown("1. Nouvelle simulation, ajouter eau et NaCl, choisir et **justifier** le paquet thermodynamique.\n"
                "2. Ajouter le courant d'alimentation, un *Heater* (E-101) et un séparateur *Vessel/Flash* (V-101).\n"
                "3. Relier : alimentation → E-101 → V-101, puis récupérer la vapeur et le liquide.\n"
                "4. Saisir les valeurs du tableau, lancer le calcul, vérifier la convergence.\n"
                "5. Relever vapeur, liquide et puissance de E-101, et les saisir ci-dessous.")
    st.warning("Un flash liquide-vapeur n'est pas une cristallisation solide-liquide. Selon le paquet choisi, "
               "DWSIM peut ne pas reproduire l'EPE : à discuter dans le rapport.")
    st.markdown("#### 4. Comparaison avec le modèle Python")
    st.caption("Saisir les résultats de DWSIM (0 = non renseigné). Aucune valeur DWSIM n'est inventée.")
    ref = [("Vapeur produite", "kg/s", e1["V"], "dw_V"), ("Saumure concentrée", "kg/s", e1["L"], "dw_L"),
           ("Puissance thermique totale", "kW", e1["Q"], "dw_Q")]
    cmp_rows, csv_rows = [], []
    cols = st.columns(3)
    for col, (nom, unite, vpy, cle) in zip(cols, ref):
        with col:
            vdw = st.number_input(f"{nom} DWSIM ({unite})", 0.0, 1e6, 0.0, format="%.4f", key=cle)
            st.caption(f"Python : {vpy:.4f} {unite}")
        if vdw > 0:
            ecart = abs(vpy - vdw)
            rel = 100 * ecart / abs(vdw)
            cmp_rows.append([nom, unite, f"{vdw:.4f}", f"{vpy:.4f}", f"{rel:.2f}"])
            csv_rows.append({"scenario": "1_effet_nominal", "grandeur": nom, "unite": unite, "valeur_DWSIM": vdw,
                             "valeur_Python": round(vpy, 4), "ecart_absolu": round(ecart, 4),
                             "ecart_relatif_pct": round(rel, 2), "reference_et_commentaire": ""})
    st.session_state["cmp_rows"] = cmp_rows
    if cmp_rows:
        st.dataframe(pd.DataFrame(cmp_rows, columns=["Grandeur", "Unité", "DWSIM", "Python", "Écart (%)"]),
                     hide_index=True, width="stretch")
        st.download_button("Télécharger comparaison.csv", pd.DataFrame(csv_rows).to_csv(index=False).encode("utf-8"),
                           "comparaison.csv", "text/csv")

# ---------------------------------- GUIDE
elif page == "guide":
    st.write("Guide pour utiliser le site et saisir les données.")
    st.download_button("📥 Télécharger le guide en PDF", pdf_bytes("Guide d'utilisation du site G05", guide_doc()),
                       "guide_utilisation_G05.pdf", "application/pdf")
    afficher(guide_doc())

# ---------------------------------- RÉSUMÉ
elif page == "resume":
    st.write("Résumé généré à partir des données saisies dans la barre latérale.")
    st.download_button("📥 Télécharger le résumé en PDF", pdf_bytes("Résumé du projet G05", resume_doc(P, res)),
                       "resume_G05.pdf", "application/pdf")
    afficher(resume_doc(P, res))

# ---------------------------------- RAPPORT
elif page == "rapport":
    cmp_rows = st.session_state.get("cmp_rows", [])
    st.write("Rapport général généré à partir des données saisies. Ouvrir « Simulation DWSIM » pour y inclure "
             "la comparaison DWSIM/Python.")
    st.download_button("📥 Télécharger le rapport en PDF",
                       pdf_bytes("Rapport général du projet G05", rapport_doc(P, res, cmp_rows)),
                       "rapport_G05.pdf", "application/pdf")
    afficher(rapport_doc(P, res, cmp_rows))
