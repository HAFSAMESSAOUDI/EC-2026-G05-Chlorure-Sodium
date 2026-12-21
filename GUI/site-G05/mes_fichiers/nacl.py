"""
Usine de sel sous vide (schema "Typical Vacuum Salt Production Process") - les 10 etapes, une fonction par etape.
 1 Dissolution / saumure      2 Purification (NaOH, coagulant, HCl)   3 Clarification + filtration
 4 Evaporation sous vide (2 effets + MVR)   5 Cristallisation a circulation forcee   6 Centrifugation
 7 Sechage + refroidissement   8 Criblage (sur-taille recyclee)   9 Additifs   10 Conditionnement
Modele : bilans matiere/energie en regime permanent. Les donnees marquees (hyp.) sont des hypotheses a remplacer
par celles de votre sujet. Dependances : pip install CoolProp pandas matplotlib numpy
"""
import os, math
import numpy as np
import pandas as pd
import matplotlib
if os.environ.get("NO_DISPLAY"): matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
import CoolProp.CoolProp as CP

# ====================================================================== DONNEES
P_PROD   = 10.0 * 1000 / 3600          # kg/s de sel emballe vise (10 t/h)
T_AMB    = 25.0 + 273.15               # K
RHO_B    = 1190.0                      # kg/m3 saumure
CP_L, CP_VAP, CP_SALT, CP_AIR = 3.30, 1.9, 0.88, 1.006   # kJ/kg/K
# 1) sel brut (fractions massiques, hyp.)
RAW      = dict(NaCl=0.975, MgCl2=0.005, CaSO4=0.010, insol=0.005, H2O=0.005)
X_DISS   = 0.255                       # fraction NaCl de la saumure en sortie du dissolveur (hyp.)
TAU_DISS = 3600.0                      # s, temps de sejour du dissolveur (hyp.)
# 2) purification (hyp.)
EXC_NAOH, W_NAOH, W_HCL = 0.10, 0.32, 0.30     # exces de soude, titres des solutions
COAG_MGL, TAU_REAC, N_REAC = 3.0, 1200.0, 3    # mg/L, s par reacteur, nb de reacteurs
# 3) clarification / filtration (hyp.)
V_RISE, SLUDGE_SOL, BACKWASH = 1.2, 0.10, 0.005   # m/h, fraction solide de la boue, % filtrat perdu
# 4-5) evaporation / cristallisation
W_SAT    = 0.275                       # NaCl dans la liqueur-mere saturee
PURGE    = 0.03                        # purge liqueur-mere / saumure alimentee
MW_CAKE  = 0.03                        # humidite du gateau de centrifugeuse (fraction massique)
TF       = 60.0 + 273.15               # K, saumure preechauffee
P_STEAM  = 3.0e5                       # Pa, vapeur vive
TB1, TB2, TBC = 110.0 + 273.15, 85.0 + 273.15, 75.0 + 273.15   # K, ebullition effet 1, effet 2, cristalliseur
DT_HX    = 10.0                        # K, DT de l'echangeur externe du cristalliseur
U_EFF, U_HX = 1.8, 1.6                 # kW/m2/K
ETA_MVR  = 0.75
DH_CRIST = 66.7                        # kJ/kg de NaCl cristallise (exothermique)
TAU_CRIST, X_MAGMA, RHO_SL = 9000.0, 0.25, 1300.0   # s, fraction cristaux du magma, kg/m3
DT_CIRC, H_CIRC, ETA_PUMP = 2.0, 8.0, 0.70          # K montee de T, m de HMT, rendement pompe
# 6-10) aval (hyp.)
CENTRI_CAP, CENTRI_KWH = 15.0, 3.0     # t/h de gateau par machine, kWh/t
R_PROD_H2O = 0.0005                    # humidite du sel sec
T_AIR_IN, T_AIR_OUT, T_SALT_DRY, T_SALT_OUT = 120.0 + 273.15, 60.0 + 273.15, 70.0 + 273.15, 35.0 + 273.15
T_AIR_COOL_OUT = 45.0 + 273.15
OVERSIZE = 0.02                        # fraction de sur-taille recyclee a la dissolution
ADD_PPM  = dict(anti_agglomerant=15.0, KIO3=30.0)   # mg/kg de sel
BAG_KG, BAGS_PALLET = 50.0, 40

# ====================================================================== OUTILS
Tsat = lambda P: CP.PropsSI("T", "P", P, "Q", 1, "Water")
Psat = lambda T: CP.PropsSI("P", "T", T, "Q", 1, "Water")
lam  = lambda T: (CP.PropsSI("H", "T", T, "Q", 1, "Water") - CP.PropsSI("H", "T", T, "Q", 0, "Water")) / 1000   # kJ/kg
def epe(T):                             # K, saumure saturee (8,7 K a 1 atm) - correlation simple
    return 8.7 * (T / 373.15) ** 2
