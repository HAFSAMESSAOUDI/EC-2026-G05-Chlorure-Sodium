%% NaCl industrial process - educational steady-state screening model
% 3-effect vacuum evaporation + crystallization + centrifugation + drying.
% Units: kg/h, degC, kJ/kg, kW.
% IMPORTANT: Not a validated plant design or Aspen Plus replacement.

clear; clc; close all;

%% INPUT DATA (edit these values)
product_salt_kg_h = 10000;
brine_feed_kg_h = 100000;
feed_nacl_mass_fraction = 0.12;
feed_temperature_C = 25;
effect_temperatures_C = [110 85 60];
steam_latent_heat_kJ_kg = 2201;
water_latent_heat_kJ_kg = 2358;
crystal_recovery = 0.90;
cake_liquid_mass_fraction = 0.04;
final_moisture_wet_basis = 0.001;
cp_brine_kJ_kgK = 3.8;
heat_loss_fraction = 0.05;

%% VALIDATION
if feed_nacl_mass_fraction <= 0 || feed_nacl_mass_fraction >= 1
    error('Feed NaCl mass fraction must be between 0 and 1.');
end
if brine_feed_kg_h * feed_nacl_mass_fraction < product_salt_kg_h
    error('Insufficient NaCl in feed for requested product rate.');
end
if crystal_recovery <= 0 || crystal_recovery > 1
    error('Crystal recovery must be between 0 and 1.');
end

%% OVERALL MASS BALANCE
salt_in = brine_feed_kg_h * feed_nacl_mass_fraction;
water_in = brine_feed_kg_h - salt_in;
crystal_salt = min(product_salt_kg_h, salt_in * crystal_recovery);
mother_liquor_salt = salt_in - crystal_salt;

% Assumption: crystallizer feed liquor at 26 wt% NaCl (simplified).
target_liquid_mass = crystal_salt / 0.26;
water_remaining = max(target_liquid_mass - crystal_salt, 0);
water_evaporated = max(water_in - water_remaining, 0);

%% THREE-EFFECT EVAPORATOR (equal split approximation)
evap_each = water_evaporated / 3;
latent_duty_kW = evap_each * water_latent_heat_kJ_kg / 3600;
sensible_duty_kW = zeros(1,3);
sensible_duty_kW(1) = brine_feed_kg_h * cp_brine_kJ_kgK * ...
    max(effect_temperatures_C(1) - feed_temperature_C, 0) / 3600;
effect_duty_kW = latent_duty_kW + sensible_duty_kW;

%% LIVE STEAM AND ENERGY INDICATORS
steam_kg_h = water_evaporated / (3 * (1 - heat_loss_fraction));
steam_duty_kW = steam_kg_h * steam_latent_heat_kJ_kg / 3600;
heat_loss_kW = steam_duty_kW * heat_loss_fraction;
steam_economy = water_evaporated / steam_kg_h;

%% CENTRIFUGE AND DRYER
wet_cake_kg_h = crystal_salt / (1 - cake_liquid_mass_fraction);
water_in_cake = wet_cake_kg_h - crystal_salt;
final_product_kg_h = crystal_salt / (1 - final_moisture_wet_basis);
water_in_product = final_product_kg_h - crystal_salt;
water_removed_dryer = max(water_in_cake - water_in_product, 0);
dryer_latent_duty_kW = water_removed_dryer * water_latent_heat_kJ_kg / 3600;

%% DISPLAY RESULTS
fprintf('\n=== MASS BALANCE ===\n');
fprintf('Brine feed:                         %.2f kg/h\n', brine_feed_kg_h);
fprintf('NaCl entering:                      %.2f kg/h\n', salt_in);
fprintf('Water entering:                     %.2f kg/h\n', water_in);
fprintf('Water evaporated:                   %.2f kg/h\n', water_evaporated);
fprintf('NaCl crystals recovered:            %.2f kg/h\n', crystal_salt);
fprintf('NaCl remaining in mother liquor:    %.2f kg/h\n', mother_liquor_salt);
fprintf('Wet centrifuge cake:                %.2f kg/h\n', wet_cake_kg_h);
fprintf('Water removed in dryer:             %.2f kg/h\n', water_removed_dryer);
fprintf('Final product:                      %.2f kg/h\n', final_product_kg_h);

fprintf('\n=== ENERGY INDICATORS ===\n');
fprintf('Live steam consumption:             %.2f kg/h\n', steam_kg_h);
fprintf('Live steam thermal duty:            %.2f kW\n', steam_duty_kW);
fprintf('Estimated heat losses:              %.2f kW\n', heat_loss_kW);
fprintf('Dryer latent duty only:              %.2f kW\n', dryer_latent_duty_kW);
fprintf('Evaporator steam economy:            %.3f kg water/kg steam\n', steam_economy);

%% TABLES AND GRAPHS
Effect = (1:3)';
Temperature_C = effect_temperatures_C(:);
Evaporated_water_kg_h = repmat(evap_each,3,1);
Latent_duty_kW = repmat(latent_duty_kW,3,1);
Sensible_duty_kW = sensible_duty_kW(:);
Estimated_duty_kW = effect_duty_kW(:);
T = table(Effect,Temperature_C,Evaporated_water_kg_h, ...
    Latent_duty_kW,Sensible_duty_kW,Estimated_duty_kW);
disp(T);

figure;
bar(1:3,effect_duty_kW);
xlabel('Effect number'); ylabel('Estimated duty (kW)');
title('Estimated thermal duty by effect'); grid on;

figure;
bar([steam_duty_kW dryer_latent_duty_kW]);
set(gca,'XTickLabel',{'Evaporator steam','Dryer latent'});
ylabel('Thermal duty (kW)');
title('Indicative energy demand'); grid on;

writetable(T,'matlab_evaporator_effects.csv');
