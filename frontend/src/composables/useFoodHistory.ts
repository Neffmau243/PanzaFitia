import { readonly, shallowRef } from 'vue'
import type { RecommendationResponseDTO } from '@/contracts/panzaBackend'
import type { HistoryDay, MacroProgress } from '@/models/viewModels'
import { panzaApi } from '@/services/panzaApi'
import { createEmptyRecommendations } from '@/utils/emptyStates'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'
import { foodLogsToHistoryDays, summaryToMacroProgress } from '@/utils/viewMappers'

export function useFoodHistory() {
  const days = shallowRef<HistoryDay[]>([])
  const macros = shallowRef<MacroProgress[]>([])
  const recommendations = shallowRef<RecommendationResponseDTO>(createEmptyRecommendations())
  const isLoading = shallowRef(false)
  const errorMessage = shallowRef<string | null>(null)

  async function load() {
    errorMessage.value = null

    isLoading.value = true
    try {
      const [history, summary, currentRecommendations] = await Promise.all([
        panzaApi.food.history({ limit: 20, offset: 0 }),
        panzaApi.food.todaySummary(),
        panzaApi.recommendations.current(),
      ])

      days.value = foodLogsToHistoryDays(history.items, summary.goals?.calories)
      macros.value = summaryToMacroProgress(summary)
      recommendations.value = currentRecommendations
    } catch (error) {
      errorMessage.value = getApiErrorMessage(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  return {
    days: readonly(days),
    macros: readonly(macros),
    recommendations: readonly(recommendations),
    isLoading: readonly(isLoading),
    errorMessage: readonly(errorMessage),
    load,
  }
}