def tv(Tb):                             # temperature de vapeur sortant d'un corps qui bout a Tb
    t = Tb
    for _ in range(5): t = Tb - epe(t)
    return t
def mvr(m, Tsuc, Pc):                   # compression isentropique (eta) de m kg/s ; retourne W (kW), q de condensation (kJ/kg)
    P1 = Psat(Tsuc)
    h1 = CP.PropsSI("H", "P", P1, "T", Tsuc + 0.01, "Water"); s1 = CP.PropsSI("S", "P", P1, "T", Tsuc + 0.01, "Water")
    h2 = h1 + (CP.PropsSI("H", "P", Pc, "S", s1, "Water") - h1) / ETA_MVR
    hf = CP.PropsSI("H", "P", Pc, "Q", 0, "Water")
    return m * (h2 - h1) / 1000, (h2 - hf) / 1000

# ====================================================================== ETAPE 1 : dissolution
def etape1(R, O):
    m = {k: R * v for k, v in RAW.items()}
    nacl = m["NaCl"] + O                                   # O = sur-taille recyclee (NaCl pur)
    brine = nacl / X_DISS
    ca_d = min(m["CaSO4"], 0.0005 * brine)                 # CaSO4 dissous (~0,5 g/kg), le reste = solide
    water = brine - nacl - m["MgCl2"] - ca_d               # eau liquide totale
    w_raw = water - m["H2O"]                               # eau brute a ajouter
    solids = m["insol"] + (m["CaSO4"] - ca_d)
    return dict(R=R, O=O, nacl=nacl, MgCl2=m["MgCl2"], ca_d=ca_d, water=water, w_raw=w_raw, solids=solids,
                liquid=brine, vol=brine / RHO_B * TAU_DISS)

# ====================================================================== ETAPE 2 : purification (Mg -> Mg(OH)2)
def etape2(d):
    n_mg = d["MgCl2"] / 95.21                              # kmol/s
    naoh_st = 2 * n_mg * 40.0; naoh = naoh_st * (1 + EXC_NAOH); exc = naoh - naoh_st
    hcl = exc / 40.0 * 36.46
    sol_c, sol_h = naoh / W_NAOH, hcl / W_HCL
    mgoh2 = n_mg * 58.32
    nacl = d["nacl"] + 2 * n_mg * 58.44 + exc / 40.0 * 58.44
    water = d["water"] + (sol_c - naoh) + (sol_h - hcl) + exc / 40.0 * 18.015
    liquid = nacl + water + d["ca_d"]
    coag = COAG_MGL * 1e-6 * 1000 * liquid / RHO_B         # kg/s (mg/L -> kg/m3)
    return dict(naoh_sol=sol_c, hcl_sol=sol_h, coag=coag, mgoh2=mgoh2, nacl=nacl, water=water, liquid=liquid,
                solids=d["solids"] + mgoh2, x=nacl / liquid, vol_reac=liquid / RHO_B * TAU_REAC, n_reac=N_REAC)

# ====================================================================== ETAPE 3 : clarificateur + filtre
def etape3(p):
    sludge = p["solids"] / SLUDGE_SOL
    liq_sl = sludge - p["solids"]                          # saumure entrainee dans la boue
    over = p["liquid"] - liq_sl
    bw = BACKWASH * over
    F = over - bw                                          # saumure purifiee vers l'evaporation
    q_over = over / RHO_B * 3600                           # m3/h
    area = q_over / V_RISE
    return dict(F=F, x=p["x"], sludge=sludge, nacl_loss=(liq_sl + bw) * p["x"], area=area,
                diam=math.sqrt(4 * area / math.pi), bw=bw)

