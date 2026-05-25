import type { FoodLogComponentDTO } from '@/contracts/panzaBackend'

const SOURCE_LABELS: Record<string, string> = {
  usda_fdc: 'USDA FoodData Central',
  open_food_facts: 'Open Food Facts',
  edamam: 'Edamam',
  panza_local_seed: 'Base Panza regional',
  ai_estimate: 'Estimación con IA',
}

const INGREDIENT_LABELS: Record<string, string> = {
  avocado: 'palta',
  beef: 'carne de res',
  'boiled egg': 'huevo sancochado',
  'cooked beans': 'frejoles cocidos',
  'cooked beef': 'carne de res cocida',
  'cooked chicken': 'pollo cocido',
  'cooked fish': 'pescado cocido',
  'cooked potato': 'papa cocida',
  'cooked rice': 'arroz cocido',
  corn: 'choclo',
  egg: 'huevo',
  fish: 'pescado',
  'fried egg': 'huevo frito',
  'fried guinea pig': 'cuy chactado',
  'fried potatoes': 'papas fritas',
  'fava beans': 'habas',
  'grilled chicken': 'pollo a la plancha',
  'guinea pig': 'cuy',
  'haba': 'habas',
  'habas': 'habas',
  'hard boiled egg': 'huevo sancochado',
  'hard-boiled egg': 'huevo sancochado',
  oil: 'aceite',
  potato: 'papa',
  potatoes: 'papas',
  rice: 'arroz',
  salad: 'ensalada',
  sauce: 'salsa',
  seafood: 'mariscos',
  'tomato sauce': 'salsa de tomate',
  'vegetable oil': 'aceite vegetal',
  'white rice': 'arroz blanco',
  'yellow sauce chicken': 'pollo en salsa de ají amarillo',
  'chicken in yellow sauce': 'pollo en salsa de ají amarillo',
}

function normalizeText(value: string | null | undefined) {
  return (value ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[_-]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()
}

function normalizeKey(value: string | null | undefined) {
  return (value ?? '').trim().toLowerCase()
}

function tidyLabel(value: string) {
  return value.replace(/[_-]/g, ' ').replace(/\s+/g, ' ').trim()
}

export function getIngredientDisplayName(component: FoodLogComponentDTO) {
  const candidates = [component.name, component.lookup_name, component.nutrition_match_name]

  for (const candidate of candidates) {
    const translated = INGREDIENT_LABELS[normalizeText(candidate)]
    if (translated) {
      return translated
    }
  }

  return tidyLabel(component.name)
}

export function getIngredientSourceLabel(component: FoodLogComponentDTO) {
  const source = component.nutrition_source
    ? (SOURCE_LABELS[normalizeKey(component.nutrition_source)] ?? component.nutrition_source)
    : null

  if (source) {
    return `Fuente nutricional: ${source}`
  }

  if (component.nutrition_lookup_status === 'ai_estimate') {
    return 'Fuente nutricional: estimación con IA'
  }

  if (component.nutrition_lookup_status === 'local_fallback') {
    return 'Fuente nutricional: estimación local'
  }

  return 'Componente detectado por el análisis'
}

export function getIngredientIcon(component: FoodLogComponentDTO) {
  const text = normalizeText(
    `${component.category ?? ''} ${component.name} ${component.lookup_name ?? ''}`,
  )

  if (/(egg|huevo)/.test(text)) return 'egg'
  if (/(rice|arroz|grain|noodle|pasta|bread|corn|choclo|potato|papa)/.test(text)) {
    return 'rice_bowl'
  }
  if (/(fish|seafood|pescado|ceviche|marisco)/.test(text)) return 'set_meal'
  if (/(oil|sauce|aceite|salsa)/.test(text)) return 'water_drop'
  if (/(avocado|vegetable|salad|bean|palta|verdura|ensalada|frejol|haba)/.test(text)) {
    return 'eco'
  }

  return 'restaurant'
}
