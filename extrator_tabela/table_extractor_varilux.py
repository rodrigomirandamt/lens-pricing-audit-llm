import os
import time
import json
import base64
from PIL import Image
import io
import sys
import csv 

from pydantic import BaseModel, Field, validator
from typing import Optional, List

from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

class Lente(BaseModel):
    series: str = Field(
        description=(
            "The series of the lens. Examples: 'varilux xclusive', 'varilux comfort max', 'eyezen boost 0.4', 'eyezen boost', 'varilux digitime near'. "
            "There are many other possible series names."
        )
    )
    type: str = Field(
        description=(
            "The type of lens. This field can only have four possible values: 'regular', 'solar', 'coloracao', or 'polarizada'. "
            "The type is indicated right above the brand name. "
            "If there is no type indicated, set this value to 'regular'. "
            "This value may also appear in uppercase in the image."
        )
    )
    material: str = Field(
        description=(
            "The material of the lens. The material can only have the following values: 'orma', 'airwear', 'stylis 1.67', 'stylis 1.74', 'tfl', 'orma 0.80', 'orma 1.30', or 'mineral 1.6'."
        )
    )
    family: str = Field(
        description=(
            "The family of the lens. This field can only have the following values: 'blue uv', 'transitions gen 8 blue uv', 'transitions extractive blue uv', 'xperio', 'coloracao padrao', 'coloracao especial'"
            "when classifying the family in the first row of a sub-table, if 'BLUE UV' is not present, set this field to 'no_family'."
            "The family information in the rowheader and is generally followed by a '+', except for 'blue uv', which is written in a special font. "
            "if a lens is 'solar', the family is 'xperio'"
            "if a lens is 'coloracao', the family is 'coloracao padrao' or 'coloracao especial'"
            
        )
    )
    coating: str = Field(
        description=(
            "The coating or treatment of the lens. Examples include 'crizal prevencia', 'crizal sapphire hr', 'optifog', 'verniz hc', and 'sem ar'. "
            "Coating information is found in the column headers of the table. "
            "Ignore columns titled 'MARCAÇÃO' and 'ESFÉRICO'."
        )
    )
    price: float = Field(
        description=(
            "The price of the lens, represented as a positive numerical value. "
            "Ignore any price that is not a positive number. "
            "Ignore entries with a '-' sign where the price should be, do not ignore it, as they represent lenses that are not sold."
        )
    )
    period: str = Field(
        description=(
            "The period during which this lens data is valid. This information is read from a file called 'period.txt'."
        )
    )


    @validator("material")
    @classmethod
    def convert_material_to_uppercase(cls, v):
        return v.upper()

    class Config:
        extra = "forbid"
        
# This class defines each individual table. It includes all common characteristics of lenses in a particular table plus specific attributes in the Lens class.
class Table(BaseModel):
    lenses: List[Lente] = Field(
        description=(
            "A list of LensAdditionalAttributes objects representing the different lenses in the series, "
            "each with their respective price, attributes and other information."
        )
    )

    class Config:
        extra = "forbid"

system_prompt = f"""
You will be provided with a table that contains prices for different lenses. The table also contains information about the series, material, family, coating and treatment of the lenses.
You will also be provided with an example of a table with the identification of sub-tables and extraction of information of a few lenses. Do not extract information from the example.
You will answer in the defined structured way.
"""

prompt = f"""
context:
You are provided with a table containing several sub-tables. Each sub-table represents a different material, which is indicated in a grey area at the start of the sub-table. The sub-tables are vertically stacked, and each sub-table shares the same column headers. Each row in a sub-table represents a specific lens configuration, where the material, family (if present), price, and coating are defined.

Task:
Your objective is to extract structured information from each sub-table by following these steps:

1. Identify the main table:
    - the main table has the lens series in the left row header and the column names in the first row. The main table contains all the sub-tables.
    - identify the series of the lenses in the main table, which will be the series of all lenses in the sub-tables.
    - identify the type of the lenses in the main table, which will be the type of all lenses in the sub-tables.

2. **Identify the sub-tables**:
   - Each sub-table starts with a grey area indicating the material name (e.g., 'Orma', 'Airwear', etc.). The material will be the same for all lenses in the sub-table.
   - Count how many sub-tables there are and extract the material name from each one.

3. **Process each sub-table**:
    - verify if there are two or three columns with the same prices. If there are, consider them separate columns. This only means that the price is the same for different coatings.
   - For each sub-table, count how many rows there are, how many columns there are and how many lenses there are.
   - Indentify the row headers of each row. Each row has a separate row header. Each row header occupies the same column where the series of the lenses is located. Make sure you read information across the entire row header in each row.
   - If the first row of the sub-table does not contain 'BLUE UV', the family of all lenses in the first row is 'no_family'. This is the only case where the family is no_family.
   - Starting with the first row, minding the case of no_family, identify the family of the lenses in each row look at its rowheader on the same row. If a row header contains 'BLUE UV' and nothing else, or if the row header contains only 'BLUE UV' and the name of the material, the family is also 'blue uv'.
   - Next, for each row, starting from the leftmost column, identify the price in each column. If the price is a positive number, associate it with the column header to determine the coating of the lens.

Instructions:
- Format of the grey area and rows: the grey area may have 1 to 4 rows. Sometimes it starts with no family, then 'BLUE UV' in the next, then transations gen 8 blue uv, and finally transitions extractive blue uv. Sometimes it is only BlUE UV, and so on.
- **Material**: The material is found in the grey area at the start of each sub-table.
- **Family**: Family information is generally to the left of the price in the rowheader. If no family is visible in the rowheader, set this field to 'no_family'.
- **Coating**: The coating is found in the column headers, which apply to each price in that column.
- **Price**: Only extract positive prices. Ignore prices that are not positive numbers or marked with a '-'.
- **Type** the type of the lenses is the same for all lenses in the sub-table and can only have the following values: 'regular', 'solar', 'coloracao', or 'polarizada'.

Deliver the output in a structured format, ensuring each lens is described by its type, material, family, price, and coating.
"""


