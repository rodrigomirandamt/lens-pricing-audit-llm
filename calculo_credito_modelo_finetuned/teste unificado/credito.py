import pandas as pd

# Load the data
sales_data = pd.read_csv('salesdata.csv')
price_table = pd.read_csv('pricetable.csv')

# Process sales_data for date classification
# Define the date ranges
date_ranges = [
    ('2023-03-15', '2023-08-15', 'from 15 Mar 2023 inclusive to 15 Ago 2023'),
    ('2023-08-15', '2024-01-15', 'from 15 Ago 2023 inclusive to 15 Jan 2024'),
    ('2024-01-15', '2024-09-15', 'from 15 Jan 2024 inclusive to 15 Set 2024'),
    ('2024-09-15', '2100-01-01', 'from 15 set. 2024 onwards')
]

# Function to classify dates
def classify_date(date):
    tz = date.tz
    if date < pd.to_datetime('2023-03-15').tz_localize(tz):
        return 'from 15 Mar 2023 inclusive to 15 Ago 2023'
    for start, end, label in date_ranges:
        if pd.to_datetime(start).tz_localize(tz) <= date < pd.to_datetime(end).tz_localize(tz):
            return label
    return 'Unknown'

# Process the sales data
sales_data['data'] = pd.to_datetime(sales_data['data'])
sales_data['period'] = sales_data['data'].apply(classify_date)

# Now proceed to merge with price_table
# Define the columns to join on
join_cols = ['period', 'coating', 'material', 'series', 'technology']

# Drop rows with missing values in the join columns
sales_data = sales_data.dropna(subset=join_cols)
price_table = price_table.dropna(subset=join_cols)

# Ensure the data types of the join columns are consistent
for col in join_cols:
    sales_data[col] = sales_data[col].astype(str)
    price_table[col] = price_table[col].astype(str)

# Perform the merge to add the 'price' column
merged_df = sales_data.merge(
    price_table[['price'] + join_cols],
    on=join_cols,
    how='inner'  # Use 'inner' to keep only exact matches
)

# Now proceed to calculate the credits
# Define the markup dictionary
markup_dict = {
    'varilux comfort max': 4.7,
    'varilux physio 3.0': 4.7,
    'varilux comfort': 4.7,
    'varilux x track': 4.7,
    'varilux sport': 4.7,
    'varilux x 4d': 4.7,
    'varilux xclusive': 4.7,
    'varilux e design': 4.7,
    'varilux digitime mid': 4.7,
    'varilux liberty 3.0': 4.7,
    'varilux liberty': 4.7,
    'varilux roadpilot': 4.7,
    'varilux digitime near': 4.7,
    'varilux x design': 4.7,
    'varilux sport wrap': 4.7,
    'varilux xr pro': 5.5,
    'varilux xr track': 5.5,
    'varilux xr design': 5.5,
    'varilux design': 4.7,
    'varilux x track lite': 4.7,
    'varilux track lite': 4.7,
    'varilux xr track lite': 5.5,
    'eyezen boost 0.4': 4.7,
    'eyezen boost 0.6': 4.7,
    'eyezen boost 0.85': 4.7,
}

# Map the 'series' column to the markup values
merged_df['markup'] = merged_df['series'].map(markup_dict)

# Calculate 'preco_condicao' as price divided by markup and round to 2 decimal places
merged_df['preco_condicao'] = (merged_df['price'] / merged_df['markup']).round(2)

# Calculate 'credito' as valor minus preco_condicao and round to 2 decimal places
merged_df['credito'] = (merged_df['valor'] - merged_df['preco_condicao']).round(2)

# Calculate 'credito_positivo' as positive values from 'credito' and round to 2 decimal places
merged_df['credito_positivo'] = merged_df['credito'].apply(lambda x: round(x, 2) if x > 0 else 0)

# Save the final DataFrame to a CSV file
merged_df.to_csv('credito.csv', index=False)

print("Processing completed and saved as 'credito.csv'")