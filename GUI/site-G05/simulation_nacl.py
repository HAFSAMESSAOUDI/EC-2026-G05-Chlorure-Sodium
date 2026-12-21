"""
NaCl industrial process - educational steady-state model
3-effect vacuum evaporation + NaCl crystallization + centrifugation + drying.
IMPORTANT: screening model, not a validated plant design or Aspen Plus replacement.
All flow rates are kg/h; temperatures °C; pressures kPa absolute; energy kW.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

@dataclass
class Inputs:
    product_salt_kg_h: float = 10_000.0
    brine_feed_kg_h: float = 100_000.0
    feed_nacl_mass_fraction: float = 0.12
    feed_temperature_C: float = 25.0
    effect_temperatures_C: tuple = (110.0, 85.0, 60.0)
    steam_temperature_C: float = 120.0
    steam_latent_heat_kJ_kg: float = 2201.0
    water_latent_heat_kJ_kg: float = 2358.0
    crystal_recovery: float = 0.90
    centrifuge_cake_liquid_mass_fraction: float = 0.04
    dryer_final_moisture_wet_basis: float = 0.001
    cp_brine_kJ_kgK: float = 3.8
    cp_water_kJ_kgK: float = 4.18
    cp_salt_kJ_kgK: float = 0.85
    heat_loss_fraction: float = 0.05

def run_simulation(p: Inputs):
    if not (0 < p.feed_nacl_mass_fraction < 1):
        raise ValueError("Feed NaCl mass fraction must be between 0 and 1.")
    if not (0 < p.crystal_recovery <= 1):
        raise ValueError("Crystal recovery must be between 0 and 1.")
    if p.brine_feed_kg_h * p.feed_nacl_mass_fraction < p.product_salt_kg_h:
        raise ValueError("Insufficient NaCl in feed for requested product rate.")
    if len(p.effect_temperatures_C) != 3:
        raise ValueError("This example is configured for exactly 3 effects.")

    F = p.brine_feed_kg_h
    salt_in = F * p.feed_nacl_mass_fraction
    water_in = F - salt_in

    # Simplified overall mass balance: target crystal production is constrained
    # by feed salt and the assumed recovery. Remaining salt stays in mother liquor.
    crystal_salt = min(p.product_salt_kg_h, salt_in * p.crystal_recovery)
    mother_liquor_salt = salt_in - crystal_salt

    # Assume the feed is concentrated to 26 wt% NaCl before crystallization.
    # This is an explicit design assumption; actual solubility depends on T and impurities.
    crystallizer_slurry_liquid_salt_fraction = 0.26
    target_liquid_mass = crystal_salt / crystallizer_slurry_liquid_salt_fraction
    water_remaining_at_crystallizer = max(
        target_liquid_mass - crystal_salt, 0.0
    )
    water_evaporated = max(water_in - water_remaining_at_crystallizer, 0.0)

    # Distribute evaporation load across 3 effects equally for first-pass estimate.
    evap_each = water_evaporated / 3.0
    effect_rows = []
    vapor_generated = evap_each
    for i, temp in enumerate(p.effect_temperatures_C, start=1):
        # Sensible heat to bring feed to first-effect temperature is assigned to effect 1.
        sensible = 0.0
        if i == 1:
            sensible = F * p.cp_brine_kJ_kgK * max(temp - p.feed_temperature_C, 0) / 3600.0
        latent = evap_each * p.water_latent_heat_kJ_kg / 3600.0
        duty = latent + sensible
        effect_rows.append({
            "Effect": f"Effect {i}",
            "Temperature_C": temp,
            "Evaporated_water_kg_h": evap_each,
            "Latent_duty_kW": latent,
            "Sensible_duty_kW": sensible,
            "Estimated_duty_kW": duty
        })

    # Idealized steam economy for N effects: about N kg evaporated/kg live steam.
    # Apply heat-loss allowance. This is a simplified estimate, not rigorous coupling.
    total_evap = water_evaporated
    steam_kg_h = total_evap / (3.0 * (1.0 - p.heat_loss_fraction))
    steam_duty_kW = steam_kg_h * p.steam_latent_heat_kJ_kg / 3600.0
    heat_loss_kW = steam_duty_kW * p.heat_loss_fraction

    # Wet cake and dryer balances
    cake_liquid_fraction = p.centrifuge_cake_liquid_mass_fraction
    wet_cake_total = crystal_salt / (1.0 - cake_liquid_fraction)
    water_in_wet_cake = wet_cake_total - crystal_salt
    final_moisture = p.dryer_final_moisture_wet_basis
    final_product_total = crystal_salt / (1.0 - final_moisture)
    water_in_final_product = final_product_total - crystal_salt
    water_removed_dryer = max(water_in_wet_cake - water_in_final_product, 0.0)
    dryer_latent_kW = water_removed_dryer * p.water_latent_heat_kJ_kg / 3600.0

    # Approximate crystallizer cooling duty using an assumed effective heat release
    # placeholder; no crystallization enthalpy/solubility model is available here.
    crystallizer_cooling_kW = 0.0

    product = final_product_total
    rows = [
        ("Brine feed", F),
        ("NaCl entering", salt_in),
        ("Water entering", water_in),
        ("Water evaporated (3 effects total)", water_evaporated),
        ("NaCl crystals recovered", crystal_salt),
        ("NaCl remaining in mother liquor", mother_liquor_salt),
        ("Wet centrifuge cake", wet_cake_total),
        ("Water removed in dryer", water_removed_dryer),
        ("Final product (wet)", product),
    ]
    mass_df = pd.DataFrame(rows, columns=["Stream_or_quantity", "kg_h"])
    effects_df = pd.DataFrame(effect_rows)

    energy_df = pd.DataFrame([
        ("Live steam consumption", steam_kg_h, "kg/h"),
        ("Live steam thermal duty", steam_duty_kW, "kW"),
        ("Estimated heat losses", heat_loss_kW, "kW"),
        ("Dryer latent duty only", dryer_latent_kW, "kW"),
        ("Evaporator steam economy", total_evap / steam_kg_h if steam_kg_h else 0, "kg water/kg steam"),
    ], columns=["Parameter", "Value", "Unit"])

    return mass_df, effects_df, energy_df

def main():
    p = Inputs()
    mass, effects, energy = run_simulation(p)
    print("\n=== NaCl PROCESS - MASS BALANCE ===")
    print(mass.to_string(index=False, formatters={"kg_h": "{:,.2f}".format}))
    print("\n=== THREE-EFFECT EVAPORATOR ===")
    print(effects.to_string(index=False, formatters={
        "Temperature_C": "{:.1f}".format,
        "Evaporated_water_kg_h": "{:,.2f}".format,
        "Latent_duty_kW": "{:,.2f}".format,
        "Sensible_duty_kW": "{:,.2f}".format,
        "Estimated_duty_kW": "{:,.2f}".format}))
    print("\n=== ENERGY INDICATORS ===")
    print(energy.to_string(index=False, formatters={"Value": "{:,.3f}".format}))

    mass.to_csv("mass_balance.csv", index=False)
    effects.to_csv("evaporator_effects.csv", index=False)
    energy.to_csv("energy_indicators.csv", index=False)

    plt.figure()
    plt.bar(effects["Effect"], effects["Estimated_duty_kW"])
    plt.ylabel("Estimated duty (kW)")
    plt.title("Estimated thermal duty by effect")
    plt.tight_layout()
    plt.savefig("effect_duties.png", dpi=160)

    plt.figure()
    plt.bar(["Evaporator", "Dryer"], [
        energy.loc[energy.Parameter == "Live steam thermal duty", "Value"].iloc[0],
        energy.loc[energy.Parameter == "Dryer latent duty only", "Value"].iloc[0]
    ])
    plt.ylabel("Thermal duty (kW)")
    plt.title("Indicative energy demand")
    plt.tight_layout()
    plt.savefig("energy_comparison.png", dpi=160)
    print("\nFiles created: mass_balance.csv, evaporator_effects.csv, energy_indicators.csv,")
    print("effect_duties.png, energy_comparison.png")

if __name__ == "__main__":
    main()
