# Simulation d'un évaporateur simple effet (saumure NaCl)
# Lancer :  python simulation.py      (nécessite : pip install matplotlib)
import matplotlib.pyplot as plt

# ========= 1) MODIFIEZ VOS DONNÉES ICI =========
DONNEES = {
    "F": 1000.0,       # débit d'alimentation (kg/h)
    "xF": 0.10,        # fraction massique NaCl à l'entrée
    "xL": 0.25,        # fraction massique NaCl à la sortie
    "TF": 40.0,        # température d'entrée (°C)
    "T_evap": 70.0,    # température d'ébullition de la saumure (°C)
    "EPE": 7.0,        # élévation du point d'ébullition (K)
}
# ========= 2) APRÈS DWSIM, ÉCRIVEZ SES RÉSULTATS (None = pas encore) =========
DWSIM = {"Vapeur (kg/h)": None, "Concentrat (kg/h)": None, "Puissance (kW)": None}


def simuler(d):
    if not 0 < d["xF"] < d["xL"] <= 0.28:
        raise ValueError("Il faut 0 < xF < xL <= 0,28.")
    T_vap = d["T_evap"] - d["EPE"]
    V = d["F"] * (1 - d["xF"] / d["xL"])
    Q = (d["F"] * 3.6 * (d["T_evap"] - d["TF"]) + V * (2501 - 2.36 * T_vap)) / 3600
    P = 10 ** (8.07131 - 1730.63 / (233.426 + T_vap)) * 0.133322
    return {"Vapeur (kg/h)": V, "Concentrat (kg/h)": d["F"] - V, "Puissance (kW)": Q, "Pression (kPa)": P}


def schema(d, r):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")

    def bloc(x, y, texte, couleur):
        ax.text(x, y, texte, ha="center", va="center", color="white", fontsize=11, bbox=dict(boxstyle="round,pad=.8", fc=couleur))

    def fleche(a, b, texte, pos):
        ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#333"))
        ax.text(*pos, texte, ha="center", fontsize=10)

    bloc(3.5, 2.5, "E-101\nRéchauffeur", "#f08c00")
    bloc(6.5, 2.5, f"V-101\nÉvaporateur\n{r['Pression (kPa)']:.1f} kPa", "#1c7ed6")
    fleche((.3, 2.5), (2.7, 2.5), f"Alimentation\n{d['F']:.0f} kg/h\n{d['TF']:.0f} °C, x={d['xF']:.2f}", (1.4, 2.8))
    fleche((4.3, 2.5), (5.6, 2.5), f"{d['T_evap']:.0f} °C", (4.95, 2.7))
    fleche((6.5, 3.4), (8.6, 4.4), f"Vapeur {r['Vapeur (kg/h)']:.0f} kg/h", (8.6, 4.6))
    fleche((6.5, 1.6), (8.6, .6), f"Concentrat {r['Concentrat (kg/h)']:.0f} kg/h, x={d['xL']:.2f}", (8.2, .2))
    ax.set_title(f"Puissance totale : {r['Puissance (kW)']:.1f} kW")
    return fig


def comparer(r, dwsim):
    return [{"Grandeur": k, "Python": round(r[k], 2), "DWSIM": v, "Écart (%)": round(100 * abs(r[k] - v) / v, 2)}
            for k, v in dwsim.items() if v]


if __name__ == "__main__":
    res = simuler(DONNEES)
    for nom, val in res.items():
        print(f"{nom:20s} {val:10.2f}")
    for ligne in comparer(res, DWSIM):
        print(ligne)
    schema(DONNEES, res).savefig("schema_simulation.png", dpi=150)
    plt.show()
