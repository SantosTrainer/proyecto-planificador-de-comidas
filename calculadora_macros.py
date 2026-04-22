"""
calculadora_macros.py
=====================
Motor de cálculo de macronutrientes y distribución de porciones.
Contiene toda la lógica matemática, separada de la E/S de datos.
"""

import pandas as pd
from dataclasses import dataclass, field

# ─── Constantes calóricas ────────────────────────────────────────────────────
KCAL_POR_GRAMO_PROTEINA  = 4.0
KCAL_POR_GRAMO_CARBO     = 4.0
KCAL_POR_GRAMO_GRASA     = 9.0

# Número de comidas permitidas
COMIDAS_VALIDAS = {4, 5}

# Tolerancia de ajuste (gramos): diferencia mínima para activar sugerencia
TOLERANCIA_GRAMOS = 5.0


# ─── Estructuras de datos ─────────────────────────────────────────────────────
@dataclass
class MetasMacros:
    """Representa los gramos objetivo de cada macronutriente."""
    calorias_totales: float
    gramos_proteina:  float
    gramos_carbos:    float
    gramos_grasas:    float

    def __str__(self) -> str:
        return (
            f"🎯 Metas diarias | "
            f"Calorías: {self.calorias_totales:.0f} kcal | "
            f"Proteína: {self.gramos_proteina:.1f}g | "
            f"Carbos: {self.gramos_carbos:.1f}g | "
            f"Grasas: {self.gramos_grasas:.1f}g"
        )


@dataclass
class Porcion:
    """Porción asignada de un alimento en una comida."""
    alimento:      str
    categoria:     str
    gramos:        float
    proteina_g:    float
    carbos_g:      float
    grasas_g:      float
    calorias:      float


@dataclass
class PlanNutricional:
    """Plan nutricional completo con comidas y totales."""
    objetivo:         str
    metas:            MetasMacros
    num_comidas:      int
    comidas:          dict = field(default_factory=dict)   # {"Comida 1": [Porcion, ...]}
    totales_reales:   dict = field(default_factory=dict)
    sugerencias:      list = field(default_factory=list)


# ─── Funciones de cálculo ─────────────────────────────────────────────────────

def calcular_metas_macros(
    calorias_totales: float,
    porcentaje_proteina: float,
    porcentaje_carbos: float,
    porcentaje_grasas: float,
) -> MetasMacros:
    """
    Convierte porcentajes calóricos a gramos exactos de cada macronutriente.

    Args:
        calorias_totales (float): Total de calorías diarias del cliente.
        porcentaje_proteina (float): % de calorías de proteína (0-100).
        porcentaje_carbos (float): % de calorías de carbohidratos (0-100).
        porcentaje_grasas (float): % de calorías de grasas (0-100).

    Returns:
        MetasMacros: Objeto con los gramos objetivo de cada macro.

    Raises:
        ValueError: Si los porcentajes no suman 100 o si las calorías son inválidas.
    """
    total_pct = porcentaje_proteina + porcentaje_carbos + porcentaje_grasas
    if abs(total_pct - 100.0) > 0.5:
        raise ValueError(
            f"Los porcentajes deben sumar 100%. Suma actual: {total_pct:.1f}%"
        )

    if calorias_totales <= 0:
        raise ValueError("Las calorías totales deben ser un valor positivo.")

    gramos_proteina = (calorias_totales * porcentaje_proteina / 100) / KCAL_POR_GRAMO_PROTEINA
    gramos_carbos   = (calorias_totales * porcentaje_carbos   / 100) / KCAL_POR_GRAMO_CARBO
    gramos_grasas   = (calorias_totales * porcentaje_grasas   / 100) / KCAL_POR_GRAMO_GRASA

    return MetasMacros(
        calorias_totales=calorias_totales,
        gramos_proteina=round(gramos_proteina, 1),
        gramos_carbos=round(gramos_carbos, 1),
        gramos_grasas=round(gramos_grasas, 1),
    )


