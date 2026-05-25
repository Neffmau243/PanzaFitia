import { readonly, shallowRef } from 'vue'
import type { RecommendationResponseDTO } from '@/contracts/panzaBackend'
import { panzaApi } from '@/services/panzaApi'
import { createEmptyRecommendations } from '@/utils/emptyStates'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

export function useRecommendations() {
  const recommendations = shallowRef<RecommendationResponseDTO>(createEmptyRecommendations())
  const isLoading = shallowRef(false)
  const errorMessage = shallowRef<string | null>(null)

  async function load() {
    errorMessage.value = null

    isLoading.value = true
    try {
      recommendations.value = await panzaApi.recommendations.current()
      return recommendations.value
    } catch (error) {
      errorMessage.value = getApiErrorMessage(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function regenerate() {
    errorMessage.value = null

    isLoading.value = true
    try {
      recommendations.value = await panzaApi.recommendations.regenerate()
      return recommendations.value
    } catch (error) {
      errorMessage.value = getApiErrorMessage(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  return {
    recommendations: readonly(recommendations),
    isLoading: readonly(isLoading),
    errorMessage: readonly(errorMessage),
    load,
    regenerate,
  }
}
