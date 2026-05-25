<script setup lang="ts">
import { computed, shallowRef, watch } from 'vue'
import type { FoodLogDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = defineProps<{
  log: FoodLogDTO
  errorMessage?: string | null
  isSaving: boolean
  statusMessage?: string | null
}>()

const emit = defineEmits<{
  submitCorrection: [correctionText: string]
}>()

const isOpen = shallowRef(false)
const correctionText = shallowRef('')
const localError = shallowRef<string | null>(null)

const shouldSuggestCorrection = computed(
  () => props.log.confidence_level !== 'high' || props.log.components.some((item) => item.confidence_level !== 'high'),
)
const helperText = computed(() =>
  shouldSuggestCorrection.value
    ? 'El analisis esta marcado con incertidumbre. Corrige solo lo que reconoces.'
    : 'Si el plato o algun ingrediente no cuadra, deja una correccion corta.',
)
const canSubmit = computed(() => correctionText.value.trim().length >= 3 && !props.isSaving)

function toggleOpen() {
  isOpen.value = !isOpen.value
  localError.value = null
}

function submit() {
  const text = correctionText.value.trim()
  if (text.length < 3) {
    localError.value = 'Escribe al menos una pista, por ejemplo: era pollo con habas y papa.'
    return
  }

  localError.value = null
  emit('submitCorrection', text)
}

watch(
  () => props.log.id,
  () => {
    isOpen.value = shouldSuggestCorrection.value
    correctionText.value = ''
    localError.value = null
  },
  { immediate: true },
)

watch(
  () => props.statusMessage,
  (message) => {
    if (message) {
      correctionText.value = ''
    }
  },
)
</script>

<template>
  <section class="food-correction card" aria-labelledby="food-correction-title">
    <div class="food-correction__header">
      <div>
        <span class="food-correction__eyebrow">
          <AppIcon name="psychology_alt" :size="18" />
          Aprendizaje Panza
        </span>
        <h2 id="food-correction-title">Afinar este analisis</h2>
        <p>{{ helperText }}</p>
      </div>

      <button class="secondary-action food-correction__toggle" type="button" @click="toggleOpen">
        <AppIcon :name="isOpen ? 'expand_less' : 'edit_note'" />
        {{ isOpen ? 'Ocultar' : 'Corregir' }}
      </button>
    </div>

    <form v-if="isOpen" class="food-correction__form" @submit.prevent="submit">
      <label class="food-correction__label" for="food-correction-text">
        Que era o que falto en el plato
      </label>
      <textarea
        id="food-correction-text"
        v-model="correctionText"
        class="food-correction__textarea"
        maxlength="2000"
        placeholder="Ej: era pollo, no cerdo; tenia habas y papa sancochada, sin frejoles."
        rows="4"
      />

      <div class="food-correction__footer">
        <p class="food-correction__hint">
          Se guarda como correccion del registro y como pista secundaria para futuros analisis.
        </p>
        <button class="primary-action food-correction__submit" :disabled="!canSubmit" type="submit">
          <AppIcon
            :class="{ 'food-correction__spinner': isSaving }"
            :name="isSaving ? 'progress_activity' : 'check_circle'"
          />
          {{ isSaving ? 'Aplicando...' : 'Aplicar correccion' }}
        </button>
      </div>

      <p v-if="localError || errorMessage" class="food-correction__message food-correction__message--error" role="alert">
        {{ localError || errorMessage }}
      </p>
      <p v-if="statusMessage" class="food-correction__message food-correction__message--success" role="status">
        {{ statusMessage }}
      </p>
    </form>
  </section>
</template>

<style scoped>
.food-correction {
  display: grid;
  gap: var(--space-5);
  padding: var(--space-6);
}

.food-correction__header {
  align-items: center;
  display: grid;
  gap: var(--space-4);
  grid-template-columns: minmax(0, 1fr) auto;
}

.food-correction__eyebrow {
  align-items: center;
  color: var(--color-teal);
  display: inline-flex;
  font-size: 13px;
  font-weight: 700;
  gap: var(--space-2);
  letter-spacing: 0;
  text-transform: uppercase;
}

.food-correction h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 24px;
  line-height: 32px;
  margin-top: var(--space-1);
}

.food-correction p {
  color: var(--color-text-muted);
  font-size: 16px;
}

.food-correction__toggle {
  min-width: 132px;
}

.food-correction__form {
  display: grid;
  gap: var(--space-3);
}

.food-correction__label {
  color: var(--color-primary);
  font-weight: 700;
}

.food-correction__textarea {
  background: var(--color-surface-soft);
  border: 1px solid rgba(26, 33, 48, 0.16);
  border-radius: var(--radius-lg);
  color: var(--color-primary);
  font: inherit;
  min-height: 128px;
  padding: var(--space-4);
  resize: vertical;
  width: 100%;
}

.food-correction__textarea:focus {
  border-color: var(--color-orange);
  outline: 3px solid rgba(254, 95, 0, 0.16);
}

.food-correction__footer {
  align-items: center;
  display: grid;
  gap: var(--space-4);
  grid-template-columns: minmax(0, 1fr) auto;
}

.food-correction__hint {
  max-width: 620px;
}

.food-correction__submit:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.food-correction__spinner {
  animation: food-correction-spin 1.1s linear infinite;
}

.food-correction__message {
  border-radius: var(--radius-md);
  padding: var(--space-3) var(--space-4);
}

.food-correction__message--error {
  background: var(--color-orange-soft);
  color: var(--color-orange-dark) !important;
}

.food-correction__message--success {
  background: rgba(0, 137, 123, 0.12);
  color: var(--color-teal) !important;
}

@keyframes food-correction-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 760px) {
  .food-correction {
    padding: var(--space-5);
  }

  .food-correction__header,
  .food-correction__footer {
    grid-template-columns: 1fr;
  }

  .food-correction__toggle,
  .food-correction__submit {
    width: 100%;
  }
}
</style>
