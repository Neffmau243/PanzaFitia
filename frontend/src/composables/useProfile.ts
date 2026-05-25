import { computed, readonly, shallowRef } from 'vue'
import type { BodyFatAnalysisDTO, UserProfileUpdateDTO } from '@/contracts/panzaBackend'
import { useAuthStore } from '@/stores/authStore'
import { panzaApi } from '@/services/panzaApi'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

export function useProfile() {
  const auth = useAuthStore()
  const isLoading = shallowRef(false)
  const errorMessage = shallowRef<string | null>(null)
  const bodyFatAnalysis = shallowRef<BodyFatAnalysisDTO | null>(null)

  const profile = computed(() => auth.profile.value)
  const isOnboardingComplete = computed(() => profile.value.onboarding_completed)

  function setError(error: unknown) {
    errorMessage.value = getApiErrorMessage(error)
  }

  async function load() {
    errorMessage.value = null

    isLoading.value = true
    try {
      const nextProfile = await panzaApi.profile.get()
      auth.setProfile(nextProfile)
      return nextProfile
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function updateProfile(payload: UserProfileUpdateDTO) {
    errorMessage.value = null

    isLoading.value = true
    try {
      const nextProfile = await panzaApi.profile.update(payload)
      auth.setProfile(nextProfile)
      return nextProfile
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function uploadPhoto(file: File) {
    errorMessage.value = null

    isLoading.value = true
    try {
      const nextProfile = await panzaApi.profile.uploadPhoto(file)
      auth.setProfile(nextProfile)
      return nextProfile
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function analyzeBodyFat(file: File) {
    errorMessage.value = null

    isLoading.value = true
    try {
      const analysis = await panzaApi.profile.analyzeBodyFat(file)
      bodyFatAnalysis.value = analysis
      auth.setProfile(analysis.profile)
      return analysis
    } catch (error) {
      setError(error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  return {
    profile,
    isOnboardingComplete,
    isLoading: readonly(isLoading),
    errorMessage: readonly(errorMessage),
    bodyFatAnalysis: readonly(bodyFatAnalysis),
    load,
    updateProfile,
    uploadPhoto,
    analyzeBodyFat,
  }
}
