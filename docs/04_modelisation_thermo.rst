Modélisation énergétique et thermodynamique
============================================

4.1 Bilan d’énergie
-------------------

Pour un volume de contrôle en régime permanent, en négligeant les variations
d’énergie cinétique et potentielle :

.. math::
   :label: bilan-energie

   \dot Q - \dot W +
   \sum_{\mathrm{entrée}} \dot m h -
   \sum_{\mathrm{sortie}} \dot m h = 0

Les signes de :math:`\dot Q` et :math:`\dot W` doivent être définis de manière
cohérente dans tout le rapport.

4.2 Évaporation et chaleur latente
----------------------------------

La chaleur nécessaire à la vaporisation de l’eau peut être estimée à partir
de la chaleur latente :

.. math::

   \dot Q_{\mathrm{vap}} =
   \dot m_{\mathrm{vap}}\,\lambda(T,P)

où :math:`\lambda` est la différence entre l’enthalpie de la vapeur saturée
et celle du liquide saturé à la pression considérée.

La charge thermique totale doit aussi prendre en compte, lorsque cela est
pertinent, le chauffage sensible de la saumure, les pertes thermiques et
l’élévation du point d’ébullition.

4.3 Évaporation à effets multiples
----------------------------------

Dans un système à effets multiples, la vapeur secondaire d’un effet peut
chauffer l’effet suivant si la différence de température disponible est
suffisante. La pression de fonctionnement diminue généralement d’un effet
au suivant afin de permettre le transfert thermique.

Le transfert thermique d’un échangeur peut être représenté par :

.. math::

   \dot Q = U A \Delta T_{\mathrm{lm}}

avec :math:`U` le coefficient global d’échange, :math:`A` la surface d’échange
et :math:`\Delta T_{\mathrm{lm}}` la différence moyenne logarithmique
de température.

.. warning::

   Le nombre d’effets présenté dans les documents doit être identique au modèle
   réellement simulé. Le script Python actuellement fourni représente deux effets
   et une MVR ; le nombre d’effets DWSIM reste à confirmer.

4.4 Recompression mécanique de vapeur (MVR)
-------------------------------------------

La MVR comprime une vapeur secondaire afin d’augmenter sa pression et sa
température de condensation. Elle peut ensuite être réutilisée comme source
de chaleur. La puissance de compression dépend du débit de vapeur, du rapport
de pression et du rendement isentropique.

Une écriture simplifiée est :

.. math::

   \dot W_{\mathrm{MVR}} =
   \dot m_v (h_2-h_1)

Le modèle réel doit préciser les états thermodynamiques d’entrée et de sortie
du compresseur, les pertes de charge et le rendement retenu.

4.5 Cristallisation et solubilité
---------------------------------

La cristallisation nécessite une solution sursaturée. La sursaturation peut être
définie par un rapport de concentration :

.. math::

   S = \frac{C}{C^*(T)}

où :math:`C` est la concentration réelle et :math:`C^*(T)` la concentration
à saturation à la température considérée. La définition exacte doit être adaptée
aux données de solubilité utilisées.

Le calcul rigoureux nécessite une relation de solubilité du NaCl en fonction
de la température et, si nécessaire, de la composition ionique. Les coefficients
d’activité deviennent importants pour les saumures concentrées. Il faut également
préciser si des sels secondaires ou des hydrates peuvent précipiter.

4.6 Hypothèses et domaine de validité
-------------------------------------

Les hypothèses numériques du script Python sont répertoriées dans la page
:doc:`06_modele_python`. Elles constituent une base de calcul pédagogique.
Elles ne doivent pas être considérées comme des propriétés validées de la saumure
réelle. Les propriétés de l’eau pure calculées avec CoolProp ne décrivent pas,
à elles seules, l’équilibre complet d’une saumure concentrée de NaCl.
