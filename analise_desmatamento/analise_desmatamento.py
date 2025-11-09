import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import contextily as ctx

# --- CONFIGURAÇÕES DO USUÁRIO ---
CAMINHO_DO_SCRIPT = Path(__file__).parent
NOME_PASTA_DADOS = "dashboard_alerts-shapefile"
NOME_ARQUIVO_SHP = "dashboard_alerts-shapefile.shp"
CAMINHO_ALERTAS = CAMINHO_DO_SCRIPT / NOME_PASTA_DADOS / NOME_ARQUIVO_SHP
CRS_PROJETADO_BRASIL = 'EPSG:5880'

# ### CONTROLE DA AMOSTRA ###
# Comece com este valor. Se rodar rápido, aumente para 20000, 30000, etc.
N_AMOSTRA = 300000
# ---------------------------

NOME_BIOMA = 'AMAZÔNIA'
col_bioma = 'BIOMA'
col_mun = 'MUNICIPIO'
col_uf = 'ESTADO'

try:
    # --- Seção 1: Carregar Dados ---
    print(f"--- INÍCIO DA ANÁLISE DO BIOMA: {NOME_BIOMA} ---")
    print(f"⚠️ Atenção: N_AMOSTRA está em {N_AMOSTRA}. Isso pode ser lento.")

    alertas_gdf = gpd.read_file(CAMINHO_ALERTAS)
    print(f"Alertas carregados: {len(alertas_gdf)} registros totais.")

    # --- Seção 2: Filtrar Bioma ---
    alertas_amazonia = alertas_gdf[
        (alertas_gdf[col_bioma].str.upper().str.strip() == NOME_BIOMA)
    ].copy()
    alertas_amazonia = alertas_amazonia[~alertas_amazonia.geometry.is_empty]

    if alertas_amazonia.empty:
        print(f"\n🚨 A filtragem encontrou 0 alertas para o bioma {NOME_BIOMA}.")
        exit()

    total_alertas_bioma = len(alertas_amazonia)
    print(f"Alertas encontrados no bioma {NOME_BIOMA}: {total_alertas_bioma}")

    # --- Seção 3: Reprojetar e Calcular Área Total ---
    print(f"Reprojetando dados para {CRS_PROJETADO_BRASIL}...")
    alertas_amazonia_proj = alertas_amazonia.to_crs(CRS_PROJETADO_BRASIL)

    print("Calculando área total...")
    alertas_amazonia_proj['area_ha'] = alertas_amazonia_proj.geometry.area / 10000
    area_total_amazonia_ha = alertas_amazonia_proj['area_ha'].sum()

    # --- Seção 4: Resultado Geral ---
    print(f"\n--- RESULTADO GERAL DO BIOMA: {NOME_BIOMA} ---")
    print(f"Total de Alertas: {total_alertas_bioma}")
    print(f"Área TOTAL Desmatada: {area_total_amazonia_ha:,.2f} hectares")
    print("-" * 50)

    # --- SEÇÃO 5: PLOT FOCADO (AMOSTRA RÁPIDA DO BIOMA) ---
    print(f"--- 🗺️ GERANDO MAPA DE AMOSTRA PARA {NOME_BIOMA} ---")

    # Pega a amostra aleatória
    print(f"Selecionando {N_AMOSTRA} alertas aleatórios (de {total_alertas_bioma} totais)...")
    if total_alertas_bioma > N_AMOSTRA:
        amostra_4326 = alertas_amazonia.sample(N_AMOSTRA, random_state=1)
    else:
        amostra_4326 = alertas_amazonia  # Plota tudo se for menor que N_AMOSTRA

    # Reprojeta a AMOSTRA para o mapa web
    print("Re-projetando amostra para o mapa web (EPSG:3857)...")
    amostra_web = amostra_4326.to_crs(epsg=3857)

    fig, ax = plt.subplots(1, 1, figsize=(12, 12))

    # Plota os pontos da amostra
    amostra_web.plot(ax=ax, color='red', edgecolor='none', alpha=0.6, markersize=10)

    ax.set_title(
        f"Amostra de Alertas ({N_AMOSTRA} pontos) no Bioma {NOME_BIOMA}\nTotal no bioma: {area_total_amazonia_ha:,.0f} ha",
        fontsize=14)
    ax.set_axis_off()

    # Adiciona o mapa base
    print("Baixando mapa de fundo... (precisa de internet)")
    ctx.add_basemap(
        ax,
        source=ctx.providers.OpenStreetMap.Mapnik,
        # source=ctx.providers.Esri.WorldImagery, # Descomente para satélite
        zoom='auto'
    )

    print("Exibindo mapa...")
    plt.show()

except Exception as e:
    print(f"\n🚨 ERRO INESPERADO: {e}")