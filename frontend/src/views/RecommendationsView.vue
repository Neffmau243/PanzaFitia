<script setup lang="ts">
import type { RecommendationResponseDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'

defineProps<{
  recommendations: RecommendationResponseDTO
  isLoading?: boolean
  errorMessage?: string | null
}>()

const emit = defineEmits<{
  regenerate: []
}>()

function formatSource(source: RecommendationResponseDTO['source']) {
  return source === 'ai' ? 'IA' : 'Plan base'
}

function formatIntensity(intensity: string | null) {
  const intensityLabels: Record<string, string> = {
    low: 'baja',
    light: 'suave',
    medium: 'media',
    moderate: 'moderada',
    high: 'alta',
    balanced: 'equilibrada',
  }

  return intensity ? (intensityLabels[intensity] ?? intensity) : 'equilibrada'
}

function categoryIcon(category: string | null) {
  if (category === 'mobility') return 'self_improvement'
  if (category === 'cardio') return 'directions_run'
  if (category === 'recovery') return 'spa'
  if (category === 'sports') return 'sports_soccer'
  return 'fitness_center'
}
</script>

<template>
  <div class="recommendations-view">
    <header class="recommendations-view__header">
      <div>
        <h1 class="page-title">Recomendaciones</h1>
        <p>Sugerencias de actividad para hoy alineadas con tu objetivo.</p>
      </div>
      <button class="primary-action" type="button" :disabled="isLoading" @click="emit('regenerate')">
        <AppIcon name="refresh" />
        {{ isLoading ? 'Regenerando...' : 'Regenerar' }}
      </button>
    </header>

    <p v-if="errorMessage" class="recommendations-view__alert" role="alert">
      {{ errorMessage }}
    </p>

    <section class="recommendations-view__grid">
      <p v-if="!recommendations.items.length" class="recommendations-view__empty">
        Aún no hay recomendaciones disponibles.
      </p>
      <article
        v-for="item in recommendations.items"
        :key="`${item.activity_name}-${item.duration_minutes}`"
        class="card recommendations-view__card"
      >
        <div class="recommendations-view__icon">
          <AppIcon :name="categoryIcon(item.category)" />
        </div>
        <span>{{ formatSource(recommendations.source) }}</span>
        <h2>{{ item.activity_name }}</h2>
        <p>{{ item.reason }}</p>
        <dl>
          <div>
            <dt>Duración</dt>
            <dd>{{ item.duration_minutes }} min</dd>
          </div>
          <div>
            <dt>Intensidad</dt>
            <dd>{{ formatIntensity(item.intensity) }}</dd>
          </div>
        </dl>
      </article>
    </section>
  </div>
</template>

<style scoped>
.recommendations-view {
  margin-inline: auto;
  max-width: 1160px;
}

.recommendations-view__header {
  align-items: end;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-8);
}

.recommendations-view__header p {
  color: var(--color-text-muted);
  font-size: 18px;
}

.recommendations-view__header .primary-action {
  box-shadow: none;
}

.recommendations-view__alert {
  background: var(--color-orange-soft);
  border: 1px solid rgba(254, 95, 0, 0.18);
  border-radius: var(--radius-lg);
  color: var(--color-orange-dark);
  font-weight: 700;
  margin-bottom: var(--space-5);
  padding: var(--space-4) var(--space-5);
}

.recommendations-view__grid {
  display: grid;
  gap: var(--space-6);
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.recommendations-view__empty {
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-radius: var(--radius-lg);
  color: var(--color-text-muted);
  grid-column: 1 / -1;
  padding: var(--space-5);
}

.recommendations-view__card {
  display: grid;
  gap: var(--space-4);
  min-height: 360px;
  padding: var(--space-7);
}

.recommendations-view__icon {
  align-items: center;
  background: var(--color-orange-soft);
  border-radius: var(--radius-lg);
  color: var(--color-orange-dark);
  display: flex;
  height: 56px;
  justify-content: center;
  width: 56px;
}

.recommendations-view__card > span {
  color: var(--color-orange-dark);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.recommendations-view__card h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 28px;
  line-height: 36px;
}

.recommendations-view__card p {
  color: var(--color-text-muted);
  font-size: 18px;
  line-height: 30px;
}

.recommendations-view__card dl {
  border-top: 1px solid rgba(26, 33, 48, 0.08);
  display: grid;
  gap: var(--space-4);
  grid-template-columns: repeat(2, 1fr);
  margin-top: auto;
  padding-top: var(--space-5);
}

.recommendations-view__card dt {
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.recommendations-view__card dd {
  color: var(--color-primary);
  font-weight: 700;
  margin-top: var(--space-1);
}

@media (max-width: 900px) {
  .recommendations-view__header {
    align-items: stretch;
    display: grid;
    gap: var(--space-4);
  }

  .recommendations-view__header .primary-action {
    justify-self: start;
  }

  .recommendations-view__grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .recommendations-view__card {
    gap: var(--space-3);
    min-height: 0;
    padding: var(--space-5);
  }

  .recommendations-view__card h2 {
    font-size: 24px;
    line-height: 31px;
  }

  .recommendations-view__card p {
    font-size: 16px;
    line-height: 26px;
  }
}
</style>
