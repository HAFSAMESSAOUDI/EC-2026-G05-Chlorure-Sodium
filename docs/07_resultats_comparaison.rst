Résultats et comparaison DWSIM / Python
=======================================

7.1 État actuel
---------------

Cette section est préparée pour recevoir les résultats définitifs. Les valeurs
ne sont pas inventées : le fichier de comparaison reste vide jusqu’à l’extraction
des résultats de DWSIM et à l’exécution vérifiée du modèle Python.

7.2 Base commune de comparaison
-------------------------------

La comparaison doit être effectuée avec les mêmes conditions d’alimentation,
la même composition, le même périmètre de procédé et des hypothèses compatibles.
Il faut également vérifier que les deux modèles représentent les mêmes opérations.
Si la cristallisation est calculée hors DWSIM, cette différence doit être signalée.

7.3 Grandeurs à comparer
------------------------

.. list-table:: Indicateurs prévus
   :header-rows: 1
   :widths: 32 33 35

   * - Grandeur
     - Unité possible
     - Vérification
   * - Débit de saumure
     - kg/h ou t/h
     - Conditions d’alimentation et pertes.
   * - Fraction massique NaCl
     - kg/kg ou %
     - Composition des courants.
   * - Eau évaporée
     - kg/h
     - Bilan d’eau des effets.
   * - Charge thermique
     - kW
     - Devoir des évaporateurs et échangeurs.
   * - Puissance MVR
     - kW
     - Puissance du compresseur.
   * - Production de cristaux
     - kg/h ou t/h
     - Bilan solide–liquide.
   * - Humidité du gâteau
     - %
     - Sortie centrifugeuse.
   * - Production de sel emballé
     - kg/h ou t/h
     - Produit final.
   * - Consommation spécifique
     - kWh/t de produit
     - Définir les consommations incluses.

7.4 Tableau de comparaison
--------------------------

Le fichier ``Resultats/comparaison.csv`` est prévu pour recevoir les données
numériques. Il contient les colonnes de comparaison mais aucune valeur calculée
dans cette version.

.. literalinclude:: ../Resultats/comparaison.csv
   :language: text

7.5 Calcul des écarts
---------------------

Pour une grandeur de référence non nulle, l’écart relatif peut être calculé par :

.. math::

   E_{r}(\%) =
   \frac{|X_{\mathrm{DWSIM}}-X_{\mathrm{Python}}|}
   {|X_{\mathrm{DWSIM}}|}\times 100

L’écart absolu est :

.. math::

   E_{a}=|X_{\mathrm{DWSIM}}-X_{\mathrm{Python}}|

Lorsque la valeur de référence est nulle ou très proche de zéro, l’écart relatif
n’est pas adapté ; il faut utiliser un écart absolu ou un indicateur défini
spécifiquement.

7.6 Discussion
--------------

Les écarts éventuels seront discutés en examinant notamment :

* les différences de propriétés thermodynamiques ;
* la représentation de l’électrolyte et de la solubilité ;
* le nombre d’effets et les niveaux de pression ;
* les pertes de charge et les rendements des équipements ;
* les hypothèses sur les purges, les recyclages et l’humidité ;
* les tolérances numériques et les critères de convergence.

Un accord numérique entre deux modèles ne suffit pas à démontrer leur validité
physique. Les résultats doivent aussi être confrontés à des références ou à des
données expérimentales lorsqu’elles sont disponibles.
