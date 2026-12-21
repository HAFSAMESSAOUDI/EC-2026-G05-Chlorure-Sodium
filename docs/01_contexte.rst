Contexte industriel et objectifs
================================

1.1 Présentation générale
-------------------------

Le chlorure de sodium (NaCl) est un produit minéral largement utilisé dans
l’industrie alimentaire, chimique et dans plusieurs applications de traitement.
La production de sel de haute qualité à partir d’une saumure nécessite généralement
des opérations de préparation, de purification, de concentration, de cristallisation
et de séparation solide–liquide.

Dans une unité de production de sel sous vide, l’évaporation permet de concentrer
la saumure en récupérant la vapeur d’eau. Lorsque plusieurs effets sont associés,
la vapeur produite dans un effet peut servir de fluide chauffant pour un effet
suivant, ce qui réduit en principe la consommation de vapeur vive. La cristallisation
permet ensuite de former des cristaux de NaCl à partir d’une solution suffisamment
concentrée.

1.2 Problématique
-----------------

L’évaporation et la cristallisation sont des opérations énergivores. La conception
et l’analyse d’une unité doivent donc considérer simultanément :

* la fermeture des bilans de matière ;
* les besoins thermiques et électriques ;
* les conditions de température et de pression ;
* la concentration de la saumure et l’équilibre de solubilité ;
* la récupération du produit et les pertes dans les purges et les boues ;
* la cohérence entre les modèles numériques utilisés.

**Problématique de l’étude :** comment représenter une unité de production de sel
par évaporation sous vide et cristallisation, puis analyser ses performances
matière et énergétiques à l’aide de DWSIM et d’un modèle développé en Python ?

1.3 Objectifs
--------------

Les objectifs du projet sont les suivants :

#. Décrire les principales étapes d’une unité de production de NaCl.
#. Établir les bilans de matière des opérations principales.
#. Étudier le principe de l’évaporation sous vide à effets multiples.
#. Décrire le rôle de la cristallisation et de la séparation des cristaux.
#. Construire et documenter un flowsheet sous DWSIM.
#. Développer ou exploiter un modèle de calcul en Python.
#. Comparer les résultats des deux approches sur une base commune.
#. Identifier les paramètres qui influencent la consommation énergétique.

1.4 Périmètre et statut des données
-----------------------------------

Le périmètre conceptuel comprend la préparation de la saumure, sa purification,
la clarification/filtration, l’évaporation, la cristallisation, la centrifugation,
le séchage/refroidissement, le criblage, le dosage des additifs et le conditionnement.

.. list-table:: Statut des informations
   :header-rows: 1
   :widths: 28 72

   * - Catégorie
     - Traitement dans cette version
   * - Sujet et équipe
     - Informations fournies dans le sujet du projet.
   * - Architecture du procédé
     - Architecture préliminaire décrite dans le code Python fourni.
   * - Paramètres numériques Python
     - Hypothèses de calcul présentes dans le script ; à vérifier.
   * - DWSIM
     - Fichier natif, modèle thermodynamique et résultats à intégrer après simulation.
   * - Données industrielles
     - Aucune donnée industrielle certifiée n’est supposée dans cette version.

Les hypothèses doivent être remplacées ou justifiées par les données du sujet,
des références bibliographiques ou les consignes de l’enseignante.