# ====================================================================== ETAPES 4 + 5 : evaporation (2 effets + MVR) et cristallisation
def etape4_5(F, xf):
    p_cake = MW_CAKE / (1 - MW_CAKE)
    C  = F * (xf - PURGE * W_SAT) / (1 + p_cake * W_SAT)   # cristaux (kg/s) : bilan NaCl
    Bc = p_cake * C                                        # saumure emportee par le gateau
    Lp = PURGE * F                                         # purge de liqueur-mere
    F2 = F * xf / W_SAT                                    # saumure saturee en sortie des effets
    V_ef = F - F2                                          # eau evaporee dans les 2 effets
    Vc = (F2 - Bc - Lp) * (1 - W_SAT)                      # eau evaporee dans le cristalliseur
    # ---- etape 4 : bilans d'energie des effets, inconnues [S, V1, V2]
    Ts = Tsat(P_STEAM); Tv1, Tv2 = tv(TB1), tv(TB2)
    lv1, lv2 = lam(Tv1) + CP_VAP * epe(Tv1), lam(Tv2) + CP_VAP * epe(Tv2)
    A = np.array([[lam(Ts), -lv1, 0.0],
                  [0.0, lam(Tv1) + CP_L * (TB2 - TB1), -lv2],
                  [0.0, 1.0, 1.0]])
    b = np.array([F * CP_L * (TB1 - TF), F * CP_L * (TB2 - TB1), V_ef])
    S, V1, V2 = np.linalg.solve(A, b)
    Q1, Q2 = S * lam(Ts), V1 * lam(Tv1)
    # ---- MVR : les vapeurs V2 et Vc sont comprimees pour chauffer l'echangeur externe du cristalliseur
    Tcond = TBC + DT_HX; Pcond = Psat(Tcond); Tvc = tv(TBC)
    W2, q2 = mvr(V2, Tv2, Pcond); Wc, qc = mvr(Vc, Tvc, Pcond)
    Q_mvr = V2 * q2 + Vc * qc
    # ---- etape 5 : bilan du cristalliseur
    Qc = Vc * (lam(Tvc) + CP_VAP * epe(TBC)) + F2 * CP_L * (TBC - TB2) - C * DH_CRIST
    S_c = max(0.0, (Qc - Q_mvr) / lam(Ts)); surplus = max(0.0, Q_mvr - Qc)
    # preechauffage de la saumure par les condensats (echangeur 'HEAT EXCHANGER' du schema)
    Q_ph = F * CP_L * (TF - T_AMB); avail = (V2 + Vc) * 4.18 * (Tcond - (T_AMB + 10))
    # dimensionnement
    m_circ = Qc / (CP_L * DT_CIRC)                         # kg/s de liqueur en circulation forcee
    P_pump = m_circ / RHO_B * 1000 * 9.81 * H_CIRC / ETA_PUMP / 1000   # kW
    vol_cr = C * TAU_CRIST / X_MAGMA / RHO_SL
    return dict(C=C, Bc=Bc, Lp=Lp, F2=F2, V_ef=V_ef, Vc=Vc, V_TOT=V_ef + Vc, S=S, V1=V1, V2=V2, Q1=Q1, Q2=Q2,
                A1=Q1 / (U_EFF * (Ts - TB1)), A2=Q2 / (U_EFF * (Tv1 - TB2)), Tv1=Tv1, Tv2=Tv2, Tvc=Tvc, Ts=Ts,
                P1=Psat(Tv1), P2=Psat(Tv2), Pc=Psat(Tvc), Tcond=Tcond, W_mvr=W2 + Wc, Q_mvr=Q_mvr, Qc=Qc,
                S_c=S_c, surplus=surplus, Q_ph=Q_ph, avail=avail, Ahx=Qc / (U_HX * DT_HX), m_circ=m_circ,
                P_pump=P_pump, vol_cr=vol_cr, lam_s=lam(Ts))

# ====================================================================== ETAPE 6 : centrifugation
def etape6(e):
    cake = e["C"] + e["Bc"]
    return dict(cake=cake, n=math.ceil(cake * 3.6 / CENTRI_CAP), P=cake * 3.6 * CENTRI_KWH, ml_return=e["Bc"])

# ====================================================================== ETAPE 7 : sechage + refroidissement
def etape7(e, c):
    solid_dry = e["C"] + e["Bc"] * W_SAT                   # NaCl sec equivalent
    D = solid_dry / (1 - R_PROD_H2O)                       # sel sec (kg/s)
    w_evap = e["Bc"] * (1 - W_SAT) - D * R_PROD_H2O        # eau evaporee
    Q_dry = w_evap * lam(T_AIR_OUT)                        # kW (latent, hyp. pertes negligees)
    m_air = Q_dry / (CP_AIR * (T_AIR_IN - T_AIR_OUT))
    Q_heat = m_air * CP_AIR * (T_AIR_IN - T_AMB)           # chauffage de l'air
    Q_cool = D * CP_SALT * (T_SALT_DRY - T_SALT_OUT)
    m_air_cool = Q_cool / (CP_AIR * (T_AIR_COOL_OUT - T_AMB))
    return dict(D=D, w_evap=w_evap, Q_dry=Q_dry, m_air=m_air, Q_heat=Q_heat, Q_cool=Q_cool, m_air_cool=m_air_cool)

# ====================================================================== ETAPE 8 : criblage
def etape8(s):
    over = OVERSIZE * s["D"]
    return dict(over=over, ok=s["D"] - over)

# ====================================================================== ETAPE 9 : additifs
def etape9(k):
    add = {n: ppm * 1e-6 * k["ok"] for n, ppm in ADD_PPM.items()}
    return dict(add=add, total=k["ok"] + sum(add.values()))

# ====================================================================== ETAPE 10 : conditionnement
def etape10(a):
    bags = a["total"] / BAG_KG
    return dict(bags_h=bags * 3600, pallets_h=bags * 3600 / BAGS_PALLET, t_h=a["total"] * 3.6)

