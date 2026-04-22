"""
data_loader.py
==============
Módulo responsable de la lectura y validación del archivo CSV de alimentos.
Separado de la lógica de cálculo para mayor modularidad y facilidad de pruebas.
"""

import pandas as pd
from pathlib import Path


# Columnas requeridas en el CSV (deben coincidir exactamente)
COLUMNAS_REQUERIDAS = ["Alimento", "Categoría", "Calorías", "Proteína", "Carbohidratos", "Grasas"]

# Mapeo de categorías válidas
CATEGORIAS_VALIDAS = {"Proteína", "Carbohidrato", "Grasa"}


def cargar_alimentos(ruta_csv: str) -> pd.DataFrame:
    """
    Carga y valida el archivo CSV de alimentos.

    Args:
        ruta_csv (str): Ruta al archivo mis-alimentos.csv

    Returns:
        pd.DataFrame: DataFrame limpio con los alimentos disponibles.

    Raises:
        FileNotFoundError: Si el archivo no existe en la ruta indicada.
        ValueError: Si el CSV no tiene las columnas requeridas.
    """
    ruta = Path(ruta_csv)

    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo CSV en: '{ruta_csv}'\n"
            "Asegúrate de que 'mis-alimentos.csv' esté en el directorio correcto."
        )

    df = pd.read_csv(ruta)

    # Validar columnas requeridas
    columnas_faltantes = [col for col in COLUMNAS_REQUERIDAS if col not in df.columns]
    if columnas_faltantes:
        raise ValueError(
            f"El CSV no contiene las siguientes columnas requeridas: {columnas_faltantes}\n"
            f"Columnas encontradas: {df.columns.tolist()}"
        )

    # Limpiar espacios en nombres de alimentos y categorías
    df["Alimento"] = df["Alimento"].str.strip()
    df["Categoría"] = df["Categoría"].str.strip()

    # Validar categorías
    categorias_invalidas = set(df["Categoría"].unique()) - CATEGORIAS_VALIDAS
    if categorias_invalidas:
        print(
            f"[Advertencia] Categorías no reconocidas encontradas y omitidas: {categorias_invalidas}\n"
            f"Categorías válidas: {CATEGORIAS_VALIDAS}"
        )
        df = df[df["Categoría"].isin(CATEGORIAS_VALIDAS)]

    # Asegurar tipos numéricos correctos
    columnas_numericas = ["Calorías", "Proteína", "Carbohidratos", "Grasas"]
    for col in columnas_numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    df = df.reset_index(drop=True)
    return df


def filtrar_alimentos_habituales(df: pd.DataFrame, nombres_habituales: list[str]) -> pd.DataFrame:
    """
    Filtra el DataFrame para retener solo los alimentos habituales del cliente.

    Args:
        df (pd.DataFrame): DataFrame completo de alimentos.
        nombres_habituales (list[str]): Lista con los nombres de los alimentos del cliente.

    Returns:
        pd.DataFrame: Subconjunto del DataFrame con los alimentos seleccionados.

    Raises:
        ValueError: Si ninguno de los alimentos habituales existe en el CSV.
    """
    nombres_normalizados = [n.strip() for n in nombres_habituales]
    df_filtrado = df[df["Alimento"].isin(nombres_normalizados)].copy()

    no_encontrados = set(nombres_normalizados) - set(df_filtrado["Alimento"].tolist())
    if no_encontrados:
        print(f"[Advertencia] Estos alimentos no se encontraron en el CSV: {no_encontrados}")

    if df_filtrado.empty:
        raise ValueError(
            "Ninguno de los alimentos habituales proporcionados existe en el CSV. "
            "Verifica los nombres exactos en 'mis-alimentos.csv'."
        )

    return df_filtrado.reset_index(drop=True)


def listar_alimentos(df: pd.DataFrame) -> dict:
    """
    Retorna un diccionario con los alimentos agrupados por categoría.
    Útil para mostrar opciones disponibles al usuario.

    Args:
        df (pd.DataFrame): DataFrame de alimentos.

    Returns:
        dict: Diccionario con categorías como llaves y listas de alimentos como valores.
    """
    return {
        categoria: df[df["Categoría"] == categoria]["Alimento"].tolist()
        for categoria in CATEGORIAS_VALIDAS
        if not df[df["Categoría"] == categoria].empty
    }
