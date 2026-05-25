<script setup lang="ts">
import { computed, onBeforeUnmount, shallowRef, useTemplateRef, watch } from 'vue'
import { ALLOWED_IMAGE_TYPES } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = defineProps<{
  errorMessage: string | null
  hasResult: boolean
  isLoading: boolean
}>()

const emit = defineEmits<{
  selectFile: [file: File]
}>()

const fileInput = useTemplateRef<HTMLInputElement>('fileInput')
const localError = shallowRef<string | null>(null)
const elapsedSeconds = shallowRef(0)
let progressTimer: ReturnType<typeof window.setInterval> | null = null

const acceptedTypes = computed(() => ALLOWED_IMAGE_TYPES.join(','))
const statusMessage = computed(() => localError.value ?? props.errorMessage)
const title = computed(() => (props.hasResult ? 'Analizar otra comida' : 'Analizar comida'))
const body = computed(() =>
  props.hasResult
    ? 'Reemplaza el análisis actual con una foto nueva.'
    : 'Empieza con una foto de tu comida para estimar calorías, macros e ingredientes.',
)
const loadingStage = computed(() => {
  if (elapsedSeconds.value < 4) return 'Subiendo foto'
  if (elapsedSeconds.value < 12) return 'Reconociendo plato e ingredientes'
  if (elapsedSeconds.value < 24) return 'Buscando valores nutricionales'
  return 'Validando porciones y macros'
})
const loadingProgress = computed(() => Math.min(96, 12 + elapsedSeconds.value * 3.5))
const elapsedLabel = computed(() => `${elapsedSeconds.value}s`)

function openFilePicker() {
  if (!props.isLoading) {
    fileInput.value?.click()
  }
}

function isAllowedImage(file: File) {
  return ALLOWED_IMAGE_TYPES.includes(file.type as (typeof ALLOWED_IMAGE_TYPES)[number])
}

function handleFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0] ?? null
  input.value = ''

  if (!file) {
    return
  }

  if (!isAllowedImage(file)) {
    localError.value = 'Usa una imagen JPG, PNG o WEBP.'
    return
  }

  localError.value = null
  emit('selectFile', file)
}

function stopProgressTimer() {
  if (progressTimer) {
    window.clearInterval(progressTimer)
    progressTimer = null
  }
}

watch(
  () => props.isLoading,
  (isLoading) => {
    stopProgressTimer()

    if (!isLoading) {
      elapsedSeconds.value = 0
      return
    }

    elapsedSeconds.value = 0
    progressTimer = window.setInterval(() => {
      elapsedSeconds.value += 1
    }, 1000)
  },
  { immediate: true },
)

onBeforeUnmount(stopProgressTimer)
</script>

<template>
  <section class="photo-analyzer card" aria-labelledby="photo-analyzer-title">
    <div class="photo-analyzer__copy">
      <span class="photo-analyzer__eyebrow">
        <AppIcon name="restaurant" :size="18" />
        Restaurante
      </span>
      <h1 id="photo-analyzer-title">{{ title }}</h1>
      <p>{{ body }}</p>
    </div>

    <div class="photo-analyzer__actions">
      <input
        ref="fileInput"
        :accept="acceptedTypes"
        capture="environment"
        class="photo-analyzer__input"
        type="file"
        @change="handleFileChange"
      />

      <button
        class="primary-action photo-analyzer__button"
        :disabled="isLoading"
        type="button"
        @click="openFilePicker"
      >
        <AppIcon
          :class="{ 'photo-analyzer__spinner': isLoading }"
          :name="isLoading ? 'progress_activity' : 'restaurant'"
          :size="22"
        />
        {{ isLoading ? 'Analizando...' : 'Analizar comida' }}
      </button>

      <span class="photo-analyzer__formats">JPG, PNG, WEBP</span>
    </div>

    <div v-if="isLoading" class="photo-analyzer__progress" role="status" aria-live="polite">
      <div class="photo-analyzer__progress-copy">
        <span>{{ loadingStage }}</span>
        <strong>{{ elapsedLabel }}</strong>
      </div>
      <div class="photo-analyzer__track" aria-hidden="true">
        <span :style="{ width: `${loadingProgress}%` }" />
      </div>
    </div>

    <p v-if="statusMessage" class="photo-analyzer__error" role="alert">
      {{ statusMessage }}
    </p>
  </section>
</template>

<style scoped>
.photo-analyzer {
  align-items: center;
  display: grid;
  gap: var(--space-5);
  grid-template-columns: minmax(0, 1fr) auto;
  padding: var(--space-6);
}

.photo-analyzer__copy {
  display: grid;
  gap: var(--space-2);
  min-width: 0;
}

.photo-analyzer__eyebrow {
  align-items: center;
  color: var(--color-orange-dark);
  display: inline-flex;
  font-size: 13px;
  font-weight: 700;
  gap: var(--space-2);
  letter-spacing: 0;
  text-transform: uppercase;
}

.photo-analyzer h1 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 32px;
  line-height: 40px;
}

.photo-analyzer p {
  color: var(--color-text-muted);
  font-size: 16px;
  max-width: 560px;
}

.photo-analyzer__actions {
  align-items: center;
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
  justify-content: flex-end;
}

.photo-analyzer__input {
  display: none;
}

.photo-analyzer__button {
  min-width: 184px;
  overflow: hidden;
  position: relative;
}

.photo-analyzer__spinner {
  animation: photo-analyzer-spin 1.1s linear infinite;
}

.photo-analyzer__formats {
  background: var(--color-surface-soft);
  border-radius: 999px;
  color: var(--color-text-muted);
  font-size: 13px;
  font-weight: 700;
  padding: var(--space-2) var(--space-3);
}

.photo-analyzer__progress {
  background: var(--color-surface-soft);
  border: 1px solid rgba(26, 33, 48, 0.08);
  border-radius: var(--radius-lg);
  display: grid;
  gap: var(--space-2);
  grid-column: 1 / -1;
  padding: var(--space-4);
}

.photo-analyzer__progress-copy {
  align-items: center;
  display: flex;
  justify-content: space-between;
  gap: var(--space-3);
}

.photo-analyzer__progress-copy span,
.photo-analyzer__progress-copy strong {
  color: var(--color-primary);
  font-size: 14px;
  font-weight: 700;
}

.photo-analyzer__track {
  background: rgba(4, 10, 24, 0.1);
  border-radius: 999px;
  height: 8px;
  overflow: hidden;
}

.photo-analyzer__track span {
  background: var(--color-orange);
  border-radius: inherit;
  display: block;
  height: 100%;
  transition: width 600ms ease;
}

.photo-analyzer__error {
  background: var(--color-orange-soft);
  border-radius: var(--radius-md);
  color: var(--color-orange-dark) !important;
  grid-column: 1 / -1;
  max-width: none !important;
  padding: var(--space-3) var(--space-4);
}

@keyframes photo-analyzer-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 860px) {
  .photo-analyzer {
    align-items: stretch;
    grid-template-columns: 1fr;
  }

  .photo-analyzer__actions {
    justify-content: flex-start;
  }
}

@media (max-width: 520px) {
  .photo-analyzer {
    padding: var(--space-5);
  }

  .photo-analyzer h1 {
    font-size: 27px;
    line-height: 34px;
  }

  .photo-analyzer__button {
    width: 100%;
  }
}
</style>
