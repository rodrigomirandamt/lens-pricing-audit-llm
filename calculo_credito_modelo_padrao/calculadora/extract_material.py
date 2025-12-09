import pandas as pd
import os
from openai import OpenAI
from tqdm import tqdm

# Load the CSV file
varilux = pd.read_csv('elano_varilux.csv')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  

def extract_material(description, client):
    prompt = f"""
    This is the description of a lens: 
    
    {description}

    Based on this description, what is the material of the lens?
    
    The material can only be one of the following options:

    Possible materials:
    orma, airwear, stylis 1.67, stylis 1.74, tfl, orma 0.80, orma 1.30, mineral 1.6

    common abbreviations:
    1.5 means that the material is orma.
    1.67 means that the material is stylis 1.67.
    1.74 means that the material is stylis 1.74.
    poly means that the material is airwear.

    If the description does not contain the material of the lens, return 'na' without quotes.

    Example 1: MF VX LIBERTY ORMA 400/300 OD(TRIO EASY CLEAN), MF VX LIBERTY ORMA 400/300 OE(TRIO EASY CLEAN)
    Response: orma
    Explanation: The description contains the material of the lens, 'orma'.

    Example 2: VX COMFORT MAX AIR TGEN8 CINZA 400/075 OD(SURFACAGEM DIGITAL,CRIZAL EASY UV), VX COMFORT MAX AIR TGEN8 CINZA 400/075 OE(SURFACAGEM DIGITAL,CRIZAL EASY UV)
    Response: airwear
    Explanation: The description contains the material of the lens, which was abbreviated to 'AIR'.

    Example 3: VX X TRACK STYLIS 1.67 TRANSITIONS 8 CINZA SURF, ANTIRREFLEXO CRIZAL SAPPHIRE HR VX X TRACK
    Response: stylis 1.67  
    Explanation: The description contains the material of the lens, 'stylis 1.67'.

    Example 4: VX COMFORT MAX ORMA SURF, COLORACAO PADRAO VX COMFORT MAX
    Response: orma
    Explanation: The description contains the material of the lens, 'orma'.

    Example 5: VX COMFORT MAX ORMA SURF, COLORACAO PADRAO VX COMFORT MAX
    Response: orma
    Explanation: The description contains the material of the lens, 'orma'.

    Example 6: VX E DESIGN AIRW, COLORACAO ESPECIAL VX E DESIGN, MONTAGEM ARO FECHADO
    Response: airwear
    Explanation: The description contains the material of the lens, which was abbreviated to 'AIRW'.

    Consider Airwear, Airwear Polypower, Polypower, Poly to be the material 'airwear'.

    Your answer should be only the name of the coating, without any other text, quote. Do not include the explanation.

    Make sure that the material matches one of the options in 'possible materials'. If it does not, return 'na' without quotes.

    Before answering na, make sure that the description does not contain any of the materials in 'possible materials' and that it does not 

    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that extracts the material of a lens from its description."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content.strip()

# Extract the material for all rows with progress bar
tqdm.pandas(desc="Extracting materials")
varilux['material'] = varilux.progress_apply(
    lambda row: extract_material(row['aggregated_descriptions'], client), axis=1)

# Show the result DataFrame
print(varilux)

# Save the result
varilux.to_csv('varilux_material_extracted.csv', index=False)
