import pandas as pd
import os
from openai import OpenAI
from tqdm import tqdm

# Load the CSV file
varilux = pd.read_csv('elano_varilux.csv')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  

def extract_family(description, client):
    prompt = f"""
You are given a description of a lens: 

"{description}"

Your task is to identify the family of the lens based on the following options:
- blue uv
- transitions gen 8 blue uv
- xperio
- coloracao padrao
- coloracao especial
- transitions extractive blue uv
- transitions style colors blue uv

special case: no_family. If the description does not contain information about any of the families, classify it as 'no_family'.

Guidelines:
1. If the description contains abbreviations like 'TGEN8', 'TRANS', or 'TRANSITIONS 8', classify it as 'transitions gen 8 blue uv'.
2. If 'coloracao padrao' or 'coloracao especial' are abbreviated (e.g., 'cor padrao', 'cor especial'), classify them accordingly.

Key points:
- If you see 'TRANS', it always refers to 'transitions gen 8 blue uv'.
- Respond **only** with one of the possible family names or 'no_family'.
- If the description doesn't clearly match any family, return 'no_family'.
- Use lowercase letters only, and avoid special characters like 'ç' or 'ã'.

Examples:

1. Description: "MF VX LIBERTY ORMA 400/300 OD(TRIO EASY CLEAN)"
   Response: no_family

2. Description: "VX COMFORT MAX AIR TGEN8 CINZA 400/075 OD(SURFACAGEM DIGITAL, CRIZAL EASY UV)"
   Response: transitions gen 8 blue uv

3. Description: "STYLIS 1.74 SURF CRIZAL SAPPHIRE, ORMA POLARIZADO XPERIO CINZA SURF"
   Response: xperio

4. Description: "VX COMFORT MAX ORMA SURF, COLORACAO PADRAO VX COMFORT MAX"
   Response: coloracao padrao

Answer only with the family name or 'no_family'.
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that extracts the family name of a lens from its description."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content.strip()

# Extract the family for all rows with progress bar
tqdm.pandas(desc="Extracting families")
varilux['family'] = varilux.progress_apply(
    lambda row: extract_family(row['aggregated_descriptions'], client), axis=1)

# Show the result DataFrame
print(varilux)

# Save the result
varilux.to_csv('varilux_family_extracted.csv', index=False)
