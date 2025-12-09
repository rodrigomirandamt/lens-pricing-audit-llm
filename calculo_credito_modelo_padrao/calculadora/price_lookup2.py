import pandas as pd

# Load the CSV files
merged_varilux_data = pd.read_csv('merged_varilux_data_with_period.csv')
complete_price_table = pd.read_csv('complete_price_table.csv')

# Perform the initial merge operation using the specified columns
merged_data_with_prices = pd.merge(
    merged_varilux_data,
    complete_price_table[['period', 'material', 'family', 'series', 'coating', 'price']],
    on=['period', 'material', 'family', 'series', 'coating'],
    how='left'  # Use left join to keep all rows from merged_varilux_data
)

# Identify rows where the price is missing and the family is 'no_family'
missing_price_mask = merged_data_with_prices['price'].isna() & (merged_data_with_prices['family'] == 'no_family')

# Change 'family' from 'no_family' to 'blue uv' in these rows
merged_data_with_prices.loc[missing_price_mask, 'family'] = 'blue uv'

# Re-attempt the price lookup for these specific rows
# Extract the rows needing the price update without the 'price' column
rows_to_update = merged_data_with_prices[missing_price_mask].drop(columns=['price'])

# Merge again to find the price with updated 'family' value
updated_prices = pd.merge(
    rows_to_update,
    complete_price_table[['period', 'material', 'family', 'series', 'coating', 'price']],
    on=['period', 'material', 'family', 'series', 'coating'],
    how='left'
)

# Update the 'price' column in the original DataFrame
merged_data_with_prices.loc[missing_price_mask, 'price'] = updated_prices['price'].values

# Export the final merged data to a CSV file
merged_data_with_prices.to_csv('merged_data_with_prices.csv', index=False)
print("Merged data with prices has been exported to 'merged_data_with_prices.csv'")