# ====================================================================== USINE COMPLETE + RECYCLE R-1 (sur-taille) + calage du debit de sel brut
def usine(R, O):
    r = {}
    r["1"] = etape1(R, O); r["2"] = etape2(r["1"]); r["3"] = etape3(r["2"])
    r["45"] = etape4_5(r["3"]["F"], r["3"]["x"]); r["6"] = etape6(r["45"]); r["7"] = etape7(r["45"], r["6"])
    r["8"] = etape8(r["7"]); r["9"] = etape9(r["8"]); r["10"] = etape10(r["9"])
    return r

R, O = P_PROD * 1.05, 0.0
for it in range(1, 200):
    r = usine(R, O)
    R_new = R * P_PROD / r["9"]["total"]; O_new = r["8"]["over"]
    if abs(R_new - R) < 1e-9 and abs(O_new - O) < 1e-9: break
    R, O = 0.5 * R + 0.5 * R_new, 0.5 * O + 0.5 * O_new
r = usine(R, O)
print(f"RECYCLE R-1 (sur-taille) + calage production : converge en {it} iterations\n")

# ====================================================================== VERIFICATIONS
e = r["45"]
chk = {"NaCl (kg/s) evap+crist": (r["3"]["F"] * r["3"]["x"], e["C"] + (e["Bc"] + e["Lp"]) * W_SAT),
       "Eau evaporee": (e["V_TOT"], e["V_ef"] + e["Vc"]),
       "Qc = MVR + appoint - excedent": (e["Qc"], e["Q_mvr"] + e["S_c"] * e["lam_s"] - e["surplus"])}
for k, (a, b) in chk.items(): print(f"  verif. {k:34s}: {a:10.4f} | {b:10.4f}")
assert e["V1"] > 0 and e["V2"] > 0 and e["S"] > 0, "effets : debits negatifs, ajuster TB1/TB2"
print(f"  excedent de chaleur MVR a evacuer au condenseur : {e['surplus']:.0f} kW (le travail du compresseur apporte plus que le besoin)")
print(f"  preechauffage : besoin {e['Q_ph']:.0f} kW | condensats disponibles {e['avail']:.0f} kW\n")

# ====================================================================== RESULTATS PAR ETAPE (t/h, kW)
th = 3.6
d1, d2, d3, d6, d7, d8, d9, d10 = r["1"], r["2"], r["3"], r["6"], r["7"], r["8"], r["9"], r["10"]
rows = [
 ["1 Dissolution", "Sel brut (t/h)", R * th], ["1 Dissolution", "Sur-taille recyclee (t/h)", O * th],
 ["1 Dissolution", "Eau brute (t/h)", d1["w_raw"] * th], ["1 Dissolution", "Saumure (t/h)", d1["liquid"] * th],
 ["1 Dissolution", "Volume dissolveur (m3)", d1["vol"]],
 ["2 Purification", "NaOH 32 % (kg/h)", d2["naoh_sol"] * 3600], ["2 Purification", "Coagulant (kg/h)", d2["coag"] * 3600],
 ["2 Purification", "HCl 30 % (kg/h)", d2["hcl_sol"] * 3600], ["2 Purification", "Mg(OH)2 forme (kg/h)", d2["mgoh2"] * 3600],
 ["2 Purification", "Volume par reacteur (m3) x3", d2["vol_reac"]], ["2 Purification", "NaCl saumure (wt %)", d2["x"] * 100],
 ["3 Clarification", "Boue a eliminer (kg/h)", d3["sludge"] * 3600], ["3 Clarification", "NaCl perdu (kg/h)", d3["nacl_loss"] * 3600],
 ["3 Clarification", "Diametre clarificateur (m)", d3["diam"]], ["3 Clarification", "Saumure purifiee F (t/h)", d3["F"] * th],
 ["4 Evaporation", "Vapeur vive effet 1 (t/h)", e["S"] * th], ["4 Evaporation", "V1 / V2 (t/h)", f"{e['V1']*th:.2f} / {e['V2']*th:.2f}"],
 ["4 Evaporation", "Surface effet 1 / 2 (m2)", f"{e['A1']:.0f} / {e['A2']:.0f}"], ["4 Evaporation", "Travail MVR (kW)", e["W_mvr"]],
 ["5 Cristallisation", "Cristaux (t/h)", e["C"] * th], ["5 Cristallisation", "Eau evaporee Vc (t/h)", e["Vc"] * th],
 ["5 Cristallisation", "Q cristalliseur (kW)", e["Qc"]], ["5 Cristallisation", "Vapeur d'appoint (t/h)", e["S_c"] * th], ["5 Cristallisation", "Excedent MVR au condenseur (kW)", e["surplus"]],
 ["5 Cristallisation", "Surface echangeur ext. (m2)", e["Ahx"]], ["5 Cristallisation", "Pompe de circulation (kW)", e["P_pump"]],
 ["5 Cristallisation", "Volume cristalliseur (m3)", e["vol_cr"]], ["5 Cristallisation", "Purge liqueur-mere (t/h)", e["Lp"] * th],
 ["6 Centrifugation", "Gateau humide (t/h)", d6["cake"] * th], ["6 Centrifugation", "Nb de machines", d6["n"]], ["6 Centrifugation", "Puissance (kW)", d6["P"]],
 ["7 Sechage", "Eau evaporee (kg/h)", d7["w_evap"] * 3600], ["7 Sechage", "Air chaud (t/h)", d7["m_air"] * th],
 ["7 Sechage", "Chauffage air (kW)", d7["Q_heat"]], ["7 Refroidissement", "Air de refroidissement (t/h)", d7["m_air_cool"] * th],
 ["8 Criblage", "Sel conforme (t/h)", d8["ok"] * th], ["8 Criblage", "Sur-taille recyclee (t/h)", d8["over"] * th],
 ["9 Additifs", "Anti-agglomerant (kg/h)", d9["add"]["anti_agglomerant"] * 3600], ["9 Additifs", "KIO3 (kg/h)", d9["add"]["KIO3"] * 3600],
 ["10 Conditionnement", "Produit emballe (t/h)", d10["t_h"]], ["10 Conditionnement", "Sacs de 50 kg / h", d10["bags_h"]],
 ["10 Conditionnement", "Palettes / h", d10["pallets_h"]]]
