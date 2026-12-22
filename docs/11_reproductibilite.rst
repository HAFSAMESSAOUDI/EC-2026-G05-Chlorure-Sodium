
Reproduction du travail
=======================

Cette section décrit les étapes nécessaires pour reproduire l'étude
de l'unité de production de chlorure de sodium (NaCl), depuis
l'ouverture de la simulation DWSIM jusqu'à la génération de la
documentation scientifique avec Sphinx.

Le fichier DWSIM présent dans le dépôt se trouve dans le dossier du site
et sa configuration finale reste à documenter et à valider. Le fichier
de comparaison CSV contient actuellement son en-tête ; les résultats
numériques doivent être ajoutés après vérification.

12.1 Organisation des fichiers
------------------------------

Les principaux fichiers et dossiers utilisés dans le projet sont :

.. code-block:: text

   EC-2026-G05-Chlorure-Sodium/
   |
   |-- DWSIM/
   |   `-- README.md
   |
   |-- Python/
   |   |-- modele_sel.py
   |   `-- README.md
   |
   |-- GUI/
   |   |-- README.md
   |   `-- site-G05/
   |       `-- mes_fichiers/
   |           `-- SEL_DWSIM.dwxmz
   |
   |-- Resultats/
   |   `-- comparaison.csv
   |
   |-- docs/
   |   |-- conf.py
   |   |-- requirements.txt
   |   `-- 11_reproductibilite.rst
   |
   `-- Presentation/

12.2 Environnement logiciel
----------------------------

Les logiciels et bibliothèques nécessaires à la reproduction du projet
sont présentés ci-dessous.

.. list-table:: Environnement logiciel
   :header-rows: 1
   :widths: 25 35 40

   * - Logiciel
     - Version
     - Utilisation
   * - DWSIM
     - À préciser selon la version installée.
     - Simulation du procédé.
   * - Python
     - À confirmer avec ``python --version``.
     - Exécution du modèle numérique.
   * - Streamlit
     - À préciser selon l'environnement installé.
     - Lancement de l'interface graphique.
   * - Sphinx
     - 8.2.3 (version définie dans ``docs/requirements.txt``)
     - Génération de la documentation.
   * - NumPy / SciPy
     - À préciser selon les dépendances utilisées.
     - Calculs numériques.
   * - Matplotlib / Pandas
     - À préciser selon les dépendances utilisées.
     - Graphiques et traitement des résultats.

Les versions réellement installées peuvent être vérifiées avec :

.. code-block:: powershell

   python --version
   python -m pip list

Pour conserver la liste exacte des bibliothèques de l'environnement :

.. code-block:: powershell

   python -m pip freeze > requirements-environnement.txt

12.3 Fichiers et données nécessaires
-------------------------------------

La reproduction nécessite les éléments suivants :

* Le fichier DWSIM ``GUI/site-G05/mes_fichiers/SEL_DWSIM.dwxmz``.
* Le script de calcul ``Python/modele_sel.py``.
* Les fichiers sources de l'interface graphique dans ``GUI/site-G05/``.
* Les données d'entrée et les paramètres du scénario étudié.
* Le fichier de comparaison ``Resultats/comparaison.csv``.
* Les fichiers sources de documentation présents dans ``docs/``.

Les paramètres du scénario doivent être conservés avec leurs unités.
Ils comprennent notamment :

* Le débit d'alimentation de la saumure (kg/h ou kg/s).
* La composition de la saumure (fraction massique ou molaire).
* La température d'alimentation (°C ou K).
* Les pressions de fonctionnement (Pa, bar ou kPa).
* Les paramètres de fonctionnement des effets d'évaporation.
* Les hypothèses relatives à la cristallisation et à la récupération
  du NaCl.

Les valeurs numériques finales doivent être reprises directement
des fichiers de simulation et des scripts utilisés dans le projet.

12.4 Ordre des étapes de reproduction
--------------------------------------

Étape 1 : Ouverture de la simulation DWSIM
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Installer la version de DWSIM utilisée lors de la simulation.
2. Ouvrir DWSIM.
3. Charger le fichier ``GUI/site-G05/mes_fichiers/SEL_DWSIM.dwxmz``.
4. Vérifier les composants, les unités, les conditions d'alimentation
   et les paramètres des équipements.
5. Exécuter le flowsheet et vérifier la convergence.
6. Enregistrer les résultats des courants et des équipements.

