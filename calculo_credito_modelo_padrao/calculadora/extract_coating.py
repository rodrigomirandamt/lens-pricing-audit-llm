import pandas as pd
import os
from openai import OpenAI
from tqdm import tqdm

# Load the CSV file
varilux_df = pd.read_csv('elano_varilux.csv')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  

def extract_coating(description, client):
    prompt = f"""
    This is the description of a lens: 
    
    {description}

    Based on this description, what is the coating of the lens?
    
    The coating can only be one of the following options:

    possible coatings:
    crizal prevencia, crizal sapphire hr, crizal rock, crizal easy pro, optifog, trio easy clean, verniz hc, sem ar, no reflex, stand ar, semp ar

    If the description does not contain the coating of the lens, return 'sem ar' without quotes. That means the lens does not have an anti-reflective coating.

    If 'HC' or 'hc' is present, coating is 'verniz hc'. 

    Example 1: MF VX LIBERTY ORMA 400/300 OD(TRIO EASY CLEAN), MF VX LIBERTY ORMA 400/300 OE(TRIO EASY CLEAN)
    Response:  trio easy clean
    Explanation: The description contains the coating of the lens, 'TRIO EASY CLEAN'.

    Example 2: VX COMFORT MAX AIR TGEN8 CINZA 400/075 OD(SURFACAGEM DIGITAL,CRIZAL EASY UV), VX COMFORT MAX AIR TGEN8 CINZA 400/075 OE(SURFACAGEM DIGITAL,CRIZAL EASY UV)
    Response: crizal easy pro
    Explanation: The description contains the coating of the lens, which was abbreviated to 'CRIZAL EASY'.

    Example 3: VX X TRACK STYLIS 1.67 TRANSITIONS 8 CINZA SURF, ANTIRREFLEXO CRIZAL SAPPHIRE HR VX X TRACK
    Response: crizal sapphire hr
    Explanation: The description contains the coating of the lens, 'CRIZAL SAPPHIRE HR'.

    Example 4: VX COMFORT MAX ORMA SURF, COLORACAO PADRAO VX COMFORT MAX
    Response: sem ar
    Explanation: The description does not contain the coating of the lens, which means it does not have an anti-reflective coating. Therefore, the response is 'SEM AR'.

    Example 5: VARILUX LIBERTY 360 ORMA BLUE UV TGEN8 CINZA CRZ EASY PRO 450/075 OD 77,VARILUX LIBERTY 360 ORMA BLUE UV TGEN8 CINZA CRZ EASY PRO 450/075 OE 77
    Response: crizal easy pro
    Explanation: The description contains the coating of the lens, which was abbreviated to 'CRZ EASY'.

    Crizal is frequently abbreviated to 'CRZ'. Consider CRZ is crizal.

    Your answer should be only the name of the coating, without any other text, quote. Do not include the explanation.

    Make sure that the coating matches one of the options in 'possible coatings'. If it does not, return 'nan' without quotes.

    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that extracts the coating of a lens from its description."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content.strip()

# Extract the coating for all rows with progress bar
tqdm.pandas(desc="Extracting coatings")
varilux_df['coating'] = varilux_df.progress_apply(
    lambda row: extract_coating(row['aggregated_descriptions'], client), axis=1)

# Show the result DataFrame
print(varilux_df)

# Save the result
varilux_df.to_csv('varilux_coating_extracted.csv', index=False)
