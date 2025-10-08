#!/usr/bin/env python
# coding: utf-8

# # INTRODUÇÃO 
# # Análise de Dados: Vendas e Marketing
# **Autor(a)**: Jeniffer Monteiro 
# **Data**: 2025-09-30
# 
# ## Objetivo:
# Realizar análises exploratórias e integradas sobre dados de vendas e marketing, respondendo às perguntas propostas e oferecendo insights adicionais que ajudem na tomada de decisão do negócio.

# # Importação de Bibliotecas

# In[1]:


import pyodbc
import pymysql
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from typing import Literal
from datetime import datetime
from pandas.tseries.offsets import DateOffset


# # Conexão com o Banco de Dados SQLite

# In[2]:


def conectar_ao_banco(caminho_db):
    try:
        conn = sqlite3.connect(caminho_db)
        print("Conexão com banco de dados estabelecida com sucesso.\n")
        return conn
    except sqlite3.Error as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        return None

# Caminho do banco de dados
caminho_db = r"C:\Users\gege_\Downloads\vendas_marketing.db"
conn = conectar_ao_banco(caminho_db)

if conn is None:
    raise SystemExit("Encerrando execução. Não foi possível conectar ao banco de dados.")


# # Visão Geral dos Dados

# In[3]:


def carregar_tabelas(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        return [t[0] for t in cursor.fetchall()]
    except sqlite3.Error as e:
        print(f"Erro ao buscar tabelas: {e}")
        return []

def carregar_dataframe(nome_tabela, conn):
    try:
        df = pd.read_sql(f"SELECT * FROM {nome_tabela};", conn)
        return df
    except Exception as e:
        print(f"Erro ao carregar tabela {nome_tabela}: {e}")
        return pd.DataFrame()

# Descrições das tabelas
descricoes = {
    "Clientes": "Informações sobre os clientes, como nome, segmento (B2B ou B2C) e cidade.",
    "Campanhas_Marketing": "Informações sobre as campanhas de marketing realizadas.",
    "Interacoes_Marketing": "Registros de interações dos clientes com as campanhas.",
    "Produtos": "Dados dos produtos disponíveis para venda.",
    "Vendas": "Registros de transações de vendas."
}

# Carregando as tabelas
tabelas = carregar_tabelas(conn)
dfs = {}

print("Carregando tabelas e exibindo descrições:\n")
for nome in tabelas:
    descricao = descricoes.get(nome, "Descrição não disponível.")
    print(f"{nome}: {descricao}")

    df = carregar_dataframe(nome, conn)
    dfs[nome] = df
    globals()[f"df_{nome.lower()}"] = df

    print(f" - Linhas: {df.shape[0]}, Colunas: {df.shape[1]}")
    display(df.head(3))
    print("-" * 40)

print("Todas as tabelas foram carregadas como DataFrames.\n")


# # Análise de Vendas

# ## Total de Vendas por Canal:
# ### Calcule o valor total de vendas por canal de aquisição (Outbound vs Inbound) em um período específico (por exemplo, no último trimestre).

# In[4]:


# Converte a coluna de data para datetime
df_vendas['data_venda'] = pd.to_datetime(df_vendas['data_venda'])


# In[5]:


# Definir a data limite - último trimestre
data_max = df_vendas['data_venda'].max()
data_limite = data_max - pd.DateOffset(months=3)


# In[6]:


# Filtrar vendas do último trimestre
df_ultimo_trimestre = df_vendas[df_vendas['data_venda'] >= data_limite]


# In[61]:


# Agrupar por canal e somar o valor das vendas
vendas_por_canal = (
    df_ultimo_trimestre
    .groupby('canal_aquisicao')['valor_total']
    .sum()
    .reset_index()
    .sort_values(by='valor_total', ascending=False)
)
print("Total de vendas por canal no ultimo trimestre:")
display(vendas_por_canal)


# In[8]:


# Visualização do resultado
plt.figure(figsize=(8,5))
sns.barplot(data=vendas_por_canal, x='canal_aquisicao', y='valor_total', palette='magma')
plt.title('Total de Vendas por Canal no Último Trimestre')
plt.xlabel('Canal de Aquisição')
plt.ylabel('Valor Total de Vendas')
plt.tight_layout()
plt.show()


# ## Top Produtos:
# ### Identifique os 5 produtos com maior volume de vendas e calcule a margem de lucro média para esses produtos.

# In[9]:


#Unir df_vendas com df_produtos para obter info de preço e custo
df_merged = df_vendas.merge(df_produtos, on='id_produto', how='left')


# In[10]:


# Calcula lucro por item (preço - custo)
df_merged['lucro_unitario'] = df_merged['preco_unitario'] - df_merged['custo_unitario']
df_merged['lucro_total'] = df_merged['lucro_unitario'] * df_merged['quantidade']


# In[11]:


# Agrupa por produto e somar quantidade total vendida
vendas_produto = (
    df_merged
    .groupby(['id_produto', 'nome_produto'])
    .agg({
        'quantidade': 'sum',
        'lucro_total': 'sum',
        'valor_total': 'sum'  # Receita bruta
    })
    .reset_index()
)


# In[12]:


# Identifica os 5 produtos com maior volume de vendas
top5_produtos = vendas_produto.sort_values(by='quantidade', ascending=False).head(5)


# In[13]:


# Passo 5: Calcular margem de lucro média para esses produtos
# Margem = Lucro / Receita
top5_produtos['margem_lucro'] = top5_produtos['lucro_total'] / top5_produtos['valor_total']


# In[14]:


# Resultado final
print("Top 5 produtos mais vendidos com margem de lucro média:")
display(top5_produtos[['id_produto', 'nome_produto', 'quantidade', 'margem_lucro']])


# In[15]:


# Ordenar produtos por quantidade para o gráfico
top5_produtos = top5_produtos.sort_values(by='quantidade', ascending=True)

# Configurar visualização
fig, ax1 = plt.subplots(figsize=(10, 6))

# Barras de quantidade vendida
color1 = 'tab:blue'
sns.barplot(
    x='quantidade',
    y='nome_produto',
    data=top5_produtos,
    ax=ax1,
    color=color1,
    label='Quantidade Vendida'
)
ax1.set_xlabel('Quantidade Vendida')
ax1.set_ylabel('Produto')
ax1.tick_params(axis='x', labelcolor=color1)
plt.title('Top 5 Produtos Mais Vendidos e sua Margem de Lucro')

# Eixo secundário para margem de lucro
ax2 = ax1.twiny()
color2 = 'tab:orange'
sns.pointplot(
    x='margem_lucro',
    y='nome_produto',
    data=top5_produtos,
    ax=ax2,
    color=color2,
    label='Margem de Lucro (%)'
)
ax2.set_xlabel('Margem de Lucro')
ax2.tick_params(axis='x', labelcolor=color2)

# Ajustar layout
fig.tight_layout()
plt.show()


# ## Segmentação de Clientes:
# ### Compare o ticket médio entre os clientes dos segmentos B2B e B2C.

# In[60]:


# Une vendas com clientes para obter segmento
df_vendas_segmento = df_vendas.merge(df_clientes[['id_cliente', 'segmento']], on='id_cliente', how='left')

# Calcular ticket médio por segmento 
ticket_medio_segmento = df_vendas_segmento.groupby('segmento')['valor_total'].mean().reset_index()

print("Ticket médio por segmento:")
display(ticket_medio_segmento)


# ## Sazonalidade:
# ### Analise o padrão de vendas ao longo do ano, identificando picos e quedas, e proponha possíveis explicações baseadas no comportamento de compra.

# In[17]:


# Garante que a data_venda está no formato datetime
df_vendas['data_venda'] = pd.to_datetime(df_vendas['data_venda'])


# In[18]:


# Extrai ano e mes da data de venda
df_vendas['ano_mes'] = df_vendas['data_venda'].dt.to_period('M')


# In[19]:


# Agrupar por ano e mes, somando o valor total das vendas
vendas_por_mes = df_vendas.groupby('ano_mes')['valor_total'].sum().reset_index()


# In[20]:


# Converter para datetime para facilitar o gráfico
vendas_por_mes['ano_mes'] = vendas_por_mes['ano_mes'].dt.to_timestamp()


# In[21]:


# Visualização
plt.figure(figsize=(12,6))
sns.lineplot(data=vendas_por_mes, x='ano_mes', y='valor_total', marker='o')
plt.title('Padrão de Vendas Mensais ao Longo do Ano')
plt.xlabel('Mês')
plt.ylabel('Valor Total de Vendas (R$)')
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.show()


# # Análise de Marketing

# ## Eficiência das Campanhas:
# ### Determine quais campanhas tiveram maior taxa de conversão, relacionando o número de interações do tipo "Conversão" com o orçamento e custo das campanhas.

# In[22]:


def calcular_eficiencia_campanhas(
    df_interacoes: pd.DataFrame, 
    df_campanhas: pd.DataFrame, 
    tipo_interacao: str = "Conversão",
    criterio_ordenacao: Literal['custo', 'orcamento'] = 'custo'
) -> pd.DataFrame:
    """
    Calcula a eficiência das campanhas com base no número de conversões
    e relaciona com orçamento e custo da campanha.

    Parâmetros:
    - df_interacoes: DataFrame com as interações de marketing.
    - df_campanhas: DataFrame com os dados das campanhas.
    - tipo_interacao: tipo de interação a filtrar (default: "Conversão").
    - criterio_ordenacao: critério para ordenar ('custo' ou 'orcamento').

    Retorna:
    - DataFrame com campanhas ordenadas pela taxa de conversão relativa.
    """
    # Validação simples do critério de ordenação
    if criterio_ordenacao not in ('custo', 'orcamento'):
        raise ValueError("criterio_ordenacao deve ser 'custo' ou 'orcamento'")

    # Filtrar interações do tipo específico
    df_filtrado = df_interacoes[df_interacoes['tipo_interacao'] == tipo_interacao]

    # Contar conversões por campanha
    conversoes = df_filtrado.groupby('id_campanha').size().reset_index(name='total_conversoes')

    # Juntar com dados das campanhas para pegar orçamento e custo
    df_merge = conversoes.merge(df_campanhas, on='id_campanha', how='left')

    # Evitar divisão por zero - substituir zero por NaN para evitar erros
    df_merge['orcamento'].replace(0, pd.NA, inplace=True)
    df_merge['custo'].replace(0, pd.NA, inplace=True)

    # Calcular taxas de conversão relativas
    df_merge['conversoes_por_orcamento'] = df_merge['total_conversoes'] / df_merge['orcamento']
    df_merge['conversoes_por_custo'] = df_merge['total_conversoes'] / df_merge['custo']

    # Ordenar conforme critério escolhido
    coluna_ordenacao = f'conversoes_por_{criterio_ordenacao}'
    df_resultado = df_merge.sort_values(by=coluna_ordenacao, ascending=False)

    # Resetar índice para limpeza
    df_resultado.reset_index(drop=True, inplace=True)

    return df_resultado


# In[23]:


# Uso da função 

resultado = calcular_eficiencia_campanhas(
    df_interacoes=df_interacoes_marketing, 
    df_campanhas=df_campanhas_marketing, 
    tipo_interacao='Conversão',
    criterio_ordenacao='custo'
)

# Exibir resultados relevantes
display(resultado[['id_campanha', 'nome_campanha', 'total_conversoes', 'orcamento', 'custo', 'conversoes_por_orcamento', 'conversoes_por_custo']])


# ## Canais de Marketing
# ### Analise qual canal de marketing (Email, Google Ads, Meta Ads, etc.) gera maior engajamento dos clientes, baseado nas interações registradas.

# In[24]:


# Juntar interações com campanhas para obter o canal
df_interacoes_canal = df_interacoes_marketing.merge(
    df_campanhas_marketing[['id_campanha', 'canal_marketing']], 
    on='id_campanha', 
    how='left'
)


# In[25]:


# Contar total de interações por canal
interacoes_por_canal = df_interacoes_canal.groupby('canal_marketing').size().reset_index(name='total_interacoes')


# In[26]:


# Ordenar por total de interações
interacoes_por_canal = interacoes_por_canal.sort_values(by='total_interacoes', ascending=False)


# In[27]:


# Mostrar tabela com resultado
print("Total de interações por canal de marketing:")
display(interacoes_por_canal)


# In[28]:


# Visualização - gráfico de barras
plt.figure(figsize=(10,6))
sns.barplot(data=interacoes_por_canal, x='canal_marketing', y='total_interacoes', palette='viridis')
plt.title('Engajamento por Canal de Marketing (Total de Interações)')
plt.xlabel('Canal de Marketing')
plt.ylabel('Total de Interações')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# # Análise Integrada (Vendas e Marketing)

# ## Relação Temporal:
# ### Investigue se há um aumento nas vendas de determinados produtos logo após o início de uma campanha de marketing.

# In[29]:


# Garante formatos datetime
df_campanhas_marketing['data_inicio'] = pd.to_datetime(df_campanhas_marketing['data_inicio'])
df_vendas['data_venda'] = pd.to_datetime(df_vendas['data_venda'])


# In[30]:


# Merge vendas com campanhas para associar data_inicio da campanha
df_vendas_campanhas = (
    df_vendas
    .merge(
        df_campanhas_marketing[['id_campanha', 'data_inicio']], 
        on='id_campanha', 
        how='left'
    )
    .dropna(subset=['data_inicio'])  # Remover vendas sem campanha associada
)


# In[31]:


# Calcula a diferença de dias entre venda e início da campanha
df_vendas_campanhas['dias_rel_campanha'] = (
    df_vendas_campanhas['data_venda'] - df_vendas_campanhas['data_inicio']
).dt.days


# In[32]:


# Filtrar vendas no período de interesse: de 7 dias antes até 14 dias após início da campanha
janela_inicio, janela_fim = -7, 14
df_analise = df_vendas_campanhas[
    df_vendas_campanhas['dias_rel_campanha'].between(janela_inicio, janela_fim)
].copy()


# In[33]:


# Classifica as vendas em 'Antes' ou 'Depois' da campanha
df_analise['periodo'] = df_analise['dias_rel_campanha'].apply(lambda x: 'Antes' if x < 0 else 'Depois')


# In[34]:


# Agrupar vendas por produto e período
df_agrupado = (
    df_analise
    .groupby(['id_produto', 'periodo'])['quantidade']
    .sum()
    .unstack(fill_value=0)  # Pivot 'periodo' para colunas, preenchendo NaN com 0
    .reset_index()
)


# In[35]:


# Garantir que as colunas 'Antes' e 'Depois' existem
for periodo in ['Antes', 'Depois']:
    if periodo not in df_agrupado.columns:
        df_agrupado[periodo] = 0


# In[36]:


# Calcular variação percentual, tratando divisão por zero
df_agrupado['variacao_%'] = (
    (df_agrupado['Depois'] - df_agrupado['Antes']) /
    df_agrupado['Antes'].replace(0, pd.NA)
) * 100

df_agrupado['variacao_%'] = df_agrupado['variacao_%'].fillna(100.0)


# In[37]:


# Acrescentar nome do produto para melhor interpretação
df_agrupado = df_agrupado.merge(
    df_produtos[['id_produto', 'nome_produto']],
    on='id_produto',
    how='left'
)


# In[38]:


# Ordenar pelo maior aumento percentual e exibir resultados relevantes
df_agrupado = df_agrupado.sort_values(by='variacao_%', ascending=False)

display(df_agrupado[['nome_produto', 'Antes', 'Depois', 'variacao_%']])


# ## Análise Regional
# ### Explore se determinadas cidades apresentam melhor resposta às campanhas de marketing e como isso se reflete nas vendas.

# In[39]:


# Garantir datas no formato datetime
df_campanhas_marketing['data_inicio'] = pd.to_datetime(df_campanhas_marketing['data_inicio'])
df_vendas['data_venda'] = pd.to_datetime(df_vendas['data_venda'])


# In[40]:


# Unir tabelas: Vendas + Campanhas + Clientes para trazer cidade e data da campanha
df_vendas_campanhas = (
    df_vendas
    .merge(df_campanhas_marketing[['id_campanha', 'nome_campanha', 'data_inicio']], on='id_campanha', how='left')
    .merge(df_clientes[['id_cliente', 'cidade']], on='id_cliente', how='left')
    .dropna(subset=['data_inicio', 'cidade'])  # Remover registros sem campanha ou cidade
)


# In[41]:


# Calcular dias entre venda e início da campanha para analisar vendas pós-campanha
df_vendas_campanhas['dias_rel_campanha'] = (df_vendas_campanhas['data_venda'] - df_vendas_campanhas['data_inicio']).dt.days


# In[42]:


# Considerar vendas no período -7 a +14 dias em relação à campanha para captar resposta próxima à ação
periodo_inicio, periodo_fim = -7, 14
df_regional_analise = df_vendas_campanhas[
    df_vendas_campanhas['dias_rel_campanha'].between(periodo_inicio, periodo_fim)
].copy()


# In[43]:


# Agrupar por cidade e campanha, somando valor total vendido e quantidade
df_resumo = (
    df_regional_analise
    .groupby(['cidade', 'nome_campanha'])
    .agg(
        total_vendas_valor=pd.NamedAgg(column='valor_total', aggfunc='sum'),
        total_vendas_quantidade=pd.NamedAgg(column='quantidade', aggfunc='sum'),
        num_vendas=pd.NamedAgg(column='id_venda', aggfunc='count')
    )
    .reset_index()
)


# In[44]:


# Para contextualizar, podemos relacionar com orçamento e custo da campanha
df_campanha_info = df_campanhas_marketing[['nome_campanha', 'orcamento', 'custo']].drop_duplicates()

df_resumo = df_resumo.merge(df_campanha_info, on='nome_campanha', how='left')


# In[45]:


# Calcular retorno sobre investimento simplificado (ROI) por cidade e campanha
df_resumo['roi_estimado'] = (df_resumo['total_vendas_valor'] - df_resumo['custo']) / df_resumo['custo']


# In[46]:


# Ordenar para encontrar cidades com melhor resposta por campanha
df_resumo = df_resumo.sort_values(['nome_campanha', 'roi_estimado'], ascending=[True, False])

# Mostra o resultado
display(df_resumo.head(20))


# # Proposta

# ## Inteligência Comercial Integrada: Otimização de Receita e Marketing por Perfil de Cliente
# ### Unificar dados de vendas, clientes e marketing para entender quais perfis de clientes geram mais receita, quais campanhas realmente funcionam e como alocar esforços de marketing e vendas para maximizar resultados.

# In[47]:


#Garantir formatos datetime
for col in ['data_venda']:
    df_vendas[col] = pd.to_datetime(df_vendas[col])

for col in ['data_inicio', 'data_fim']:
    df_campanhas_marketing[col] = pd.to_datetime(df_campanhas_marketing[col])

df_interacoes_marketing['data_interacao'] = pd.to_datetime(df_interacoes_marketing['data_interacao'])


# In[48]:


# Merge para unir dados de vendas, clientes e campanhas 
df_vendas_clientes = df_vendas.merge(df_clientes, on='id_cliente', how='left')
print("Vendas + Clientes:")
display(df_vendas_clientes.head())

df_vendas_completa = df_vendas_clientes.merge(
    df_campanhas_marketing[['id_campanha', 'nome_campanha', 'canal_marketing', 'orcamento', 'custo', 'data_inicio', 'data_fim']],
    on='id_campanha', how='left'
)
print("Vendas + Clientes + Campanhas:")
display(df_vendas_completa.head())


# In[49]:


# Receita total por segmento e canal de marketing 

receita_segmento_canal = (
    df_vendas_completa
    .groupby(['segmento', 'canal_marketing'])
    .agg(
        receita_total=('valor_total', 'sum'),
        quantidade_vendas=('id_venda', 'count')
    )
    .reset_index()
    .sort_values('receita_total', ascending=False)
)

print("Receita por Segmento e Canal:")
display(receita_segmento_canal.head())


# In[50]:


# Análise de campanhas por segmento

campanhas_segmento = (
    df_vendas_completa
    .groupby(['nome_campanha', 'segmento'])
    .agg(
        receita_total=('valor_total', 'sum'),
        vendas=('id_venda', 'count'),
        orcamento=('orcamento', 'first'),
        custo=('custo', 'first')
    )
    .reset_index()
)


# In[51]:


# Calcular ROI
campanhas_segmento['roi'] = (campanhas_segmento['receita_total'] - campanhas_segmento['custo']) / campanhas_segmento['custo']


# In[52]:


# Ordenar por segmento e ROI
campanhas_segmento = campanhas_segmento.sort_values(['segmento', 'roi'], ascending=[True, False])

print("Campanhas por Segmento com ROI:")
display(campanhas_segmento.head())


# In[53]:


# Top segmentos/canais e campanhas para foco 

top_segmentos_canais = receita_segmento_canal.head(5)
top_campanhas = campanhas_segmento.groupby('segmento').apply(lambda x: x.nlargest(3, 'roi')).reset_index(drop=True)

print("Top Segmentos e Canais para foco:")
display(top_segmentos_canais)

print("\nTop 3 Campanhas por Segmento (ROI):")
display(top_campanhas)


# # Fechar o cursor e a conexão

# In[58]:


conn.close()

