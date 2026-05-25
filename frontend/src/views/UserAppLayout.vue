<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { UserProfileUpdateDTO } from '@/contracts/panzaBackend'
import { navItems } from '@/data/navigation'
import type { ViewId } from '@/models/viewModels'
import AppShell from '@/components/layout/AppShell.vue'
import { useDashboardData } from '@/composables/useDashboardData'
import { useFoodAnalysis } from '@/composables/useFoodAnalysis'
import { useFoodHistory } from '@/composables/useFoodHistory'
import { useProfile } from '@/composables/useProfile'
import { useRecommendations } from '@/composables/useRecommendations'
import { useAuthStore } from '@/stores/authStore'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const dashboardData = useDashboardData()
const foodAnalysis = useFoodAnalysis()
const foodHistory = useFoodHistory()
const profileData = useProfile()
const recommendationsData = useRecommendations()
const profileStatusMessage = ref<string | null>(null)
const profileErrorMessage = ref<string | null>(null)
let profileNoticeTimer: ReturnType<typeof window.setTimeout> | null = null

const routeByView: Record<ViewId, string> = {
  dashboard: '/app/dashboard',
  history: '/app/history',
  nutrition: '/app/nutrition-search',
  recommendations: '/app/recommendations',
  profile: '/app/profile',
}

const activeView = computed<ViewId>(() => {
  if (route.name === 'history' || route.name === 'food-detail') return 'history'
  if (route.name === 'nutrition') return 'nutrition'
  if (route.name === 'recommendations') return 'recommendations'
  if (route.name === 'profile') return 'profile'
  return 'dashboard'
})

const routeProps = computed(() => {
  if (route.name === 'history') {
    return {
      days: foodHistory.days.value,
      macros: foodHistory.macros.value,
      recommendations: foodHistory.recommendations.value,
    }
  }

  if (route.name === 'nutrition') {
    return {
      errorMessage: foodAnalysis.errorMessage.value,
      isAnalyzing: foodAnalysis.isLoading.value,
      isSavingCorrection: foodAnalysis.isSavingFeedback.value,
      log: foodAnalysis.log.value,
      correctionStatusMessage: foodAnalysis.statusMessage.value,
      onAnalyzeFood: analyzeFood,
      onSubmitCorrection: submitFoodCorrection,
    }
  }

  if (route.name === 'recommendations') {
    return {
      recommendations: recommendationsData.recommendations.value,
      isLoading: recommendationsData.isLoading.value,
      errorMessage: recommendationsData.errorMessage.value,
      onRegenerate: regenerateRecommendations,
    }
  }

  if (route.name === 'profile') {
    return {
      user: auth.user.value,
      profile: profileData.profile.value,
      onboardingRedirect:
        typeof route.query.redirect === 'string' && route.query.onboarding === '1'
          ? route.query.redirect
          : null,
      isSaving: profileData.isLoading.value,
      statusMessage: profileStatusMessage.value,
      errorMessage: profileErrorMessage.value ?? profileData.errorMessage.value,
      onUpdateProfile: updateProfile,
      onUploadPhoto: uploadProfilePhoto,
      onProfileError: showProfileError,
    }
  }

  return {
    summary: dashboardData.summary.value,
    macros: dashboardData.macros.value,
    suggestions: dashboardData.suggestions.value,
    recentMeals: dashboardData.recentMeals.value,
  }
})

function navigate(view: ViewId) {
  if (route.path !== routeByView[view]) {
    router.push(routeByView[view])
  }
}

async function updateProfile(payload: UserProfileUpdateDTO) {
  const wasIncomplete = !auth.profile.value.onboarding_completed
  clearProfileNotice()

  try {
    await profileData.updateProfile(payload)
  } catch {
    showProfileError(profileData.errorMessage.value ?? 'No se pudo guardar el perfil.')
    return
  }

  try {
    await recommendationsData.regenerate()
    showProfileSuccess('Perfil guardado y plan actualizado.')
  } catch {
    showProfileSuccess('Perfil guardado. Regenera recomendaciones si quieres refrescar el plan.')
  }

  if (wasIncomplete && auth.profile.value.onboarding_completed) {
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/app/dashboard'
    await router.replace(redirect)
  }
}

async function uploadProfilePhoto(file: File) {
  clearProfileNotice()

  try {
    await profileData.uploadPhoto(file)
    showProfileSuccess('Foto de perfil actualizada.')
  } catch {
    showProfileError(profileData.errorMessage.value ?? 'No se pudo actualizar la foto de perfil.')
  }
}

function clearProfileNotice() {
  profileStatusMessage.value = null
  profileErrorMessage.value = null

  if (profileNoticeTimer) {
    window.clearTimeout(profileNoticeTimer)
    profileNoticeTimer = null
  }
}

function showProfileSuccess(message: string) {
  showProfileNotice(message, 'success')
}

function showProfileError(message: string) {
  showProfileNotice(message, 'error')
}

function showProfileNotice(message: string, tone: 'success' | 'error') {
  clearProfileNotice()

  if (tone === 'success') {
    profileStatusMessage.value = message
  } else {
    profileErrorMessage.value = message
  }

  profileNoticeTimer = window.setTimeout(clearProfileNotice, 4500)
}

async function regenerateRecommendations() {
  await recommendationsData.regenerate()
}

async function analyzeFood(file: File) {
  try {
    await foodAnalysis.analyzeFood(file)
  } catch {
    // El composable expone el mensaje de error que muestra la vista.
  }
}

async function submitFoodCorrection(correctionText: string) {
  try {
    await foodAnalysis.submitFeedback(correctionText)
  } catch {
    // El composable expone el mensaje de error que muestra la vista.
  }
}

async function logout() {
  await auth.logout()
  await router.replace('/auth/login')
}

async function loadRouteData(routeName: unknown) {
  try {
    if (routeName === 'history') {
      await foodHistory.load()
      return
    }

    if (routeName === 'recommendations') {
      await recommendationsData.load()
      return
    }

    if (routeName === 'profile') {
      await profileData.load()
      return
    }

    if (routeName === 'dashboard') {
      await dashboardData.load()
    }
  } catch {
    // Composables expose user-facing error state; route rendering should remain stable.
  }
}

watch(
  () => route.name,
  (routeName) => {
    void loadRouteData(routeName)
  },
  { immediate: true },
)
</script>

<template>
  <AppShell
    v-if="auth.user.value"
    :active-view="activeView"
    :nav-items="navItems"
    :user="auth.user.value"
    :profile="auth.profile.value"
    @navigate="navigate"
    @logout="logout"
  >
    <RouterView v-slot="{ Component }">
      <component :is="Component" v-bind="routeProps" />
    </RouterView>
  </AppShell>
</template>
