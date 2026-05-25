import { computed, shallowRef } from 'vue'
import type { UserDTO, UserProfileDTO, UserProfileUpdateDTO } from '@/contracts/panzaBackend'
import { ApiClientError, sessionStorage as apiSessionStorage } from '@/services/apiClient'
import { panzaApi } from '@/services/panzaApi'
import { createEmptyProfile } from '@/utils/emptyStates'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

type LoginPayload = {
  email: string
  password: string
}

type RegisterPayload = LoginPayload & {
  fullName: string
}

const user = shallowRef<UserDTO | null>(null)
const profile = shallowRef<UserProfileDTO>(createEmptyProfile())
const isBootstrapped = shallowRef(false)
const isLoading = shallowRef(false)
const authError = shallowRef<string | null>(null)

function setSessionFromToken(response: Awaited<ReturnType<typeof panzaApi.auth.login>>) {
  apiSessionStorage.setFromTokenResponse(response)
  user.value = response.user
  profile.value = createEmptyProfile(response.user.id)
}

async function loadProfileIfPossible() {
  profile.value = await panzaApi.profile.get()
}

async function bootstrap() {
  if (isBootstrapped.value) {
    return
  }

  const storedSession = apiSessionStorage.getSession()
  if (!storedSession) {
    isBootstrapped.value = true
    return
  }

  user.value = storedSession.user

  try {
    user.value = await panzaApi.auth.me()
    await loadProfileIfPossible()
  } catch (error) {
    if (error instanceof ApiClientError && error.status === 401) {
      apiSessionStorage.clear()
      user.value = null
      profile.value = createEmptyProfile()
      return
    }

    authError.value = getApiErrorMessage(error)
  } finally {
    isBootstrapped.value = true
  }
}

async function login(payload: LoginPayload) {
  isLoading.value = true
  authError.value = null

  try {
    const response = await panzaApi.auth.login(payload)
    setSessionFromToken(response)
    await loadProfileIfPossible()
  } catch (error) {
    apiSessionStorage.clear()
    user.value = null
    profile.value = createEmptyProfile()
    authError.value = getApiErrorMessage(error)
    throw error
  } finally {
    isLoading.value = false
  }
}

async function register(payload: RegisterPayload) {
  isLoading.value = true
  authError.value = null

  try {
    const response = await panzaApi.auth.register({
      email: payload.email,
      password: payload.password,
      full_name: payload.fullName,
    })
    setSessionFromToken(response)
    await loadProfileIfPossible()
  } catch (error) {
    apiSessionStorage.clear()
    user.value = null
    profile.value = createEmptyProfile()
    authError.value = getApiErrorMessage(error)
    throw error
  } finally {
    isLoading.value = false
  }
}

function getMissingOnboardingFields(nextProfile: UserProfileDTO) {
  return [
    ['height_cm', nextProfile.height_cm],
    ['weight_kg', nextProfile.weight_kg],
    ['age', nextProfile.age],
    ['sex', nextProfile.sex],
    ['goal', nextProfile.goal],
    ['activity_level', nextProfile.activity_level],
  ]
    .filter(([, value]) => value === null || value === undefined || value === '')
    .map(([field]) => field as string)
}

function setProfile(nextProfile: UserProfileDTO) {
  profile.value = nextProfile
}

function updateProfile(payload: UserProfileUpdateDTO) {
  const nextProfile = {
    ...profile.value,
    ...payload,
  }
  const missingFields = getMissingOnboardingFields(nextProfile)

  profile.value = {
    ...nextProfile,
    onboarding_completed: missingFields.length === 0,
    missing_onboarding_fields: missingFields,
    updated_at: new Date().toISOString(),
  }
}

async function logout() {
  const refreshToken = apiSessionStorage.getRefreshToken()

  try {
    if (refreshToken) {
      await panzaApi.auth.logout(refreshToken)
    }
  } catch {
    // Local cleanup still wins if the backend session is already gone.
  } finally {
    apiSessionStorage.clear()
    user.value = null
    profile.value = createEmptyProfile()
  }
}

function homePathForRole(role = user.value?.role) {
  return role === 'admin' ? '/admin' : '/app/dashboard'
}

export function useAuthStore() {
  return {
    user,
    profile,
    isAdmin: computed(() => user.value?.role === 'admin'),
    isAuthenticated: computed(() => Boolean(user.value)),
    isBootstrapped,
    isLoading,
    authError,
    bootstrap,
    login,
    register,
    setProfile,
    updateProfile,
    logout,
    homePathForRole,
  }
}
