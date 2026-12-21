# Groupe 05 — Production de sel NaCl

**Sujet :** Ingénierie énergétique d’une unité de production de sel (NaCl) : évaporation sous vide à multiples effets et cristallisation.

**Étudiantes :** ESSARRAR Soukaina ; MAJJOUD Majda  
**Encadrement :** Pr. Hafsa Messaoudi  
**Établissement :** Université Hassan Premier — FST Settat  
**Année universitaire :** 2026–2027

## Documentation Sphinx

La documentation scientifique se trouve dans `docs/`. Elle est rédigée en français et comporte les chapitres sur le procédé, les bilans, la modélisation, DWSIM, Python, les résultats, l'optimisation, la sécurité, les références et la reproductibilité.

### Construire sous Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r docs/requirements.txt
.\.venv\Scripts\python -m sphinx -n -W --keep-going -b html docs docs/_build/html
```

Ouvrir `docs/_build/html/index.html`.

## Site web Streamlit

Le code du site fourni est conservé dans `GUI/site-G05/`. Sous Windows, ouvrir PowerShell dans ce dossier puis exécuter :

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Le site s'ouvre normalement sur `http://localhost:8501`. Le script `dwsim_auto.py` est optionnel et demande DWSIM installé sous Windows ainsi que `pythonnet`. GitHub Pages peut publier la documentation Sphinx statique, mais pas exécuter directement l'application Streamlit.

## Présentation PowerPoint

Le fichier de présentation transmis est conservé dans `Presentation/`. La documentation fournit également un lien de téléchargement. Les emplacements réservés aux captures DWSIM, à la capture du site et aux résultats de comparaison restent à compléter avec les éléments vérifiés.

## État de cette version

Cette version est une documentation complète de travail. Le modèle Python existant a été intégré dans `Python/modele_sel.py`. Les paramètres numériques du script sont identifiés comme hypothèses à confirmer. Le fichier DWSIM natif, ses captures et les résultats comparatifs restent à ajouter après finalisation de la simulation. Le site Streamlit et la présentation fournie ont été intégrés. Aucune valeur DWSIM n'a été inventée.
