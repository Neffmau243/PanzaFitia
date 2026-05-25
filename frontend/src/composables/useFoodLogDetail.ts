import { readonly, shallowRef } from 'vue'
import type { FoodLogDTO } from '@/contracts/panzaBackend'
import { panzaApi } from '@/services/panzaApi'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

export function useFoodLogDetail() {
  const log = shallowRef<FoodLogDTO | null>(null)
  const isLoading = shallowRef(false)
  const isSavingFeedback = shallowRef(false)
  const errorMessage = shallowRef<string | null>(null)
  const statusMessage = shallowRef<string | null>(null)

  function setError(error: unknown) {
    errorMessage.value = getApiErrorMessage(error)
  }

  async function load(logId: number) {
    errorMessage.value = null
    statusMessage.value = null
    isLoading.value = true

    try {
      log.value = await panzaApi.food.get(logId)
      return log.value
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function submitFeedback(correctionText: string) {
    if (!log.value) {
      throw new Error('Carga el plato antes de enviar una correccion.')
    }

    errorMessage.value = null
    statusMessage.value = null
    isSavingFeedback.value = true

    try {
      const response = await panzaApi.food.submitFeedback(log.value.id, {
        correction_text: correctionText,
      })
      log.value = response.log
      statusMessage.value = response.message
      return response
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isSavingFeedback.value = false
    }
  }

  return {
    log: readonly(log),
    isLoading: readonly(isLoading),
    isSavingFeedback: readonly(isSavingFeedback),
    errorMessage: readonly(errorMessage),
    statusMessage: readonly(statusMessage),
    load,
    submitFeedback,
  }
}
