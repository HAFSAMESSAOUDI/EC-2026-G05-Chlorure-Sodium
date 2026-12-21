Bilans de matière
=================

3.1 Principe général
--------------------

Pour une opération en régime permanent, sans accumulation, le bilan massique
global s’écrit :

.. math::
   :label: bilan-masse-global

   \sum \dot m_{\mathrm{entrée}} -
   \sum \dot m_{\mathrm{sortie}} = 0

Pour un constituant :math:`i`, le bilan s’écrit :

.. math::
   :label: bilan-composant

   \sum_j \dot m_{j,\mathrm{entrée}} w_{i,j}
   -
   \sum_k \dot m_{k,\mathrm{sortie}} w_{i,k}
   + \dot m_{i,\mathrm{réaction}} = 0

où :math:`\dot m` désigne le débit massique et :math:`w_i` la fraction massique
du constituant.

3.2 Dissolution
---------------

Pour une alimentation de sel brut, le débit massique de NaCl entrant est :

.. math::

   \dot m_{\mathrm{NaCl,brut}}
   = \dot m_{\mathrm{sel\,brut}}\,w_{\mathrm{NaCl,brut}}

Si un recyclage de sur-taille est présent, le débit de NaCl envoyé au dissolveur
comprend également le débit recyclé. La quantité d’eau est ensuite déterminée
à partir de la concentration cible de la saumure.

3.3 Purification et précipitation
---------------------------------

La réaction simplifiée du magnésium est :

.. math::

   \mathrm{MgCl_2 + 2NaOH \rightarrow Mg(OH)_2 + 2NaCl}

Le bilan stœchiométrique permet d’estimer la quantité théorique de soude.
Un excès éventuel est un paramètre opératoire qui doit être déclaré. Les boues
contiennent les solides précipités ainsi qu’une fraction de saumure entraînée.

3.4 Clarification et filtration
-------------------------------

Le débit de saumure clarifiée est égal au débit entrant diminué des pertes
dans les boues et du liquide de lavage ou de contre-lavage, selon la convention
de calcul choisie. Les pertes en NaCl doivent être calculées à partir de la
composition du liquide entraîné.

3.5 Évaporation
---------------

En négligeant les pertes de soluté dans la vapeur, le NaCl reste principalement
dans la phase liquide :

.. math::

   \dot m_{\mathrm{NaCl,entrée}}
   \simeq \dot m_{\mathrm{NaCl,sortie\,liquide}}

Le bilan d’eau permet d’estimer l’eau évaporée :

.. math::

   \dot m_{\mathrm{eau,entrée}}
   = \dot m_{\mathrm{eau,liquide\,sortie}}
   + \dot m_{\mathrm{vapeur}}

Cette approximation doit être adaptée si le modèle thermodynamique considère
un entraînement de gouttelettes ou d’autres pertes.

3.6 Cristallisation et séparation
---------------------------------

Le bilan global du cristalliseur peut être écrit :

.. math::

   \dot m_{\mathrm{alimentation}}
   = \dot m_{\mathrm{magma\,sortie}}
   + \dot m_{\mathrm{vapeur}}
   + \dot m_{\mathrm{purge}}

Le magma contient des cristaux et une liqueur-mère. La masse de NaCl cristallisée
dépend de la solubilité à la température considérée et de la composition de la
solution. Une simple fraction massique constante de liqueur-mère est une
approximation de calcul ; elle ne remplace pas un calcul d’équilibre solide–liquide.

3.7 Indicateurs de fermeture
----------------------------

L’erreur relative de fermeture d’un bilan global peut être suivie par :

.. math::

   \varepsilon_m =
   \frac{|\dot m_{\mathrm{entrée}}-\dot m_{\mathrm{sortie}}|}
   {\max(\dot m_{\mathrm{entrée}},\dot m_{\mathrm{sortie}})}
   \times 100

Le seuil d’acceptation doit être fixé et justifié pour chaque scénario.
Les bilans doivent être contrôlés séparément pour NaCl, eau et impuretés.
