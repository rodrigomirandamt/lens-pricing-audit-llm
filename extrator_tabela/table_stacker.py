import pandas as pd
import os

# Specify the CSV files to process in the desired order
csv_files = [
    'from 15 Mar 2023 inclusive to 15 Ago 2023.csv',
    'from 15 Ago 2023 inclusive to 15 Jan 2024.csv',
    'from 15 Jan 2024 inclusive to 15 Set 2024.csv',
    'from 15 set. 2024 onwards.csv'
]

# Initialize an empty list to store dataframes
dfs = []

# Read each specified CSV file and append to the list
for file in csv_files:
    if os.path.exists(file):
        df = pd.read_csv(file)
        # Add a column with the filename (without extension) as the period
        df['period'] = os.path.splitext(file)[0]
        dfs.append(df)
    else:
        print(f"Warning: File '{file}' not found.")

# Concatenate all dataframes vertically
result = pd.concat(dfs, ignore_index=True)

# Perform the conversions in the 'coating' column
conversions = 0
if 'coating' in result.columns:
    conversions += (result['coating'] == 'sem ar').sum()
    conversions += (result['coating'] == 'stand ar').sum()
    result['coating'] = result['coating'].replace({'sem ar': 'verniz hc', 'stand ar': 'verniz hc'})

# Save the result to a new CSV file
result.to_csv('complete_price_table.csv', index=False)

print(f"Stacked table has been saved as 'complete_price_table.csv'")
print(f"Number of conversions made in the 'coating' column: {conversions}")