def _asignar_gramos_por_macro(
    alimentos_categoria: pd.DataFrame,
    gramos_objetivo: float,
    col_macro: str,
) -> list[Porcion]:
    """
    Distribuye los gramos objetivo entre los alimentos de una categoría.
    Reparte equitativamente entre todos los alimentos disponibles.

    Returns:
        list[Porcion]: Lista de porciones calculadas.
    """
    porciones = []
    if alimentos_categoria.empty or gramos_objetivo <= 0:
        return porciones

    n = len(alimentos_categoria)
    gramos_por_alimento = gramos_objetivo / n  # distribución equitativa

    for _, fila in alimentos_categoria.iterrows():
        # Cuántos gramos del alimento debemos pesar para obtener 'gramos_macro'
        # macro_alimento está en g por 100g → factor = gramos_por_alimento / (macro_por_100g/100)
        macro_por_100g = fila[col_macro]
        if macro_por_100g <= 0:
            continue  # el alimento no aporta este macro

        gramos_alimento = (gramos_por_alimento / macro_por_100g) * 100

        porcion = Porcion(
            alimento   = fila["Alimento"],
            categoria  = fila["Categoría"],
            gramos     = round(gramos_alimento, 1),
            proteina_g = round(gramos_alimento * fila["Proteína"]      / 100, 1),
            carbos_g   = round(gramos_alimento * fila["Carbohidratos"] / 100, 1),
            grasas_g   = round(gramos_alimento * fila["Grasas"]        / 100, 1),
            calorias   = round(gramos_alimento * fila["Calorías"]      / 100, 1),
        )
        porciones.append(porcion)

    return porciones


def distribuir_en_comidas(porciones: list[Porcion], num_comidas: int) -> dict:
    """
    Divide la lista total de porciones en N comidas del día.
    Intenta repartir los alimentos de forma balanceada.

    Args:
        porciones (list[Porcion]): Todas las porciones calculadas.
        num_comidas (int): Número de comidas (4 o 5).

    Returns:
        dict: {"Comida 1": [Porcion...], "Comida 2": [...], ...}
    """
    if num_comidas not in COMIDAS_VALIDAS:
        raise ValueError(f"El número de comidas debe ser 4 o 5. Recibido: {num_comidas}")

    comidas = {f"Comida {i+1}": [] for i in range(num_comidas)}

    # Dividir cada porción entre el número de comidas y repartirla
    for porcion in porciones:
        gramos_por_comida = round(porcion.gramos / num_comidas, 1)
        for i in range(num_comidas):
            nombre_comida = f"Comida {i+1}"
            porcion_dividida = Porcion(
                alimento   = porcion.alimento,
                categoria  = porcion.categoria,
                gramos     = gramos_por_comida,
                proteina_g = round(porcion.proteina_g / num_comidas, 1),
                carbos_g   = round(porcion.carbos_g   / num_comidas, 1),
                grasas_g   = round(porcion.grasas_g   / num_comidas, 1),
                calorias   = round(porcion.calorias   / num_comidas, 1),
            )
            comidas[nombre_comida].append(porcion_dividida)

    return comidas


def _calcular_totales(comidas: dict) -> dict:
    """Suma los macros reales de todas las comidas."""
    totales = {"proteina_g": 0.0, "carbos_g": 0.0, "grasas_g": 0.0, "calorias": 0.0}
    for porciones in comidas.values():
        for p in porciones:
            totales["proteina_g"] += p.proteina_g
            totales["carbos_g"]   += p.carbos_g
            totales["grasas_g"]   += p.grasas_g
            totales["calorias"]   += p.calorias
    return {k: round(v, 1) for k, v in totales.items()}


