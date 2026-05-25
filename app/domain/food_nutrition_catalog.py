from __future__ import annotations

import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class NutritionEntry:
    category: str
    display_name: str
    aliases: tuple[str, ...]
    calories_per_100g: float
    protein_g_per_100g: float
    carbs_g_per_100g: float
    fat_g_per_100g: float
    default_g: float
    step_g: float


@dataclass(frozen=True)
class DishTemplateComponent:
    name: str
    category: str
    estimated_g: float
    confidence_level: str = "medium"


@dataclass(frozen=True)
class DishTemplate:
    dish_key: str
    aliases: tuple[str, ...]
    components: tuple[DishTemplateComponent, ...]


def normalize_food_text(value: str | None) -> str:
    if not value:
        return ""
    text = unicodedata.normalize("NFKD", value)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return " ".join(text.lower().strip().split())


NUTRITION_CATALOG: tuple[NutritionEntry, ...] = (
    NutritionEntry(
        category="white_rice",
        display_name="arroz blanco",
        aliases=("arroz", "arroz blanco", "rice", "white rice"),
        calories_per_100g=130,
        protein_g_per_100g=2.4,
        carbs_g_per_100g=28.2,
        fat_g_per_100g=0.3,
        default_g=150,
        step_g=50,
    ),
    NutritionEntry(
        category="fried_rice",
        display_name="arroz chaufa",
        aliases=("chaufa", "arroz chaufa", "fried rice"),
        calories_per_100g=185,
        protein_g_per_100g=5.5,
        carbs_g_per_100g=25,
        fat_g_per_100g=6.5,
        default_g=220,
        step_g=60,
    ),
    NutritionEntry(
        category="guinea_pig",
        display_name="cuy",
        aliases=(
            "cuy",
            "cuy chactado",
            "cuy frito",
            "cuy al horno",
            "cobayo",
            "guinea pig",
        ),
        calories_per_100g=230,
        protein_g_per_100g=24,
        carbs_g_per_100g=0,
        fat_g_per_100g=14,
        default_g=180,
        step_g=50,
    ),
    NutritionEntry(
        category="fried_potato",
        display_name="papas fritas",
        aliases=("papa frita", "papas fritas", "fries", "fried potatoes"),
        calories_per_100g=312,
        protein_g_per_100g=3.4,
        carbs_g_per_100g=41,
        fat_g_per_100g=15,
        default_g=130,
        step_g=50,
    ),
    NutritionEntry(
        category="boiled_potato",
        display_name="papa cocida",
        aliases=("papa", "papa cocida", "potato", "boiled potato"),
        calories_per_100g=87,
        protein_g_per_100g=1.9,
        carbs_g_per_100g=20.1,
        fat_g_per_100g=0.1,
        default_g=90,
        step_g=40,
    ),
    NutritionEntry(
        category="sweet_potato",
        display_name="camote",
        aliases=("camote", "sweet potato", "batata"),
        calories_per_100g=90,
        protein_g_per_100g=2,
        carbs_g_per_100g=20.7,
        fat_g_per_100g=0.1,
        default_g=80,
        step_g=40,
    ),
    NutritionEntry(
        category="corn",
        display_name="choclo",
        aliases=("choclo", "maiz", "corn"),
        calories_per_100g=96,
        protein_g_per_100g=3.4,
        carbs_g_per_100g=21,
        fat_g_per_100g=1.5,
        default_g=60,
        step_g=30,
    ),
    NutritionEntry(
        category="beef",
        display_name="carne salteada",
        aliases=("carne", "res", "beef", "lomo", "steak"),
        calories_per_100g=220,
        protein_g_per_100g=26,
        carbs_g_per_100g=0,
        fat_g_per_100g=12,
        default_g=120,
        step_g=50,
    ),
    NutritionEntry(
        category="chicken",
        display_name="pollo",
        aliases=("pollo", "gallina", "chicken"),
        calories_per_100g=165,
        protein_g_per_100g=31,
        carbs_g_per_100g=0,
        fat_g_per_100g=3.6,
        default_g=130,
        step_g=50,
    ),
    NutritionEntry(
        category="fish",
        display_name="pescado",
        aliases=("pescado", "fish", "ceviche", "corvina", "tilapia"),
        calories_per_100g=120,
        protein_g_per_100g=24,
        carbs_g_per_100g=0,
        fat_g_per_100g=2,
        default_g=150,
        step_g=50,
    ),
    NutritionEntry(
        category="seafood",
        display_name="mariscos",
        aliases=("mariscos", "camaron", "langostino", "seafood", "shrimp"),
        calories_per_100g=110,
        protein_g_per_100g=22,
        carbs_g_per_100g=1,
        fat_g_per_100g=1.5,
        default_g=130,
        step_g=50,
    ),
    NutritionEntry(
        category="fried_egg",
        display_name="huevo frito",
        aliases=("huevo", "huevo frito", "egg", "fried egg"),
        calories_per_100g=196,
        protein_g_per_100g=13.6,
        carbs_g_per_100g=0.8,
        fat_g_per_100g=14.8,
        default_g=50,
        step_g=50,
    ),
    NutritionEntry(
        category="vegetable_sauce",
        display_name="cebolla y tomate",
        aliases=(
            "cebolla",
            "tomate",
            "verduras",
            "vegetales",
            "onion",
            "tomato",
            "vegetables",
        ),
        calories_per_100g=30,
        protein_g_per_100g=1,
        carbs_g_per_100g=6,
        fat_g_per_100g=0.2,
        default_g=70,
        step_g=30,
    ),
    NutritionEntry(
        category="cooking_oil",
        display_name="aceite o salsa",
        aliases=("aceite", "salsa", "grasa", "oil", "sauce"),
        calories_per_100g=884,
        protein_g_per_100g=0,
        carbs_g_per_100g=0,
        fat_g_per_100g=100,
        default_g=10,
        step_g=5,
    ),
    NutritionEntry(
        category="aji_gallina_sauce",
        display_name="crema de aji de gallina",
        aliases=("aji de gallina", "crema de aji", "salsa de aji"),
        calories_per_100g=210,
        protein_g_per_100g=10,
        carbs_g_per_100g=8,
        fat_g_per_100g=15,
        default_g=180,
        step_g=50,
    ),
    NutritionEntry(
        category="causa_mash",
        display_name="masa de causa",
        aliases=("causa", "masa de causa", "papa amarilla"),
        calories_per_100g=175,
        protein_g_per_100g=2,
        carbs_g_per_100g=27,
        fat_g_per_100g=6,
        default_g=180,
        step_g=50,
    ),
    NutritionEntry(
        category="beans",
        display_name="frejoles",
        aliases=("frejol", "frejoles", "beans"),
        calories_per_100g=132,
        protein_g_per_100g=9,
        carbs_g_per_100g=24,
        fat_g_per_100g=0.5,
        default_g=140,
        step_g=50,
    ),
    NutritionEntry(
        category="broad_beans",
        display_name="habas",
        aliases=("haba", "habas", "broad beans", "fava beans"),
        calories_per_100g=110,
        protein_g_per_100g=7.6,
        carbs_g_per_100g=19.7,
        fat_g_per_100g=0.4,
        default_g=120,
        step_g=50,
    ),
    NutritionEntry(
        category="green_noodles",
        display_name="tallarines verdes",
        aliases=("tallarin verde", "tallarines verdes", "green noodles"),
        calories_per_100g=220,
        protein_g_per_100g=7,
        carbs_g_per_100g=31,
        fat_g_per_100g=7,
        default_g=230,
        step_g=60,
    ),
    NutritionEntry(
        category="avocado",
        display_name="palta",
        aliases=("palta", "avocado"),
        calories_per_100g=160,
        protein_g_per_100g=2,
        carbs_g_per_100g=8.5,
        fat_g_per_100g=14.7,
        default_g=50,
        step_g=30,
    ),
    NutritionEntry(
        category="salad",
        display_name="ensalada",
        aliases=("ensalada", "lechuga", "salad", "lettuce"),
        calories_per_100g=25,
        protein_g_per_100g=1.2,
        carbs_g_per_100g=4,
        fat_g_per_100g=0.2,
        default_g=80,
        step_g=40,
    ),
)


