
Analyse critique et optimisation
================================

L'objectif de cette partie est d'étudier les possibilités d'amélioration
du procédé de production du chlorure de sodium (NaCl), en considérant
l'évaporation sous vide à multiples effets et la cristallisation.

L'optimisation vise principalement à réduire la consommation énergétique,
tout en maintenant un rendement de récupération satisfaisant et une
qualité de produit conforme aux objectifs de l'étude.

8.1 Objectifs de l'optimisation
-------------------------------

L'optimisation du procédé repose sur trois objectifs principaux :

* Réduire la consommation énergétique de l'unité.
* Améliorer la récupération du chlorure de sodium.
* Maintenir une pureté satisfaisante du produit cristallisé.

Ces objectifs peuvent être contradictoires. Une réduction excessive
de la consommation énergétique peut limiter la concentration de la
saumure ou modifier les conditions de cristallisation. À l'inverse,
une augmentation de la récupération peut entraîner une consommation
énergétique supplémentaire ou favoriser la précipitation d'impuretés.

8.2 Variables de décision
-------------------------

Les principales variables susceptibles d'influencer les performances
du procédé sont présentées ci-dessous.

.. list-table:: Variables de décision
   :header-rows: 1
   :widths: 28 35 37

   * - Variable
     - Unité
     - Influence sur le procédé
   * - Pression de fonctionnement
     - bar ou kPa
     - Influence sur la température d'ébullition.
   * - Température de fonctionnement
     - °C
     - Influence sur l'évaporation et les transferts thermiques.
   * - Nombre d'effets
     - Sans unité
     - Influence sur la réutilisation de la vapeur.
   * - Débit de vapeur chauffante
     - kg/h
     - Influence sur la consommation énergétique.
   * - Débit d'alimentation
     - kg/h
     - Influence sur la capacité de production.
   * - Taux de concentration
     - Sans unité
     - Influence sur la concentration de la saumure.
   * - Conditions de cristallisation
     - °C et concentration
     - Influence sur la formation et la qualité des cristaux.

Les plages de variation de ces paramètres doivent être définies
à partir des données du procédé, des limites des équipements et
des hypothèses retenues dans les simulations.

8.3 Contraintes du procédé
---------------------------

L'optimisation doit respecter les contraintes suivantes :

* Conservation de la matière : les bilans de matière doivent être
  correctement fermés.
* Conservation de l'énergie : les bilans énergétiques doivent être
  cohérents.
* Conditions de pression et de température compatibles avec les
  équipements.
* Respect des limites de fonctionnement des échangeurs thermiques.
* Concentration suffisante de la saumure avant la cristallisation.
* Maintien de la qualité et de la pureté du NaCl produit.
* Éviter la précipitation excessive des sels indésirables.

La cristallisation doit également respecter les conditions
d'équilibre solide-liquide et de sursaturation nécessaires
à la formation des cristaux.

8.4 Critères de performance
---------------------------

Les performances du procédé peuvent être évaluées à partir
des indicateurs suivants.

.. list-table:: Indicateurs de performance
   :header-rows: 1
   :widths: 30 35 35

   * - Critère
     - Expression ou unité
     - Objectif
   * - Consommation énergétique
     - kWh ou kWh/kg de NaCl
     - Minimiser.
   * - Rendement de récupération
     - %
     - Maximiser.
   * - Pureté du NaCl
     - % massique
     - Maximiser ou respecter la spécification.
   * - Production de NaCl
     - kg/h
     - Maximiser selon la capacité de l'unité.
   * - Consommation spécifique de vapeur
     - kg vapeur/kg eau évaporée
     - Minimiser.

Le rendement de récupération du NaCl peut être exprimé par :

.. math::

   R_{NaCl} = \frac{m_{NaCl,\ produit}}{m_{NaCl,\ alimentation}}
   \times 100

La consommation énergétique spécifique peut être calculée par :

.. math::

   E_{sp} = \frac{E_{total}}{m_{NaCl,\ produit}}

où :

* :math:`E_{total}` représente l'énergie consommée sur la période
  considérée ;
* :math:`m_{NaCl,\\ produit}` représente la masse de NaCl récupérée
  sur la même période.

Les unités doivent être cohérentes entre le numérateur et
le dénominateur.

8.5 Méthode d'optimisation
---------------------------

Une démarche progressive peut être appliquée afin d'identifier
les paramètres qui améliorent les performances du procédé.

La méthode proposée comprend les étapes suivantes :

1. Définir un scénario nominal à partir des paramètres de référence.
2. Identifier les variables de décision et leurs plages de variation.
3. Faire varier un paramètre à la fois afin d'étudier son influence.
4. Réaliser plusieurs simulations avec DWSIM et le modèle Python.
5. Comparer les consommations énergétiques, les rendements et
   les puretés obtenues.
6. Identifier les scénarios présentant les meilleurs compromis.
7. Vérifier la cohérence des bilans de matière et d'énergie.

Une analyse de sensibilité peut être réalisée en faisant varier
les paramètres d'entrée autour de leurs valeurs nominales.

Pour une variable d'entrée :math:`X`, la sensibilité d'une grandeur
de sortie :math:`Y` peut être étudiée par :

.. math::

   S_{Y,X} \approx
   \frac{\Delta Y / Y}{\Delta X / X}

Cette expression représente une sensibilité relative approximative,
lorsque les valeurs de référence sont non nulles.

8.6 Comparaison des scénarios
------------------------------

Trois catégories de scénarios peuvent être considérées :

