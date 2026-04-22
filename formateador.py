"""
formateador.py
==============
Módulo de presentación: convierte PlanNutricional en distintos formatos de salida.
- Diccionario Python (listo para API REST / JSON)
- Mensaje de texto formateado para WhatsApp
"""

from planificador.calculadora_macros import PlanNutricional, Porcion


# ─── Exportar a diccionario (API-ready) ──────────────────────────────────────

def a_diccionario(plan: PlanNutricional) -> dict:
    """
    Serializa el PlanNutricional a un diccionario Python plano.
    Puede enviarse directamente vía API o convertirse a JSON con json.dumps().

    Args:
        plan (PlanNutricional): Plan generado por generar_plan().

    Returns:
        dict: Estructura lista para API o almacenamiento.
    """
    comidas_serializadas = {}
    for nombre_comida, porciones in plan.comidas.items():
        comidas_serializadas[nombre_comida] = [
            {
                "alimento":    p.alimento,
                "categoria":   p.categoria,
                "gramos":      p.gramos,
                "proteina_g":  p.proteina_g,
                "carbos_g":    p.carbos_g,
                "grasas_g":    p.grasas_g,
                "calorias":    p.calorias,
            }
            for p in porciones
        ]

    return {
        "objetivo": plan.objetivo,
        "metas_diarias": {
            "calorias_totales": plan.metas.calorias_totales,
            "proteina_g":       plan.metas.gramos_proteina,
            "carbos_g":         plan.metas.gramos_carbos,
            "grasas_g":         plan.metas.gramos_grasas,
        },
        "num_comidas": plan.num_comidas,
        "comidas":     comidas_serializadas,
        "totales_reales": plan.totales_reales,
        "sugerencias": plan.sugerencias,
    }


# ─── Exportar a mensaje WhatsApp ──────────────────────────────────────────────

def a_whatsapp(plan: PlanNutricional, nombre_cliente: str = "Cliente") -> str:
    """
    Genera un mensaje de texto elegante y estructurado para enviar por WhatsApp.

    Args:
        plan (PlanNutricional): Plan generado por generar_plan().
        nombre_cliente (str): Nombre del cliente para personalizar el mensaje.

    Returns:
        str: Texto listo para copiar y pegar en WhatsApp.
    """
    lineas = []

    # ── Encabezado ──────────────────────────────────────────────────────
    lineas.append(f"🏋️ *PLAN NUTRICIONAL — {nombre_cliente.upper()}*")
    lineas.append(f"🎯 Objetivo: _{plan.objetivo}_")
    lineas.append("─" * 38)

    # ── Metas diarias ───────────────────────────────────────────────────
    m = plan.metas
    lineas.append("📊 *METAS DIARIAS*")
    lineas.append(f"  🔥 Calorías:  {m.calorias_totales:.0f} kcal")
    lineas.append(f"  🥩 Proteína:  {m.gramos_proteina:.1f} g")
    lineas.append(f"  🌾 Carbos:    {m.gramos_carbos:.1f} g")
    lineas.append(f"  🥑 Grasas:    {m.gramos_grasas:.1f} g")
    lineas.append("─" * 38)

    # ── Comidas ──────────────────────────────────────────────────────────
    iconos_comida = {
        "Comida 1": "🌅", "Comida 2": "☀️",
        "Comida 3": "🍽️", "Comida 4": "🌆", "Comida 5": "🌙",
    }

    for nombre_comida, porciones in plan.comidas.items():
        icono = iconos_comida.get(nombre_comida, "🍴")
        lineas.append(f"{icono} *{nombre_comida.upper()}*")

        if not porciones:
            lineas.append("  (Sin alimentos asignados)")
            continue

        for p in porciones:
            lineas.append(f"  • {p.alimento}: *{p.gramos}g*")
            lineas.append(
                f"    P: {p.proteina_g}g | C: {p.carbos_g}g | "
                f"G: {p.grasas_g}g | {p.calorias} kcal"
            )

        # Subtotal de la comida
        sub_p = sum(x.proteina_g for x in porciones)
        sub_c = sum(x.carbos_g   for x in porciones)
        sub_g = sum(x.grasas_g   for x in porciones)
        sub_k = sum(x.calorias   for x in porciones)
        lineas.append(
            f"  _Subtotal → P:{sub_p:.1f}g C:{sub_c:.1f}g "
            f"G:{sub_g:.1f}g {sub_k:.0f}kcal_"
        )
        lineas.append("")

    # ── Totales reales ───────────────────────────────────────────────────
    t = plan.totales_reales
    lineas.append("─" * 38)
    lineas.append("📈 *TOTALES REALES DEL DÍA*")
    lineas.append(f"  🔥 Calorías:  {t['calorias']:.0f} kcal")
    lineas.append(f"  🥩 Proteína:  {t['proteina_g']:.1f} g")
    lineas.append(f"  🌾 Carbos:    {t['carbos_g']:.1f} g")
    lineas.append(f"  🥑 Grasas:    {t['grasas_g']:.1f} g")
    lineas.append("")

    # ── Sugerencias ──────────────────────────────────────────────────────
    lineas.append("💡 *SUGERENCIAS DE AJUSTE*")
    for s in plan.sugerencias:
        lineas.append(f"  {s}")

    # ── Firma ────────────────────────────────────────────────────────────
    lineas.append("")
    lineas.append("─" * 38)
    lineas.append("_Generado por Proyecto Planificador_ 💪")
    lineas.append("_Santos Trainer | Coaching Fitness_")

    return "\n".join(lineas)
