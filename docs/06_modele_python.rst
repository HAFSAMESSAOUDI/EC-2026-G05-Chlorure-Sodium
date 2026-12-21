Modèle de calcul développé en Python
====================================

6.1 Fichier et architecture
---------------------------

Le fichier fourni pour le projet est ``Python/modele_sel.py``. Il représente
une unité conceptuelle de production de sel organisée en dix étapes :

#. dissolution ;
#. purification ;
#. clarification et filtration ;
#. évaporation sous vide à deux effets avec MVR ;
#. cristallisation à circulation forcée ;
#. centrifugation ;
#. séchage et refroidissement ;
#. criblage et recyclage de la sur-taille ;
#. dosage des additifs ;
#. conditionnement.

Le script utilise des fonctions dédiées aux opérations, des calculs de propriétés
de l’eau via CoolProp, des tableaux de données avec Pandas et des graphiques
avec Matplotlib.

6.2 Dépendances
----------------

Les bibliothèques importées par le script sont :

.. code-block:: text

   numpy
   pandas
   matplotlib
   CoolProp

Installation indicative dans un environnement virtuel :

.. code-block:: powershell

   py -m venv .venv
   .\.venv\Scripts\activate
   python -m pip install --upgrade pip
   python -m pip install numpy pandas matplotlib CoolProp

La version de Python et les versions exactes des bibliothèques devront être
enregistrées dans le fichier de dépendances après validation sur l’ordinateur
du groupe.

6.3 Paramètres actuellement inscrits dans le script
---------------------------------------------------

Les valeurs suivantes sont lues directement dans le script fourni. Elles sont
des **hypothèses de calcul à confirmer**, et non des données DWSIM validées.

.. list-table:: Principales hypothèses présentes dans le code Python
   :header-rows: 1
   :widths: 34 22 44

   * - Paramètre
     - Valeur du script
     - Commentaire
   * - Production cible
     - 10 t/h
     - Débit de sel emballé visé dans le modèle.
   * - Fraction massique initiale de NaCl
     - 0,975
     - Composition supposée du sel brut.
   * - Fraction massique de MgCl2
     - 0,005
     - Composition supposée du sel brut.
   * - Fraction massique de CaSO4
     - 0,010
     - Composition supposée du sel brut.
   * - Concentration cible après dissolution
     - 0,255
     - Fraction massique de NaCl selon le script.
   * - NaCl dans la liqueur-mère saturée
     - 0,275
     - Approximation constante du script.
   * - Purge
     - 0,03
     - Rapport défini dans le code.
   * - Température d’ébullition effet 1
     - 110 °C
     - Hypothèse du script.
   * - Température d’ébullition effet 2
     - 85 °C
     - Hypothèse du script.
   * - Température du cristalliseur
     - 75 °C
     - Hypothèse du script.
   * - Rendement isentropique MVR
     - 0,75
     - Valeur supposée.
   * - Humidité du gâteau centrifugé
     - 0,03
     - Fraction massique supposée.

La composition brute complète et les autres constantes figurent dans le code source.
Elles doivent être examinées avant toute utilisation des résultats comme valeurs
de référence.

6.4 Méthodes de calcul
----------------------

Le script utilise notamment :

* les propriétés de saturation de l’eau et la chaleur latente obtenues par CoolProp ;
* une corrélation simplifiée d’élévation du point d’ébullition ;
* un calcul de compression de vapeur avec rendement isentropique ;
* des bilans massiques simplifiés pour les opérations de préparation et de séparation ;
* des calculs d’équipements basés sur des paramètres de dimensionnement supposés ;
* une boucle de recyclage et un ajustement de la production cible.

6.5 Limites scientifiques à examiner
------------------------------------

Avant la validation du modèle, les points suivants doivent être vérifiés :

* l’emploi des propriétés de l’eau pure pour représenter une saumure concentrée ;
* la corrélation d’élévation du point d’ébullition ;
* les données de solubilité et l’équilibre solide–liquide du NaCl ;
* la cohérence stœchiométrique et chimique de la purification ;
* les pertes de NaCl dans les boues, purges et eaux de lavage ;
* les bilans d’énergie de chaque équipement ;
* les conditions de convergence du recyclage ;
* l’accord du périmètre et des hypothèses avec le modèle DWSIM.

6.6 Lancement
-------------

Depuis le répertoire racine du projet :

.. code-block:: powershell

   python Python/modele_sel.py

Le script est conçu pour produire des fichiers de résultats et un schéma
du procédé dans le répertoire d’exécution. Le lancement doit être testé avec
les dépendances installées. Les sorties obtenues ne seront intégrées à la
documentation qu’après contrôle des bilans et des hypothèses.
