# 🏋️ Proyecto Planificador — Motor de Nutrición Personalizada

> Motor de cálculo de macronutrientes y planes nutricionales diarios para clientes de entrenamiento personal.  
> Desarrollado para **Santos Trainer | Coaching Fitness**

---

## 📌 ¿Qué hace este proyecto?

Dado un perfil calórico y una lista de alimentos habituales del cliente, el motor:

1. **Calcula los gramos exactos** de proteína, carbohidratos y grasas a partir de porcentajes.
2. **Selecciona alimentos** de la base de datos del entrenador (`mis-alimentos.csv`).
3. **Distribuye las porciones** en 4 o 5 comidas balanceadas.
4. **Detecta déficits** y sugiere aumentar el alimento de mayor densidad nutricional.
5. **Exporta en dos formatos**:
   - `dict` de Python listo para enviarse por API REST / JSON.
   - Mensaje de texto elegante para copiar en **WhatsApp**.

---

## 🗂️ Estructura del Proyecto

```
proyecto-planificador/
│
├── planificador/                  # Paquete principal
│   ├── __init__.py               # Exporta las funciones públicas
│   ├── data_loader.py            # Lectura y validación del CSV
│   ├── calculadora_macros.py     # Motor de cálculo (lógica pura)
│   └── formateador.py            # Salidas: dict/API y WhatsApp
│
├── mis-alimentos.csv              # Base de datos de alimentos (tu CSV)
├── main.py                        # Script de ejemplo de uso
├── requirements.txt               # Dependencias Python
├── .gitignore                     # Archivos excluidos de Git
└── README.md                      # Este archivo
```

---

## ⚙️ Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/proyecto-planificador.git
cd proyecto-planificador

# 2. Crear entorno virtual (recomendado)
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## 🚀 Uso rápido

### Opción A — Ejecutar el ejemplo incluido

```bash
python main.py
```

Esto imprime el plan completo y guarda el mensaje de WhatsApp en `plan_<nombre_cliente>.txt`.

### Opción B — Integración programática

```python
from planificador import (
    cargar_alimentos,
    filtrar_alimentos_habituales,
    generar_plan,
    a_diccionario,
    a_whatsapp,
)

# Cargar tu CSV
df = cargar_alimentos("mis-alimentos.csv")

# Alimentos habituales del cliente
df_cliente = filtrar_alimentos_habituales(df, [
    "Pechuga de pollo",
    "Arroz blanco cocido",
    "Aguacate",
    "Avena en hojuelas",
])

# Generar plan
plan = generar_plan(
    calorias_totales    = 2400,
    objetivo            = "Aumento de masa muscular",
    porcentaje_proteina = 40,
    porcentaje_carbos   = 30,
    porcentaje_grasas   = 30,
    df_habituales       = df_cliente,
    num_comidas         = 5,
)

# Exportar
plan_json   = a_diccionario(plan)   # → dict listo para API
mensaje_wa  = a_whatsapp(plan, nombre_cliente="Carlos")  # → texto WhatsApp
```

---

## 📋 Formato del CSV (`mis-alimentos.csv`)

El archivo debe tener exactamente estas columnas:

| Alimento | Categoría | Calorías | Proteína | Carbohidratos | Grasas |
|---|---|---|---|---|---|
| Pechuga de pollo | Proteína | 165 | 31.0 | 0.0 | 3.6 |
| Arroz blanco cocido | Carbohidrato | 130 | 2.7 | 28.0 | 0.3 |
| Aguacate | Grasa | 160 | 2.0 | 9.0 | 15.0 |

> **Valores por cada 100g de alimento.**  
> Categorías válidas: `Proteína`, `Carbohidrato`, `Grasa`.

---

## 📐 Lógica de Cálculo

```
Gramos de proteína  = (kcal_totales × %proteína / 100) ÷ 4
Gramos de carbos    = (kcal_totales × %carbos   / 100) ÷ 4
Gramos de grasas    = (kcal_totales × %grasas   / 100) ÷ 9
```

Los gramos de cada macro se distribuyen equitativamente entre los alimentos de esa categoría, y cada porción se divide en N comidas.

---

## 💡 Lógica de Ajuste Automático

Si al sumar todas las porciones hay un **déficit > 5g** en algún macro, el sistema detecta el alimento de **mayor densidad** en ese nutriente y sugiere cuántos gramos extra añadir.

---

## 🛡️ Privacidad

Los archivos de planes generados (`plan_*.txt`, `plan_*.json`) y cualquier carpeta de datos de clientes están excluidos del repositorio via `.gitignore`.

---

## 🤝 Créditos

Desarrollado para **Santos Trainer | Coaching Fitness**  
Motor de cálculo: `Proyecto Planificador v1.0`