# Function to encode the image
def encode_image(image):
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# Function to stack images vertically
def stack_images(image_path, example_path):
    image = Image.open(image_path)
    example = Image.open(example_path)
    
    # Resize the example image to match the width of the main image
    example = example.resize((image.width, int(example.height * image.width / example.width)))
    
    # Create a new image with the combined height
    combined = Image.new('RGB', (image.width, image.height + example.height))
    
    # Paste the images
    combined.paste(image, (0, 0))
    combined.paste(example, (0, image.height))
    
    return combined

# Function to call OpenAI API for each image
def call_openai_api(system_prompt, prompt, base64_image):
    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
            ]
        }
    ]
    # Call the OpenAI API
    completion = client.beta.chat.completions.parse(
        model="gpt-4o-2024-08-06", messages=messages, temperature=0, response_format=Table
    )
    return completion

# Function to process multiple images and store the extracted data in a CSV
def process_images_from_folder(folder_path):
    all_lenses_data = []
    
    # Read the period from period.txt
    period_file_path = os.path.join(folder_path, 'period.txt')
    try:
        with open(period_file_path, 'r') as period_file:
            period = period_file.read().strip()
        output_file = f"{period}.csv"
    except FileNotFoundError:
        print("Warning: period.txt not found. Using 'output.csv' as the default filename.")
        period = ""
        output_file = 'output.csv'
    
    # Get the list of images in the folder
    image_files = [f for f in os.listdir(folder_path) if f.endswith((".png", ".jpg", ".jpeg"))]
    total_images = len(image_files)
    
    print(f"Total images found: {total_images}")
    
    if total_images == 0:
        print("No images found in the specified folder. Please check the folder path and try again.")
        return
    
    # Path to the example image (in the same directory as the script)
    script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    example_path = os.path.join(script_dir, 'example.png')
    
    # Check if example.png exists
    if not os.path.exists(example_path):
        print("Warning: 'example.png' not found in the script directory. Proceeding without stacking.")
    
    start_time = time.time()
    
    # Iterate over all images in the folder
    for idx, filename in enumerate(image_files):
        image_path = os.path.join(folder_path, filename)
        
        if os.path.exists(example_path):
            # Stack the current image with example.png
            combined_image = stack_images(image_path, example_path)
            base64_image = encode_image(combined_image)
        else:
            # If example.png doesn't exist, just encode the original image
            base64_image = encode_image(Image.open(image_path))

        # Call OpenAI API for the image, now using the detailed prompt
        completion = call_openai_api(system_prompt, prompt, base64_image)

        # Extract data from the completion result
        message_content = completion.choices[0].message.content
        content_dict = json.loads(message_content)
        lenses_data = content_dict['lenses']

        # Add period to each lens data
        for lens in lenses_data:
            lens['period'] = period

        # Append to all lenses data
        all_lenses_data.extend(lenses_data)

        # Calculate and display progress
        elapsed_time = time.time() - start_time
        images_processed = idx + 1
        images_remaining = total_images - images_processed
        avg_time_per_image = elapsed_time / images_processed
        estimated_time_remaining = avg_time_per_image * images_remaining

        print(f"Processed image {images_processed}/{total_images}: {filename}")
        print(f"Time elapsed: {elapsed_time:.2f} seconds")
        print(f"Estimated time remaining: {estimated_time_remaining:.2f} seconds")
        print("--------------------")
    
    # Write all data to a single CSV
    if all_lenses_data:
        with open(output_file, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=all_lenses_data[0].keys())
            writer.writeheader()
            writer.writerows(all_lenses_data)
        print(f"Data from all images has been written to {output_file}")
    else:
        print("No lens data was extracted from the images. The output file was not created.")

    total_time = time.time() - start_time
    print(f"Total processing time: {total_time:.2f} seconds")

# Ask the user to input the path to the folder
folder_path = input("Please enter the path to the folder containing images: ")
process_images_from_folder(folder_path)
