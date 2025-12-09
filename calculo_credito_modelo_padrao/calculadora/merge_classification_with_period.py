import pandas as pd
from datetime import datetime

# Load the CSV files into DataFrames
df_family = pd.read_csv('varilux_family_extracted.csv')
df_coating = pd.read_csv('varilux_coating_extracted.csv')
df_material = pd.read_csv('varilux_material_extracted.csv')
df_series = pd.read_csv('varilux_series_extracted.csv')

# Merge the DataFrames on the common columns
merged_df = df_family.iloc[:, :-1]  # Select all columns except the last one from family DataFrame

# Add the unique columns from each CSV (last column)
merged_df['family'] = df_family.iloc[:, -1]
merged_df['coating'] = df_coating.iloc[:, -1]
merged_df['material'] = df_material.iloc[:, -1]
merged_df['series'] = df_series.iloc[:, -1]

# Change 'sem ar' and 'stand ar' to 'verniz hc' in the coating column
merged_df['coating'] = merged_df['coating'].replace({'sem ar': 'verniz hc', 'stand ar': 'verniz hc'})

# Convert 'Data de Emissão' to datetime
merged_df['data_emissao'] = pd.to_datetime(merged_df['data_emissao'], format='%Y-%m-%d')

# Define the date ranges
date_ranges = [
    ('2023-03-15', '2023-08-15', 'from 15 Mar 2023 inclusive to 15 Ago 2023'),
    ('2023-08-15', '2024-01-15', 'from 15 Ago 2023 inclusive to 15 Jan 2024'),
    ('2024-01-15', '2024-09-15', 'from 15 Jan 2024 inclusive to 15 Set 2024'),
    ('2024-09-15', '2100-01-01', 'from 15 set. 2024 onwards')
]

# Function to classify dates
def classify_date(date):
    # Convert comparison dates to timezone-aware
    tz = date.tz
    if date < pd.to_datetime('2023-03-15').tz_localize(tz):
        return 'from 15 Mar 2023 inclusive to 15 Ago 2023'
    for start, end, label in date_ranges:
        if pd.to_datetime(start).tz_localize(tz) <= date < pd.to_datetime(end).tz_localize(tz):
            return label
    return 'Unknown'

# Apply the classification
merged_df['period'] = merged_df['data_emissao'].apply(classify_date)

# Sort the DataFrame
merged_df = merged_df.sort_values(['period', 'series', 'coating', 'material', 'family'])

# Save the merged DataFrame to a new CSV
merged_df.to_csv('merged_varilux_data_with_period.csv', index=False)

print("Data merged, period added, sorted, and saved as 'merged_varilux_data_with_period.csv'")

# Print the first few rows to verify
print(merged_df[['data_emissao', 'period', 'coating']].head())

# Print value counts of the new 'period' column
print("\nPeriod distribution:")
print(merged_df['period'].value_counts())

# Print value counts of the updated 'coating' column
print("\nCoating distribution:")
print(merged_df['coating'].value_counts())
