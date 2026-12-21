import pandas as pd
import streamlit as st
from simulation import simuler, schema, comparer


def afficher_comparaison(d):
    st.subheader("1. Données")
    st.caption("Modifiez-les dans la barre latérale à gauche. Simple effet : la température du dernier effet fixe l'ébullition.")
    st.dataframe(pd.DataFrame(d.items(), columns=["Donnée", "Valeur"]).round(3), hide_index=True)
    try:
        r = simuler(d)
    except (ValueError, ZeroDivisionError) as e:
        st.error(str(e))
        return
    st.subheader("2. Schéma et valeurs finales Python")
    st.pyplot(schema(d, r))
    st.dataframe(pd.DataFrame(r.items(), columns=["Grandeur", "Valeur"]).round(2), hide_index=True)
    st.subheader("3. Comparaison avec DWSIM")
    st.caption("Faites la même simulation dans DWSIM avec les mêmes données, puis saisissez ses résultats (0 = vide).")
    cols = st.columns(3)
    dw = {k: cols[i].number_input(f"{k} DWSIM", min_value=0.0, key=f"c_{k}") for i, k in enumerate(list(r)[:3])}
    lignes = comparer(r, dw)
    if lignes:
        t = pd.DataFrame(lignes)
        st.dataframe(t, hide_index=True)
        st.bar_chart(t, x="Grandeur", y="Écart (%)")
        st.download_button("Télécharger la comparaison (CSV)", t.to_csv(index=False).encode("utf-8-sig"), "comparaison.csv")