df = pd.DataFrame(rows, columns=["Etape", "Grandeur", "Valeur"])
pd.set_option("display.width", 140); pd.set_option("display.max_rows", 200)
print(df.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

q_th = (e["S"] + e["S_c"]) * e["lam_s"]
print(f"\nBILAN ENERGIE : vapeur totale = {(e['S']+e['S_c'])*th:.2f} t/h ({(e['S']+e['S_c'])*th/(P_PROD*th):.3f} t/t sel) | "
      f"chaleur = {q_th/(P_PROD*th):.0f} kWh_th/t | electricite MVR = {e['W_mvr']/(P_PROD*th):.0f} kWh/t | "
      f"pompe + centrifugeuse = {(e['P_pump']+d6['P'])/(P_PROD*th):.0f} kWh/t | chauffage air sechoir = {d7['Q_heat']/(P_PROD*th):.0f} kWh/t")
df.to_csv("sel_usine_10_etapes.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")

# ====================================================================== SCHEMA (style DWSIM, matplotlib)
BLEU, LIGNE, ORANGE, TXT, VERT = "#1E90FF", "#2A6CB0", "#E8854A", "#1F4E79", "#2E8B2E"
fig, ax = plt.subplots(figsize=(24, 9.5))
ax.set_xlim(0, 2200); ax.set_ylim(760, 80); ax.set_aspect("equal"); ax.axis("off")
fig.suptitle("Typical Vacuum Salt Production Process - reproduction Python (10 etapes)", fontsize=14, weight="bold", color=TXT)

def ligne(pts, color=LIGNE, ls="-", lw=1.4): ax.plot(*zip(*pts), color=color, ls=ls, lw=lw, solid_capstyle="round", zorder=2)
def noeud(x, y, d="right", color=BLEU):
    dx, dy = {"right": (1, 0), "left": (-1, 0), "down": (0, 1), "up": (0, -1)}[d]
    ax.annotate("", xy=(x + 10 * dx, y + 10 * dy), xytext=(x - 10 * dx, y - 10 * dy),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.2, mutation_scale=11), zorder=4)
def txt(x, y, t, size=7.5, color=TXT, weight="normal"): ax.text(x, y, t, ha="center", va="center", fontsize=size, color=color, weight=weight, zorder=5)
def info(x, y, lines, size=6.8):
    for k, t in enumerate(lines): txt(x, y + 13 * k, t, size, "#555555" if k else TXT)
def cuve(cx, cy, w=70, h=110, cone=True):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc="#D5DEE8", ec="#34495E", lw=1.5, zorder=3))
    ax.add_patch(Polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + 8, cy - h / 2 - 14), (cx - 8, cy - h / 2 - 14)], fc="#9FB4C7", ec="#34495E", lw=1.5, zorder=3))
    if cone: ax.add_patch(Polygon([(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2), (cx + 8, cy + h / 2 + 30), (cx - 8, cy + h / 2 + 30)], fc="#9FB4C7", ec="#34495E", lw=1.5, zorder=3))
