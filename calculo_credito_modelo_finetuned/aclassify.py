import pandas as pd
import os
from openai import OpenAI
from tqdm import tqdm
from dotenv import load_dotenv
import json

# Load environment variables from .env file
load_dotenv()

# Load the CSV file
varilux_data = pd.read_csv('data_with_period.csv')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  

# Function to classify description based on series values
def classify_description(description, client):
    prompt = f"""
This is the lens description: {description}

### Classification Instructions:
Classify the lens description into the following categories:
1. **Series**: Examples include 'varilux physio 3.0', 'varilux comfort max', 'varilux liberty', 'varilux digitime near', etc. 
   - Ensure you read the description carefully. Do not truncate the series name.

2. **Material**: Common options are 'orma', 'airwear', 'stylis 1.67', or 'stylis 1.74'.
   - '1.50' indicates 'orma'.
   - '1.59' indicates 'airwear'.

3. **Technology**: Examples include 'transitions gen 8 blue uv', 'transitions extractive blue uv', 'blue uv', 'xperio', 'coloracao padrao', 'coloracao especial', or 'no_extra_tech' (if none mentioned).
   - Some abbreviations to note (there are more):
     - 'TRANS', 'TRG8', 'TR8' → 'transitions gen 8 blue uv'.
     - 'TRX', 'TRS XTR', 'TR extractive' → 'transitions extractive blue uv'.
     - 'XPR' → 'xperio'.
   - Do not confuse:
     - 'coloracao padrao' with 'coloracao especial'.
     - 'transitions gen 8 blue uv' with 'transitions extractive blue uv'.

4. **Coating**: Common options include 'crizal easy pro', 'crizal easy clean', 'liberty', etc.
   - Some abbreviations to note (there are more):
   - CRZRCK means crizal rock
   - 'CRZ' (if standalone) → 'crizal easy pro'.
   - 'EASY CLN', 'CZ EASY CLEAN', 'CLN' → 'trio easy clean'.

### Additional Notes:
- Treat 'VX', 'Varilux', and 'VAR' as referring to 'varilux'.
- Ignore the acronym 'PROG'.
- Answer in **lowercase** only.
- Please make sure that you don't miss any abbreviation for transtions gen8: TRG8, TR8, TRANS, TR, TR VIII etc.  This is super important.

### Output Examples:
{{"series": "varilux comfort max", "material": "orma", "technology": "no_extra_tech", "coating": "crizal easy pro"}}
{{"series": "varilux liberty 3.0", "material": "airwear", "technology": "blue uv", "coating": "crizal easy pro"}}
{{"series": "varilux xr design", "material": "orma", "technology": "blue uv", "coating": "crizal easy pro"}}
"""
    model = 'ft:gpt-4o-2024-08-06:lentes:lentes:AZNJkTh7'
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a varilux lens specialist who reads the description of a lens and classifies it into the following categories: series, material, technology, coating."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content.strip()

# Add a new function to get user input for max rows
def get_max_rows():
    while True:
        try:
            max_rows = int(input("Enter the maximum number of rows to process (0 for all rows): "))
            if max_rows < 0:
                print("Please enter a non-negative number.")
            else:
                return max_rows
        except ValueError:
            print("Please enter a valid integer.")

# Get max_rows from user
max_rows = get_max_rows()

# Classify rows with progress bar
tqdm.pandas(desc="Classifying Lenses")
# Get the raw responses and classifications as dictionaries
raw_responses = varilux_data.head(max_rows if max_rows > 0 else len(varilux_data)).progress_apply(
    lambda row: classify_description(row['lente'], client), axis=1)
classifications = raw_responses.apply(json.loads)

# Get the index position of 'lente' column
lente_idx = varilux_data.columns.get_loc('lente')

# Insert new columns right after 'lente'
varilux_data.insert(lente_idx + 1, 'raw_response', raw_responses)
varilux_data.insert(lente_idx + 2, 'series', classifications.apply(lambda x: x['series']))
varilux_data.insert(lente_idx + 3, 'technology', classifications.apply(lambda x: x['technology']))
varilux_data.insert(lente_idx + 4, 'material', classifications.apply(lambda x: x['material']))
varilux_data.insert(lente_idx + 5, 'coating', classifications.apply(lambda x: x['coating']))

# Show the result DataFrame
print(varilux_data.head(max_rows if max_rows > 0 else len(varilux_data)))

# Save the result
varilux_data.head(max_rows if max_rows > 0 else len(varilux_data)).to_csv('fabricio_data_classified.csv', index=False)

print(f"Processed and saved {min(max_rows, len(varilux_data)) if max_rows > 0 else len(varilux_data)} rows to fabricio_data_classified.csv")