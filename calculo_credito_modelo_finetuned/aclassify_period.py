import pandas as pd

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

# Read and process the data
df = pd.read_csv('fabricio.csv')
df['data'] = pd.to_datetime(df['data'])
df['period'] = df['data'].apply(classify_date)

# Save the results
df.to_csv('data_with_period.csv', index=False)

print("Period classification completed and saved as 'data_with_period.csv'")
print("\nPeriod distribution:")
print(df['period'].value_counts())