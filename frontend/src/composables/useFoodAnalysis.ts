import { computed, readonly, shallowRef } from 'vue'
import type {
  FoodLogComponentCreateDTO,
  FoodLogComponentUpdateDTO,
  FoodLogDTO,
  FoodLogUpdateDTO,
} from '@/contracts/panzaBackend'
import { panzaApi } from '@/services/panzaApi'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

function requireCurrentLog(log: FoodLogDTO | null) {
  if (!log) {
    throw new Error('Analiza una foto de comida antes de editar los detalles.')
  }

  return log
}

export function useFoodAnalysis() {
  const log = shallowRef<FoodLogDTO | null>(null)
  const isLoading = shallowRef(false)
  const isSavingFeedback = shallowRef(false)
  const errorMessage = shallowRef<string | null>(null)
  const statusMessage = shallowRef<string | null>(null)

  const selectedLogId = computed(() => log.value?.id ?? null)

  function setError(error: unknown) {
    errorMessage.value = getApiErrorMessage(error)
  }

  async function analyzeFood(file: File) {
    errorMessage.value = null
    statusMessage.value = null
    isLoading.value = true

    try {
      const response = await panzaApi.food.analyze(file)
      log.value = response.log
      return response.log
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function updateLog(payload: FoodLogUpdateDTO) {
    errorMessage.value = null
    statusMessage.value = null
    const currentLog = requireCurrentLog(log.value)
    isLoading.value = true

    try {
      log.value = await panzaApi.food.update(currentLog.id, payload)
      return log.value
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function addComponent(payload: FoodLogComponentCreateDTO) {
    errorMessage.value = null
    statusMessage.value = null
    const currentLog = requireCurrentLog(log.value)
    isLoading.value = true

    try {
      log.value = await panzaApi.food.addComponent(currentLog.id, payload)
      return log.value
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function updateComponent(componentId: number, payload: FoodLogComponentUpdateDTO) {
    errorMessage.value = null
    statusMessage.value = null
    const currentLog = requireCurrentLog(log.value)
    isLoading.value = true

    try {
      log.value = await panzaApi.food.updateComponent(currentLog.id, componentId, payload)
      return log.value
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function deleteComponent(componentId: number) {
    errorMessage.value = null
    statusMessage.value = null
    const currentLog = requireCurrentLog(log.value)
    isLoading.value = true

    try {
      log.value = await panzaApi.food.deleteComponent(currentLog.id, componentId)
      return log.value
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function submitFeedback(correctionText: string) {
    errorMessage.value = null
    statusMessage.value = null
    const currentLog = requireCurrentLog(log.value)
    isSavingFeedback.value = true

    try {
      const response = await panzaApi.food.submitFeedback(currentLog.id, {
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
    selectedLogId,
    isLoading: readonly(isLoading),
    isSavingFeedback: readonly(isSavingFeedback),
    errorMessage: readonly(errorMessage),
    statusMessage: readonly(statusMessage),
    analyzeFood,
    updateLog,
    addComponent,
    updateComponent,
    deleteComponent,
    submitFeedback,
  }
}
