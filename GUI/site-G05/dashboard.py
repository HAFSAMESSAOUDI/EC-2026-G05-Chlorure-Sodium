from base64 import b64encode
from pathlib import Path
import pandas as pd
import streamlit as st

ICI = Path(__file__).parent


@st.cache_data
def b64(nom):
    return b64encode((ICI / nom).read_bytes()).decode()


def entete():
    nuit = st.sidebar.toggle("🌙 Mode nuit", key="nuit")
    voile, panneau, carte, texte, champ = (("rgba(10,6,30,.72)", "rgba(20,18,40,.93)", "#27244a", "#f4f1ff", "#343060")
        if nuit else ("rgba(255,255,255,.15)", "rgba(255,255,255,.87)", "#ffffff", "#2a1650", "#ffffff"))
    st.markdown(f"""<style>
.stApp{{background:linear-gradient({voile},{voile}),url("data:image/jpeg;base64,{b64('fond.jpg')}") center/cover fixed}}
[data-testid="stHeader"]{{background:transparent}}
[data-testid="stSidebar"]{{background:{'#140f2e' if nuit else '#4b1d6b'}}}
[data-testid="stSidebar"] h2,[data-testid="stSidebar"] p,[data-testid="stSidebar"] label{{color:#fff}}
[data-testid="stSidebar"] button{{background:#8e2f7c;border:0;justify-content:flex-start}}
[data-testid="stSidebar"] summary{{background:#8e2f7c}}
[data-testid="stSidebar"] input{{color:{texte}}}
[data-testid="stMainBlockContainer"]{{max-width:1300px;margin-top:3rem;padding-top:1rem;background:{panneau};border-radius:12px}}
[data-testid="stMain"] :is(h1,h2,h3,h4,p,li,label,td,th,summary){{color:{texte}}}
[data-testid="stMain"] :is(button,input,[data-baseweb="select"] div,[data-baseweb="input"],[data-testid="stChatInput"] textarea){{background-color:{champ};color:{texte}}}
[data-testid="stBottomBlockContainer"]{{background:transparent}}
[data-testid="stVegaLiteChart"]{{background:#fff;border-radius:8px;padding:6px}}
.bandeau{{display:flex;gap:16px;align-items:center;border-radius:10px;padding:14px 20px;margin-bottom:10px;
background:linear-gradient(90deg,#4b1d6b,#c2378a)}}
.bandeau div,.bandeau p{{color:#fff!important}}
.kpi{{background:{carte};color:{texte};border-radius:10px;padding:10px 14px;border-bottom:5px solid #e0529c;box-shadow:0 1px 5px #0002}}
.kpi b{{font-size:1.6rem;display:block}}
</style><div class="bandeau"><img src="data:image/svg+xml;base64,{b64('logo.svg')}" width="56">
<div><div style="font-size:1.7rem;font-weight:700">NaCrys · SALT-PROCESS SIMULATOR</div>
<div>Évaporation multi-effets et cristallisation du NaCl · Python et DWSIM</div></div></div>""", unsafe_allow_html=True)


def menu(pages, aller):
    st.button("🏠 Dashboard", on_click=aller, args=("home",), key="m_home", width="stretch")
    for cle, icone, titre, _ in pages:
        st.button(f"{icone} {titre}", on_click=aller, args=(cle,), key=f"m_{cle}", width="stretch")


def schema(P, T, Pk):
    n = len(T)
    W = 260 + 130 * n + 270
    t = lambda x, y, s: f'<text x="{x}" y="{y}" text-anchor="middle" font-size="14" font-family="Arial" fill="#0b2a4f">{s}</text>'
    cuve = lambda x, nom: (f'<rect x="{x}" y="80" width="80" height="130" rx="22" fill="#dde6ee" stroke="#456" stroke-width="2"/>'
                           f'<rect x="{x + 4}" y="140" width="72" height="66" rx="16" fill="#3a9bea"/>' + t(x + 40, 130, nom))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 270" width="{W}" height="270"><rect width="{W}" height="270" fill="#fff"/>'
    s += f'<path d="M80 180H{W - 90}" stroke="#1565c0" stroke-width="5" fill="none"/>' + cuve(30, "Saumure") + t(70, 235, f"{P.xF:.0%} NaCl, {P.TF:.0f} °C")
    for i in range(n):
        x = 180 + 130 * i
        s += f'<path d="M{x + 40} 35V80" stroke="#e53935" stroke-width="4"/>' + t(x + 40, 25, "Vapeur") + cuve(x, f"Effet {i + 1}")
        s += t(x + 40, 235, f"{T[i]:.0f} °C") + t(x + 40, 255, f"{Pk[i] / 100:.2f} bar")
    x = 180 + 130 * n
    s += cuve(x + 10, "Cristallis.") + t(x + 50, 235, f"sortie {P.xL:.0%}")
    s += f'<path d="M{W - 130} 215L{W - 75} 140L{W - 20} 215z" fill="#f4f8fb" stroke="#89a" stroke-width="2"/>' + t(W - 75, 235, "Sel")
    return s + "</svg>"


def afficher_dashboard(P, res, psat, latente, aller):
    T, V = res["temperatures_C"], res["V_kg_s"]
    Pk = [psat(t - e) for t, e in zip(T, P.epe)]
    sel = P.F * P.xF
    conc, reste = [], P.F
    for v in V:
        reste -= v
        conc.append(100 * sel / reste)
    energie = res["vapeur_vive_kg_s"] * latente(P.T_vapeur) / 1000
    kpis = [("Sel traité", f"{sel * 3.6:.1f} t/h"), ("Consommation d'énergie", f"{energie / sel:.2f} GJ/t"),
            ("Eau évaporée", f"{res['V_total_kg_s'] * 3.6:.1f} t/h"), ("Économie de vapeur", f"{res['economie_vapeur']:.2f}")]
    for c, (nom, val) in zip(st.columns(4), kpis):
        c.markdown(f"<div class='kpi'>{nom}<b>{val}</b></div>", unsafe_allow_html=True)
    g, d = st.columns([2, 1])
    with g.container(border=True):
        st.markdown("**⚙️ Schéma du procédé**")
        st.image(schema(P, T, Pk), width="stretch")
    with d.container(border=True):
        st.markdown("**📈 Profils de fonctionnement**")
        for onglet, (nom, y) in zip(st.tabs(["T (°C)", "P (kPa)", "NaCl (%)"]), [("T", T), ("P", Pk), ("x", conc)]):
            onglet.line_chart(pd.DataFrame({"Effet": range(1, len(y) + 1), nom: y}), x="Effet", y=nom, height=220)
    a, b, c = st.columns(3)
    with a.container(border=True):
        st.markdown("**📊 Bilans principaux**")
        st.dataframe(pd.DataFrame([["Alimentation (t/h)", P.F * 3.6], ["NaCl initial (%)", P.xF * 100],
                     ["Vapeur vive (t/h)", res["vapeur_vive_kg_s"] * 3.6], ["Chaleur (MW)", energie]],
                     columns=["Paramètre", "Valeur"]).round(2), hide_index=True)
    with b.container(border=True):
        st.markdown("**⚖️ Python / DWSIM**")
        st.write("Saisissez vos résultats DWSIM pour voir les écarts.")
        st.button("Comparer", on_click=aller, args=("comparaison",), key="d_cmp")
    with c.container(border=True):
        st.markdown("**🧊 Vue 3D de l'unité**")
        st.write("Intérieur des 10 appareils, avec entrées et sorties.")
        st.button("Voir en 3D", on_click=aller, args=("interieur",), key="d_3d")
