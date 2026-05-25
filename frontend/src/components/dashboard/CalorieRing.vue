<script setup lang="ts">
import { computed } from 'vue'
import type { DailySummaryDTO } from '@/contracts/panzaBackend'

const props = defineProps<{
  summary: DailySummaryDTO
}>()

const totalCalories = computed(() => props.summary.goals?.calories ?? 0)
const remainingCalories = computed(() => props.summary.progress?.remaining_calories ?? null)
const goalStatus = computed(() => (props.summary.goals_ready ? 'Metas listas' : 'Perfil pendiente'))
const caloriesGoalLabel = computed(() =>
  totalCalories.value ? totalCalories.value.toLocaleString() : '--',
)
const caloriesProgressLabel = computed(() =>
  props.summary.progress?.calories_pct === null || props.summary.progress?.calories_pct === undefined
    ? '--'
    : `${Math.round(props.summary.progress.calories_pct)}%`,
)

const progress = computed(() => {
  if (!totalCalories.value) {
    return 0
  }

  return Math.min(100, Math.max(0, (props.summary.calories / totalCalories.value) * 100))
})

const ringStyle = computed(() => ({
  background: `radial-gradient(closest-side, #ffffff 81%, transparent 82%), conic-gradient(var(--color-orange) ${progress.value}%, var(--color-primary-container) 0)`,
}))
</script>

<template>
  <section class="card calorie-card" aria-labelledby="daily-calories-title">
    <span class="calorie-card__badge">{{ goalStatus }}</span>

    <div class="calorie-card__ring" :style="ringStyle">
      <strong id="daily-calories-title" class="metric-number">{{ summary.calories.toLocaleString() }}</strong>
      <span>de {{ caloriesGoalLabel }} kcal</span>
    </div>

    <dl class="calorie-card__stats">
      <div>
        <dt>Restantes</dt>
        <dd>{{ remainingCalories?.toLocaleString() ?? '--' }}</dd>
      </div>
      <div>
        <dt>Registros</dt>
        <dd class="calorie-card__accent">{{ summary.entries }}</dd>
      </div>
      <div>
        <dt>Progreso</dt>
        <dd>{{ caloriesProgressLabel }}</dd>
      </div>
    </dl>
  </section>
</template>

<style scoped>
.calorie-card {
  align-items: center;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 500px;
  padding: var(--space-5);
  position: relative;
}

.calorie-card__badge {
  background: var(--color-orange-soft);
  border-radius: 999px;
  color: var(--color-orange-dark);
  font-weight: 600;
  line-height: 22px;
  padding: var(--space-1) var(--space-4);
  position: absolute;
  right: var(--space-5);
  top: var(--space-4);
}

.calorie-card__ring {
  align-items: center;
  border-radius: 999px;
  display: flex;
  flex-direction: column;
  height: 292px;
  justify-content: center;
  width: 292px;
}

.calorie-card__ring strong {
  color: var(--color-primary);
  font-size: 19px;
  line-height: 24px;
}

.calorie-card__ring span {
  color: var(--color-text);
  font-size: 18px;
}

.calorie-card__stats {
  display: grid;
  gap: var(--space-8);
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-top: var(--space-7);
  max-width: 470px;
  width: 100%;
}

.calorie-card__stats div {
  text-align: center;
}

.calorie-card__stats dt {
  color: var(--color-text-muted);
  font-size: 17px;
  line-height: 24px;
  text-transform: uppercase;
}

.calorie-card__stats dd {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 700;
  line-height: 28px;
  margin-top: var(--space-1);
}

.calorie-card__stats .calorie-card__accent {
  color: var(--color-orange-dark);
}

@media (max-width: 760px) {
  .calorie-card {
    min-height: 0;
    padding: var(--space-5);
  }

  .calorie-card__badge {
    position: static;
    margin-bottom: var(--space-5);
  }

  .calorie-card__ring {
    height: min(62vw, 248px);
    width: min(62vw, 248px);
  }

  .calorie-card__stats {
    gap: var(--space-3);
    margin-top: var(--space-5);
  }

  .calorie-card__stats dt {
    font-size: 12px;
  }
}

@media (max-width: 430px) {
  .calorie-card__ring {
    height: 220px;
    width: 220px;
  }
}
</style>
