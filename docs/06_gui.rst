Interface graphique NaCrys
==========================

Le site fourni avec le projet est développé en **Python avec Streamlit**. Son code
source est conservé dans ``GUI/site-G05/``. Il s'agit d'une application locale
interactive et non d'un site HTML statique.

Fonctionnalités présentes dans le code fourni
---------------------------------------------

L'application propose notamment les espaces suivants :

* **Accueil** : présentation du projet, visualisation 3D illustrative du réseau
  cristallin et aperçu de courbes.
* **Procédé 10 étapes** et **intérieur des appareils** : vues pédagogiques du
  procédé et des équipements.
* **Cours** : vaporisation, évaporation, cristallisation, équations, courbes et
  support PDF ``cours_NaCrys.pdf``.
* **Calcul** : bilans de matière et d'énergie, températures par effet, débits
  évaporés et résidus des bilans.
* **Simulation Python** : calcul multi-effets paramétrable de 1 à 6 effets,
  sensibilité à la température, comparaison du nombre d'effets et estimation
  pédagogique de la solubilité.
* **Simulation DWSIM** : préparation d'une mini-simulation à un effet, données
  à reporter dans DWSIM et saisie des valeurs DWSIM pour calculer les écarts.
* **Simulation et comparaison** : schéma et comparaison d'un modèle simple effet.
* **Galerie / logiciels** : illustrations et informations complémentaires.
* **Guide, résumé et rapport** : affichage et génération de documents PDF.

Paramètres d'entrée affichés dans la barre latérale
---------------------------------------------------

Les valeurs par défaut sont des exemples pédagogiques ; elles ne sont pas
présentées comme des données industrielles validées.

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Plage affichée
     - Unité
   * - Débit d'alimentation F
     - 0,1 à 1000
     - kg/s
   * - Fraction massique NaCl à l'entrée xF
     - 0,01 à 0,25
     - sans unité
   * - Fraction massique NaCl en sortie xL
     - 0,02 à 0,27
     - sans unité
   * - Température d'alimentation TF
     - 5 à 100
     - °C
   * - Température de vapeur vive
     - 80 à 200
     - °C
   * - Température du dernier effet
     - 30 à 90
     - °C
   * - Nombre d'effets
     - 1 à 6
     - —
   * - EPE par effet
     - 0 à 15
     - K

Les contrôles imposent notamment que ``xL`` soit supérieur à ``xF`` et que
l'écart de température disponible reste positif.

Lancement local sous Windows
----------------------------

Depuis PowerShell, se placer dans le dossier ``GUI/site-G05/`` puis exécuter :

.. code-block:: powershell

   python -m pip install -r requirements.txt
   python -m streamlit run app.py

Le site est normalement accessible à l'adresse locale ``http://localhost:8501``.
Le fichier ``lancer.bat`` permet également de lancer l'application depuis
Windows. Les chemins relatifs du site supposent que le lancement se fait depuis
son propre dossier ; le fichier batch effectue ce changement de dossier.

Limites et distinction avec DWSIM
---------------------------------

* Le site Streamlit exécute ses propres calculs Python ; il ne lance pas DWSIM
  automatiquement pendant une session web.
* La page **Simulation DWSIM** prépare une étude simplifiée à un effet et
  compare trois grandeurs saisies par l'utilisateur : vapeur produite,
  saumure concentrée et puissance thermique.
* Le module ``simulation.py`` utilisé par la page **Simulation et comparaison**
  est également un modèle simplifié à un effet. Il ne faut donc pas présenter
  cette page comme une validation quantitative du modèle multi-effets complet.
* Le script séparé ``dwsim_auto.py`` utilise ``pythonnet`` et l'API .NET de
  DWSIM sous Windows. Il nécessite DWSIM installé et configuré ; il n'est pas
  requis pour démarrer Streamlit.
* Le modèle de solubilité et plusieurs corrélations affichés dans l'interface
  sont des approximations pédagogiques. Ils doivent être vérifiés avant toute
  interprétation industrielle.
* Une application Streamlit nécessite un hébergement exécutant Python. Le
  contenu HTML de la documentation Sphinx peut être publié sur GitHub Pages,
  mais cela ne suffit pas pour héberger cette application.

Captures d'écran et validation
------------------------------

Les captures de l'interface finale seront ajoutées après validation de la
version exécutée. La présentation PowerPoint contient également un emplacement
prévu pour la capture de l'interface ; il n'est pas remplacé ici par une image
fictive.