def echangeur(cx, cy, w=70, vertical=False):
    if vertical:
        ax.add_patch(Rectangle((cx - 14, cy - w / 2), 28, w, fc="#BDE3F5", ec="#1F4E79", lw=1.2, zorder=3))
        for yy in (cy - w / 2, cy + w / 2 - 8): ax.add_patch(Rectangle((cx - 16, yy), 32, 8, fc="#2F5F8F", ec="#1F4E79", zorder=4))
        t = np.linspace(0, 6 * np.pi, 100); ax.plot(cx + 8 * np.sin(t), cy - w / 2 + 12 + (w - 24) * t / t[-1], color="#1F4E79", lw=1.1, zorder=4)
    else:
        ax.add_patch(Rectangle((cx - w / 2, cy - 14), w, 28, fc="#BDE3F5", ec="#1F4E79", lw=1.2, zorder=3))
        for xx in (cx - w / 2, cx + w / 2 - 8): ax.add_patch(Rectangle((xx, cy - 16), 8, 32, fc="#2F5F8F", ec="#1F4E79", zorder=4))
        t = np.linspace(0, 6 * np.pi, 100); ax.plot(cx - w / 2 + 12 + (w - 24) * t / t[-1], cy + 7 * np.sin(t), color="#1F4E79", lw=1.1, zorder=4)
def pompe(cx, cy):
    ax.add_patch(Rectangle((cx - 22, cy + 3), 44, 12, fc="#7FB2E5", ec="#1F4E79", zorder=3))
    ax.add_patch(Circle((cx - 4, cy), 12, fc="#3A8DDE", ec="#1F4E79", lw=1.5, zorder=4))

Y = 455                                                        # ligne principale
XS = [110, 340, 590, 870, 1180, 1400, 1600, 1780, 1930, 2080]
TITRES = ["Brine Source /\nSalt Dissolution", "Brine\nPurification", "Clarification\nand Filtration", "Vacuum\nEvaporation",
          "Forced Circulation\nCrystallization", "Centrifugal\nSeparation", "Drying and\nCooling", "Screening", "Additive Dosing", "Packaging"]
for i, (x, t) in enumerate(zip(XS, TITRES)):
    ax.add_patch(Circle((x, 118), 13, fc="#1F4E79", ec="#1F4E79", zorder=4)); txt(x, 118, str(i + 1), 9, "white", "bold"); txt(x, 150, t, 8.5, TXT, "bold")

# ---- 1 dissolveur
cuve(XS[0], 420, 80, 100, False); ligne([(30, 380), (70, 380)]); noeud(30, 380); txt(30, 360, "EAU BRUTE", 6.8)
ligne([(XS[0], 250), (XS[0], 358)]); noeud(XS[0], 290, "down"); txt(XS[0], 235, "SEL BRUT (+ recycle sur-taille)", 7)
# ---- 2 reacteurs (3) + dosages
for k, dx in enumerate((-70, 0, 70)): cuve(XS[1] + dx, 430, 50, 90, False)
for k, (dx, nom) in enumerate(zip((-70, 0, 70), ("NaOH", "Coagulant", "HCl"))):
    ligne([(XS[1] + dx, 215), (XS[1] + dx, 350)], color=ORANGE); noeud(XS[1] + dx, 290, "down", ORANGE); txt(XS[1] + dx, 200, nom, 7)
# ---- 3 clarificateur + filtre
cuve(XS[2] - 30, 420, 90, 90, True); ax.add_patch(Rectangle((XS[2] + 50, 395), 40, 70, fc="#BDE3F5", ec="#1F4E79", lw=1.2, zorder=3))
ligne([(XS[2] - 30, 505), (XS[2] - 30, 570)]); noeud(XS[2] - 30, 560, "down"); txt(XS[2] - 30, 585, "BOUE", 7)
# ---- 4 effets + MVR
for cx in (800, 950):
    cuve(cx, 420, 56, 100, True); echangeur(cx - 55, 430, 44, True)
    ligne([(cx - 41, 430), (cx - 28, 430)], lw=1.0, ls="--")