def _generar_sugerencias(
    metas: MetasMacros,
    totales_reales: dict,
    df_habituales: pd.DataFrame,
) -> list[str]:
    """
    Lógica de ajuste: detecta déficits y sugiere aumentar porciones.
    """
    sugerencias = []

    deficit_proteina = metas.gramos_proteina - totales_reales["proteina_g"]
    deficit_carbos   = metas.gramos_carbos   - totales_reales["carbos_g"]
    deficit_grasas   = metas.gramos_grasas   - totales_reales["grasas_g"]

    if deficit_proteina > TOLERANCIA_GRAMOS:
        # Alimento de mayor densidad proteica
        proteinas_df = df_habituales[df_habituales["Categoría"] == "Proteína"]
        if not proteinas_df.empty:
            top = proteinas_df.loc[proteinas_df["Proteína"].idxmax()]
            gramos_extra = round((deficit_proteina / top["Proteína"]) * 100, 0)
            sugerencias.append(
                f"⚠️  Déficit de proteína: {deficit_proteina:.1f}g. "
                f"Sugiere agregar {gramos_extra:.0f}g de '{top['Alimento']}' "
                f"({top['Proteína']}g proteína/100g)."
            )

    if deficit_carbos > TOLERANCIA_GRAMOS:
        carbos_df = df_habituales[df_habituales["Categoría"] == "Carbohidrato"]
        if not carbos_df.empty:
            top = carbos_df.loc[carbos_df["Carbohidratos"].idxmax()]
            gramos_extra = round((deficit_carbos / top["Carbohidratos"]) * 100, 0)
            sugerencias.append(
                f"⚠️  Déficit de carbohidratos: {deficit_carbos:.1f}g. "
                f"Sugiere agregar {gramos_extra:.0f}g de '{top['Alimento']}' "
                f"({top['Carbohidratos']}g carbos/100g)."
            )

    if deficit_grasas > TOLERANCIA_GRAMOS:
        grasas_df = df_habituales[df_habituales["Categoría"] == "Grasa"]
        if not grasas_df.empty:
            top = grasas_df.loc[grasas_df["Grasas"].idxmax()]
            gramos_extra = round((deficit_grasas / top["Grasas"]) * 100, 0)
            sugerencias.append(
                f"⚠️  Déficit de grasas: {deficit_grasas:.1f}g. "
                f"Sugiere agregar {gramos_extra:.0f}g de '{top['Alimento']}' "
                f"({top['Grasas']}g grasa/100g)."
            )

    if not sugerencias:
        sugerencias.append("✅ Los macros están dentro del rango objetivo. ¡Plan equilibrado!")

    return sugerencias


def generar_plan(
    calorias_totales: float,
    objetivo: str,
    porcentaje_proteina: float,
    porcentaje_carbos: float,
    porcentaje_grasas: float,
    df_habituales: pd.DataFrame,
    num_comidas: int = 5,
) -> PlanNutricional:
    """
    Función principal del motor. Genera el plan nutricional completo.

    Args:
        calorias_totales (float): Calorías diarias del cliente.
        objetivo (str): Objetivo del cliente (ej. 'Aumento de masa muscular').
        porcentaje_proteina (float): % de calorías de proteína.
        porcentaje_carbos (float): % de calorías de carbohidratos.
        porcentaje_grasas (float): % de calorías de grasas.
        df_habituales (pd.DataFrame): Alimentos habituales filtrados del CSV.
        num_comidas (int): Número de comidas al día (4 o 5). Default: 5.

    Returns:
        PlanNutricional: Plan completo listo para exportar.
    """
    # 1. Calcular metas en gramos
    metas = calcular_metas_macros(
        calorias_totales, porcentaje_proteina, porcentaje_carbos, porcentaje_grasas
    )

    # 2. Separar alimentos por categoría
    proteinas_df  = df_habituales[df_habituales["Categoría"] == "Proteína"]
    carbos_df     = df_habituales[df_habituales["Categoría"] == "Carbohidrato"]
    grasas_df     = df_habituales[df_habituales["Categoría"] == "Grasa"]

    # 3. Calcular porciones por macro
    porciones_proteina = _asignar_gramos_por_macro(proteinas_df, metas.gramos_proteina, "Proteína")
    porciones_carbos   = _asignar_gramos_por_macro(carbos_df,    metas.gramos_carbos,   "Carbohidratos")
    porciones_grasas   = _asignar_gramos_por_macro(grasas_df,    metas.gramos_grasas,   "Grasas")

    todas_porciones = porciones_proteina + porciones_carbos + porciones_grasas

    # 4. Distribuir en comidas
    comidas = distribuir_en_comidas(todas_porciones, num_comidas)

    # 5. Calcular totales reales
    totales_reales = _calcular_totales(comidas)

    # 6. Generar sugerencias de ajuste
    sugerencias = _generar_sugerencias(metas, totales_reales, df_habituales)

    return PlanNutricional(
        objetivo=objetivo,
        metas=metas,
        num_comidas=num_comidas,
        comidas=comidas,
        totales_reales=totales_reales,
        sugerencias=sugerencias,
    )
