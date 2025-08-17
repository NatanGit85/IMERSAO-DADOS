import streamlit as st
import pandas as pd

import pycountry
import plotly.express as px



df=pd.read_csv("df.csv")

st.set_page_config(
    page_title="Dashboard de Salários na Área de Dados",
    page_icon="📈",
    layout="wide"
)

#filtro ano
st.sidebar.header("Filtros")
anos_disponiveis=sorted(df["ano"].unique())
anos_selecionados=st.sidebar.multiselect("Ano",anos_disponiveis,default=anos_disponiveis)
#filtro de senioridade
senioridade_disponiveis=sorted(df["senioridade"].unique())
senioridade_selecionados=st.sidebar.multiselect("Senioridade",senioridade_disponiveis,default=senioridade_disponiveis)
#Filtro por tipo de contrato
contrato_disponiveis=sorted(df["contrato"].unique())
contrato_selecionados=st.sidebar.multiselect("Contrato",contrato_disponiveis,default=contrato_disponiveis)
#Filtro por tamanho de empresa
tamanhos_disponiveis=sorted(df["tamanho_empresa"].unique())
tamanhos_selecionados=st.sidebar.multiselect("Tamanho da Empresa",tamanhos_disponiveis,default=tamanhos_disponiveis)

#df filtrado para os graficos
df_filtrado=df[
    df["ano"].isin(anos_selecionados)&
    df["senioridade"].isin(senioridade_selecionados)&
    df["contrato"].isin(contrato_selecionados)&
    df["tamanho_empresa"].isin(tamanhos_selecionados)
]

#titulo
st.title("Dashboard de Análise de sálarios na Área de Dados")
st.markdown("Explore os dados salarias na área de dados nos últimos anos. Utilize os filtros à esquerda para refinar a sua ánalise")

st.subheader("Métricas gerais (Salário anual em USD)")
if not df_filtrado.empty:
    salario_medio=df["usd"].mean()
    salario_maximo=df["usd"].max()
    total_registros=df_filtrado.shape[0]
    cargo_mais_frequente=df_filtrado["cargo"].mode()[0]
else:
    salario_medio,salario_maximo,total_registros,cargo_mais_frequente=0,0,0,""
col1,col2,col3,col4=st.columns(4)
col1.metric("Salário Médio",f"{salario_medio:,.0f}")
col2.metric("Salário Máximo:",f"{salario_maximo:,.0f}")
col3.metric("Total de Registros:",f"{total_registros:,.0f}")
col4.metric("Cargo mais Frequente",cargo_mais_frequente)

st.subheader("Gráficos")
col_graph1,col_graph2=st.columns(2)
with col_graph1:
    if not df_filtrado.empty:
        top_cargos=df_filtrado.groupby("cargo")["usd"].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_cargos=px.bar(
            top_cargos,
            x="usd",
            y="cargo",
            orientation="h",
            title="Top 10 cargos por salário médio",
            labels={
                "usd":"Média Salárial anual (USD)",
                "cargo":""
            }
        )    
        grafico_cargos.update_layout(
            title_x=0.1,
            yaxis=(
                {
                    "categoryorder":"total ascending"
                }
            )
        )
        st.plotly_chart(grafico_cargos,use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")
    with col_graph2:
        if not df_filtrado.empty:
            grafico_hist=px.histogram(
                df_filtrado,
                x="usd",
                nbins=30,
                title="Distribuição dos salários anuais",
                labels={
                    "usd":"Faixa Salárial(USD)",
                    "count":""
                }
                
            )
            grafico_hist.update_layout(title_x=0.1)
            st.plotly_chart(grafico_hist,use_container_width=True)
        else:
            st.warning("Nenhum Dado encontrado para exibir no gráfico de distruibuição")
col_graph3,col_graph4=st.columns(2)
with col_graph3:
    if not df_filtrado.empty:
        remoto_contagem=df_filtrado["remoto"].value_counts().reset_index()
        remoto_contagem.columns=["tipo_trabalho","quantidade"]
        grafico_remoto=px.pie(
            remoto_contagem,
            names="tipo_trabalho",
            values="quantidade",
            title="Proporção dos Tipos de Trabalho",
            hole=0.5
        )
        grafico_remoto.update_traces(textinfo="percent+label")
        grafico_remoto.update_layout(title_x=0.1)
        st.plotly_chart(grafico_remoto,use_container_width=True)
    else:
        st.warning("Nenhum Dado para exibir no gráfico dos tipos de trabalho")
with col_graph4:
    if not df_filtrado.empty:
        df_ds=df_filtrado[df_filtrado["cargo"]=="Data Scientist"]
        media_ds_pais=df_ds.groupby("residencia_iso3")["usd"].mean().reset_index()
        grafico_paises=px.choropleth(
            media_ds_pais,
            locations="residencia_iso3",
            color="usd",
            color_continuous_scale="rdylgn",
            title="Salário médio ed Cientista de Dados por país",
            labels={
                "usd":"Salário medio (USD)",
                "residencia_iso3":"País"
            }            
        )
        grafico_paises.update_layout(title_x=0.1)
        st.plotly_chart(grafico_paises,use_container_width=True)
    else:
        st.warning("Nenhum Dado para exibir non gráfico de países")
st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)