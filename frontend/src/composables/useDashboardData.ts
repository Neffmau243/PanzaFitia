import { readonly, shallowRef } from 'vue'
import type { DashboardSuggestion, MacroProgress, MealPreview } from '@/models/viewModels'
import { panzaApi } from '@/services/panzaApi'
import { createEmptyDailySummary } from '@/utils/emptyStates'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'
import {
  foodLogToMealPreview,
  recommendationsToSuggestions,
  summaryToMacroProgress,
} from '@/utils/viewMappers'

export function useDashboardData() {
  const summary = shallowRef(createEmptyDailySummary())
  const macros = shallowRef<MacroProgress[]>([])
  const suggestions = shallowRef<DashboardSuggestion[]>([])
  const meals = shallowRef<MealPreview[]>([])
  const isLoading = shallowRef(false)
  const errorMessage = shallowRef<string | null>(null)

  async function load() {
    errorMessage.value = null

    isLoading.value = true
    try {
      const [todaySummary, recommendations, history] = await Promise.all([
        panzaApi.food.todaySummary(),
        panzaApi.recommendations.current(),
        panzaApi.food.history({ limit: 2, offset: 0 }),
      ])

      summary.value = todaySummary
      macros.value = summaryToMacroProgress(todaySummary)
      suggestions.value = recommendationsToSuggestions(recommendations)
      meals.value = history.items.map(foodLogToMealPreview)
    } catch (error) {
      errorMessage.value = getApiErrorMessage(error)
    } finally {
      isLoading.value = false
    }
  }

  return {
    summary: readonly(summary),
    macros: readonly(macros),
    suggestions: readonly(suggestions),
    recentMeals: readonly(meals),
    isLoading: readonly(isLoading),
    errorMessage: readonly(errorMessage),
    load,
  }
}
