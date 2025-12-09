import pandas as pd

# Load the data
complete_price_table = pd.read_csv('complete_price_table.csv')
fabricio_data_classified = pd.read_csv('fabricio_data_classified.csv')

# Define the columns to join on
join_cols = ['period', 'coating', 'material', 'series', 'technology']

# Drop rows with missing values in the join columns
fabricio_data_classified = fabricio_data_classified.dropna(subset=join_cols)
complete_price_table = complete_price_table.dropna(subset=join_cols)

# Ensure the data types of the join columns are consistent
for col in join_cols:
    fabricio_data_classified[col] = fabricio_data_classified[col].astype(str)
    complete_price_table[col] = complete_price_table[col].astype(str)

# Perform the merge to add the 'price' column
merged_df = fabricio_data_classified.merge(
    complete_price_table[['price'] + join_cols],
    on=join_cols,
    how='inner'  # Use 'inner' to keep only exact matches
)

# export the merged dataframe to a csv file
merged_df.to_csv('price.csv', index=False)