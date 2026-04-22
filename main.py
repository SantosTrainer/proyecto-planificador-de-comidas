"""
main.py
=======
Punto de entrada del Proyecto Planificador.
Ejecuta un plan de ejemplo y muestra los dos formatos de salida disponibles.

Uso:
    python main.py
"""

import json
import sys
from pathlib import Path

# Asegurar que el directorio raíz esté en el path de Python
sys.path.insert(0, str(Path(__file__).parent))

from planificador.data_loader        import cargar_alimentos, filtrar_alimentos_habituales, listar_alimentos
from planificador.calculadora_macros import generar_plan
from planificador.formateador        import a_diccionario, a_whatsapp


def main():
    # ─────────────────────────────────────────────────────────────────────
    # 1. INPUTS DEL CLIENTE
    #    Modifica estos valores según cada cliente.
    # ─────────────────────────────────────────────────────────────────────
    NOMBRE_CLIENTE       = "Carlos Rodríguez"
    CALORIAS_TOTALES     = 2400.0          # kcal diarias
    OBJETIVO             = "Aumento de masa muscular"
    PORCENTAJE_PROTEINA  = 40.0            # %
    PORCENTAJE_CARBOS    = 30.0            # %
    PORCENTAJE_GRASAS    = 30.0            # % — deben sumar 100
    NUM_COMIDAS          = 5              # 4 o 5

    # Alimentos habituales del cliente (nombres exactos del CSV)
    ALIMENTOS_HABITUALES = [
        "Pechuga de pollo",
        "Atún en agua",
        "Arroz blanco cocido",
        "Avena en hojuelas",
        "Aguacate",
        "Aceite de oliva",
        "Batata (camote)",
    ]

    # ─────────────────────────────────────────────────────────────────────
    # 2. CARGAR Y FILTRAR ALIMENTOS
    # ─────────────────────────────────────────────────────────────────────
    ruta_csv = Path(__file__).parent / "mis-alimentos.csv"

    print("📂 Cargando base de datos de alimentos...")
    df_todos = cargar_alimentos(str(ruta_csv))
    print(f"   ✔ {len(df_todos)} alimentos cargados desde '{ruta_csv.name}'")

    # Mostrar alimentos disponibles por categoría (opcional)
    disponibles = listar_alimentos(df_todos)
    print("\n📋 Alimentos disponibles por categoría:")
    for cat, alimentos in disponibles.items():
        print(f"   {cat}: {', '.join(alimentos)}")

    df_habituales = filtrar_alimentos_habituales(df_todos, ALIMENTOS_HABITUALES)
    print(f"\n✅ Alimentos habituales del cliente: {df_habituales['Alimento'].tolist()}")

    # ─────────────────────────────────────────────────────────────────────
    # 3. GENERAR PLAN
    # ─────────────────────────────────────────────────────────────────────
    print("\n⚙️  Calculando plan nutricional...\n")

    plan = generar_plan(
        calorias_totales    = CALORIAS_TOTALES,
        objetivo            = OBJETIVO,
        porcentaje_proteina = PORCENTAJE_PROTEINA,
        porcentaje_carbos   = PORCENTAJE_CARBOS,
        porcentaje_grasas   = PORCENTAJE_GRASAS,
        df_habituales       = df_habituales,
        num_comidas         = NUM_COMIDAS,
    )

    # ─────────────────────────────────────────────────────────────────────
    # 4a. OUTPUT: DICCIONARIO / JSON (para API)
    # ─────────────────────────────────────────────────────────────────────
    plan_dict = a_diccionario(plan)

    print("=" * 50)
    print("📦 OUTPUT 1 — DICCIONARIO PYTHON (listo para API)")
    print("=" * 50)
    print(json.dumps(plan_dict, ensure_ascii=False, indent=2))

    # ─────────────────────────────────────────────────────────────────────
    # 4b. OUTPUT: MENSAJE WHATSAPP
    # ─────────────────────────────────────────────────────────────────────
    mensaje_wa = a_whatsapp(plan, nombre_cliente=NOMBRE_CLIENTE)

    print("\n" + "=" * 50)
    print("💬 OUTPUT 2 — MENSAJE WHATSAPP")
    print("=" * 50)
    print(mensaje_wa)

    # Guardar el mensaje en un archivo de texto
    salida_txt = Path(__file__).parent / f"plan_{NOMBRE_CLIENTE.replace(' ', '_').lower()}.txt"
    salida_txt.write_text(mensaje_wa, encoding="utf-8")
    print(f"\n💾 Mensaje guardado en: {salida_txt.name}")

    return plan_dict  # Retorna el dict para uso programático (ej. envío por API)


if __name__ == "__main__":
    main()
