from base64 import b64encode
from dataclasses import replace
from pathlib import Path
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

STYLE = """<style>
.stApp{background:linear-gradient(180deg,#dcecf7 0,#f7fafc 420px)}
h1{color:#0b3d66;border-bottom:4px solid #1b6ca8;padding-bottom:.3rem}
.hero{background:linear-gradient(120deg,#082f4f,#1b6ca8);border-radius:6px;padding:2.5rem 1rem}
.hero h1,.hero p{color:#fff!important;border:0}
.st-key-home button{min-height:5rem;background:#fff;border:1px solid #9cc3e0;border-left:6px solid #1b6ca8}
</style>"""


def page_cours(solubilite, psat, latente):
    v, c, o = st.tabs(["Vaporisation / évaporation", "Cristallisation", "Exemple résolu"])
    T = np.arange(20, 101, 5)
    with v:
        st.markdown("""**Vaporisation** : passage de l'état liquide à l'état vapeur. **L'ébullition** a lieu quand la pression de vapeur du liquide égale la pression ambiante.

**Sous vide**, la saumure bout à plus basse température : on peut réutiliser la vapeur d'un effet pour chauffer le suivant.

**Élévation du point d'ébullition (EPE)** : le sel dissous abaisse la pression de vapeur, donc la saumure bout plus haut que l'eau pure.""")
        st.latex(r"Q=\dot m_{vap}\,\lambda=U\,A\,\Delta T\qquad \text{économie}=\frac{\text{eau évaporée}}{\text{vapeur vive}}")
        st.markdown("**Simple effet** : environ 1 kg d'eau évaporée par kg de vapeur, ou moins. **Multi-effets** : économie plus grande, mais surface d'échange et investissement plus élevés. **MVR** : un compresseur relève la température de la vapeur pour la réutiliser.")
        st.caption("Courbe : pression de saturation de l'eau (kPa) selon T (°C), équation d'Antoine")
        st.line_chart(pd.DataFrame({"T": T, "P (kPa)": [psat(t) for t in T]}), x="T", y="P (kPa)")
        st.caption("Courbe : chaleur latente (kJ/kg) selon T (°C), corrélation approchée")
        st.line_chart(pd.DataFrame({"T": T, "λ": latente(T)}), x="T", y="λ")
    with c:
        st.markdown("""**Cristallisation** : formation d'un solide ordonné à partir d'une solution **sursaturée**.

1. **Sursaturation**, la force motrice : S = c / c\\*. Elle est obtenue par évaporation, refroidissement ou ajout d'un anti-solvant.
2. **Nucléation** : naissance de germes. Primaire sans cristaux présents, secondaire au contact de cristaux existants (chocs, pompe).
3. **Croissance** : les ions diffusent vers la surface puis s'intègrent au réseau.
4. **Granulométrie** : forte sursaturation → beaucoup de petits grains ; faible sursaturation et long séjour → grains plus gros.

**Pourquoi évaporer pour NaCl ?** Sa solubilité varie très peu avec la température : refroidir produit très peu de cristaux.

**Circulation forcée** : la pompe maintient les cristaux en suspension et limite l'encrassement de l'échangeur. **Métastable** : zone où la croissance est possible avec peu de nucléation spontanée.""")
        st.latex(r"G=k_g\,\Delta c^{\,g}\qquad \tau=\frac{V}{Q_{v}}\qquad L_{dominant}\approx 3G\tau\ \ \text{(MSMPR)}")
        st.caption("Courbe : solubilité de NaCl (fraction massique) selon T (°C), corrélation du projet")
        st.line_chart(pd.DataFrame({"T": T, "x": [solubilite(t) for t in T]}), x="T", y="x")
    with o:
        st.markdown("""**Données** : F = 1000 kg/h de saumure à 10 % ; on concentre à 25 %.

1. Sel : F·xF = 100 kg/h, conservé.
2. Saumure concentrée : L = 100 / 0,25 = **400 kg/h**.
3. Eau évaporée : V = 1000 − 400 = **600 kg/h**.
4. Chaleur latente seule avec λ ≈ 2300 kJ/kg : Q = 600 × 2300 / 3600 ≈ **383 kW** (sans le préchauffage).""")


