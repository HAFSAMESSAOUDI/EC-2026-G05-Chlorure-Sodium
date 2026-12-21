Analyse critique et pistes d’optimisation
==========================================

8.1 Enjeux énergétiques
-----------------------

Les principaux postes à examiner sont l’évaporation, la compression mécanique
de vapeur, le chauffage du cristalliseur et le séchage. La consommation spécifique
doit être calculée en rapportant l’énergie consommée à une base de production
clairement définie, par exemple une tonne de sel emballé.

8.2 Variables de décision
-------------------------

Les variables susceptibles d’être étudiées, sous réserve de faisabilité du modèle,
sont :

* les pressions et températures de chaque effet ;
* la répartition de l’évaporation entre les effets ;
* le débit de vapeur recomprimée et le rapport de compression MVR ;
* la température et le taux de circulation du cristalliseur ;
* le débit de purge de liqueur-mère ;
* l’humidité du gâteau à l’entrée du sécheur ;
* les pertes de produit dans les boues et les recyclages.

8.3 Critères et contraintes
---------------------------

Une étude d’optimisation peut chercher à minimiser la consommation énergétique
tout en respectant des contraintes de production, de pureté, de récupération,
de pression, de température et de fonctionnement des équipements.

.. math::

   \min \; E_{\mathrm{sp}}

sous contraintes de production, de qualité du produit, de bilans matière et énergie
et de limites opératoires. La fonction objectif et les contraintes définitives
seront précisées après validation du modèle.

8.4 Scénarios
-------------

.. list-table:: Scénarios à étudier
   :header-rows: 1

   * - Scénario
     - Description
     - Statut
   * - S0
     - Cas nominal de référence
     - À définir à partir du DWSIM final.
   * - S1
     - Modification des conditions de pression/température
     - À calculer.
   * - S2
     - Modification de la récupération de vapeur / MVR
     - À calculer.
   * - S3
     - Modification de la purge ou du recyclage
     - À calculer.

8.5 Limites et incertitudes
---------------------------

Les conclusions d’optimisation dépendront de la qualité des données d’entrée,
de la représentation thermodynamique, des bilans et de la convergence. Les
résultats ne doivent pas être extrapolés à une installation industrielle sans
validation complémentaire.