DISH_TEMPLATES: tuple[DishTemplate, ...] = (
    DishTemplate(
        dish_key="lomo_saltado",
        aliases=("lomo saltado",),
        components=(
            DishTemplateComponent("arroz blanco", "white_rice", 150),
            DishTemplateComponent("papas fritas", "fried_potato", 130),
            DishTemplateComponent("carne salteada", "beef", 120),
            DishTemplateComponent("cebolla y tomate", "vegetable_sauce", 70),
            DishTemplateComponent("aceite o salsa", "cooking_oil", 10, "low"),
        ),
    ),
    DishTemplate(
        dish_key="ceviche",
        aliases=("ceviche", "cebiche"),
        components=(
            DishTemplateComponent("pescado", "fish", 150),
            DishTemplateComponent("camote", "sweet_potato", 80),
            DishTemplateComponent("choclo", "corn", 60),
            DishTemplateComponent("cebolla y limon", "vegetable_sauce", 50),
        ),
    ),
    DishTemplate(
        dish_key="aji_de_gallina",
        aliases=("aji de gallina",),
        components=(
            DishTemplateComponent("crema de aji de gallina", "aji_gallina_sauce", 180),
            DishTemplateComponent("arroz blanco", "white_rice", 150),
            DishTemplateComponent("papa cocida", "boiled_potato", 90),
            DishTemplateComponent("huevo", "fried_egg", 25, "low"),
        ),
    ),
    DishTemplate(
        dish_key="arroz_con_pollo",
        aliases=("arroz con pollo",),
        components=(
            DishTemplateComponent("arroz verde", "white_rice", 210),
            DishTemplateComponent("pollo", "chicken", 130),
            DishTemplateComponent("verduras", "vegetable_sauce", 60),
        ),
    ),
    DishTemplate(
        dish_key="pollo_a_la_brasa",
        aliases=("pollo a la brasa", "pollo brasa"),
        components=(
            DishTemplateComponent("pollo", "chicken", 180),
            DishTemplateComponent("papas fritas", "fried_potato", 150),
            DishTemplateComponent("ensalada", "salad", 60),
            DishTemplateComponent("salsa", "cooking_oil", 8, "low"),
        ),
    ),
    DishTemplate(
        dish_key="cuy_chactado",
        aliases=("cuy", "cuy chactado", "cuy frito", "cuy al horno", "cobayo"),
        components=(
            DishTemplateComponent("cuy chactado", "guinea_pig", 180),
            DishTemplateComponent("papa o guarnicion", "boiled_potato", 120, "low"),
            DishTemplateComponent("aceite de fritura", "cooking_oil", 8, "low"),
        ),
    ),
    DishTemplate(
        dish_key="causa",
        aliases=("causa", "causa rellena"),
        components=(
            DishTemplateComponent("masa de causa", "causa_mash", 180),
            DishTemplateComponent("pollo", "chicken", 90),
            DishTemplateComponent("palta", "avocado", 50, "low"),
        ),
    ),
    DishTemplate(
        dish_key="chaufa",
        aliases=("chaufa", "arroz chaufa"),
        components=(
            DishTemplateComponent("arroz chaufa", "fried_rice", 230),
            DishTemplateComponent("pollo o carne", "chicken", 90),
            DishTemplateComponent("huevo", "fried_egg", 50),
        ),
    ),
    DishTemplate(
        dish_key="seco_con_frejoles",
        aliases=("seco con frejoles", "seco de carne"),
        components=(
            DishTemplateComponent("carne", "beef", 130),
            DishTemplateComponent("frejoles", "beans", 140),
            DishTemplateComponent("arroz blanco", "white_rice", 140),
        ),
    ),
)


def find_nutrition_entry(name: str | None, category: str | None = None) -> NutritionEntry | None:
    normalized_category = normalize_food_text(category)
    if normalized_category:
        for entry in NUTRITION_CATALOG:
            if normalized_category == entry.category:
                return entry

    normalized_name = normalize_food_text(name)
    if not normalized_name:
        return None

    for entry in NUTRITION_CATALOG:
        if entry.category in normalized_name:
            return entry
        if any(normalize_food_text(alias) in normalized_name for alias in entry.aliases):
            return entry
    return None


def find_dish_template(dish_name: str | None) -> DishTemplate | None:
    normalized_dish = normalize_food_text(dish_name)
    if not normalized_dish:
        return None
    for template in DISH_TEMPLATES:
        if any(normalize_food_text(alias) in normalized_dish for alias in template.aliases):
            return template
    return None
