<script setup lang="ts">
import type { MacroProgress } from '@/models/viewModels'

defineProps<{
  macros: MacroProgress[]
}>()
</script>

<template>
  <section class="card balance-panel" aria-labelledby="balance-title">
    <h2 id="balance-title" class="section-title">Balance diario</h2>

    <div class="balance-panel__rows">
      <p v-if="!macros.length" class="balance-panel__empty">
        El balance diario aparecerá cuando el backend devuelva tus metas.
      </p>

      <div v-for="macro in macros" :key="macro.label" class="balance-panel__row">
        <div>
          <span>{{ macro.label }}</span>
          <strong>{{ macro.value }}{{ macro.unit }} / {{ macro.goal }}{{ macro.unit }}</strong>
        </div>
        <div class="balance-panel__track">
          <span
            class="balance-panel__fill"
            :class="`balance-panel__fill--${macro.color}`"
            :style="{ width: `${macro.goal ? Math.min(100, (macro.value / macro.goal) * 100) : 0}%` }"
          />
        </div>
      </div>
    </div>

    <button class="secondary-action" type="button">Ver detalles</button>
  </section>
</template>

<style scoped>
.balance-panel {
  padding: var(--space-7);
}

.balance-panel__rows {
  display: grid;
  gap: var(--space-7);
  margin: var(--space-6) 0 var(--space-8);
}

.balance-panel__empty {
  color: var(--color-text-muted);
  font-size: 16px;
  line-height: 25px;
}

.balance-panel__row div:first-child {
  align-items: end;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-2);
}

.balance-panel__row span,
.balance-panel__row strong {
  color: var(--color-primary);
  font-size: 20px;
  font-weight: 400;
}

.balance-panel__track {
  background: rgba(4, 10, 24, 0.1);
  border-radius: 999px;
  height: 14px;
  overflow: hidden;
}

.balance-panel__fill {
  border-radius: inherit;
  display: block;
  height: 100%;
}

.balance-panel__fill--orange {
  background: var(--color-orange);
}

.balance-panel__fill--teal {
  background: var(--color-teal);
}

.balance-panel__fill--coral {
  background: var(--color-coral);
}

.balance-panel__fill--midnight {
  background: var(--color-primary-container);
}

.balance-panel .secondary-action {
  box-shadow: none;
  width: 100%;
}

@media (max-width: 760px) {
  .balance-panel {
    padding: var(--space-5);
  }

  .balance-panel__rows {
    gap: var(--space-5);
    margin: var(--space-5) 0;
  }

  .balance-panel__row div:first-child {
    align-items: start;
    display: grid;
    gap: var(--space-1);
  }

  .balance-panel__row span,
  .balance-panel__row strong {
    font-size: 16px;
  }
}
</style>