ax.add_patch(Circle((1010, 268), 16, fc="#7FB2E5", ec="#1F4E79", lw=1.5, zorder=4)); txt(1010, 240, "MVR", 8)
# ---- 5 cristalliseur + echangeur externe + pompe
cuve(XS[4], 420, 80, 110, True); echangeur(1260, 430, 70, True); pompe(1180, 545)
for k in range(8): ax.add_patch(Circle((XS[4] - 28 + 8 * k, 455 - 6 * (k % 2)), 3, fc="white", ec="#34495E", lw=0.6, zorder=4))
# ---- 6 centrifugeuse
ax.add_patch(Rectangle((XS[5] - 50, 430), 100, 50, fc="#9FB4C7", ec="#34495E", lw=1.5, zorder=3)); ax.add_patch(Circle((XS[5], 455), 17, fc="#D5DEE8", ec="#34495E", lw=1.5, zorder=4))
# ---- 7 secheur / refroidisseur
ax.add_patch(Rectangle((XS[6] - 70, 435), 140, 40, fc="#D5DEE8", ec="#34495E", lw=1.5, zorder=3))
for xx in np.linspace(XS[6] - 60, XS[6] + 60, 9): ax.plot([xx, xx], [438, 472], color="#34495E", lw=0.8, zorder=4)
ligne([(XS[6] - 30, 380), (XS[6] - 30, 433)], color=ORANGE); noeud(XS[6] - 30, 410, "down", ORANGE); txt(XS[6] - 30, 365, "AIR CHAUD", 6.8)
ligne([(XS[6] + 30, 433), (XS[6] + 30, 380)], color=ORANGE); noeud(XS[6] + 30, 405, "up", ORANGE); txt(XS[6] + 30, 350, "AIR HUMIDE", 6.8)
# ---- 8 crible
ax.add_patch(Polygon([(XS[7] - 40, 445), (XS[7] + 40, 425), (XS[7] + 40, 465), (XS[7] - 40, 485)], fc="#D5DEE8", ec="#34495E", lw=1.5, zorder=3))
# ---- 9 additifs
ax.add_patch(Rectangle((XS[8] - 22, 330), 44, 50, fc="#D5DEE8", ec="#34495E", lw=1.5, zorder=3)); ligne([(XS[8], 380), (XS[8], 440)], color=ORANGE); noeud(XS[8], 415, "down", ORANGE)
ax.add_patch(Circle((XS[8], 455), 14, fc="#BDE3F5", ec="#1F4E79", lw=1.2, zorder=4)); txt(XS[8], 318, "TREMIE ADDITIFS", 6.8)
# ---- 10 sac
ax.add_patch(Rectangle((XS[9] - 28, 425), 56, 70, fc="#F4F1EA", ec="#34495E", lw=1.5, zorder=3)); txt(XS[9], 460, "NaCl\n50 kg", 7)

# ---- flux principaux (ligne Y) + etiquettes
liens = [(150, 305, "SAUMURE BRUTE", f"{d1['liquid']*th:.1f} t/h"), (375, 540, "SAUMURE + Mg(OH)2", f"{d2['liquid']*th:.1f} t/h"),
         (630, 745, "SAUMURE PURIFIEE", f"F={d3['F']*th:.1f} t/h  x={d3['x']*100:.1f} %"), (980, 1135, "SAUMURE SATUREE", f"F2={e['F2']*th:.1f} t/h"),
         (1225, 1345, "BOUE DE SEL", f"cristaux {e['C']*th:.1f} t/h"), (1450, 1525, "SEL HUMIDE", f"{d6['cake']*th:.1f} t/h"),
         (1670, 1735, "SEL SEC", f"{d7['D']*th:.1f} t/h"), (1820, 1900, "SEL CRIBLE", f"{d8['ok']*th:.2f} t/h"), (1955, 2045, "SEL + ADD.", f"{d9['total']*th:.2f} t/h")]
tab = []
for k, (x0, x1, nom, v) in enumerate(liens):
    ligne([(x0, Y), (x1, Y)]); noeud(x1 - 12, Y)
    ax.text((x0 + x1) / 2, Y - 13, f"S{k+1}", ha="center", va="center", fontsize=6.5, color=TXT, zorder=6,
            bbox=dict(fc="white", ec=LIGNE, boxstyle="round,pad=0.15", lw=0.6))
    tab.append(f"S{k+1}  {nom} : {v}")
ax.text(25, 560, "Flux principaux\n" + "\n".join(tab), fontsize=7, va="top", ha="left", color=TXT,
        bbox=dict(fc="white", ec="#999999", boxstyle="round,pad=0.4"))
