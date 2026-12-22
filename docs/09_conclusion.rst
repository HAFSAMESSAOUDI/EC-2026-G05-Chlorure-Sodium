
Conclusion et perspectives
==========================

9.1 Conclusion générale
-----------------------

Le présent projet a porté sur l'étude et la modélisation d'une
unité de production de chlorure de sodium (NaCl), basée sur
l'évaporation sous vide à multiples effets suivie d'une étape
de cristallisation.

L'objectif principal était d'étudier le fonctionnement du procédé,
d'établir les bilans de matière et d'énergie, de réaliser une
simulation sous DWSIM, de développer un modèle numérique sous Python
et de comparer les résultats obtenus à travers une interface
graphique.

Les différentes étapes du travail ont permis d'aborder les aspects
thermodynamiques, énergétiques et numériques associés à la
concentration d'une saumure et à la récupération du chlorure
de sodium.

9.2 Objectifs du projet
------------------------

Les principaux objectifs du projet peuvent être résumés comme suit :

* Étudier le procédé industriel de production du NaCl par évaporation
  et cristallisation.
* Analyser les transferts de matière et d'énergie au sein de l'unité.
* Construire et exploiter une simulation du procédé avec DWSIM.
* Développer un modèle de calcul numérique avec Python.
* Mettre en place une interface graphique permettant d'exploiter
  les calculs et de visualiser les résultats.
* Comparer les résultats des deux approches de modélisation.

Ces objectifs décrivent le périmètre du travail. Leur niveau
de réalisation et les résultats associés doivent être précisés
après validation des simulations.

9.3 Résultats à présenter
-------------------------

Les résultats quantitatifs doivent être renseignés à partir
des simulations finales et des calculs effectivement vérifiés.

.. list-table:: Synthèse des principaux résultats
   :header-rows: 1
   :widths: 35 35 30

   * - Grandeur
     - Résultat final
     - Unité
   * - Débit d'alimentation
     - À renseigner
     - kg/h
   * - Débit d'eau évaporée
     - À renseigner
     - kg/h
   * - Débit de NaCl récupéré
     - À renseigner
     - kg/h
   * - Consommation énergétique totale
     - À renseigner
     - kW ou kWh
   * - Rendement de récupération du NaCl
     - À renseigner
     - %
   * - Pureté du NaCl obtenu
     - À renseigner
     - %
   * - Écart entre DWSIM et Python
     - À renseigner
     - %

Les résultats doivent être accompagnés des conditions de simulation,
notamment la température, la pression, la composition de la saumure
et les hypothèses retenues.

La comparaison entre DWSIM et Python devra évaluer la cohérence
des deux approches de calcul. Les écarts devront être interprétés
en tenant compte des modèles thermodynamiques, des hypothèses et des
méthodes numériques employés.

9.4 Limites de l'étude
-----------------------

Malgré les travaux réalisés, certaines limites doivent être
prises en considération.

Premièrement, la précision des résultats dépend de la qualité
des données thermodynamiques et des propriétés utilisées pour
représenter la saumure.

Deuxièmement, la modélisation de la cristallisation peut nécessiter
des informations supplémentaires sur la sursaturation, la nucléation,
la croissance cristalline et la séparation solide-liquide.

Troisièmement, les pertes thermiques, l'encrassement des échangeurs
et les variations des conditions de fonctionnement peuvent influencer
les performances réelles de l'installation.

Enfin, les résultats issus de la simulation ne constituent pas
à eux seuls une validation expérimentale du procédé industriel.

9.5 Perspectives d'amélioration
--------------------------------

Plusieurs améliorations réalistes peuvent être envisagées
pour approfondir le travail réalisé.

**1. Amélioration du modèle thermodynamique**

Utiliser des données expérimentales ou bibliographiques fiables
pour mieux représenter les propriétés des saumures concentrées,
notamment la solubilité du NaCl en fonction de la température.

**2. Approfondissement de la cristallisation**

Intégrer une étude plus détaillée de la sursaturation, de la
nucléation et de la croissance des cristaux afin d'améliorer
la prédiction de la qualité du produit.

**3. Optimisation énergétique**

Étudier l'influence du nombre d'effets, des pressions de
fonctionnement et de la récupération de chaleur sur la
consommation énergétique spécifique.

**4. Amélioration de la comparaison DWSIM-Python**

Utiliser exactement les mêmes données d'alimentation, hypothèses,
unités et conditions opératoires dans les deux modèles. Ajouter
des indicateurs d'écart et des contrôles de fermeture des bilans.

**5. Validation expérimentale**

Comparer les résultats numériques à des données expérimentales
ou à des données industrielles fiables afin d'évaluer la précision
et les limites des modèles.

**6. Étude technico-économique**

Évaluer les coûts énergétiques, les coûts d'investissement,
la maintenance et la rentabilité des différentes configurations
du procédé.

9.6 Conclusion finale
----------------------

Ce projet porte sur l'étude d'une chaîne de production du chlorure
de sodium associant évaporation sous vide à multiples effets
et cristallisation, en mobilisant des outils de simulation
et de calcul numérique.

L'utilisation complémentaire de DWSIM et de Python offre une
possibilité d'analyse et de comparaison des performances du procédé.
L'interface graphique facilite également l'exploitation et la
visualisation des calculs.

Après validation et ajout des résultats, cette étude pourra servir
de base à l'amélioration du procédé. Les perspectives proposées visent
à renforcer la précision des modèles, à améliorer l'efficacité
énergétique et à rapprocher davantage la simulation des conditions
réelles de fonctionnement industriel.
