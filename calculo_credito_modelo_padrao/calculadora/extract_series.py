import pandas as pd
import os
from openai import OpenAI
from tqdm import tqdm

# Load the CSV file
varilux_data = pd.read_csv('elano_varilux.csv')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  

# Function to classify description based on series values
def classify_description(description, client):
    prompt = f"""
    This is the description of the lens: 
    {description}. In this description, VX stands for Varilux.
    
    First task:

    Is the description one the common brands below?
    common brands:
    (varilux comfort max
    varilux comfort
    varilux physio 3.0
    varilux xr design
    varilux xr track
    varilux xclusive
    varilux xr pro)

    If it is, return the brand and do not perform any other task. If it is not, go to the second task.

    Second task:
    
    Is the description one of the series of the less common brands below?
    less common brands:
    (
    varilux digitime near
    varilux digitime mid
    varilux liberty
    varilux liberty 3.0
    varilux x track
    varilux x 4d
    varilux digitime.mid
    varilux x design ​​
    )

    If it is, return the brand and do not perform any other task. If it is not, go to the third task.

    Third task:

    Is the description one of the series of the more uncommon brands below?
    more uncommon brands:
    (varilux sport
    eyezen boost
    eyezen start
    varilux e design
    varilux roadpilot
    varilux sport wrap
    eyezen kids)

    If it is, return the brand and do not perform any other task. If it is not, return 'unknown'.

    Fourth task:

    Is the description one of the series of the most uncommon brands below?
    (varilux x track lite
    eyezen boost 0.4 0.6 0.85
    varilux track lite
    eyezen boost 0.4
    eyezen boost 0.85
    varilux xr track lite
    eyezen boost 0.6)




    If it is, return the brand and do not perform any other task. If it is not, return 'unknown'.

    Note: consider that physio 360 means that the series is varilux physio 3.0.
    Note: consider that liberty 360 means that the series is varilux liberty 3.0.

    Your response should be the brand of the lens. Your response should be one the options in 'possible brands'. Do not say anything else. Do not inclued brackets.
    
    Example 1:
    Description: "MF VX LIBERTY ORMA 400/300 OD(TRIO EASY CLEAN), MF VX LIBERTY ORMA 400/300 OE(TRIO EASY CLEAN)"
    Response: varilux liberty

    Example 2:
    Description: "VX XCLUSIVE ORMA  SURF, ANTIRREFLEXO CRIZAL SAPPHIRE HR VX XCLUSIVE, MONTAGEM ARO FECHADO, VX X DESIGN AIRWEAR  SURF, ANTIRREFLEXO CRIZAL SAPPHIRE HR VX X DESIGN, MONTAGEM ARO FECHADO, ESTOJO para receituario - Modelo LEMANS 16 X 6 X 5CM, VX X DESIGN AIRWEAR  SURF, ANTIRREFLEXO CRIZAL SAPPHIRE HR VX X DESIGN, MONTAGEM ARO FECHADO, ESTOJO para receituario - Modelo LEMANS 16 X 6 X 5CM"
    Response: varilux xclusive

    Example 3:
    Description: "VX E DESIGN STYLIS TRAN, ANTIRREFLEXO CRIZAL SAPPHIRE HR VX E DESIGN"
    Response: varilux e design

    Example 4:
    Description: "LT VARILUX PHYSIO 360 AIRWEAR BLUE UV CRZ SAPPHIRE HR, LT VARILUX PHYSIO 360 AIRWEAR TGEN8 CRZ SAPPHIRE HR"
    Response: varilux physio 3.0


    Answer only with the brand name or unknown and nothing else.

    Answer in lowercase.

    If you cannot find the brand, return 'unknown'.

    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that reads the description of a lens and extracts the brand of the lens."},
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
tqdm.pandas(desc="Classifying descriptions")
varilux_data['classification'] = varilux_data.head(max_rows if max_rows > 0 else len(varilux_data)).progress_apply(
    lambda row: classify_description(row['aggregated_descriptions'], client), axis=1)

# Show the result DataFrame
print(varilux_data.head(max_rows if max_rows > 0 else len(varilux_data)))

# Save the result
varilux_data.head(max_rows if max_rows > 0 else len(varilux_data)).to_csv('varilux_series_extracted.csv', index=False)

print(f"Processed and saved {min(max_rows, len(varilux_data)) if max_rows > 0 else len(varilux_data)} rows to varilux_series_extracted.csv")
