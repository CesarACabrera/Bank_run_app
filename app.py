# app.py
from pathlib import Path
import plotly.graph_objects as gr
from src.minero import AnalizadorFinanciero, calcular_barrera_quiebra
import streamlit as st

# Configuración de la página web
st.set_page_config(
    page_title="RiskBank - Stress Testing", layout="wide", page_icon="📊"
)

st.title("📊 Monitor de Corridas Bancarias y Barreras de Quiebra")
st.markdown(
    "Minería de estados financieros en tiempo real y calibración de modelos estocásticos."
)

# 1. Inicializar el motor de datos apuntando a tu OneDrive/Ruta local
# Para producción, esta ruta puede ser relativa dentro del proyecto
RUTA_LOCAL = r"C:\Users\cesar\OneDrive - upb.edu\DocumentsUPB\python\Bank project\Data\scbm"
minero = AnalizadorFinanciero(RUTA_LOCAL)

with st.spinner("Minando y consolidando estados financieros..."):
    df_global = minero.cargar_y_limpiar_todo()

if df_global.empty:
    st.error(
        f"No se encontraron archivos .xls en la ruta especificada: {RUTA_LOCAL}"
    )
    st.stop()

# --- PANEL LATERAL DE CONTROL (PARAMETRIZACIÓN) ---
st.sidebar.header("⚙️ Parámetros del Modelo")

# Filtro dinámico de bancos extraídos de los nombres de tus archivos
lista_bancos = df_global["banco"].unique()
banco_seleccionado = st.sidebar.selectbox("Seleccione el Banco:", lista_bancos)

st.sidebar.markdown("---")
st.sidebar.subheader("Calibración de Estrés")

# Parámetros que alimentarán el modelo matemático
volatilidad = st.sidebar.slider(
    "Volatilidad de Activos (σ)", min_value=0.05, max_value=0.60, value=0.20
)
factor_depositos = st.sidebar.slider(
    "Umbral de Retiro de Depósitos", min_value=10, max_value=100, value=50
)

# --- PROCESAMIENTO FILTRADO ---
# Filtrado ultra rápido en memoria
df_banco = df_global[df_global["banco"] == banco_seleccionado].sort_values(
    "periodo"
)

# Ejecutar el modelo matemático optimizado con los parámetros de la interfaz
activos, barrera, pro_quiebra = calcular_barrera_quiebra(
    df_banco, volatilidad, factor_depositos
)

# --- VISUALIZACIÓN (DASHBOARD) ---
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"Evolución de Activos vs Barrera de Corrida: {banco_seleccionado}")

    # Gráfico interactivo con Plotly
    fig1 = gr.Figure()
    fig1.add_trace(
        gr.Scatter(
            x=df_banco["periodo"],
            y=activos,
            name="Valor de Activos (Modelo)",
            line=dict(color="blue", width=2),
        )
    )
    fig1.add_trace(
        gr.Scatter(
            x=df_banco["periodo"],
            y=[barrera] * len(df_banco),
            name="Barrera de Quiebra (K)",
            line=dict(color="red", dash="dash"),
        )
    )

    fig1.update_layout(
        xaxis_title="Periodo (Tiempo)", yaxis_title="Valor", margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("Probabilidad de Quiebra Estructural (Merton)")

    fig2 = gr.Figure()
    fig2.add_trace(
        gr.Scatter(
            x=df_banco["periodo"],
            y=pro_quiebra,
            name="Probabilidad de Default",
            line=dict(color="orange", width=2.5),
            fill="tozeroy",
        )
    )

    fig2.update_layout(
        xaxis_title="Periodo (Tiempo)",
        yaxis_title="Probabilidad (0-1)",
        margin=dict(l=20, r=20, t=20, b=20),
    )
    st.plotly_chart(fig2, use_container_width=True)

# Vista previa de la minería de datos cruda por debajo
if st.checkbox("Mostrar matriz de datos minados del banco"):
    st.dataframe(df_banco)