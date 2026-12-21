Reproductibilité et organisation des fichiers
==============================================

12.1 Arborescence du projet
---------------------------

.. code-block:: text

   EC-2026-G05-Chlorure-Sodium/
   ├── DWSIM/
   │   ├── README.md
   │   └── simulation_native.dwxmz       (à ajouter)
   ├── Python/
   │   ├── modele_sel.py
   │   └── requirements.txt
   ├── Resultats/
   │   ├── comparaison.csv
   │   └── figures/                      (à ajouter)
   ├── GUI/
   │   └── README.md
   ├── Presentation/
   │   └── README.md
   └── docs/
       ├── conf.py
       ├── index.rst
       └── ...

12.2 Construction locale de la documentation
--------------------------------------------

Depuis le répertoire racine du projet, sous Windows PowerShell :

.. code-block:: powershell

   py -m venv .venv
   .\.venv\Scripts\python -m pip install -r docs/requirements.txt
   .\.venv\Scripts\python -m sphinx -n -W --keep-going -b html docs docs/_build/html

Ouvrir ensuite ``docs/_build/html/index.html`` dans un navigateur.

12.3 Reproductibilité des calculs
---------------------------------

Pour chaque scénario, archiver :

* le fichier DWSIM natif et la version du logiciel ;
* les composants, les unités et le modèle thermodynamique ;
* les paramètres d’entrée et les conditions opératoires ;
* le script Python et les versions des bibliothèques ;
* les fichiers CSV et les figures générés ;
* les critères de convergence et les contrôles de bilans ;
* la date et l’identifiant de la version utilisée.

12.4 Répartition du travail
---------------------------

La répartition exacte des tâches doit être validée par les membres du groupe.
Les contributions scientifiques, la programmation, la simulation, l’analyse
des résultats et la rédaction doivent être décrites de manière fidèle.

12.5 Validation
---------------

Toute modification scientifique importante, notamment celle des hypothèses,
des modèles thermodynamiques et des résultats, doit être vérifiée par le groupe
et soumise à l’enseignante selon les consignes du module.
