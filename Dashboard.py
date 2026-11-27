import streamlit as st
import pandas as pd
import requests
import plotly.express as px

st.set_page_config(page_title='Dashboard de Vendas', page_icon=':shopping_cart:', layout='wide')

def formata_numero(valor, prefixo = ''):
    for unidade in ['', 'mil']:
        if valor < 1000:
            return f'{prefixo} {valor:.2f} {unidade}'
        valor /= 1000
    return f'{prefixo} {valor:.2f} milhões'

st.title('DASHBOARD DE VENDAS :shopping_cart:')

regioes = ['Brasil', 'Norte', 'Nordeste', 'Centro-Oeste', 'Sudeste', 'Sul']

st.sidebar.title('Filtros')
regiao = st.sidebar.selectbox('Região', regioes)
if regiao == 'Brasil':
    regiao = ''

todos_anos = st.sidebar.checkbox('Todos os anos', value=True)
if todos_anos:
    ano = ''
else:
    ano = st.sidebar.slider('Ano', 2020, 2023)

url = 'https://labdados.com/produtos'
query_string = {'regiao': regiao.lower(), 'ano': ano}
response = requests.get(url, params=query_string)
dados = pd.DataFrame.from_dict(response.json())
dados['Data da Compra'] = pd.to_datetime(dados['Data da Compra'], format='%d/%m/%Y')

filtro_vendedores = st.sidebar.multiselect('Vendedores', dados['Vendedor'].unique())
if filtro_vendedores:
    dados = dados[dados['Vendedor'].isin(filtro_vendedores)]

## Tabelas
### Receitas
receita_estados = dados.groupby('Local da compra')[['Preço']].sum()
receita_estados = dados.drop_duplicates(subset='Local da compra')[['Local da compra', 'lat', 'lon']].merge(receita_estados, 
                                                                                                           left_on='Local da compra', 
                                                                                                           right_index=True).sort_values('Preço', ascending=False)

receita_mensal = dados.set_index('Data da Compra').groupby(pd.Grouper(freq='ME'))[['Preço']].sum().reset_index()
receita_mensal['Ano'] = receita_mensal['Data da Compra'].dt.year
receita_mensal['Mês'] = receita_mensal['Data da Compra'].dt.month_name()

receita_categorias = dados.groupby('Categoria do Produto')[['Preço']].sum().sort_values('Preço', ascending=False)

### Quantidade de vendas
vendas_estados = dados.groupby('Local da compra')[['Produto']].count()
vendas_estados = dados.drop_duplicates(subset='Local da compra')[['Local da compra', 'lat', 'lon']].merge(vendas_estados,
                                                                                                          left_on='Local da compra',
                                                                                                          right_index=True).sort_values('Produto', ascending=False)

vendas_mensal = dados.set_index('Data da Compra').groupby(pd.Grouper(freq='ME'))[['Produto']].count().reset_index()
vendas_mensal['Ano'] = vendas_mensal['Data da Compra'].dt.year
vendas_mensal['Mês'] = vendas_mensal['Data da Compra'].dt.month_name()

vendas_categorias = dados.groupby('Categoria do Produto')[['Produto']].count().sort_values('Produto', ascending=False)

### Vendedores
vendedores = pd.DataFrame(dados.groupby('Vendedor')['Preço'].agg(['sum', 'count']))
vendedores_receita = vendedores.sort_values('sum', ascending=False)

## Gráficos
fig_mapa_receita = px.scatter_geo(receita_estados,
                                  lat='lat',
                                  lon='lon',
                                  scope='south america',
                                  size='Preço',
                                  template='seaborn',
                                  hover_name='Local da compra',
                                  hover_data={'lat': False, 'lon': False},
                                  title='Receita por Estado')

fig_receita_mensal = px.line(receita_mensal,
                             x='Mês',
                             y='Preço',
                             markers=True,
                             range_y=(0, receita_mensal.max()),
                             color='Ano',
                             line_dash='Ano',
                             title='Receita mensal')
fig_receita_mensal.update_layout(yaxis_title = 'Receita')