ligne([(2108, Y), (2170, Y)]); noeud(2170, Y); txt(2150, Y - 14, "EMBALLE", 6.5)
# vapeurs / MVR / vapeur vive (section 4-5)
ligne([(740, 405), (740, 330)], color=ORANGE); ligne([(740, 330), (740, 300)], color=ORANGE); noeud(740, 330, "down", ORANGE)
txt(740, 285, "VAPEUR VIVE", 7); txt(740, 272, f"{e['S']*th:.2f} t/h", 6.3, "#555555")
ligne([(800, 340), (800, 315), (895, 315), (895, 407)]); noeud(850, 315); txt(848, 302, f"V1 {e['V1']*th:.2f} t/h", 6.3, "#555555")
ligne([(950, 340), (950, 268), (994, 268)]); noeud(975, 268); txt(950, 255, f"V2 {e['V2']*th:.2f}", 6.3, "#555555")
ligne([(XS[4], 335), (XS[4], 268), (1026, 268)]); noeud(1100, 268, "left"); txt(1100, 255, f"Vc {e['Vc']*th:.1f} t/h (a l'evaporation)", 6.3, "#555555")
ligne([(1010, 284), (1010, 310), (1290, 310), (1290, 415), (1276, 415)], color=ORANGE); noeud(1100, 310, "right", ORANGE)
txt(1100, 324, f"vapeur comprimee {e['Tcond']-273.15:.0f} C", 6.3, "#555555")
ligne([(1260, 395), (1260, 372), (1218, 372)]); noeud(1240, 372, "left")                     # retour de la liqueur chaude
ligne([(XS[4], 505), (XS[4], 533)]); ligne([(1190, 545), (1260, 545), (1260, 465)]); noeud(1225, 545)   # pompe -> echangeur
txt(1110, 565, "POMPE DE CIRC.", 6.5)
ligne([(1400, 480), (1400, 585), (1200, 585), (1200, 562)], color=ORANGE, ls=(0, (2, 3)), lw=1.1)       # filtrat recycle
txt(1300, 598, "FILTRAT (liqueur-mere) recycle", 6.5)
ligne([(1400, 585), (1400, 640), (1480, 640)]); noeud(1480, 640); txt(1440, 656, f"PURGE {e['Lp']*th:.2f} t/h", 6.8)
# recycle R-1 : sur-taille -> dissolveur
ligne([(XS[7], 485), (XS[7], 735), (12, 735), (12, 420), (70, 420)], color=ORANGE, ls=(0, (2, 3)), lw=1.2); noeud(XS[7], 560, "up", ORANGE); noeud(60, 420, "right", ORANGE)
ax.add_patch(Circle((900, 735), 13, fc="#7CE07C", ec=VERT, lw=1.5, zorder=4)); txt(900, 735, "R", 9, "#1E5E1E", "bold"); txt(900, 715, f"R-1 sur-taille {d8['over']*th:.2f} t/h", 7)

# ---- informations par etape
info(XS[0], 505, [f"Dissolveur {d1['vol']:.0f} m3", f"sel brut {R*th:.1f} t/h", f"eau {d1['w_raw']*th:.1f} t/h"])
info(XS[1], 505, [f"3 reacteurs x {d2['vol_reac']:.1f} m3", f"NaOH 32 % {d2['naoh_sol']*3600:.0f} kg/h", f"HCl 30 % {d2['hcl_sol']*3600:.0f} kg/h"])
info(XS[2], 600, [f"clarif. D={d3['diam']:.1f} m", f"boue {d3['sludge']*3600:.0f} kg/h", f"NaCl perdu {d3['nacl_loss']*3600:.0f} kg/h"])
info(870, 560, [f"EFFET 1: {TB1-273.15:.0f} C {e['P1']/1e3:.0f} kPa  A={e['A1']:.0f} m2", f"EFFET 2: {TB2-273.15:.0f} C {e['P2']/1e3:.0f} kPa  A={e['A2']:.0f} m2",
                f"MVR {e['W_mvr']:.0f} kW  (excedent {e['surplus']:.0f} kW -> condenseur)"])
info(XS[4], 640, [f"T={TBC-273.15:.0f} C  P={e['Pc']/1e3:.0f} kPa  V={e['vol_cr']:.0f} m3", f"Q={e['Qc']:.0f} kW  A_hx={e['Ahx']:.0f} m2", f"pompe {e['P_pump']:.0f} kW  appoint {e['S_c']*th:.2f} t/h"])
info(XS[5], 505, [f"{d6['n']} centrifugeuse(s)", f"{d6['P']:.0f} kW"])
info(XS[6], 505, [f"eau evap. {d7['w_evap']*3600:.0f} kg/h", f"air {d7['m_air']*th:.0f} t/h  chauff. {d7['Q_heat']:.0f} kW", f"refroid.: air {d7['m_air_cool']*th:.0f} t/h"])
info(XS[7], 520, [f"sur-taille {OVERSIZE*100:.0f} %"])
info(XS[8], 470 + 55, [f"anti-agglo {d9['add']['anti_agglomerant']*3600:.2f} kg/h", f"KIO3 {d9['add']['KIO3']*3600:.2f} kg/h"])
info(XS[9], 520, [f"{d10['bags_h']:.0f} sacs/h", f"{d10['pallets_h']:.1f} palettes/h"])
ax.text(1560, 600, "Bilan energie (Python)\n"
        f"Vapeur totale = {(e['S']+e['S_c'])*th:.2f} t/h ({(e['S']+e['S_c'])*th/(P_PROD*th):.3f} t/t sel)\n"
        f"Electricite MVR = {e['W_mvr']/(P_PROD*th):.0f} kWh/t sel\n"
        f"Chaleur vapeur = {q_th/(P_PROD*th):.0f} kWh/t sel\n"
        f"Production = {d10['t_h']:.2f} t/h de sel emballe",
        fontsize=9, va="top", color=TXT, bbox=dict(fc="#FFFBE6", ec="#999999", boxstyle="round,pad=0.5"))
plt.savefig("flowsheet_sel_10_etapes.png", dpi=170, bbox_inches="tight")
print("Schema enregistre : flowsheet_sel_10_etapes.png")
plt.show()
