# Crée et calcule la simulation dans DWSIM (Windows).  pip install pythonnet   puis   python dwsim_auto.py
import os
import clr

DOSSIER = os.path.expandvars(r"%LOCALAPPDATA%\DWSIM")   # à changer si DWSIM est installé ailleurs
# ===== VOS DONNÉES =====
F, xF, xL = 1000.0, 0.10, 0.25          # kg/h et fractions massiques NaCl
TF, P_evap = 40.0, 22.8                 # °C et kPa
PAQUET = "Raoult's Law"                 # paquet à justifier ; ne modélise pas les électrolytes

for dll in ("DWSIM.Automation.dll", "DWSIM.Interfaces.dll"):
    clr.AddReference(os.path.join(DOSSIER, dll))
from System import Array
from DWSIM.Automation import Automation3
from DWSIM.Interfaces.Enums.GraphicObjects import ObjectType
from DWSIM.UnitOperations import UnitOperations

auto = Automation3()
sim = auto.CreateFlowsheet()
for compose in ("Water", "Sodium Chloride"):
    sim.AddCompound(compose)

def ajouter(type_, x, y, nom):
    return sim.AddObject(type_, x, y, nom).GetAsObject()

s1 = ajouter(ObjectType.MaterialStream, 50, 100, "1")
h = ajouter(ObjectType.Heater, 200, 100, "E-101")
q = ajouter(ObjectType.EnergyStream, 100, 220, "Q")
s2 = ajouter(ObjectType.MaterialStream, 320, 100, "2")
v = ajouter(ObjectType.Vessel, 450, 100, "V-101")
s3 = ajouter(ObjectType.MaterialStream, 600, 40, "3-vapeur")
s4 = ajouter(ObjectType.MaterialStream, 600, 180, "4-concentrat")
for a, b in ((s1, h), (q, h), (h, s2), (s2, v), (v, s3), (v, s4)):
    sim.ConnectObjects(a.GraphicObject, b.GraphicObject, -1, -1)
sim.CreateAndAddPropertyPackage(PAQUET)

n_eau, n_sel = F * (1 - xF) / 18.015, F * xF / 58.44
n_vap = F * (1 - xF / xL) / 18.015
s1.SetTemperature(TF + 273.15)
s1.SetPressure(101325.0)
s1.SetOverallComposition(Array[float]([n_eau / (n_eau + n_sel), n_sel / (n_eau + n_sel)]))
s1.SetMassFlow(F / 3600)

h.CalcMode = UnitOperations.Heater.CalculationMode.OutletVaporFraction
h.OutletVaporFraction = n_vap / (n_eau + n_sel)
h.DeltaP = 101325.0 - P_evap * 1000

erreurs = auto.CalculateFlowsheet4(sim)
for e in erreurs:
    print("Erreur :", e.Message)
print("Vapeur (kg/h)     :", s3.GetMassFlow() * 3600)
print("Concentrat (kg/h) :", s4.GetMassFlow() * 3600)
print("Température (°C)  :", s2.GetTemperature() - 273.15)
print("Puissance (kW)    :", h.DeltaQ)
fichier = os.path.abspath("simulation_NaCrys.dwxmz")
auto.SaveFlowsheet(sim, fichier, True)
print("Fichier créé :", fichier)