.. list-table:: Scénarios d'étude
   :header-rows: 1
   :widths: 23 37 40

   * - Scénario
     - Description
     - Objectif
   * - Nominal
     - Conditions de fonctionnement de référence du modèle.
     - Établir les performances initiales.
   * - Amélioré 1
     - Modification des conditions de pression et de température.
     - Étudier la réduction de la consommation énergétique.
   * - Amélioré 2
     - Modification des paramètres de concentration et de cristallisation.
     - Étudier l'amélioration de la récupération et de la pureté.

Les résultats numériques doivent être obtenus par simulation.
Le tableau suivant permet de les présenter sans introduire
de valeurs non vérifiées.

.. list-table:: Comparaison des performances
   :header-rows: 1
   :widths: 24 19 19 19 19

   * - Indicateur
     - Nominal
     - Amélioré 1
     - Amélioré 2
     - Unité
   * - Énergie totale
     - À calculer
     - À calculer
     - À calculer
     - kWh
   * - Énergie spécifique
     - À calculer
     - À calculer
     - À calculer
     - kWh/kg NaCl
   * - Récupération du NaCl
     - À calculer
     - À calculer
     - À calculer
     - %
   * - Pureté du NaCl
     - À calculer
     - À calculer
     - À calculer
     - %
   * - Production de NaCl
     - À calculer
     - À calculer
     - À calculer
     - kg/h

La comparaison doit être réalisée avec une alimentation identique
et des hypothèses cohérentes pour tous les scénarios.

8.7 Compromis entre énergie, rendement et pureté
-------------------------------------------------

L'amélioration d'un indicateur peut entraîner la dégradation
d'un autre indicateur.

**Compromis énergétique :**

L'augmentation du nombre d'effets permet de mieux valoriser
la chaleur disponible grâce à la réutilisation de la vapeur.
Cependant, elle peut augmenter les coûts d'investissement,
la complexité de l'installation et les pertes de charge.

**Compromis rendement :**

Une concentration plus importante de la saumure peut favoriser
la récupération du NaCl. Toutefois, elle peut également augmenter
les risques d'entartrage et de précipitation d'autres sels.

**Compromis pureté :**

Les conditions de cristallisation influencent la taille,
la morphologie et la pureté des cristaux. Une séparation
insuffisante de la solution mère peut entraîner la présence
d'impuretés dans le produit final.

Le choix du meilleur scénario doit donc tenir compte simultanément
de la consommation énergétique, du rendement de récupération
et de la qualité du produit.

8.8 Analyse de sensibilité et incertitudes
-------------------------------------------

Les résultats de simulation dépendent de plusieurs paramètres
d'entrée et hypothèses de calcul.

Les principales sources d'incertitude sont :

* Les propriétés thermodynamiques de la saumure.
* Les données de solubilité du NaCl.
* Les coefficients de transfert thermique.
* Les pertes thermiques des équipements.
* Les conditions de pression et de température.
* Les hypothèses relatives à la cristallisation.
* Les approximations numériques utilisées dans le modèle Python.

L'analyse de sensibilité permet d'identifier les paramètres
ayant le plus d'influence sur les résultats.

Il est recommandé de comparer les résultats obtenus lorsque
les paramètres d'entrée varient dans des intervalles réalistes.
Les incertitudes doivent être documentées et ne doivent pas
être confondues avec les écarts numériques entre les deux logiciels.

8.9 Limites du modèle
----------------------

Malgré l'intérêt de la simulation numérique, plusieurs limites
doivent être prises en considération.

**Limites thermodynamiques :**

La représentation des saumures concentrées peut être difficile
en raison des interactions entre les ions et de la variation
des propriétés avec la concentration et la température.

**Limites de la cristallisation :**

La prédiction de la formation des cristaux nécessite des informations
sur la solubilité, la sursaturation, la nucléation et la croissance
cristalline. Une représentation simplifiée de ces phénomènes
peut limiter la précision des résultats.

**Limites énergétiques :**

Les pertes thermiques, l'encrassement des surfaces d'échange
et les variations des coefficients de transfert peuvent ne pas
être entièrement représentés dans les modèles.

**Limites numériques :**

Les résultats dépendent des hypothèses, des méthodes de calcul,
des tolérances de convergence et des données utilisées dans
chaque logiciel.

8.10 Difficultés d'extrapolation industrielle
----------------------------------------------

Le passage d'une simulation numérique à une installation industrielle
nécessite des vérifications supplémentaires.

Les principales difficultés concernent :

* Le dimensionnement réel des évaporateurs et des échangeurs.
* Les pertes de charge dans les conduites et les équipements.
* L'encrassement et l'entartrage des surfaces thermiques.
* La corrosion liée aux saumures concentrées.
* La stabilité du fonctionnement en régime continu.
* La maîtrise de la distribution granulométrique des cristaux.
* Les coûts d'investissement, de maintenance et d'exploitation.
* La disponibilité des données expérimentales pour valider le modèle.

Ainsi, les résultats numériques constituent une base d'étude
et de comparaison. Ils ne remplacent pas une étude de dimensionnement
industriel ni une validation expérimentale à l'échelle pilote.

8.11 Conclusion de l'analyse critique
--------------------------------------

L'analyse critique montre que l'optimisation d'une unité de production
de NaCl par évaporation à multiples effets et cristallisation
nécessite de considérer simultanément les performances énergétiques,
le rendement de récupération et la qualité du produit.

La réutilisation de la vapeur entre les effets constitue une
possibilité importante de réduction de la consommation énergétique.
Cependant, le choix des conditions de fonctionnement doit également
tenir compte des contraintes thermodynamiques, des phénomènes
de cristallisation et des limites des équipements.

La comparaison entre les simulations DWSIM et Python permet
d'étudier la cohérence des résultats et d'identifier les paramètres
qui méritent une analyse plus approfondie.

Une validation expérimentale et une étude technico-économique
restent nécessaires avant toute extrapolation à une installation
industrielle.