def page_logiciels(P, resoudre, un_effet):
    st.info("Le site ne lance pas Aspen, HYSYS ni DWSIM. Les courbes « Python » sont calculées ici ; "
            "les points des logiciels sont ceux que vous saisissez après vos propres simulations.")
    e = un_effet(P, resoudre(P))
    st.subheader("Comment entrer les données (1 effet)")
    st.table(pd.DataFrame([["Débit massique", f"{P.F * 3600:.0f} kg/h"], ["Fraction NaCl / eau", f"{P.xF:.3f} / {1 - P.xF:.3f}"],
        ["Température et pression d'entrée", f"{P.TF:.1f} °C ; 101,325 kPa"], ["Sortie réchauffeur", f"{e['T_ebu']:.1f} °C"],
        ["Pression du flash", f"{e['P_kpa']:.2f} kPa"]], columns=["Donnée", "Valeur"]))
    a, h, d = st.tabs(["Aspen Plus", "Aspen HYSYS", "DWSIM"])
    for onglet, nom_l in ((a, "Aspen Plus"), (h, "HYSYS"), (d, "DWSIM")):
        with onglet:
            schema(nom_l, P, e)
    a.markdown("""1. New → modèle **Solids** ou Electrolytes. Components : WATER, NaCl ; lancer *Electrolyte Wizard*.
2. Methods : **ELECNRTL**.
3. Flowsheet : *Heater* → *Flash2* (ou bloc *Crystallizer* pour obtenir le solide).
4. Clic sur le courant d'entrée : T, P, *Total flow* en **Mass** kg/h, composition en **Mass-Frac**.
5. Heater : T et P. Flash2 : P et *Duty* = 0 ou T. *Run* (F5) puis *Stream Results*.
6. Courbe : *Model Analysis Tools → Sensitivity* ; faire varier le débit, relever la vapeur.""")
    h.markdown("""1. New Case → *Component List* : H2O et NaCl.
2. *Fluid Package* : choisir un paquet électrolyte et vérifier qu'il accepte NaCl (selon la licence).
3. *Simulation* : flux **1** → *Heater* → *Separator*.
4. Feuille du flux (*Worksheet*) : Temperature, Pressure, **Mass Flow** ; *Composition* en fractions massiques.
5. Courbe : *Case Studies* ; variable indépendante = débit, dépendante = vapeur.
La cristallisation solide de NaCl est limitée dans HYSYS : à signaler dans le rapport.""")
    d.markdown("""1. Nouvelle simulation : Water et Sodium Chloride ; paquet adapté aux électrolytes, à justifier.
2. Insérer *Material Stream* → *Heater* → *Gas-Liquid Separator*.
3. Flux d'entrée : T, P, *Mass Flow*, *Mass Fraction*. Puis **Solve (F5)**.
4. Courbe : *Sensitivity Analysis* ; débit en entrée, vapeur en sortie.""")

    st.subheader("Courbes : Python et vos résultats")
    nom = st.selectbox("Grandeur", ["Vapeur produite (kg/h)", "Saumure concentrée (kg/h)", "Puissance (kW)"])
    cle, k = {"V": ("V", 3600), "S": ("L", 3600), "P": ("Q", 1)}[nom[0]]
    F = P.F * 3600
    base = pd.DataFrame({"Débit": F * np.linspace(.5, 1.5, 11)})
    base["Valeur"] = e[cle] * k * base["Débit"] / F
    base["Source"] = "Python"
    st.caption("Saisissez le débit d'entrée (kg/h) et la valeur lue dans chaque logiciel.")
    saisie = st.data_editor(pd.DataFrame({"Source": ["Aspen Plus", "HYSYS", "DWSIM"], "Débit": [None] * 3, "Valeur": [None] * 3}).astype(
        {"Débit": "float", "Valeur": "float"}), num_rows="dynamic", hide_index=True, key=f"pts_{cle}")
    x = alt.X("Débit:Q", title="Débit d'alimentation (kg/h)", scale=alt.Scale(zero=False))
    y = alt.Y("Valeur:Q", title=nom)
    st.altair_chart(alt.Chart(base).mark_line().encode(x=x, y=y, color="Source:N")
                    + alt.Chart(saisie.dropna()).mark_point(size=120, filled=True).encode(x=x, y=y, color="Source:N"))


