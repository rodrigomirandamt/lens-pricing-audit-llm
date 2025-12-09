## Auditoria de Notas Fiscais para Óticas com IA Generativa

Este repositório contém um **software completo de auditoria de notas fiscais para óticas no Brasil**.  
O sistema compara **contratos/tabelas de preço** (incluindo regras de markup) com as **notas fiscais efetivamente emitidas**, para descobrir se a ótica tem **crédito a receber** (casos em que pagou mais caro do que o previsto em contrato).

Para viabilizar essa auditoria de ponta a ponta, o projeto é dividido em fases:
- **Fase 1 – Construção da tabela de preço oficial** a partir de catálogos em PDF, usando IA generativa multimodal para extrair tabelas complexas de lentes.
- **Fase 2 – Leitura e classificação das notas fiscais**, usando IA generativa para entender descrições textuais de lentes e classificá-las nas mesmas dimensões da tabela de preço (série, material, família, coating, período).
- **Fase 3 – Cálculo de preço teórico, markup e crédito**, comparando o que foi cobrado em cada NF com o que deveria ter sido cobrado segundo a tabela e o contrato.

O objetivo deste repositório é ser **didático e leve**, mostrando como usar IA generativa para:
- extrair tabelas visuais em PDFs para dados estruturados,
- ler e classificar descrições livres de NF,
- construir um pipeline de auditoria numérica completo, de dados brutos a crédito calculado.

---

### Visão geral do pipeline de auditoria

- **Entrada principal**:
  - PDFs de catálogos de preço em `Tabela de Preço/`.
  - (Opcional para re-execução) imagens de tabelas já recortadas em subpastas de `extrator_tabela/`.
- **Etapas**:
  1. **Extração de imagens dos PDFs** (passo manual ou com outra ferramenta externa).
  2. **Leitura das imagens por IA generativa**:
     - Script: `extrator_tabela/table_extractor_varilux.py`.
     - Cada imagem é enviada para o modelo GPT‑4o (com visão) junto com um prompt detalhado e um exemplo de anotação.
     - A resposta é validada/parseada com **Pydantic** (`Lente` e `Table`) e salva em CSV.
  3. **Empilhamento e limpeza de tabelas**:
     - Script: `extrator_tabela/table_stacker.py`.
     - Concatena diversos CSVs de períodos diferentes em uma **tabela de preço completa**.

Os arquivos de imagem intermediários (screenshots das tabelas) **não são versionados no Git** para manter o repositório leve.  
Os **PDFs e o código** são suficientes para entender toda a solução e reimplementar o fluxo.

---

### Tecnologias usadas

- **Python 3.10+**
- **OpenAI Python SDK** – chamadas ao modelo GPT‑4o com visão
- **Pydantic** – definição e validação dos objetos de domínio (`Lente`, `Table`)
- **Pandas** – empilhamento e pós-processamento das tabelas
- **Pillow (PIL)** – manipulação de imagens (empilhar imagem real + imagem de exemplo)

As dependências principais estão listadas em `requirements.txt`.

---

### Estrutura principal do repositório

- **`Tabela de Preço/`**  
  Contém os **PDFs originais** dos catálogos de preço separados por período:
  - `1. 15Mar2023-15Ago2023/`
  - `2. 15Ago2023-15Jan2024/`
  - `3. 15Jan2024-15Set2024/`
  - `4. 15 Set 2024-/`

- **`calculo_credito_modelo_finetuned/`**
  Evolução do modelo padrão de crédito:
  - Reaproveita o mesmo conceito de auditoria, mas substitui várias chamadas isoladas à API (série, material, família, coating, período) por **um único modelo fine‑tuned**.
  - A pasta `finetuning/` contém os arquivos usados para treinar e testar o modelo customizado (ex.: `training_data.jsonl`, `test_data.jsonl`, `treino.csv`, `Fine-tuning_Preparation_Table.csv`), com exemplos reais rotulados a partir de clientes anteriores.
  - Scripts como `aclassify.py`, `aclassify_period.py`, `aprice.py` e `acredito.py` usam esse modelo fine‑tuned para:
    - classificar a linha da NF em todas as dimensões relevantes de uma vez,
    - associar o período e buscar o preço na tabela,
    - calcular o crédito em um fluxo mais simples e barato.
  - Na prática, isso reduz em **mais de 10x** o custo de classificação por nota, pois:
    - o prompt é muito menor,
    - e há apenas uma chamada de classificação por linha (em vez de uma por atributo).

- **`calculo_credito_modelo_padrao/`**
  - `notas fiscais/`  
    Notas fiscais reais (`CarolElano.xlsx` etc.), com descrições textuais complexas das lentes compradas.
  - `calculadora/`  
    Scripts que:
    - classificam cada linha de NF em `series`, `material`, `family` e `coating` usando IA generativa,
    - associam cada venda ao período correto de tabela de preço,
    - fazem o lookup do preço teórico,
    - aplicam o markup acordado e calculam o crédito.

