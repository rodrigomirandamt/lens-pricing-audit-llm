import pandas as pd

# Load the CSV file
file_path = 'merged_data_with_prices.csv'
df = pd.read_csv(file_path)

# Define the markup values based on the 'series' column
markup_dict = {
    'varilux liberty': 4.5,
    'varilux comfort max': 4.5,
    'varilux comfort': 4.5,
    'varilux physio 3.0': 4.5,
    'varilux liberty 3.0': 4.5,
    'varilux e design': 4.5,
    'varilux digitime near': 4.5,
    'varilux digitime mid': 4.5,
    'varilux x design': 4.5,
    'varilux x track': 4.5,
    'varilux xr design': 4.5,
    'varilux xr pro': 4.5,
    'varilux xr track': 4.5,
    'varilux e design fit': 4.5,
    'varilux physio': 4.5,
    'varilux x 4d': 5,
    'varilux xclusive': 5,
    'varilux xr design fit': 5,
}

# Remove duplicate entry (lowercase version)
markup_dict.pop('varilux digitime mid', None)

# Note: 'eyezen boost', 'eyezen start', 'eyezen kids', and 'eyezen boost 0.4 0.6 0.85' are not included as they don't have specific markup values

# Add the 'markup' column based on the 'series' column
df['markup'] = df['series'].map(markup_dict)

# Save the updated file
output_path = 'merged_data_with_prices_and_markup.csv'
df.to_csv(output_path, index=False)

output_path