Étape 2 : Exécution du modèle Python
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Depuis le répertoire principal du projet, ouvrir PowerShell
ou un terminal et exécuter :

.. code-block:: powershell

   python Python/modele_sel.py

Le programme effectue les calculs numériques définis dans le modèle
Python et permet d'obtenir les résultats du scénario étudié.

Étape 3 : Génération et conservation des résultats
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les résultats obtenus avec DWSIM et Python doivent être enregistrés
avec leurs unités dans le dossier ``Resultats/``.

Le fichier ``Resultats/comparaison.csv`` permet de regrouper
les grandeurs calculées et de comparer les deux approches.

Les colonnes utilisées sont :

* ``scenario`` : scénario étudié.
* ``grandeur`` : variable comparée.
* ``unite`` : unité de la grandeur.
* ``valeur_DWSIM`` : résultat issu de DWSIM.
* ``valeur_Python`` : résultat issu de Python.
* ``ecart_absolu`` : différence absolue.
* ``ecart_relatif_pct`` : différence relative en pourcentage.
* ``reference_et_commentaire`` : origine et commentaire du résultat.

Étape 4 : Lancement de l'interface graphique
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

L'interface graphique est développée avec Streamlit.
Depuis le répertoire principal du projet, lancer :

.. code-block:: powershell

   streamlit run GUI/site-G05/app.py

L'interface permet de renseigner les paramètres du procédé,
d'exécuter les calculs prévus par l'application et de visualiser
les résultats disponibles.

Le fichier ``app.py`` doit correspondre au point d'entrée réel
de l'application. Si son nom ou son emplacement est différent,
adapter la commande au fichier principal présent dans ``GUI/site-G05/``.

Étape 5 : Construction de la documentation Sphinx
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Créer un environnement virtuel :

.. code-block:: powershell

   python -m venv .venv

Installer les dépendances :

.. code-block:: powershell

   .\.venv\Scripts\python -m pip install -r docs/requirements.txt

Construire la documentation HTML :

.. code-block:: powershell

   .\.venv\Scripts\python -m sphinx -n -W --keep-going -b html docs docs/_build/html

Après une construction réussie, ouvrir le fichier :

.. code-block:: text

   docs/_build/html/index.html

12.5 Vérification et comparaison
---------------------------------

Pour garantir la reproductibilité, les vérifications suivantes
doivent être effectuées :

* Vérifier la cohérence des unités dans les deux modèles.
* Vérifier la fermeture des bilans de matière.
* Vérifier la cohérence des bilans énergétiques.
* Comparer les résultats DWSIM et Python pour un même scénario.
* Identifier les écarts numériques et leurs causes possibles.
* Conserver les paramètres et les versions utilisés.

Les résultats doivent être associés au scénario correspondant
et à la version des fichiers ayant servi à les produire.

12.6 Auteurs et répartition du travail
---------------------------------------

Le projet a été réalisé par les deux étudiantes suivantes :

.. list-table:: Équipe du projet
   :header-rows: 1
   :widths: 25 75

   * - Auteur
     - Contribution
   * - ESSARRAR Soukaina
     - Modélisation, simulation, analyse des résultats et documentation :
       préciser les tâches effectivement réalisées.
   * - MAJJOUD Majda
     - Développement Python, interface graphique, comparaison des
       résultats et documentation : préciser les tâches effectivement
       réalisées.

Les contributions indiquées doivent être ajustées selon la répartition
réelle du travail au sein du groupe.

**Encadrement :** Pr. Hafsa Messaoudi.

12.7 Identification de la version finale
-----------------------------------------

Pour identifier précisément la version du projet correspondant
aux résultats présentés, renseigner les informations suivantes :

* Dépôt GitHub :
  https://github.com/HAFSAMESSAOUDI/EC-2026-G05-Chlorure-Sodium

* Branche utilisée : ``main`` (à confirmer).
* Tag de la version finale : à renseigner après création du tag.
* Identifiant du commit : à renseigner avec le hash du commit final.
* Date de la version : à renseigner.

Pour récupérer l'identifiant du commit utilisé :

.. code-block:: powershell

   git rev-parse HEAD

Pour consulter les tags disponibles :

.. code-block:: powershell

   git tag

Pour consulter le dernier commit :

.. code-block:: powershell

   git log -1 --oneline

La version identifiée doit correspondre aux fichiers DWSIM, Python,
GUI et aux résultats présentés dans le rapport et la présentation finale.
