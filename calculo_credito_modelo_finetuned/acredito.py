import pandas as pd

# Load the CSV file into a DataFrame
df = pd.read_csv('price.csv')

# Define the markup dictionary
markup_dict = {
    'varilux comfort max': 5,
    'varilux physio 3.0': 5,
    'varilux comfort': 5,
    'varilux x track': 5,
    'varilux sport': 5,
    'varilux x 4d': 5,
    'varilux xclusive': 5,
    'varilux e design': 5,
    'varilux digitime mid': 4,
    'varilux liberty 3.0': 4,
    'varilux liberty': 4,
    'varilux roadpilot': 4,
    'varilux digitime near': 4,
    'varilux x design': 5,
    'varilux sport wrap': 4,
    'varilux xr pro': 5,
    'varilux xr track': 5,
    'varilux xr design': 5,
    'varilux design': 5,
    'varilux x track lite': 5,
    'varilux track lite': 5,
    'varilux xr track lite': 5,
    'eyezen boost 0.4': 4,
    'eyezen boost 0.6': 4,
    'eyezen boost 0.85': 4,
}

# Map the 'series' column to the markup values
df['markup'] = df['series'].map(markup_dict)

# Calculate 'preco_condicao' as price divided by markup and round to 2 decimal places
df['preco_condicao'] = (df['price'] / df['markup']).round(2)

# Calculate 'credito' as valor minus preco_condicao and round to 2 decimal places
df['credito'] = (df['valor'] - df['preco_condicao']).round(2)

# Calculate 'credito_positivo' as positive values from 'credito' and round to 2 decimal places
df['credito_positivo'] = df['credito'].apply(lambda x: round(x, 2) if x > 0 else 0)

# Save the updated DataFrame to a new CSV file
df.to_csv('credito.csv', index=False)