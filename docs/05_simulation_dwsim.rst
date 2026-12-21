Simulation du procédé avec DWSIM
================================

5.1 Objectif de la simulation
-----------------------------

DWSIM est utilisé pour représenter les opérations du procédé sous forme de
flowsheet, définir les courants de matière et d’énergie, spécifier les
équipements et calculer les états des flux. La simulation doit permettre
d’extraire des résultats reproductibles pour les comparer au modèle Python.

5.2 Informations de configuration à renseigner
-----------------------------------------------

.. list-table:: Fiche de configuration DWSIM
   :header-rows: 1
   :widths: 32 68

   * - Information
     - Valeur définitive
   * - Version de DWSIM
     - À compléter après vérification dans le logiciel.
   * - Fichier natif
     - À déposer dans ``DWSIM/`` (format natif du projet).
   * - Système d’unités
     - À confirmer et à reporter exactement.
   * - Liste des composants
     - À confirmer selon les composants réellement disponibles dans le flowsheet.
   * - Méthode thermodynamique
     - À préciser ; justifier son domaine d’application.
   * - Paramètres binaires / électrolytes
     - À documenter si le modèle en utilise.
   * - Conditions d’alimentation
     - À extraire du flowsheet.
   * - Critères de convergence
     - À documenter.
   * - Modèle de cristallisation
     - À préciser : calcul direct, modèle externe ou bilan simplifié.

5.3 Construction du flowsheet
-----------------------------

Le flowsheet final doit identifier clairement :

* les courants d’alimentation et de produit ;
* les appareils de dissolution et de purification, s’ils sont modélisés ;
* les évaporateurs et leurs niveaux de pression ;
* les échangeurs et les utilités ;
* le compresseur MVR, s’il est inclus ;
* le cristalliseur et le traitement de la phase solide ;
* les séparateurs, purges et recyclages.

Une opération de type flash liquide–vapeur ne représente pas automatiquement
une cristallisation solide–liquide. Si DWSIM ne calcule pas directement la formation
des cristaux dans la configuration retenue, la méthode externe doit être décrite
séparément et les limites doivent être explicitées.

5.4 Résultats à exporter
------------------------

Pour chaque courant pertinent, exporter au minimum :

* débit massique total et débits par constituant ;
* température et pression ;
* fractions massiques ou molaires ;
* état de phase ;
* enthalpie, si disponible.

Pour les équipements énergétiques, relever les devoirs thermiques, les puissances
et les paramètres de fonctionnement. Les unités doivent être conservées et
uniformisées avant la comparaison.

5.5 Captures et preuves de simulation
-------------------------------------

Les captures suivantes seront ajoutées dans ``docs/_static/`` après réception
du fichier et des résultats :

* vue générale du flowsheet DWSIM ;
* fenêtre de propriétés des composants et méthode thermodynamique ;
* spécifications des principaux équipements ;
* résultats des courants principaux ;
* bilans et messages de convergence.

.. note::

   Aucun résultat DWSIM n’est renseigné dans cette version. Les valeurs seront
   ajoutées à partir du fichier de simulation et des captures effectivement vérifiées.
