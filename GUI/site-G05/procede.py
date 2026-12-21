"""Les 10 étapes du procédé. Valeurs reprises du flowsheet du groupe (10 t/h de sel)."""
import json
from pathlib import Path

CLES = ("nom", "appareil", "entre", "sort", "conditions", "explication", "cours")
ETAPES = [dict(zip(CLES, e)) for e in [
 ("Dissolution", "Dissolveur 36 m³", "Sel brut 11,0 t/h par le haut ; eau 31,8 t/h par le côté ; recycle sur-taille 0,20 t/h", "Saumure brute S1 : 42,8 t/h vers la purification", "Agitation, pression atmosphérique",
  "L'eau dissout le sel brut. Le sel passe de l'état solide à l'état dissous ; les insolubles restent en suspension.", "Dissolution : la saturation limite la concentration (environ 26 % massique de NaCl). Bilan : entrées = sorties."),
 ("Purification", "3 réacteurs de 12 m³", "S1 ; NaOH 32 % 159 kg/h ; coagulant ; HCl 30 % 14 kg/h", "S2 : 43,0 t/h (saumure + Mg(OH)₂)", "Réacteurs agités en série",
  "La soude précipite le magnésium, le coagulant agglomère les fines, l'acide ajuste le pH.", "Précipitation : Mg²⁺ + 2 OH⁻ → Mg(OH)₂(s). Le solide se forme quand le produit ionique dépasse Ks."),
 ("Clarification et filtration", "Décanteur D = 6,1 m + filtre", "S2 : 43,0 t/h", "S3 : 41,2 t/h à 25,6 % ; boue 1772 kg/h par le bas (NaCl perdu 461 kg/h)", "Décantation puis filtration",
  "Les solides lourds tombent au fond du décanteur. Le filtre retient les particules restantes.", "Loi de Stokes : v = g·d²·(ρs − ρl) / 18μ. Surface du décanteur choisie selon la vitesse de chute."),
 ("Évaporation sous vide", "2 effets + MVR", "S3 ; vapeur vive 3,90 t/h vers l'effet 1", "S4 : 38,3 t/h saturée ; V1 0,73 t/h chauffe l'effet 2 ; V2 2,13 t/h vers le MVR", "Effet 1 : 110 °C, 106 kPa. Effet 2 : 85 °C, 43 kPa",
  "La saumure bout et perd de l'eau. La vapeur d'un effet chauffe le suivant, qui est à plus basse pression.", "Q = U·A·ΔT. Multi-effets : économie = eau évaporée / vapeur vive. MVR : la vapeur est recomprimée pour être réutilisée."),
 ("Cristallisation FC", "Cristalliseur 78 m³, échangeur, pompe", "S4 ; vapeur comprimée à 85 °C dans l'échangeur ; filtrat recyclé", "S5 : boue avec 10,1 t/h de cristaux par le bas ; vapeur Vc 26,7 t/h par le haut", "75 °C, 28 kPa ; Q = 16887 kW",
  "La pompe fait circuler la boue dans l'échangeur puis la renvoie au cristalliseur. L'eau s'évapore et NaCl cristallise.", "Sursaturation → nucléation puis croissance. La solubilité de NaCl varie peu avec T : on cristallise par évaporation."),
 ("Centrifugation", "Centrifugeuse, 31 kW", "S5 : boue de sel", "S6 : sel humide 10,4 t/h ; liqueur-mère recyclée ; purge 1,24 t/h", "Force centrifuge",
  "La rotation plaque les cristaux sur un tamis ; le liquide le traverse.", "Accélération ω²r, bien supérieure à g. La purge évite l'accumulation des impuretés."),
 ("Séchage et refroidissement", "Lit fluidisé", "S6 ; air chaud 9 t/h ; air de refroidissement 16 t/h", "S7 : sel sec 10,2 t/h ; air humide", "Chauffage 230 kW ; eau évaporée 222 kg/h",
  "L'air soulève les grains, emporte l'humidité puis refroidit le sel.", "Transfert simultané de chaleur et de matière. Fluidisation : débit d'air au-dessus de la vitesse minimale."),
 ("Criblage", "Tamis vibrant", "S7 : 10,2 t/h", "S8 : 10,00 t/h conforme ; sur-taille 0,20 t/h (2 %) retourne au dissolveur", "Vibration",
  "Le tamis sépare les grains selon leur taille.", "Granulométrie : passant et refus. Le recyclage du refus évite de perdre du produit."),
 ("Dosage des additifs", "Trémie + mélangeur", "S8 ; anti-agglomérant 0,15 kg/h ; KIO₃ 0,30 kg/h", "S9 : 10,00 t/h", "Dosage continu",
  "On ajoute de l'iode (KIO₃) et un anti-agglomérant.", "Dosage proportionnel au débit ; l'homogénéité du mélange est essentielle."),
 ("Emballage", "Ensacheuse", "S9 : 10,00 t/h", "200 sacs/h de 50 kg ; 5 palettes/h", "Atmosphère sèche",
  "Le sel est pesé, ensaché et palettisé.", "Vérification : 10 000 kg/h ÷ 50 kg = 200 sacs/h."),
]]


def page_html():
    modele = Path(__file__).with_name("pfd.html").read_text(encoding="utf-8")
    return modele.replace("__ETAPES__", json.dumps(ETAPES, ensure_ascii=False))


def page_interieur():
    modele = Path(__file__).with_name("interieur.html").read_text(encoding="utf-8")
    return modele.replace("__ETAPES__", json.dumps(ETAPES, ensure_ascii=False))
