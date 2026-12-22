from pathlib import Path

import pandas as pd
import streamlit as st

DOSSIER_APP = Path(__file__).resolve().parent

# Python : sortie de nacl.py ; DWSIM : courants lus dans SEL_DWSIM.dwxmz
VALEURS = [("Saumure brute S1 (t/h)", 42.84, 42.80), ("Saumure purifiée S3 (t/h)", 41.18, 41.20), ("Boue (t/h)", 1.772, 1.77),
    ("Vapeur vive (t/h)", 3.90, 3.90), ("V1 (t/h)", .73, .73), ("V2 (t/h)", 2.13, 2.13), ("Vapeur cristalliseur VC (t/h)", 26.66, 26.68),
    ("Purge (t/h)", 1.24, 1.23), ("Sel humide (t/h)", 10.43, 10.43), ("Refus du crible (t/h)", .20, .20),
    ("Sel emballé (t/h)", 10.00, 10.01), ("Puissance MVR (kW)", 1247.65, 1248.48)]


def afficher_resultats():
    st.subheader("Flowsheet DWSIM")
    st.image(str(DOSSIER_APP / "mes_fichiers" / "flowsheet_dwsim.png"))
    st.subheader("Flowsheet Python")
    st.image(str(DOSSIER_APP / "mes_fichiers" / "flowsheet_python.png"))
    st.subheader("Comparaison Python / DWSIM")
    t = pd.DataFrame(VALEURS, columns=["Grandeur", "Python", "DWSIM"])
    t["Écart (%)"] = (100 * (t.DWSIM - t.Python).abs() / t.Python).round(2)
    st.dataframe(t, hide_index=True, width="stretch")
    st.caption("Valeurs enregistrées de vos deux fichiers : elles ne suivent pas la barre latérale. Les valeurs Python sont arrondies.")
    st.bar_chart(t, x="Grandeur", y="Écart (%)")
    for fichier, nom in (("nacl.py", "Code Python"), ("SEL_DWSIM.dwxmz", "Fichier DWSIM")):
        st.download_button(f"Télécharger : {nom}", (DOSSIER_APP / "mes_fichiers" / fichier).read_bytes(), fichier)
