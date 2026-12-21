# Génère cours_NaCrys.pdf et les graphes (python gen_cours.py ; nécessite matplotlib)
import io, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dataclasses import dataclass, field
from fpdf import FPDF
from extra import E
src = open("app.py", encoding="utf-8").read()
exec(src[src.index("def chaleur_latente"):src.index("# ============================ DOCUMENTS")])
C = ["#d63384", "#1c7ed6", "#2f9e44", "#f08c00", "#7048e8", "#0c8599"]
T = np.linspace(20, 100, 100); X = np.linspace(0, .25, 50)
P0 = Parametres(10, .10, .25, 40, 120, 50, 3, epe_par_defaut(3)); R = resoudre(P0); N = range(1, 7)
RS = [resoudre(Parametres(10, .10, .25, 40, 120, 50, n, epe_par_defaut(n))) for n in N]

def schema(*noms):
    def f(ax):
        ax.axis("off"); k = len(noms)
        for i, n in enumerate(noms):
            y = 1 - (i + .5) / k
            ax.text(.5, y, n, ha="center", va="center", fontsize=12, color="white", bbox=dict(boxstyle="round,pad=.7", fc=C[i % 6]))
            if i < k - 1: ax.annotate("", (.5, y - .7 / k), (.5, y - .3 / k), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#495057"))
    return f

def courbes(x, series, xl, yl, barres=False):
    def f(ax):
        for i, (nom, y) in enumerate(series):
            if barres: ax.bar(x, y, color=C)
            else: ax.plot(x, y, color=C[i], lw=2.5, label=nom)
        ax.set_xlabel(xl); ax.set_ylabel(yl); ax.grid(alpha=.3)
        if not barres and len(series) > 1: ax.legend()
    return f

def zones(ax):
    s = solubilite_nacl(T) * 100
    for bas, haut, c, n in ((s - .8, s, C[1], "stable (dissolution)"), (s, s + .5, C[2], "métastable (croissance)"), (s + .5, s + 1.4, C[0], "labile (nucléation)")):
        ax.fill_between(T, bas, haut, color=c, alpha=.35, label=n)
    ax.plot(T, s, "k"); ax.annotate("évaporation", (60, s[50] + .6), (60, s[50] - .6), arrowprops=dict(arrowstyle="->", lw=2))
    ax.set_xlabel("T (°C)"); ax.set_ylabel("NaCl (% massique)"); ax.legend()

L = np.linspace(0, 2, 200); S = np.linspace(1, 1.05, 80)
bpe = np.interp(X, [0, .05, .1, .15, .2, .25], [0, .8, 1.8, 3.2, 5.1, 7.4])
Psat = [pression_saturation_kpa(t) for t in T]
PAGES = [
("Objectifs et plan", schema("Vaporisation", "Évaporateurs", "Multi-effets et MVR", "Cristallisation", "Procédé du sel"), "Ce cours relie la théorie au procédé de production de sel sous vide : comment on évapore l'eau, comment les cristaux se forment, puis comment on obtient un sel sec et emballé."),
("Les trois états de la matière", schema("Solide : réseau ordonné", "Liquide : molécules mobiles", "Vapeur : molécules éloignées"), "La vaporisation va du liquide à la vapeur et absorbe de l'énergie. La condensation libère la même énergie. La cristallisation fait passer un soluté dissous à l'état solide."),
("Évaporation et ébullition", schema("Évaporation : en surface, à toute température", "Ébullition : dans toute la masse", "Condition : P vapeur = P ambiante"), "En industrie, un évaporateur fonctionne à l'ébullition : le transfert est beaucoup plus rapide qu'en surface."),
("Courbe de chauffage de l'eau", courbes([0, 335, 2592, 2630], [("", [20, 100, 100, 120])], "Chaleur fournie (kJ/kg)", "T (°C)"), "Pour 1 kg d'eau à 1 atm : environ 335 kJ pour chauffer de 20 à 100 °C, puis 2257 kJ pour vaporiser à température constante. La chaleur latente domine largement."),
("Pression de saturation", courbes(T, [("", Psat)], "T (°C)", "P (kPa)"), "Équation d'Antoine : log10 P(mmHg) = 8,07131 - 1730,63 / (233,426 + T). La pression augmente très vite avec la température."),
("Loi de Clausius-Clapeyron", courbes(1000 / (T + 273.15), [("", np.log(Psat))], "1000 / T (1/K)", "ln P"), "ln P est presque linéaire en 1/T. La pente vaut -ΔHvap / R : elle permet d'estimer la chaleur de vaporisation."),
("Chaleur latente", courbes(T, [("", chaleur_latente(T))], "T (°C)", "λ (kJ/kg)"), "Corrélation utilisée : λ = 2501 - 2,36 T. La chaleur latente diminue quand la température augmente."),
("Intérêt du vide", schema("Baisser la pression", "Ébullition à plus basse température", "Plus grand ΔT disponible", "Vapeur réutilisable"), "À 28 kPa l'eau pure bout vers 67 °C. La saumure bout un peu plus haut à cause du sel dissous."),
("Élévation du point d'ébullition", courbes(X * 100, [("", bpe)], "NaCl (% massique)", "EPE (K), valeurs approchées à 1 atm"), "Le sel abaisse la pression de vapeur. L'EPE augmente avec la concentration et réduit le ΔT utile de l'évaporateur."),
("Diagramme de Dühring (approché)", courbes(T, [(f"{int(x*100)} % NaCl", T + d) for x, d in ((0, 0), (.1, 1.8), (.25, 7.4))], "T ébullition de l'eau (°C)", "T de la saumure (°C)"), "Règle de Dühring : à composition fixée, la température d'ébullition de la solution varie presque linéairement avec celle de l'eau. Ici, l'EPE est supposée constante."),
("Transfert de chaleur", courbes(np.linspace(5, 40, 50), [(f"U = {u} W/m².K", 2000e3 / (u * np.linspace(5, 40, 50))) for u in (1000, 2000, 3000)], "ΔT (K)", "Surface A (m²) pour Q = 2000 kW"), "Q = U A ΔT. Une petite différence de température exige une grande surface d'échange."),
("Encrassement", courbes(np.linspace(0, 5e-4, 50), [("", 1 / (1 / 2500 + np.linspace(0, 5e-4, 50)))], "Résistance d'encrassement (m².K/W)", "U (W/m².K)"), "1/U = 1/U propre + Rf. Le tartre et le sel déposés diminuent U. La circulation rapide limite les dépôts."),
("Évaporateur à circulation forcée", schema("Alimentation", "Pompe de circulation", "Échangeur (chauffe sans bouillir)", "Chambre de détente : vapeur", "Concentrat et cristaux"), "La pression dans les tubes empêche l'ébullition sur la surface chaude. La détente a lieu ensuite dans la chambre."),
("Bilans d'un évaporateur", schema("F, xF", "Évaporateur + chaleur S", "Vapeur V (sans sel)", "Concentrat L, xL"), "Masse : F = L + V. Sel : F xF = L xL. Donc V = F (1 - xF / xL). Énergie : S λS = V λV + F cp (T - TF)."),
("Exemple résolu : simple effet", courbes(["F", "L", "V"], [("", [1000, 400, 600])], "Courant", "kg/h", True), "F = 1000 kg/h à 10 %, sortie à 25 %. Sel : 100 kg/h. L = 400 kg/h, V = 600 kg/h. Chaleur latente avec λ = 2300 kJ/kg : environ 383 kW."),
("Principe du multi-effets", schema("Vapeur vive -> effet 1", "Vapeur 1 chauffe l'effet 2", "Vapeur 2 chauffe l'effet 3", "Condenseur sous vide"), "Chaque effet est à une pression plus basse que le précédent. La vapeur produite devient la vapeur de chauffe du suivant."),
("Profil des températures (3 effets)", courbes([1, 2, 3], [("", R["temperatures_C"])], "Effet", "T (°C)", True), "Calcul du modèle du projet : F = 10 kg/s, 10 % vers 25 %, vapeur à 120 °C, dernier effet à 50 °C."),
("Vapeur produite par effet", courbes([1, 2, 3], [("", R["V_kg_s"])], "Effet", "V (kg/s)", True), f"Eau totale évaporée : {R['V_total_kg_s']:.2f} kg/s. Vapeur vive : {R['vapeur_vive_kg_s']:.2f} kg/s. Les bilans d'énergie sont résolus simultanément."),
("Nombre d'effets et vapeur vive", courbes(list(N), [("", [r["vapeur_vive_kg_s"] for r in RS])], "Nombre d'effets", "Vapeur vive (kg/s)"), "Plus d'effets réduit la vapeur consommée, mais le gain diminue et le coût des surfaces augmente."),
("Économie de vapeur", courbes(list(N), [("", [r["economie_vapeur"] for r in RS])], "Nombre d'effets", "kg eau / kg vapeur", True), "Économie = eau évaporée / vapeur vive. L'optimum résulte du compromis entre énergie et investissement."),
("Recompression mécanique (MVR)", schema("Vapeur basse pression", "Compresseur électrique", "Vapeur plus chaude", "Chauffe l'évaporateur"), "La MVR réutilise la chaleur latente de la vapeur. On remplace une grande partie de la vapeur vive par de l'électricité."),
("Cristallisation : principe", schema("Solution", "Sursaturation", "Nucléation", "Croissance", "Cristaux à séparer"), "Un cristal est un solide à structure ordonnée. NaCl cristallise dans un réseau cubique."),
("Solubilité de NaCl", courbes(T, [("", solubilite_nacl(T) * 100)], "T (°C)", "% massique à saturation"), "La courbe est presque plate (26,4 % à 20 °C et 28,1 % à 100 °C, corrélation du projet)."),
("Refroidir ou évaporer ?", courbes(["Refroidir 100 à 20 °C", "Évaporer 20 kg d'eau"], [("", [2.3, 7.8])], "Pour 100 kg de solution saturée à 100 °C", "NaCl cristallisé (kg)", True), "Le refroidissement donne environ 2,3 kg. L'évaporation de 20 kg d'eau donne environ 7,8 kg. C'est pourquoi on cristallise NaCl par évaporation."),
("Zones de sursaturation (schéma)", zones, "S = c / c*. Dans la zone métastable, les cristaux existants grossissent avec peu de nouveaux germes. Au-delà, la nucléation devient massive. Largeurs illustratives."),
("Nucléation et croissance", courbes(S, [("Nucléation", ((S - 1) / .05) ** 5), ("Croissance", (S - 1) / .05)], "Sursaturation S", "Vitesse relative (schéma)"), "La nucléation augmente beaucoup plus vite que la croissance. Une sursaturation modérée favorise de gros cristaux."),
("Bilan de population MSMPR", courbes(L, [(f"Gτ = {g} mm", np.exp(-L / g)) for g in (.15, .25, .35)], "Taille L (mm)", "n(L) / n0"), "Pour un cristalliseur continu parfaitement mélangé : n(L) = n0 exp(-L / Gτ). Un long temps de séjour élargit la population vers les grandes tailles."),
("Distribution massique", courbes(L, [(f"Gτ = {g} mm", (L / g) ** 3 * np.exp(-L / g) / 6) for g in (.1, .15, .2)], "Taille L (mm)", "Fraction massique relative"), "La masse varie comme L³ exp(-L / Gτ). La taille dominante vaut 3 Gτ."),
("Cristalliseur à circulation forcée", schema("Boue en suspension", "Pompe", "Échangeur", "Détente et sursaturation", "Croissance sur les cristaux"), "La suspension dissipe la sursaturation sur les cristaux et réduit l'encrassement."),
("Séparation, séchage, criblage", schema("Centrifugeuse : sel humide", "Lit fluidisé : sel sec", "Tamis : taille conforme", "Sur-taille recyclée", "Additifs et sacs"), "La liqueur-mère retourne au cristalliseur ; une purge limite l'accumulation des impuretés."),
("Exercices corrigés", courbes([15, 20, 25], [("V (kg/h)", [1000 * (1 - .10 / x) for x in (.15, .20, .25)])], "Concentration de sortie (%)", "Eau évaporée (kg/h)"), "F = 1000 kg/h à 10 %. Sortie 15 % : V = 333 kg/h. Sortie 20 % : V = 500 kg/h. Sortie 25 % : V = 600 kg/h."),
("Résumé et références", schema("Vaporiser : fournir λ", "Économiser : effets ou MVR", "Cristalliser : sursaturer", "Contrôler : taille et pureté"), "Mullin, Crystallization, 4e éd., 2001. McCabe, Smith, Harriott, Unit Operations of Chemical Engineering, 7e éd. Geankoplis, Transport Processes and Separation Process Principles, 4e éd. Perry's Chemical Engineers' Handbook, 9e éd."),
]

pdf = FPDF(); pdf.set_auto_page_break(False)
def t(s): return s.replace("->", "→").replace("→", "->").replace("’", "'").replace("Δ", "D").replace("λ", "lambda ").replace("τ", "tau").encode("latin-1", "replace").decode("latin-1")
for i, (titre, dessin, texte) in enumerate(PAGES, 1):
    fig, ax = plt.subplots(figsize=(7.5, 5.6)); dessin(ax); fig.tight_layout()
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=110); plt.close(fig)
    if dessin.__name__ == "zones" or "courbes" in dessin.__qualname__:
        open(f"graphes/{i:02d}.png", "wb").write(b.getvalue())
    pdf.add_page(); pdf.set_fill_color(214, 51, 132); pdf.rect(0, 0, 210, 30, "F")
    pdf.set_text_color(255); pdf.set_font("Helvetica", "B", 18); pdf.set_xy(12, 10); pdf.cell(0, 10, t(f"{i}. {titre}"))
    pdf.image(b, x=35, y=34, w=140)
    formule, plus = E[i - 1]
    fig = plt.figure(figsize=(7.5, .8)); fig.text(.5, .5, formule, ha="center", va="center", fontsize=17, color="#8a1c52")
    f = io.BytesIO(); fig.savefig(f, format="png", dpi=150, facecolor="#fdeaf3"); plt.close(fig)
    pdf.image(f, x=15, y=143, w=180)
    pdf.set_text_color(20); pdf.set_font("Helvetica", "", 12); pdf.set_xy(15, 168)
    pdf.multi_cell(180, 6.5, t(texte) + "\n\n" + t(plus)); assert pdf.get_y() < 280, i
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(15, 283); pdf.cell(180, 6, f"NaCrys - Groupe 05 - page {i}", align="R")
pdf.output("cours_NaCrys.pdf"); print(len(PAGES), "pages")
