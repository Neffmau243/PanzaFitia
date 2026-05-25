<script setup lang="ts">
import type { MealPreview } from '@/models/viewModels'

defineProps<{
  meals: MealPreview[]
}>()
</script>

<template>
  <section class="recent-meals" aria-labelledby="recent-meals-title">
    <h2 id="recent-meals-title" class="section-title">Comidas recientes</h2>

    <div class="recent-meals__list">
      <div v-if="!meals.length" class="recent-meals__empty">
        Aún no hay comidas analizadas.
      </div>
      <article v-for="meal in meals" :key="meal.id" class="recent-meals__item">
        <img :src="meal.imageUrl" :alt="meal.title" />
        <div>
          <h3>{{ meal.title }}</h3>
          <p>{{ meal.subtitle }}</p>
        </div>
        <div class="recent-meals__macros">
          <strong>{{ meal.calories }} kcal</strong>
          <span>Prot: {{ meal.protein }}g</span>
          <span>Carb: {{ meal.carbs }}g</span>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.recent-meals {
  min-width: 0;
}

.recent-meals__list {
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  overflow: hidden;
}

.section-title {
  margin-bottom: var(--space-5);
}

.recent-meals__item {
  align-items: center;
  display: grid;
  gap: var(--space-4);
  grid-template-columns: 72px 1fr auto;
  min-height: 106px;
  padding: var(--space-4) var(--space-5);
}

.recent-meals__empty {
  color: var(--color-text-muted);
  font-size: 17px;
  padding: var(--space-6);
}

.recent-meals__item + .recent-meals__item {
  border-top: 1px solid rgba(26, 33, 48, 0.06);
}

.recent-meals__item img {
  aspect-ratio: 1;
  border-radius: var(--radius-md);
  height: 72px;
  object-fit: cover;
  width: 72px;
}

.recent-meals__item h3 {
  color: var(--color-primary);
  font-size: 18px;
  font-weight: 400;
}

.recent-meals__item p {
  color: var(--color-text);
  font-size: 16px;
}

.recent-meals__macros {
  display: grid;
  gap: var(--space-1);
  justify-items: end;
  min-width: 110px;
}

.recent-meals__macros strong {
  color: var(--color-primary);
  font-size: 18px;
  font-weight: 400;
}

.recent-meals__macros span {
  color: var(--color-teal);
  font-size: 12px;
  font-weight: 700;
}

.recent-meals__macros span:last-child {
  color: var(--color-orange);
}

@media (max-width: 620px) {
  .recent-meals__item {
    align-items: start;
    grid-template-columns: 64px 1fr;
    min-height: 0;
    padding: var(--space-4);
  }

  .recent-meals__item img {
    height: 64px;
    width: 64px;
  }

  .recent-meals__item h3 {
    font-size: 16px;
    line-height: 23px;
  }

  .recent-meals__item p {
    font-size: 14px;
  }

  .recent-meals__macros {
    display: flex;
    flex-wrap: wrap;
    grid-column: 2;
    justify-items: start;
    min-width: 0;
  }
}
</style>
