"""
Script to generate 2024 and 2025 groundwater data based on 2023 data
Simulates realistic water level changes with depletion trends
"""

import pandas as pd
import random

# Read existing 2023 data
df_2023 = pd.read_csv('data/groundwater_data.csv')

# Function to calculate next year's water level with realistic variation
def calculate_next_year_level(current_level, scenario):
    """
    Calculate next year's water level based on current scenario
    Higher water level = deeper = worse (depletion)
    """
    if scenario == 'Safe':
        # Safe areas: slight increase (0-5% depletion)
        change_factor = random.uniform(0.00, 0.05)
    elif scenario == 'Semi-Critical':
        # Semi-Critical: moderate increase (2-8% depletion)
        change_factor = random.uniform(0.02, 0.08)
    elif scenario == 'Critical':
        # Critical: significant increase (5-12% depletion)
        change_factor = random.uniform(0.05, 0.12)
    else:  # Over-Exploited
        # Over-Exploited: severe increase (8-15% depletion)
        change_factor = random.uniform(0.08, 0.15)
    
    return round(current_level * (1 + change_factor), 2)

def calculate_ph_change(current_ph):
    """Slight pH variation year over year"""
    change = random.uniform(-0.05, 0.05)
    new_ph = current_ph + change
    # Keep pH in realistic range
    return round(max(6.0, min(7.5, new_ph)), 2)

def update_scenario(water_level):
    """Update scenario based on water level"""
    if water_level < 10:
        return 'Safe'
    elif water_level < 15:
        return 'Semi-Critical'
    elif water_level < 20:
        return 'Critical'
    else:
        return 'Over-Exploited'

def update_quality(ph, water_level):
    """Update quality based on pH and water level"""
    if ph >= 7.0 and water_level < 15:
        return 'Good'
    elif ph >= 6.7 and water_level < 20:
        return 'Moderate'
    else:
        return 'Poor'

# Generate 2024 data
df_2024 = df_2023.copy()
df_2024['Year'] = 2024
df_2024['WaterLevel_mbgl'] = df_2024.apply(
    lambda row: calculate_next_year_level(row['WaterLevel_mbgl'], row['Scenario']), 
    axis=1
)
df_2024['pH'] = df_2024['pH'].apply(calculate_ph_change)
df_2024['Scenario'] = df_2024['WaterLevel_mbgl'].apply(update_scenario)
df_2024['Quality'] = df_2024.apply(
    lambda row: update_quality(row['pH'], row['WaterLevel_mbgl']), 
    axis=1
)

# Generate 2025 data based on 2024
df_2025 = df_2024.copy()
df_2025['Year'] = 2025
df_2025['WaterLevel_mbgl'] = df_2025.apply(
    lambda row: calculate_next_year_level(row['WaterLevel_mbgl'], row['Scenario']), 
    axis=1
)
df_2025['pH'] = df_2025['pH'].apply(calculate_ph_change)
df_2025['Scenario'] = df_2025['WaterLevel_mbgl'].apply(update_scenario)
df_2025['Quality'] = df_2025.apply(
    lambda row: update_quality(row['pH'], row['WaterLevel_mbgl']), 
    axis=1
)

# Combine all years
df_combined = pd.concat([df_2023, df_2024, df_2025], ignore_index=True)

# Sort by District, Location, Year
df_combined = df_combined.sort_values(['District', 'Location', 'Year'])

# Save to CSV
df_combined.to_csv('data/groundwater_data.csv', index=False)

print(f"✅ Generated groundwater data:")
print(f"   - 2023: {len(df_2023)} records")
print(f"   - 2024: {len(df_2024)} records")
print(f"   - 2025: {len(df_2025)} records")
print(f"   - Total: {len(df_combined)} records")
print(f"\nSample 2025 data for Coimbatore:")
coimbatore_2025 = df_combined[(df_combined['District'] == 'Coimbatore') & (df_combined['Year'] == 2025)]
print(coimbatore_2025[['Location', 'WaterLevel_mbgl', 'pH', 'Quality', 'Scenario']].head(10))
