import pandas as pd

# Load the CSV file
df = pd.read_csv('merged_data_with_prices_and_markup.csv')

# Step 1: Rename the 'price' column to 'sellout_price'
df.rename(columns={'price': 'sellout_price'}, inplace=True)

# Step 2: Create a new column 'sellin_price' which is 'sellout_price' divided by 'markup'
df['sellin_price'] = (df['sellout_price'] / df['markup']).round(2)

# Step 3: Create a new column 'credit', which is 'total_invoice' - 'sellin_price'
df['credit'] = (df['total_invoice'] - df['sellin_price']).round(2)

# Step 4: Create a new column 'positive_credit', which is equal to 'credit' if 'credit' > 0, otherwise 0
df['positive_credit'] = df['credit'].apply(lambda x: round(x, 2) if x > 0 else 0)

# New Step: Calculate and print the sum of the 'positive_credit' column
total_positive_credit = df['positive_credit'].sum()
print(f"The sum of positive credits is: {total_positive_credit:.2f}")

# Rearrange columns to bring total_invoice next to sellin_price
columns_order = [
    'Unnamed: 0', 'NF', 'data_emissao', 'CNPJ', 'Razão Social',
    # Remove 'infNFe_id' from this list
    'aggregated_descriptions', 'family', 'coating', 'material', 'series', 'period',
    'sellout_price', 'markup', 'sellin_price', 'total_invoice', 'credit', 'positive_credit'
]

# Filter columns_order to include only existing columns
columns_order = [col for col in columns_order if col in df.columns]

df = df[columns_order]

# Translate column headers to Portuguese
translation_dict = {
    'Unnamed: 0': 'ID',
    'NF': 'NF',
    'Natureza de Operação': 'natureza_operacao',
    'Ordem de Serviço': 'ordem_servico',
    'CNPJ': 'CNPJ_Emitente',
    'Razão Social': 'nome_emitente',
    'Nome Fantasia': 'loja',
    'data_emissao': 'data_emissao',
    'aggregated_descriptions': 'Descricoes_Agregadas',
    'family': 'familia',
    'coating': 'revestimento',
    'material': 'material',
    'series': 'serie',
    'period': 'periodo',
    'sellout_price': 'preco_brochura',
    'markup': 'markup',
    'sellin_price': 'preco_condicao',
    'total_invoice': 'valor_total_nf',
    'credit': 'credito',
    'positive_credit': 'credito_positivo'
}

df.rename(columns=translation_dict, inplace=True)

# Save the updated DataFrame to a new CSV file
df.to_csv('credit_calculation.csv', index=False)
