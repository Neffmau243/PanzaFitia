<script setup lang="ts">
import type { MacroProgress } from '@/models/viewModels'

defineProps<{
  macros: MacroProgress[]
}>()

function progressWidth(macro: MacroProgress) {
  if (!macro.goal) {
    return 0
  }

  return Math.min(100, Math.max(0, (macro.value / macro.goal) * 100))
}
</script>

<template>
  <section class="card macro-card" aria-labelledby="macro-title">
    <h2 id="macro-title" class="section-title">Macronutrientes</h2>

    <div class="macro-card__list">
      <p v-if="!macros.length" class="macro-card__empty">
        Completa tu perfil y el resumen diario para cargar tus metas de macros.
      </p>
      <div v-for="macro in macros" :key="macro.label" class="macro-card__item">
        <div class="macro-card__row">
          <span>{{ macro.label }}</span>
          <span>{{ macro.value }}{{ macro.unit }} / {{ macro.goal }}{{ macro.unit }}</span>
        </div>
        <div class="macro-card__track">
          <div
            class="macro-card__fill"
            :class="`macro-card__fill--${macro.color}`"
            :style="{ width: `${progressWidth(macro)}%` }"
          />
        </div>
      </div>
    </div>

    <p class="macro-card__note">El backend calcula tus metas de macros a partir de tu perfil.</p>
  </section>
</template>

<style scoped>
.macro-card {
  min-height: 500px;
  padding: var(--space-6);
}

.macro-card__list {
  display: grid;
  gap: var(--space-6);
  margin-top: var(--space-6);
}

.macro-card__row {
  align-items: end;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-2);
}

.macro-card__row span:first-child {
  color: var(--color-primary);
  font-size: 18px;
}

.macro-card__row span:last-child {
  color: var(--color-text-muted);
  font-size: 17px;
}

.macro-card__track {
  background: rgba(4, 10, 24, 0.1);
  border-radius: 999px;
  height: 13px;
  overflow: hidden;
}

.macro-card__fill {
  border-radius: inherit;
  height: 100%;
}

.macro-card__fill--teal {
  background: var(--color-teal-bright);
}

.macro-card__fill--orange {
  background: var(--color-orange);
}

.macro-card__fill--midnight {
  background: var(--color-primary-container);
}

.macro-card__fill--coral {
  background: var(--color-coral);
}

.macro-card__empty,
.macro-card__note {
  background: var(--color-surface-soft);
  border: 1px solid rgba(26, 33, 48, 0.05);
  border-radius: var(--radius-md);
  color: var(--color-text);
  font-size: 17px;
  line-height: 27px;
  margin-top: var(--space-8);
  padding: var(--space-5);
}

.macro-card__empty {
  margin-top: 0;
}

@media (max-width: 760px) {
  .macro-card {
    min-height: 0;
    padding: var(--space-5);
  }

  .macro-card__list {
    gap: var(--space-5);
    margin-top: var(--space-5);
  }

  .macro-card__row {
    align-items: start;
    display: grid;
    gap: var(--space-1);
  }

  .macro-card__row span:first-child {
    font-size: 16px;
  }

  .macro-card__row span:last-child {
    font-size: 15px;
  }

  .macro-card__empty,
  .macro-card__note {
    font-size: 15px;
    line-height: 24px;
    margin-top: var(--space-5);
    padding: var(--space-4);
  }
}
</style>
