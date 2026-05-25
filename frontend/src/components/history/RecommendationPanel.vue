<script setup lang="ts">
import type { RecommendationResponseDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'

defineProps<{
  recommendations: RecommendationResponseDTO
}>()
</script>

<template>
  <section class="recommendation-panel" aria-labelledby="activity-title">
    <h2 id="activity-title">
      <AppIcon name="auto_awesome" />
      Actividades sugeridas por IA
    </h2>

    <div class="recommendation-panel__items">
      <p v-if="!recommendations.items.length" class="recommendation-panel__empty">
        Aún no hay recomendaciones de actividad.
      </p>
      <article
        v-for="item in recommendations.items"
        :key="`${item.activity_name}-${item.duration_minutes}`"
        class="recommendation-panel__item"
      >
        <div class="recommendation-panel__item-heading">
          <span class="recommendation-panel__icon">
            <AppIcon :name="item.category === 'mobility' ? 'self_improvement' : 'fitness_center'" />
          </span>
          <h3>{{ item.activity_name }}</h3>
          <AppIcon name="arrow_forward" class="recommendation-panel__arrow" />
        </div>
        <p>{{ item.reason }}</p>
      </article>
    </div>

    <button type="button">Registrar actividad</button>
  </section>
</template>

<style scoped>
.recommendation-panel {
  background: var(--color-primary-container);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card-strong);
  color: #ffffff;
  padding: var(--space-7);
}

.recommendation-panel h2 {
  align-items: center;
  display: flex;
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 700;
  gap: var(--space-2);
}

.recommendation-panel h2 :deep(.app-icon) {
  color: var(--color-orange);
}

.recommendation-panel__items {
  display: grid;
  gap: var(--space-5);
  margin: var(--space-6) 0;
}

.recommendation-panel__empty {
  color: rgba(255, 255, 255, 0.72);
  font-size: 15px;
  line-height: 24px;
}

.recommendation-panel__item + .recommendation-panel__item {
  border-top: 1px solid rgba(255, 255, 255, 0.12);
  padding-top: var(--space-5);
}

.recommendation-panel__item-heading {
  align-items: center;
  display: grid;
  gap: var(--space-3);
  grid-template-columns: 52px 1fr 32px;
}

.recommendation-panel__icon {
  align-items: center;
  background: rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-lg);
  color: var(--color-orange-dark);
  display: flex;
  height: 52px;
  justify-content: center;
  width: 52px;
}

.recommendation-panel h3 {
  font-size: 20px;
  font-weight: 400;
}

.recommendation-panel__arrow {
  color: rgba(255, 255, 255, 0.5);
}

.recommendation-panel p {
  color: rgba(255, 255, 255, 0.72);
  font-size: 18px;
  line-height: 30px;
  margin-top: var(--space-3);
}

.recommendation-panel button {
  background: var(--color-orange);
  border-radius: var(--radius-lg);
  color: #ffffff;
  font-weight: 700;
  min-height: 60px;
  width: 100%;
}

@media (max-width: 760px) {
  .recommendation-panel {
    padding: var(--space-5);
  }

  .recommendation-panel__item-heading {
    grid-template-columns: 44px 1fr;
  }

  .recommendation-panel__icon {
    height: 44px;
    width: 44px;
  }

  .recommendation-panel h3 {
    font-size: 17px;
  }

  .recommendation-panel__arrow {
    display: none;
  }

  .recommendation-panel p {
    font-size: 15px;
    line-height: 25px;
  }
}
</style>
