 Résultats : comparaison entre DWSIM et Python

## 1. Objectif
Vérifier le modèle Python (`nacl.py`) en comparant ses résultats à ceux de la simulation DWSIM d'une unité de production de sel : évaporation sous vide, cristallisation et recompression mécanique de vapeur (MVR).

## 2. Données de base
- Alimentation en saumure : environ 42,8 t/h, à environ 25,7 % massique de NaCl
- Vapeur vive : 3 bar, environ 133,5 °C
- Effet 1 : 110 °C, 106 kPa
- Effet 2 : 85 °C, 43 kPa
- Cristalliseur : 75 °C, 28 kPa
- Production visée : environ 10 t/h de sel

## 3. Comparaison

| Grandeur | DWSIM | Python | Écart relatif |
|---|---|---|---|
| Saumure clarifiée S3 (t/h) | 41,21 | 41,18 | 0,06 % |
| Eau évaporée totale V1 + V2 + Vc (t/h) | 29,54 | 29,52 | 0,07 % |
| Vapeur vive (t/h) | 3,90 | 3,90 | 0,05 % |
| Température du cristalliseur (°C) | 75,0 | 75,0 | 0,00 % |
| Pression du cristalliseur (kPa) | 28,0 | 28,3 | 0,98 % |
| Puissance du compresseur MVR (kW) | 1248 | 1248 | 0,07 % |
| Chaleur fournie au cristalliseur (kW) | 19512 | 19384 | 0,66 % |
| Sel emballé (t/h) | 10,02 | 10,00 | 0,17 % |

Écart relatif (%) = |Python − DWSIM| / |DWSIM| × 100. Il est calculé avant arrondi des valeurs.

## 4. Analyse
**Bilans de matière.** Les écarts sur les débits (saumure, eau évaporée, vapeur vive, sel) restent inférieurs à 0,2 %. Les deux modèles donnent donc des bilans de matière cohérents.

**Énergie.** La puissance du MVR concorde (0,07 %). La chaleur fournie au cristalliseur présente un écart de 0,66 %, et la pression du cristalliseur un écart de 0,98 %. Ces écarts peuvent venir de différences entre les propriétés thermodynamiques utilisées par les deux outils.

**Répartition de l'évaporation (DWSIM).**

| Appareil | Eau évaporée (t/h) |
|---|---|
| Effet 1 | 0,73 |
| Effet 2 | 2,13 |
| Cristalliseur | 26,68 |

- Dans l'effet 1, la vapeur vive sert en grande partie à chauffer la saumure d'environ 60 °C à 110 °C, d'où une évaporation limitée.
- Dans l'effet 2, la baisse de pression et la vapeur de l'effet 1 permettent d'évaporer davantage d'eau.
- Le cristalliseur assure l'essentiel de l'évaporation. Sa vapeur est recomprimée par le MVR puis réutilisée pour le chauffer.

**Indicateurs.**
- Vapeur vive par tonne de sel : 3,90 / 10,02 = 0,39 t/t
- Eau évaporée totale par tonne de vapeur vive : 29,54 / 3,90 = 7,6 t/t. Ce rapport élevé est dû surtout au MVR, qui consomme aussi 1248 kW. Il ne représente pas la seule économie de vapeur des deux effets, qui est de 2,86 / 3,90 = 0,73.

## 5. Limites
- Les énergies négatives des séparateurs DWSIM ne sont pas comparées, car elles ne sont pas exploitables avec le modèle thermodynamique utilisé.
- L'accord entre les deux modèles vérifie leur cohérence, mais ne remplace pas une validation par des données industrielles.

## 6. Conclusion
Tous les écarts relatifs sont inférieurs à 1 %. Le modèle Python reproduit bien la simulation DWSIM dans les conditions étudiées.