def page_galerie():
    st.subheader("Photos")
    fichiers = sorted(p for p in (Path(__file__).parent / "photos").iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    for f in fichiers:
        st.image(str(f), caption=f.stem.replace("_", " "))
    st.caption("Ajoutez vos photos réelles dans le dossier « photos » (avec leur source dans le nom) : elles s'affichent ici.")
    for t, q in [("Évaporateurs", "industrial+evaporator"), ("Cristalliseurs", "industrial+crystallizer"), ("Production de sel", "salt+evaporation+plant"), ("Centrifugeuses", "pusher+centrifuge")]:
        st.markdown(f"- [Chercher des photos : {t} (Wikimedia Commons)](https://commons.wikimedia.org/w/index.php?search={q})")
    st.subheader("Références")
    st.markdown("""1. J. W. Mullin, *Crystallization*, 4e éd., Butterworth-Heinemann, 2001.
2. W. L. McCabe, J. C. Smith, P. Harriott, *Unit Operations of Chemical Engineering*, 7e éd., McGraw-Hill, 2005.
3. C. J. Geankoplis, *Transport Processes and Separation Process Principles*, 4e éd., Prentice Hall, 2003.
4. D. W. Green, M. Z. Southard, *Perry's Chemical Engineers' Handbook*, 9e éd., McGraw-Hill, 2019.
5. A. S. Myerson (éd.), *Handbook of Industrial Crystallization*.
6. DWSIM : [dwsim.org](https://dwsim.org)""")


def courbes_python(P, resoudre):
    with st.expander("📈 Courbes selon le débit, xL et la température de vapeur", expanded=True):
        choix = st.selectbox("Paramètre à faire varier", ["Débit F (kg/s)", "Concentration finale xL", "Température vapeur (°C)"])
        nom, vals = {"D": ("F", np.linspace(.5, 1.5, 15) * P.F), "C": ("xL", np.linspace(P.xF + .02, P.xL, 15)),
                     "T": ("T_vapeur", np.linspace(P.T_vapeur - 10, P.T_vapeur + 15, 15))}[choix[0]]
        lignes = []
        for v in vals:
            try:
                r = resoudre(replace(P, **{nom: float(v)}))
                lignes.append({choix: v, "Eau évaporée (kg/s)": r["V_total_kg_s"], "Vapeur vive (kg/s)": r["vapeur_vive_kg_s"]})
            except ValueError:
                pass
        if lignes:
            st.line_chart(pd.DataFrame(lignes), x=choix)


def schema(logiciel, P, e):
    fond, bloc, noms = {"Aspen Plus": ("#ffffff", "#ffffff", ("HEATER", "FLASH")),
                        "HYSYS": ("#d9d9d9", "#f4f4f4", ("E-100", "V-100")),
                        "DWSIM": ("#eef4fb", "#cfe2f7", ("HT-1", "V-1"))}[logiciel]
    F = P.F * 3600
    V, L = e["V"] * 3600, e["L"] * 3600
    q1 = P.F * P.cp * (e["T_ebu"] - P.TF)
    q2 = e["Q"] - q1

    def t(x, y, s, c="#111"):
        return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Arial" font-size="13" fill="{c}">{s}</text>'

    def ligne(d, c="#0b3d91"):
        return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.5" marker-end="url(#a)"/>'

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 320" width="760" height="320">'
           '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto">'
           f'<path d="M0 0L8 4L0 8z"/></marker></defs><rect width="760" height="320" fill="{fond}" stroke="#777"/>'
           + ligne("M30 160H190") + ligne("M260 160H430") + ligne("M480 90V40H700") + ligne("M480 230V280H700")
           + ligne("M225 280V197", "#d9480f") + ligne("M570 160H512", "#d9480f")
           + f'<circle cx="225" cy="160" r="35" fill="{bloc}" stroke="#111" stroke-width="2"/>'
           + '<path d="M192 172L215 145L235 175L258 148" fill="none" stroke="#111" stroke-width="2"/>'
           + f'<rect x="450" y="90" width="60" height="140" rx="28" fill="{bloc}" stroke="#111" stroke-width="2"/>'
           + t(225, 115, noms[0]) + t(560, 100, noms[1])
           + t(100, 150, "1 : alimentation") + t(100, 180, f"{F:.0f} kg/h") + t(100, 197, f"{P.TF:.0f} °C")
           + t(350, 150, "2") + t(350, 180, f"{e['T_ebu']:.1f} °C")
           + t(620, 30, f"3 : vapeur {V:.0f} kg/h") + t(620, 270, f"4 : concentrat {L:.0f} kg/h")
           + t(225, 300, f"Q1 = {q1:.0f} kW", "#d9480f") + t(630, 165, f"Q2 = {q2:.0f} kW", "#d9480f") + "</svg>")
    st.markdown(f"**Schéma style {logiciel}** (dessiné par le site, valeurs calculées par Python)")
    st.image(svg)
    st.dataframe(pd.DataFrame({
        "Courant": ["1", "2", "3", "4"],
        "T (°C)": [P.TF, e["T_ebu"], e["T_ebu"], e["T_ebu"]],
        "P (kPa)": [101.325, 101.325, e["P_kpa"], e["P_kpa"]],
        "Débit (kg/h)": [F, F, V, L],
        "NaCl (kg/h)": [F * P.xF, F * P.xF, 0, F * P.xF],
        "Eau (kg/h)": [F * (1 - P.xF), F * (1 - P.xF), V, L - F * P.xF],
        "w NaCl": [P.xF, P.xF, 0, P.xF * F / L]}).round(3), hide_index=True)


# ---- Identité : changez le nom ici
NOM = "NaCrys"
SLOGAN = "Sel pur par cristallisation"
# Photo réelle chargée depuis Wikimedia Commons ; un fichier « fond.jpg » à côté d'app.py la remplace
PHOTO_WEB = "https://commons.wikimedia.org/wiki/Special:FilePath/2018-07-14%2045%20Sifto%20Salt%20Mine%2C%20Goderich%20ON%20Canada.jpg?width=1920"


def fond_svg():
    cube = lambda x, y, k: (f'<g transform="translate({x} {y}) scale({k})" stroke="#1b6ca8" stroke-width="1.5" opacity=".45">'
        '<path d="M0-30L26-15L0 0L-26-15z" fill="#fff"/><path d="M-26-15L0 0V30L-26 15z" fill="#a9d4f2"/><path d="M26-15L0 0V30L26 15z" fill="#6fb3e3"/></g>')
    formes = "".join(cube(*v) for v in [(60, 70, 1.3), (330, 40, .6), (210, 190, .8), (370, 300, 1.5), (90, 330, .7)])
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="380"><rect width="420" height="380" fill="#d8ecfa"/>'
            '<circle cx="280" cy="130" r="55" fill="#bfe0f7"/><path d="M0 260Q105 215 210 260T420 260" fill="none" stroke="#8cc4ea" stroke-width="5"/>'
            + formes + "</svg>")


