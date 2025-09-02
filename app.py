from google.cloud import bigquery
import pandas as pd
from dash import Dash,html,dcc,Output,Input,dash_table
import plotly.express as px
import numpy as np
import polars as pl
import json
import os
import dash_bootstrap_components as dbc
import requests
url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"


app=Dash(external_stylesheets=[dbc.themes.DARKLY])
server = app.server  

# credencial = 'fluid-amulet-376006-855ec409f315.json'

credenciail_json= os.environ.get("GOOGLE_APPLICATION_CREDENTIALS_JSON")
# credencial_info = json.loads(credenciail_json)
# client = bigquery.Client.from_service_account_info(credencial_info)
if credenciail_json:  # Caso esteja no Cloud
    credenciais_info = json.loads(credenciail_json)
    client = bigquery.Client.from_service_account_info(credenciais_info)
else:  # Caso esteja rodando local
    client = bigquery.Client.from_service_account_json("fluid-amulet-376006-855ec409f315.json")
# ----------------Fig 1-----------------
query_ano = """
    select ano,count(ano) as Total from basedosdados.br_ms_sinasc.microdados group by (ano)
    order by ano asc
"""


    
resultado_ano = client.query(query_ano)

df_ano= resultado_ano.to_dataframe()
fig1=px.bar(df_ano,x='ano',y='Total',color='Total',template='plotly_dark')
n,b=np.polyfit(df_ano['ano'],df_ano['Total'],1)
# y=x*n+m
y=(df_ano['ano'] * n) + b
df_ano['Tendencia']= y.round(2)
# df_ano
fig1.add_scatter(x=df_ano['ano'],y=df_ano['Tendencia'])
fig1.update_layout(
    # width=1200,height=500,
                  margin=dict(l=10,r=5,t=30,b=5))
# ----------------Fig 1-----------------
# ----------------Fig 2-----------------
query_estado = """
    SELECT diretorio_sigla_uf.nome AS sigla_uf_nome, count(diretorio_sigla_uf.nome) as Total

FROM `basedosdados.br_ms_sinasc.microdados` AS dados
LEFT JOIN (SELECT DISTINCT sigla,nome  FROM `basedosdados.br_bd_diretorios_brasil.uf`) AS diretorio_sigla_uf
    ON dados.sigla_uf = diretorio_sigla_uf.sigla
    group by(diretorio_sigla_uf.nome)
"""
resultado_estado=client.query(query_estado)
df_estado=resultado_estado.to_dataframe()
# px.pie(data_frame=df_estado,values='Total')




brasil =requests.get(url).json()
brasil=requests.get(url)
# with open('geaojson.json','r',encoding='utf-8') as f:
#     brasil=json.load(f)
fig2=px.choropleth_map(df_estado,
                      geojson=brasil,
                      locations='sigla_uf_nome',
                      featureidkey='properties.name',
                    color='Total',
                    center={"lat": -14.2350, "lon": -51.9253},
                    zoom = 2.5,
                    labels={'Estado':'Estado'},
                    title='Taxa de Natalidade Por Estado',template='plotly_dark'
                      )
fig2.update_layout(width=800,
                  height=500
                  ,margin=dict(l=0,r=0,t=30,b=0)
                  )
# ----------------Fig 2-----------------
# ----------------Fig 3-----------------
query_estado_civil_mae="""
WITH 

dicionario_estado_civil_mae AS (
    SELECT
        chave AS chave_estado_civil_mae,
        valor AS descricao_estado_civil_mae
    FROM `basedosdados.br_ms_sinasc.dicionario`
    WHERE
        TRUE
        AND nome_coluna = 'estado_civil_mae'
        AND id_tabela = 'microdados'
)
SELECT
   
    descricao_estado_civil_mae AS estado_civil_mae,count(descricao_estado_civil_mae) as Total
   
FROM `basedosdados.br_ms_sinasc.microdados` AS dados

LEFT JOIN `dicionario_estado_civil_mae`
    ON dados.estado_civil_mae = chave_estado_civil_mae
    group by (descricao_estado_civil_mae)
    order by (descricao_estado_civil_mae)
    """
result=client.query(query_estado_civil_mae)
df_estado_civil=result.to_dataframe()
fig3=px.pie(data_frame=df_estado_civil,
            values='Total',
            names='estado_civil_mae',
            title='Estado Civil-Mãe'
            ,template='plotly_dark')
fig3.update_layout(margin=dict(l=0,r=0,t=50,b=0), legend_orientation="h")
# ----------------Fig 2-----------------


app.layout=dbc.Container(
    children=[
        
    dbc.Row(children=[
              # dcc.Dropdown(options=[{"label": str(x), "value": int(x)} for x in df_ano["ano"].unique()]),
             dbc.Col(dcc.Graph(id='figura2',figure=fig2),width=4),
             dbc.Col(dcc.Graph(id='figura3',figure=fig3),width=4,class_name='ms-auto')]),
    dbc.Row(children=[dbc.Col(dcc.Graph(id='figura1',figure=fig1),width='12')])],fluid=True

                    )

# @app.callback(
#     Output('figura1','figure'),
#     # Output('tabela','value'),
#     Input('drop','value'),
#     Input('mes','value'))

# def update_Output(dado,dado1):
#     df_filter = df[(df['ano']==dado) & (df['mes']==dado1)]
    
#     dd=df_filter
#     fig=px.density_mapbox(dd,lon=dd['longitude'],lat=dd['latitude'],z=dd['potencia_radiativa_fogo'],mapbox_style='open-street-map')
#     fig.update_layout(height=600, 
#                   width=1200,
#                                     margin=dict(l=2, r=2, t=1, b=1), 

#                   mapbox_center={"lat": -14.2350, "lon": -51.9253},
#                   mapbox_zoom=2.78)

#     return fig


if __name__ == '__main__':
    app.run(debug=True)