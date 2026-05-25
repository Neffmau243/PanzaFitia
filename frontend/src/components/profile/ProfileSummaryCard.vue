<script setup lang="ts">
import { computed, ref } from 'vue'
import { ALLOWED_IMAGE_TYPES, type UserDTO, type UserProfileDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = defineProps<{
  user: UserDTO
  profile: UserProfileDTO
}>()

const emit = defineEmits<{
  photoSelected: [file: File]
  photoError: [message: string]
}>()

const fileInput = ref<HTMLInputElement | null>(null)
const acceptedImageTypes = ALLOWED_IMAGE_TYPES.join(',')

const userInitials = computed(() => {
  const displayName = props.user.full_name?.trim() || props.user.email
  return displayName
    .split(/\s|@/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join('')
})

const requiredProfileFields = [
  'height_cm',
  'weight_kg',
  'age',
  'sex',
  'goal',
  'activity_level',
] as const

const completedFields = computed(
  () => requiredProfileFields.length - props.profile.missing_onboarding_fields.length,
)
const completionPercent = computed(() =>
  Math.round((Math.max(0, completedFields.value) / requiredProfileFields.length) * 100),
)
const profileStatus = computed(() =>
  props.profile.onboarding_completed ? 'Perfil completo' : 'Perfil incompleto',
)

function openPhotoPicker() {
  fileInput.value?.click()
}

function handlePhotoChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''

  if (!file) {
    return
  }

  if (!ALLOWED_IMAGE_TYPES.includes(file.type as (typeof ALLOWED_IMAGE_TYPES)[number])) {
    emit('photoError', 'Solo se permiten imágenes JPG, PNG o WEBP.')
    return
  }

  emit('photoSelected', file)
}
</script>

<template>
  <div class="profile-summary">
    <section class="card profile-summary__identity">
      <div class="profile-summary__avatar">
        <img
          v-if="profile.profile_photo_url"
          :src="profile.profile_photo_url"
          :alt="`Avatar de ${user.full_name ?? 'usuario Panza'}`"
        />
        <span v-else>{{ userInitials }}</span>
        <input
          ref="fileInput"
          class="profile-summary__file-input"
          type="file"
          :accept="acceptedImageTypes"
          @change="handlePhotoChange"
        />
        <button type="button" aria-label="Editar foto de perfil" @click="openPhotoPicker">
          <AppIcon name="edit" :size="18" />
        </button>
      </div>
      <h2>{{ user.full_name }}</h2>
      <p>{{ user.email }}</p>
      <span>
        <AppIcon name="verified_user" :size="18" />
        {{ profileStatus }}
      </span>
    </section>

    <section class="profile-summary__progress">
      <h3>Progreso actual</h3>
      <div class="profile-summary__progress-row">
        <strong>{{ completionPercent }}%</strong>
        <span>{{ completedFields }} de {{ requiredProfileFields.length }} campos</span>
      </div>
      <div class="profile-summary__track">
        <span :style="{ width: `${completionPercent}%` }" />
      </div>
      <p>
        Los datos del perfil calibran calorías diarias, BMR, TDEE y metas de macros.
      </p>
    </section>
  </div>
</template>

<style scoped>
.profile-summary {
  display: grid;
  gap: var(--space-6);
}

.profile-summary__identity {
  min-height: 356px;
  padding: var(--space-8);
  text-align: center;
}

.profile-summary__avatar {
  height: 112px;
  margin: 0 auto var(--space-6);
  position: relative;
  width: 112px;
}

.profile-summary__avatar img {
  border: 4px solid var(--color-background);
  border-radius: 999px;
  height: 100%;
  object-fit: cover;
  width: 100%;
}

.profile-summary__avatar > span {
  align-items: center;
  background: var(--color-teal-soft);
  border: 4px solid var(--color-background);
  border-radius: 999px;
  color: var(--color-teal);
  display: flex;
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 700;
  height: 100%;
  justify-content: center;
  width: 100%;
}

.profile-summary__file-input {
  display: none;
}

.profile-summary__avatar button {
  align-items: center;
  background: var(--color-orange-dark);
  border: 4px solid var(--color-surface);
  border-radius: 999px;
  bottom: 0;
  color: #ffffff;
  display: flex;
  height: 44px;
  justify-content: center;
  position: absolute;
  right: 0;
  width: 44px;
}

.profile-summary__identity h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 28px;
  font-weight: 700;
}

.profile-summary__identity p {
  color: var(--color-text);
  margin-top: var(--space-1);
}

.profile-summary__identity > span {
  align-items: center;
  background: var(--color-teal-soft);
  border-radius: 999px;
  color: var(--color-teal);
  display: inline-flex;
  font-weight: 600;
  gap: var(--space-2);
  margin-top: var(--space-6);
  padding: var(--space-2) var(--space-5);
}

.profile-summary__progress {
  background: var(--color-primary-container);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card-strong);
  color: #ffffff;
  padding: var(--space-6);
}

.profile-summary__progress h3 {
  color: var(--color-primary-muted);
  font-size: 16px;
  font-weight: 700;
  margin-bottom: var(--space-4);
}

.profile-summary__progress-row {
  align-items: end;
  display: flex;
  justify-content: space-between;
}

.profile-summary__progress-row strong {
  font-family: var(--font-display);
  font-size: 32px;
  line-height: 40px;
}

.profile-summary__progress-row span {
  color: rgba(255, 255, 255, 0.72);
  font-size: 14px;
  font-weight: 700;
}

.profile-summary__track {
  background: rgba(255, 255, 255, 0.12);
  border-radius: 999px;
  height: 11px;
  margin-top: var(--space-2);
  overflow: hidden;
}

.profile-summary__track span {
  background: var(--color-orange);
  display: block;
  height: 100%;
  width: 0;
}

.profile-summary__progress p {
  color: var(--color-primary-muted);
  font-size: 17px;
  line-height: 27px;
  margin-top: var(--space-5);
}

@media (max-width: 760px) {
  .profile-summary {
    gap: var(--space-4);
  }

  .profile-summary__identity {
    min-height: 0;
    padding: var(--space-5);
  }

  .profile-summary__avatar {
    height: 92px;
    margin-bottom: var(--space-4);
    width: 92px;
  }

  .profile-summary__identity h2 {
    font-size: 24px;
    line-height: 31px;
  }

  .profile-summary__identity > span {
    margin-top: var(--space-4);
  }

  .profile-summary__progress {
    padding: var(--space-5);
  }

  .profile-summary__progress p {
    font-size: 15px;
    line-height: 24px;
  }
}
</style>
