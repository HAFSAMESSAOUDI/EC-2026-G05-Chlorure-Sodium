# Interface graphique NaCrys — Groupe 05

Le dossier `site-G05/` contient le site Streamlit fourni avec le projet : calculs d'évaporation multi-effets, pages pédagogiques, visualisations, préparation d'une mini-simulation DWSIM à un effet et génération de documents PDF.

## Lancement sous Windows

1. Installer Python 3.10 ou une version compatible avec les dépendances.
2. Ouvrir PowerShell dans `GUI/site-G05/`.
3. Installer les dépendances :

```powershell
python -m pip install -r requirements.txt
```

4. Démarrer le site :

```powershell
python -m streamlit run app.py
```

Le navigateur s'ouvre normalement sur `http://localhost:8501`. On peut aussi double-cliquer sur `lancer.bat`.

## Remarques techniques

- L'application est une application Python/Streamlit : elle ne peut pas être publiée comme un simple site statique GitHub Pages. Il faut un hébergement compatible avec Python/Streamlit.
- Pour la publier sur Streamlit Community Cloud, connecter le compte GitHub, créer une application depuis le dépôt, choisir la branche `main` et le fichier principal `GUI/site-G05/app.py`. Les dépendances sont dans `GUI/site-G05/requirements.txt`. Une fois le déploiement terminé, Streamlit fournit une URL publique.
- `dwsim_auto.py` est un script séparé d'automatisation DWSIM pour Windows. Il nécessite une installation DWSIM compatible et `pythonnet` ; il n'est pas nécessaire pour lancer l'interface Streamlit.
- Les valeurs par défaut de l'interface sont pédagogiques et doivent être remplacées par les données validées du projet.
- La page DWSIM intégrée prépare une mini-simulation à un effet. Elle ne constitue pas à elle seule une simulation complète de cristallisation solide-liquide.
