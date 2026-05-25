import type { DailySummaryDTO, FoodLogDTO, RecommendationResponseDTO } from '@/contracts/panzaBackend'
import type { DashboardSuggestion, HistoryDay, MacroProgress, MealPreview } from '@/models/viewModels'

const TIMEZONE_SUFFIX_PATTERN = /(z|[+-]\d{2}:?\d{2})$/i

export function parseBackendTimestamp(value: string) {
  return new Date(TIMEZONE_SUFFIX_PATTERN.test(value) ? value : `${value}Z`)
}

function localDateKey(value: string) {
  const date = parseBackendTimestamp(value)
  const parts = new Intl.DateTimeFormat('en-US', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }).formatToParts(date)
  const byType = Object.fromEntries(parts.map((part) => [part.type, part.value]))

  return `${byType.year}-${byType.month}-${byType.day}`
}

function dateFromLocalKey(value: string) {
  return new Date(`${value}T12:00:00`)
}

function formatMealTime(value: string) {
  return new Intl.DateTimeFormat('es-CO', {
    hour: 'numeric',
    minute: '2-digit',
  }).format(parseBackendTimestamp(value))
}

function formatHistoryDate(value: Date) {
  return new Intl.DateTimeFormat('es-CO', {
    month: 'long',
    day: 'numeric',
  }).format(value)
}

export function foodLogToMealPreview(log: FoodLogDTO): MealPreview {
  return {
    id: log.id,
    title: log.dish_name,
    subtitle: formatMealTime(log.analyzed_at),
    calories: log.calories,
    protein: log.protein_g,
    carbs: log.carbs_g,
    fat: log.fat_g,
    imageUrl: log.photo_url,
  }
}

export function summaryToMacroProgress(summary: DailySummaryDTO): MacroProgress[] {
  return [
    {
      label: 'Proteína',
      value: summary.protein_g,
      goal: summary.goals?.protein_g ?? 0,
      unit: 'g',
      color: 'teal',
    },
    {
      label: 'Carbohidratos',
      value: summary.carbs_g,
      goal: summary.goals?.carbs_g ?? 0,
      unit: 'g',
      color: 'orange',
    },
    {
      label: 'Grasas',
      value: summary.fat_g,
      goal: summary.goals?.fat_g ?? 0,
      unit: 'g',
      color: 'midnight',
    },
  ]
}

export function recommendationsToSuggestions(
  response: RecommendationResponseDTO,
): DashboardSuggestion[] {
  return response.items.slice(0, 3).map((item, index) => ({
    id: index + 1,
    icon: item.category === 'mobility' ? 'self_improvement' : 'fitness_center',
    title: item.activity_name,
    body: item.reason,
    action: 'Ver plan',
    tone: index === 1 ? 'blue' : 'orange',
  }))
}

export function foodLogsToHistoryDays(logs: FoodLogDTO[], dailyGoal?: number | null): HistoryDay[] {
  const groupedLogs = logs.reduce((groups, log) => {
    const dateKey = localDateKey(log.analyzed_at)
    const nextLogs = groups.get(dateKey) ?? []
    groups.set(dateKey, [...nextLogs, log])
    return groups
  }, new Map<string, FoodLogDTO[]>())

  return [...groupedLogs.entries()].map(([dateKey, dayLogs], index) => {
    const calories = dayLogs.reduce((total, log) => total + log.calories, 0)
    const date = dateFromLocalKey(dateKey)
    const goalLabel = dailyGoal ? ` / ${dailyGoal.toLocaleString()} kcal` : ' kcal'

    return {
      id: dateKey,
      label: index === 0 ? 'Hoy' : formatHistoryDate(date),
      dateLabel: formatHistoryDate(date),
      caloriesLabel: `${calories.toLocaleString()}${goalLabel}`,
      caloriesTone: dailyGoal && calories <= dailyGoal ? 'teal' : 'orange',
      meals: dayLogs.map(foodLogToMealPreview),
    }
  })
}