- **`extrator_tabela/`**
  - `table_extractor_varilux.py`  
    Script principal de extração via IA generativa.  
    Lê imagens de tabelas em uma pasta, chama o modelo OpenAI e grava um CSV com todas as lentes.
  - `table_stacker.py`  
    Empilha vários CSVs (um por período) em um arquivo único de tabela de preço consolidada.
  - `example.png`  
    Imagem de exemplo usada como few-shot visual (empilhada com cada tabela real para ajudar o modelo).
  - Arquivos CSV gerados (não versionados se estiver usando o `.gitignore` deste repositório).

---

### Fase 1 – Extração da tabela de preço oficial (`table_extractor_varilux.py`)

Em alto nível:

- Define dois modelos Pydantic:
  - **`Lente`**: série, tipo, material, família, coating, preço e período.
  - **`Table`**: contém uma lista de `Lente`.
- Constrói um **prompt detalhado** explicando:
  - como identificar sub‑tabelas por material,
  - como mapear famílias, coatings e preços,
  - como tratar casos especiais (linhas com `-`, família `no_family`, colunas repetidas etc.).
- Para cada imagem na pasta:
  - opcionalmente empilha (`stack_images`) a tabela com `example.png`, criando uma imagem única com:
    - a tabela real em cima,
    - o exemplo anotado embaixo.
  - converte a imagem para base64 e envia para o endpoint de **chat multimodal**:
    - modelo: `gpt-4o-2024-08-06`
    - com `response_format=Table` (usando `.parse` da SDK).
  - converte a resposta JSON em lista de dicionários e adiciona a coluna `period` (lida de `period.txt` na pasta das imagens).
  - acumula todas as lentes em um único CSV por período.

Este design mostra como usar IA generativa não só para “texto livre”, mas para **extração estruturada com schema forte** (Pydantic), algo muito relevante em pipelines de dados reais.

---

### Fase 2 e 3 – Classificação das NFs e cálculo de crédito (modelo padrão)

Depois de construir a tabela de preço completa, o projeto avança para a análise das vendas reais para calcular **quanto crédito o cliente deveria ter** em relação às condições combinadas.

- **1. Dados de notas fiscais**
  - As NFs estão em `calculo_credito_modelo_padrao/notas fiscais/` (por exemplo, `CarolElano.xlsx`).
  - As descrições de itens são textuais e pouco padronizadas, exigindo interpretação inteligente para identificar qual lente foi vendida.
  - Um pré-processamento gera um CSV consolidado (ex.: `elano_varilux.csv`) com uma coluna de descrições agregadas (`aggregated_descriptions`).

- **2. Classificação das lentes com IA generativa**
  - Na pasta `calculo_credito_modelo_padrao/calculadora/`, cada script extrai um atributo da lente a partir da descrição:
    - `extract_series.py`: classifica a **série** da lente (ex.: `varilux xclusive`, `varilux comfort max`), retornando `varilux_series_extracted.csv`.
    - `extract_material.py`: identifica o **material** (ex.: `orma`, `airwear`, `stylis 1.67`), gerando `varilux_material_extracted.csv`.
    - `extract_family.py`: classifica a **família** (ex.: `blue uv`, `transitions gen 8 blue uv`, `xperio`, `coloracao padrao`), gerando `varilux_family_extracted.csv`.
    - `extract_coating.py`: identifica o **revestimento/coating** (ex.: `crizal sapphire hr`, `trio easy clean`, `verniz hc`), gerando `varilux_coating_extracted.csv`.
  - Todos esses scripts usam **GPT‑4o** com prompts bem específicos para mapear abreviações e padrões da indústria para um conjunto fechado de classes.

- **3. Merge das classificações com o período de tabela**
  - Script: `merge_classification_with_period.py`.
  - Passos principais:
    - Junta os resultados de família, coating, material e série em um único DataFrame.
    - Converte a data de emissão da NF (`data_emissao`) e classifica cada linha em um **período de tabela de preço** (mesmos rótulos usados na extração: `from 15 Mar 2023 inclusive to 15 Ago 2023`, etc.).
    - Ajusta alguns valores de coating (por exemplo, `sem ar` / `stand ar` → `verniz hc`) para alinhar com o dicionário da tabela de preço.
    - Salva o resultado em um arquivo como `merged_varilux_data_with_period.csv`.

- **4. Busca do preço teórico na tabela de preço**
  - Script: `price_lookup2.py`.
  - Faz um `merge` entre:
    - os dados classificados + período (`merged_varilux_data_with_period.csv`),
    - a tabela de preço consolidada (`complete_price_table.csv`) produzida pelo extrator de tabelas.
  - Chave de junção: `period`, `material`, `family`, `series`, `coating`.
  - Possui um refinamento para casos em que a família vem como `no_family`: tenta uma segunda busca assumindo `blue uv` quando isso faz sentido, para maximizar o número de linhas com preço encontrado.
  - Gera um CSV intermediário (ex.: `merged_data_with_prices.csv`) com o **preço de tabela (sellout)** para cada item vendido.

