<script setup lang="ts">
defineProps<{
  currentStep: number
}>()

const steps = [
  { id: 1, label: 'Datos físicos' },
  { id: 2, label: 'Objetivo' },
  { id: 3, label: 'Plan nutricional' },
]
</script>

<template>
  <div class="progress-stepper" aria-label="Progreso de onboarding">
    <template v-for="step in steps" :key="step.id">
      <div class="progress-stepper__item">
        <span
          class="progress-stepper__dot"
          :class="{
            'progress-stepper__dot--active': step.id <= currentStep,
            'progress-stepper__dot--current': step.id === currentStep,
          }"
        >
          {{ step.id }}
        </span>
        <span class="progress-stepper__label">{{ step.label }}</span>
      </div>
      <span v-if="step.id < steps.length" class="progress-stepper__line" />
    </template>
  </div>
</template>

<style scoped>
.progress-stepper {
  align-items: start;
  display: grid;
  grid-template-columns: auto 1fr auto 1fr auto;
  margin: 0 auto var(--space-9);
  max-width: 940px;
  width: 100%;
}

.progress-stepper__item {
  align-items: center;
  display: grid;
  gap: var(--space-2);
  justify-items: center;
  min-width: 120px;
}

.progress-stepper__dot {
  align-items: center;
  background: var(--color-surface-muted);
  border-radius: 999px;
  color: var(--color-text);
  display: flex;
  flex: 0 0 52px;
  font-weight: 700;
  height: 52px;
  justify-content: center;
  width: 52px;
}

.progress-stepper__dot--active {
  background: var(--color-primary);
  color: #ffffff;
}

.progress-stepper__dot--current {
  box-shadow: 0 0 0 6px rgba(4, 10, 24, 0.1);
}

.progress-stepper__label {
  color: var(--color-text-muted);
  font-size: 14px;
  font-weight: 700;
  line-height: 18px;
  text-align: center;
}

.progress-stepper__line {
  align-self: start;
  background: var(--color-surface-muted);
  height: 2px;
  margin: 25px var(--space-4) 0;
}

@media (max-width: 760px) {
  .progress-stepper {
    grid-template-columns: auto 1fr auto 1fr auto;
    margin-bottom: var(--space-5);
  }

  .progress-stepper__item {
    min-width: 72px;
  }

  .progress-stepper__dot {
    flex-basis: 40px;
    height: 40px;
    width: 40px;
  }

  .progress-stepper__label {
    font-size: 12px;
    line-height: 16px;
  }

  .progress-stepper__line {
    margin: 20px var(--space-2) 0;
  }
}
</style>
