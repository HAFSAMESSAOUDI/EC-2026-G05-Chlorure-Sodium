Description du procédé et schéma fonctionnel
=============================================

2.1 Vue d’ensemble
------------------

Le schéma ci-dessous représente l’architecture préliminaire du modèle Python fourni.
Il sert à expliquer l’enchaînement des opérations ; il ne constitue pas encore
une capture du flowsheet DWSIM final.

.. figure:: _static/schema_procede.svg
   :alt: Schéma conceptuel des dix étapes de production de sel
   :align: center
   :width: 100%

   Schéma conceptuel du procédé en dix étapes, à faire correspondre au flowsheet
   final après validation de la simulation.

2.2 Description des opérations
------------------------------

**Étape 1 — Dissolution et préparation de la saumure**

Le sel brut est mis en contact avec de l’eau afin de dissoudre le chlorure de sodium
et de préparer une saumure. Les matières insolubles et certains sels peu solubles
peuvent rester sous forme solide. Le débit d’eau doit être ajusté pour atteindre
la concentration visée.

**Étape 2 — Purification chimique**

Le modèle Python représente une élimination du magnésium par ajout de soude,
avec formation d’hydroxyde de magnésium selon une réaction simplifiée :

.. math::

   \mathrm{MgCl_2 + 2 NaOH \rightarrow Mg(OH)_2(s) + 2 NaCl}

Un coagulant peut être ajouté pour favoriser l’agglomération des particules.
Le traitement acide éventuel de l’excès de base doit être justifié par la stratégie
réelle de purification et les réactions retenues.

**Étape 3 — Clarification et filtration**

Les solides formés lors de la purification sont séparés de la saumure. Une fraction
de liquide peut être entraînée avec les boues ou perdue lors du lavage du filtre.
Ces pertes doivent être intégrées aux bilans.

**Étape 4 — Évaporation sous vide à effets multiples avec MVR**

La saumure purifiée est concentrée par évaporation. La diminution de la pression
permet de faire bouillir le liquide à une température inférieure à celle
correspondant à la pression atmosphérique. Le script Python actuellement fourni
représente **deux effets d’évaporation et une recompression mécanique de vapeur
(MVR)**. Cette configuration doit être harmonisée avec le nombre d’effets réellement
retenu dans le fichier DWSIM et dans la présentation.

**Étape 5 — Cristallisation à circulation forcée**

La liqueur concentrée est refroidie ou évaporée dans des conditions permettant
la sursaturation et la formation de cristaux. Une pompe assure la circulation
du magma dans le modèle conceptuel. La solubilité du NaCl, la température,
la composition de la liqueur-mère et la purge doivent être décrites avec des
données cohérentes.

**Étape 6 — Centrifugation**

Les cristaux sont séparés de la liqueur-mère. Le gâteau obtenu contient encore
une certaine humidité. Une partie de la liqueur peut être recyclée ou purgée.

**Étape 7 — Séchage et refroidissement**

Le gâteau humide est séché par contact avec un courant d’air chaud, puis refroidi
avant les opérations de finition. Le bilan d’eau évaporée et les besoins thermiques
doivent être calculés.

**Étape 8 — Criblage**

Le sel est classé selon sa granulométrie. Le modèle Python prévoit le recyclage
d’une fraction de sur-taille vers la dissolution. Le taux de recyclage est une
hypothèse à confirmer.

**Étape 9 — Dosage des additifs**

Des additifs peuvent être dosés selon les spécifications du produit final.
Leur nature et leur quantité doivent être conformes au cahier des charges du projet.

**Étape 10 — Conditionnement**

Le produit fini est conditionné. Le modèle Python fourni considère des sacs
de masse nominale fixée dans le script ; cette donnée devra être confirmée.

2.3 Tableau des équipements
---------------------------

.. list-table:: Équipements conceptuels
   :header-rows: 1
   :widths: 12 35 53

   * - Repère
     - Équipement
     - Fonction
   * - E-01
     - Dissolveur
     - Préparation de la saumure à partir du sel brut et de l’eau.
   * - R-01
     - Réacteurs de purification
     - Réaction de précipitation des impuretés dissoutes.
   * - C-01
     - Clarificateur / filtre
     - Séparation des matières solides.
   * - EV-01 / EV-02
     - Évaporateurs
     - Concentration de la saumure en deux effets dans le modèle Python actuel.
   * - MVR-01
     - Compresseur de vapeur
     - Recompression de vapeur pour récupération thermique.
   * - CR-01
     - Cristalliseur
     - Formation des cristaux de NaCl.
   * - CF-01
     - Centrifugeuse
     - Séparation des cristaux et de la liqueur-mère.
   * - SE-01
     - Sécheur / refroidisseur
     - Réduction de l’humidité et refroidissement du sel.
   * - SC-01
     - Crible
     - Classement granulométrique.
   * - PK-01
     - Conditionnement
     - Emballage du produit fini.

Les repères définitifs seront alignés sur ceux du flowsheet DWSIM.
