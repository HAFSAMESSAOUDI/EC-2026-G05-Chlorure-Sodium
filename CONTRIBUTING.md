# Contribuer au projet

1. Conserver une copie du fichier DWSIM natif et des données d'entrée.
2. Modifier le modèle Python dans une branche dédiée et décrire les changements.
3. Mettre à jour les pages Sphinx concernées.
4. Ajouter les résultats bruts (CSV), les unités, les hypothèses et les captures vérifiables.
5. Construire la documentation et corriger les avertissements.
6. Faire relire les changements scientifiques par le groupe et l'enseignante.

## Construction locale

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r docs/requirements.txt
.\.venv\Scripts\python -m sphinx -n -W --keep-going -b html docs docs/_build/html
```

Les résultats comparatifs doivent utiliser des conditions d'entrée et un périmètre cohérents. Ne jamais remplacer une valeur manquante par une valeur inventée.
