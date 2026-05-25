<script setup lang="ts">
import { computed } from 'vue'
import type { UserDTO, UserProfileDTO, UserProfileUpdateDTO } from '@/contracts/panzaBackend'
import { profileTrustItems } from '@/data/navigation'
import AppIcon from '@/components/ui/AppIcon.vue'
import BaselineForm from '@/components/profile/BaselineForm.vue'
import ProfileSummaryCard from '@/components/profile/ProfileSummaryCard.vue'
import ProgressStepper from '@/components/profile/ProgressStepper.vue'

const props = defineProps<{
  user: UserDTO
  profile: UserProfileDTO
  onboardingRedirect?: string | null
  isSaving?: boolean
  statusMessage?: string | null
  errorMessage?: string | null
}>()

const emit = defineEmits<{
  updateProfile: [payload: UserProfileUpdateDTO]
  uploadPhoto: [file: File]
  profileError: [message: string]
}>()

const baselineFields = ['height_cm', 'weight_kg', 'age', 'sex'] as const
const goalFields = ['goal', 'activity_level'] as const

const currentStep = computed(() => {
  const missingFields = new Set(props.profile.missing_onboarding_fields)

  if (baselineFields.some((field) => missingFields.has(field))) {
    return 1
  }

  if (goalFields.some((field) => missingFields.has(field))) {
    return 2
  }

  return 3
})

const alertMessage = computed(() => props.errorMessage ?? props.statusMessage ?? null)
const alertTone = computed(() => (props.errorMessage ? 'error' : 'success'))
</script>

<template>
  <div class="profile-view">
    <ProgressStepper :current-step="currentStep" />

    <div v-if="onboardingRedirect" class="profile-view__notice" role="status">
      Completa y guarda tu línea base para desbloquear la vista solicitada.
    </div>

    <div
      v-if="alertMessage"
      class="profile-view__alert"
      :class="`profile-view__alert--${alertTone}`"
      role="status"
    >
      {{ alertMessage }}
    </div>

    <div class="profile-view__grid">
      <ProfileSummaryCard
        :user="user"
        :profile="profile"
        @photo-selected="emit('uploadPhoto', $event)"
        @photo-error="emit('profileError', $event)"
      />
      <BaselineForm
        :profile="profile"
        :is-saving="isSaving"
        @submit="emit('updateProfile', $event)"
      />
    </div>

    <footer class="profile-view__trust">
      <span v-for="item in profileTrustItems" :key="item.label">
        <AppIcon :name="item.icon" />
        {{ item.label }}
      </span>
    </footer>
  </div>
</template>

<style scoped>
.profile-view {
  margin-inline: auto;
  max-width: 1440px;
  padding-top: var(--space-9);
}

.profile-view__grid {
  display: grid;
  gap: var(--space-6);
  grid-template-columns: 460px minmax(0, 1fr);
}

.profile-view__notice,
.profile-view__alert {
  border-radius: var(--radius-lg);
  font-weight: 700;
  margin-bottom: var(--space-5);
  padding: var(--space-4) var(--space-5);
}

.profile-view__notice {
  background: var(--color-orange-soft);
  border: 1px solid rgba(254, 95, 0, 0.18);
  color: var(--color-orange-dark);
}

.profile-view__alert--success {
  background: var(--color-teal-soft);
  border: 1px solid rgba(0, 128, 128, 0.16);
  color: var(--color-teal);
}

.profile-view__alert--error {
  background: var(--color-orange-soft);
  border: 1px solid rgba(254, 95, 0, 0.2);
  color: var(--color-orange-dark);
}

.profile-view__trust {
  align-items: center;
  color: rgba(25, 28, 29, 0.62);
  display: flex;
  gap: var(--space-9);
  justify-content: center;
  margin-top: var(--space-9);
}

.profile-view__trust span {
  align-items: center;
  display: inline-flex;
  font-size: 15px;
  font-weight: 700;
  gap: var(--space-3);
}

@media (max-width: 1180px) {
  .profile-view {
    max-width: 860px;
    padding-top: var(--space-5);
  }

  .profile-view__grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .profile-view__trust {
    align-items: flex-start;
    display: grid;
    gap: var(--space-3);
    justify-content: stretch;
    margin-top: var(--space-6);
  }

  .profile-view__notice,
  .profile-view__alert {
    font-size: 15px;
    padding: var(--space-3) var(--space-4);
  }
}
</style>