fig_receita_estados = px.bar(receita_estados.head(),
                             x='Local da compra',
                             y='Preço',
                             text_auto=True,
                             title='Estados com as maiores receitas')
fig_receita_estados.update_layout(yaxis_title='Receita')

fig_receita_categorias = px.bar(receita_categorias,
                                text_auto=True,
                                title='Receita por categoria')
fig_receita_categorias.update_layout(yaxis_title='Receita')

fig_mapa_vendas = px.scatter_geo(vendas_estados,
                                  lat='lat',
                                  lon='lon',
                                  scope='south america',
                                  size='Produto',
                                  template='seaborn',
                                  hover_name='Local da compra',
                                  hover_data={'lat': False, 'lon': False},
                                  title='Vendas por Estado')

fig_vendas_mensal = px.line(vendas_mensal,
                             x='Mês',
                             y='Produto',
                             markers=True,
                             range_y=(0, vendas_mensal.max()),
                             color='Ano',
                             line_dash='Ano',
                             title='Quantidade de vendas por mês')
fig_vendas_mensal.update_layout(yaxis_title = 'Quantidade')

fig_vendas_estados = px.bar(vendas_estados.head(),
                             x='Local da compra',
                             y='Produto',
                             text_auto=True,
                             title='Estados com as maiores quantidades de vendas')
fig_receita_estados.update_layout(yaxis_title='Quantidade')

fig_vendas_categorias = px.bar(vendas_categorias,
                                text_auto=True,
                                title='Quantidade de vendas por categoria')
fig_vendas_categorias.update_layout(yaxis_title='Quantidade')

## Visualização no streamlit
tab1, tab2, tab3 = st.tabs(['Receita', 'Quantidade de vendas', 'Vendedores'])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.metric('Receita', formata_numero(dados['Preço'].sum(), 'R$'))
        st.plotly_chart(fig_mapa_receita, use_container_width=True)
        st.plotly_chart(fig_receita_estados, use_container_width=True)
    with col2:
        st.metric('Quantidade de vendas', formata_numero(dados.shape[0]))
        st.plotly_chart(fig_receita_mensal, use_container_width=True)
        st.plotly_chart(fig_receita_categorias, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        st.metric('Receita', formata_numero(dados['Preço'].sum(), 'R$'))
        st.plotly_chart(fig_mapa_vendas, use_container_width=True)
        st.plotly_chart(fig_vendas_estados, use_container_width=True)
    with col2:
        st.metric('Quantidade de vendas', formata_numero(dados.shape[0]))
        st.plotly_chart(fig_vendas_mensal, use_container_width=True)
        st.plotly_chart(fig_vendas_categorias, use_container_width=True)

with tab3:
    qtd_vendedores = st.number_input('Quantidade de vendedores', 2, 10, 5)

    col1, col2 = st.columns(2)
    with col1:
        st.metric('Receita', formata_numero(dados['Preço'].sum(), 'R$'))
        fig_receita_vendedores = px.bar(vendedores_receita.head(qtd_vendedores),
                                        x='sum',
                                        y=vendedores_receita.head(qtd_vendedores).index,
                                        text_auto=True,
                                        title=f'Top {qtd_vendedores} vendedores com base na receita')
        fig_receita_vendedores.update_layout(xaxis_title='', yaxis_title='')
        fig_receita_vendedores.update_yaxes(categoryorder='total ascending')
        st.plotly_chart(fig_receita_vendedores, use_container_width=True)
    with col2:
        st.metric('Quantidade de vendas', formata_numero(dados.shape[0]))
        fig_venda_vendedores = px.bar(vendedores[['count']].sort_values('count', ascending=False).head(qtd_vendedores),
                                                x='count',
                                                y=vendedores[['count']].sort_values('count', ascending=False).head(qtd_vendedores).index,
                                                text_auto=True,
                                                title=f'Top {qtd_vendedores} vendedores com base na quantidade de vendas')
        fig_venda_vendedores.update_layout(xaxis_title='', yaxis_title='')
        fig_venda_vendedores.update_yaxes(categoryorder='total ascending')
        st.plotly_chart(fig_venda_vendedores, use_container_width=True)

