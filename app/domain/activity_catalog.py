from app.domain.enums import Goal

DEFAULT_ACTIVITY_CATEGORIES = [
    {
        "code": "cardio",
        "name": "Cardio",
        "description": "Actividades enfocadas en resistencia cardiovascular y gasto energetico.",
        "target_goal": Goal.LOSE_FAT.value,
        "sort_order": 10,
    },
    {
        "code": "strength",
        "name": "Fuerza",
        "description": "Entrenamiento de resistencia para musculo, fuerza y salud metabolica.",
        "target_goal": Goal.GAIN_MUSCLE.value,
        "sort_order": 20,
    },
    {
        "code": "mobility",
        "name": "Movilidad",
        "description": "Sesiones de movilidad, estiramiento y calidad de movimiento.",
        "target_goal": Goal.MAINTAIN.value,
        "sort_order": 30,
    },
    {
        "code": "sports",
        "name": "Deportes",
        "description": (
            "Actividades deportivas que mezclan condicion fisica, habilidad y adherencia."
        ),
        "target_goal": Goal.MAINTAIN.value,
        "sort_order": 40,
    },
    {
        "code": "recovery",
        "name": "Recuperacion",
        "description": "Sesiones de baja intensidad para manejar fatiga y sostener constancia.",
        "target_goal": Goal.MAINTAIN.value,
        "sort_order": 50,
    },
]
