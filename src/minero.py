# src/minero.py
import concurrent.futures
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st


class AnalizadorFinanciero:

    def __init__(self, ruta_datos):
        self.ruta_datos = Path(ruta_datos)

    def _optimizar_tipos(self, df):
        """Minería inicial: reduce drásticamente el uso de RAM."""
        for col in df.columns:
            if df[col].dtype == "object":
                df[col] = df[col].astype(str).str.strip()
            else:
                df[col] = pd.to_numeric(df[col], errors="coerce").astype(
                    np.float32
                )
        return df

    def _procesar_archivo(self, ruta_archivo):
        try:
            df = pd.read_excel(
                ruta_archivo, skiprows=7, usecols="A:P", engine="xlrd"
            )
            if df.empty:
                return None
            df = self._optimizar_tipos(df)
            # Usamos el nombre del archivo (sin extensión) como identificador del banco
            df["banco"] = ruta_archivo.stem
            # Simulamos una columna de tiempo/periodo para el histórico (ajusta según tus archivos)
            df["periodo"] = range(len(df))
            return df
        except Exception:
            return None

    # Cacheamos el proceso para que solo lea los Excel UNA VEZ
    @st.cache_data
    def cargar_y_limpiar_todo(_self):
        lista_archivos = list(_self.ruta_datos.glob("*.xls"))
        if not lista_archivos:
            return pd.DataFrame()

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            resultados = executor.map(_self._procesar_archivo, lista_archivos)

        lista_dfs = [df for df in resultados if df is not None]
        if lista_dfs:
            return pd.concat(lista_dfs, ignore_index=True, copy=False)
        return pd.DataFrame()


# Función dummy para simular el cálculo de la barrera de corrida (Merton/Black-Cox)
def calcular_barrera_quiebra(df_banco, volatilidad_estres, nivel_depositos):
    """Aquí irá tu modelo matemático (SciPy, simulaciones, etc.).

    Optimizado usando operaciones vectorizadas de NumPy.
    """
    periodos = df_banco["periodo"].values
    # Ecuación simplificada con fines ilustrativos de la trayectoria de la barrera
    trayectoria_activos = 100 * np.exp(-0.02 * periodos)
    barrera_salida = nivel_depositos * (1 + volatilidad_estres * 0.1)

    # Probabilidad simulada acumulada
    prob_quiebra = 1 / (1 + np.exp(-(periodos - volatilidad_estres * 10)))

    return trayectoria_activos, barrera_salida, prob_quiebra