- **5. Aplicação de markup**
  - Script: `set_markup.py`.
  - Define um **markup alvo por série** (por exemplo, 4.5x para linhas de entrada e 5x para linhas mais premium).
  - Cria a coluna `markup` a partir de `series` e grava o resultado em `merged_data_with_prices_and_markup.csv`.

- **6. Cálculo de crédito**
  - Script: `credit_calculation.py`.
  - Etapas:
    - Renomeia o preço de tabela para `sellout_price`.
    - Calcula o **preço de referência na condição combinada** (`sellin_price = sellout_price / markup`).
    - Calcula o **crédito** como `total_invoice - sellin_price`.
    - Cria a coluna `positive_credit`, que só considera créditos positivos (casos em que o cliente pagou mais do que o combinado).
    - Reorganiza e traduz os nomes das colunas para português de negócio (`preco_brochura`, `preco_condicao`, `credito`, `credito_positivo` etc.).
  - O resultado final é um CSV (por exemplo, `credit_calculation.csv` / `credito_elano.csv`) que mostra, linha a linha, **quanto crédito o cliente tem direito** com base nas regras de preço acordadas.

Esse fluxo complementa a parte de extração de tabela de preço e mostra o uso da IA generativa **de ponta a ponta**: desde a leitura das tabelas PDF até a reconciliação de notas fiscais reais com a política comercial do cliente.

---

### Como rodar o projeto localmente

1. **Clonar o repositório**:

```bash
git clone <URL_DO_SEU_REPOSITORIO>
cd auditoria
```

2. **Criar e ativar um ambiente virtual (opcional, mas recomendado)**:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS / Linux
# No Windows (PowerShell):
# .venv\\Scripts\\Activate.ps1
```

3. **Instalar dependências**:

```bash
pip install -r requirements.txt
```

4. **Configurar a variável de ambiente da OpenAI**:

```bash
export OPENAI_API_KEY="sua_chave_aqui"  # macOS / Linux
# No Windows (PowerShell):
# $Env:OPENAI_API_KEY="sua_chave_aqui"
```

5. **Preparar uma pasta de imagens de tabelas**:

Como os arquivos de imagem não são versionados:

- Escolha um catálogo (um dos PDFs em `Tabela de Preço/`) e extraia manualmente as imagens das páginas de interesse (por exemplo, com Preview, Acrobat ou outra ferramenta).
- Salve as imagens (PNG/JPEG) em uma pasta, por exemplo:
  - `extrator_tabela/tabelas_imagens_varilux_15Mar2023-15Ago2023/`
- Dentro dessa mesma pasta, crie um arquivo `period.txt` com o texto que você quer que apareça na coluna `period` (por exemplo, `from 15 Mar 2023 inclusive to 15 Ago 2023`).

6. **Executar o extrator**:

```bash
cd extrator_tabela
python table_extractor_varilux.py
```

O script vai pedir o caminho da pasta com as imagens:

```text
Please enter the path to the folder containing images:
```

Informe algo como:

```text
/caminho/completo/para/extrator_tabela/tabelas_imagens_varilux_15Mar2023-15Ago2023
```

No final, ele criará um CSV na mesma pasta em que o script estiver sendo executado, com nome baseado no valor de `period.txt` (por exemplo, `from 15 Mar 2023 inclusive to 15 Ago 2023.csv`).

7. **Empilhar as tabelas em uma tabela única (opcional)**:

Depois que você tiver vários CSVs (um por período), ajuste a lista `csv_files` em `table_stacker.py` conforme os nomes reais dos arquivos e rode:

```bash
cd extrator_tabela
python table_stacker.py
```

Isso gerará um arquivo `complete_price_table.csv` com todas as linhas dos períodos configurados.

---

### .gitignore e dados pesados

Para manter o repositório enxuto:

- O arquivo `.gitignore` deste projeto **ignora automaticamente**:
  - arquivos de imagem (`*.png`, `*.jpeg`, `*.jpg`),
  - arquivos CSV e planilhas (`*.csv`, `*.xlsx`),
  - pastas antigas ou intermediárias (`extrator_tabela/OLD/`, `tabelas_imagens/`, `tabelas imagens/`),
  - ambientes virtuais e arquivos temporários de Python.

Assim, você pode subir tranquilamente **apenas**:
- o **código**,
- os **PDFs** em `Tabela de Preço/`,
- e arquivos auxiliares leves (como `example.png`, se desejar).

Caso queira versionar algum CSV de exemplo, basta remover essa extensão ou criar uma exceção no `.gitignore`.

---

### Destaques técnicos do projeto

Este projeto demonstra:

- Uso de **IA generativa multimodal** para resolver um problema real de extração de dados de negócio (tabelas de precificação).
- Combinação de:
  - engenharia de prompt estruturada,
  - definição de schema forte com Pydantic,
  - manipulação de imagens,
  - pós-processamento de dados com Pandas.
- Boas práticas de:
  - integração com APIs de IA,
  - desenho de pipelines de dados reprodutíveis,
  - organização e versionamento de projeto.



