from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st
from simulation_nacl import Inputs, run_simulation

DOSSIER_APP = Path(__file__).resolve().parent


def afficher_nacl():
    st.subheader("Simulation NaCl (code VS Code)")
    if st.button("📷 Afficher / masquer la simulation", key="b_nacl"):
        st.session_state.voir_nacl = not st.session_state.get("voir_nacl", False)
    if not st.session_state.get("voir_nacl"):
        return
    masse, effets, energie = run_simulation(Inputs())
    figures = [("Charge thermique par effet (kW)", list(effets["Effect"]), list(effets["Estimated_duty_kW"])),
               ("Demande d'énergie indicative (kW)", ["Évaporateur", "Séchoir"],
                [energie["Value"].iloc[1], energie["Value"].iloc[3]])]
    for col, (titre, x, y) in zip(st.columns(2), figures):
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(x, y, color=["#8e2f7c", "#e0529c", "#4b7bd6"][:len(x)])
        ax.set_title(titre)
        col.pyplot(fig)
        plt.close(fig)
    for titre, tableau in (("Bilan matière", masse), ("Évaporateur 3 effets", effets), ("Énergie", energie)):
        st.markdown(f"**{titre}**")
        st.dataframe(tableau.round(2), hide_index=True)
    st.download_button("Télécharger le code Python", (DOSSIER_APP / "simulation_nacl.py").read_bytes(), "simulation_nacl.py")
    st.download_button("Télécharger le code MATLAB", (DOSSIER_APP / "simulation_nacl.m").read_bytes(), "simulation_nacl.m")