def entete():
    ici = Path(__file__).parent
    local = ici / "fond.jpg"
    if local.exists():
        url = "data:image/jpeg;base64," + b64encode(local.read_bytes()).decode()
    else:
        url = "data:image/svg+xml;base64," + b64encode(fond_svg().encode()).decode()
    taille = "cover" if local.exists() else "420px"
    logo = b64encode((ici / "logo.svg").read_bytes()).decode()
    st.markdown(f"""<style>
.stApp{{background:url("{url}") center/{taille} fixed}}
[data-testid="stMainBlockContainer"]{{background:rgba(255,255,255,.84);border-radius:10px;margin-top:2rem;margin-bottom:2rem;max-width:1200px}}
</style>
<div style="display:flex;align-items:center;gap:14px"><img src="data:image/svg+xml;base64,{logo}" width="60">
<div><div style="font-size:1.9rem;font-weight:700;color:#0b3d66">{NOM}</div><div>{SLOGAN}</div></div></div>""", unsafe_allow_html=True)


LIENS = {
    "📚 Cours en ligne": [
        ("Opérations unitaires fluide/solide, cristallisation (Univ. Béjaïa)", "https://elearning.univ-bejaia.dz/mod/resource/view.php?id=366278"),
        ("Génie des séparations, cristallisation (Univ. El Oued)", "https://archives.univ-eloued.dz/bitstreams/db90b604-c3e9-4f03-bc5a-2b7604696427/download"),
        ("Opérations unitaires 3e année (Univ. Guelma)", "https://dspace.univ-guelma.dz/jspui/bitstream/123456789/15845/1/BAHLOUL%20ABIDA%20OPRATION%20UNITAIRES.pdf"),
        ("Évaporation et cristallisation, plan de module (Univ. Souk Ahras)", "https://univ-soukahras.dz/fr/module/4576"),
    ],
    "📰 Articles et projets": [
        ("Fabrication du sel sous vide, simulation DWSIM (FOSSEE)", "https://dwsim.fossee.in/flowsheeting-project/download/project-file/404"),
        ("Pré-dimensionnement d'une usine de sel par vacuum pan (ITS, résumé)", "https://repository.its.ac.id/100531/"),
        ("Chauffage des évaporateurs : simple et multiples effets (GEA, industriel)", "https://www.gea.com/fr/articles/thermal-separation-heating-options/index.jsp?i=beverage"),
        ("Dessalement : multiple effet et compression de vapeur (article technique)", "https://perso.ens-lyon.fr/timothee.audinet-de-pieuchon/fichiers/LC4_TI_Dessalement_eau_de_mer.pdf"),
    ],
}


def page_articles():
    for titre, liens in LIENS.items():
        st.subheader(titre)
        for nom, url in liens:
            st.markdown(f"- [{nom}]({url})")
    page_galerie()
