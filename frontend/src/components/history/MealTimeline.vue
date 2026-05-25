<script setup lang="ts">
import type { HistoryDay } from '@/models/viewModels'
import AppIcon from '@/components/ui/AppIcon.vue'

defineProps<{
  days: HistoryDay[]
}>()
</script>

<template>
  <div class="meal-timeline">
    <p v-if="!days.length" class="meal-timeline__empty">
      Aún no hay historial de comida disponible.
    </p>
    <section v-for="day in days" :key="day.id" class="meal-timeline__day">
      <div class="meal-timeline__header">
        <h2>
          {{ day.label }}
          <span>{{ day.dateLabel }}</span>
        </h2>
        <strong :class="`meal-timeline__calories--${day.caloriesTone}`">
          {{ day.caloriesLabel }}
        </strong>
      </div>

      <div class="meal-timeline__cards">
        <RouterLink
          v-for="meal in day.meals"
          :key="meal.id"
          class="meal-timeline__card"
          :to="{ name: 'food-detail', params: { logId: meal.id } }"
        >
          <img :src="meal.imageUrl" :alt="meal.title" />

          <div class="meal-timeline__body">
            <div class="meal-timeline__copy">
              <h3>{{ meal.title }}</h3>
              <p>{{ meal.subtitle }}</p>
            </div>
            <div class="meal-timeline__macros">
              <span>{{ meal.protein }}g Prot</span>
              <span>{{ meal.carbs }}g Carb</span>
              <span v-if="meal.fat !== undefined">{{ meal.fat }}g Grasa</span>
            </div>
          </div>

          <div class="meal-timeline__energy">
            <strong>{{ meal.calories }}</strong>
            <span>kcal</span>
          </div>

          <AppIcon name="chevron_right" class="meal-timeline__chevron" />
        </RouterLink>
      </div>
    </section>
  </div>
</template>

<style scoped>
.meal-timeline {
  align-content: start;
  display: grid;
  gap: var(--space-8);
}

.meal-timeline__empty {
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-radius: var(--radius-lg);
  color: var(--color-text-muted);
  padding: var(--space-5);
}

.meal-timeline__header {
  align-items: center;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-4);
}

.meal-timeline__header h2 {
  align-items: center;
  color: var(--color-primary);
  display: flex;
  font-size: 19px;
  font-weight: 600;
  gap: var(--space-2);
}

.meal-timeline__header h2 span {
  background: var(--color-surface-muted);
  border-radius: 999px;
  color: var(--color-text-muted);
  font-weight: 400;
  padding: var(--space-1) var(--space-2);
}

.meal-timeline__header strong {
  font-size: 20px;
  font-weight: 400;
}

.meal-timeline__calories--orange {
  color: var(--color-orange-dark);
}

.meal-timeline__calories--teal {
  color: var(--color-teal);
}

.meal-timeline__cards {
  display: grid;
  gap: var(--space-5);
}

.meal-timeline__card {
  align-items: center;
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  display: grid;
  gap: var(--space-5);
  grid-template-columns: 80px 1fr auto 28px;
  min-height: 142px;
  padding: var(--space-5);
  text-decoration: none;
  transition:
    border-color 180ms ease,
    transform 180ms ease;
}

.meal-timeline__card:hover,
.meal-timeline__card:focus-visible {
  border-color: rgba(254, 95, 0, 0.4);
  outline: none;
  transform: translateY(-1px);
}

.meal-timeline__card img {
  aspect-ratio: 1;
  border-radius: var(--radius-lg);
  height: 80px;
  object-fit: cover;
  width: 80px;
}

.meal-timeline__copy h3 {
  color: var(--color-primary);
  font-size: 20px;
  font-weight: 400;
  line-height: 28px;
}

.meal-timeline__copy p {
  color: var(--color-text);
  font-size: 18px;
}

.meal-timeline__macros {
  display: flex;
  gap: var(--space-5);
  margin-top: var(--space-2);
}

.meal-timeline__macros span {
  color: var(--color-teal);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.meal-timeline__macros span:nth-child(2) {
  color: var(--color-orange-dark);
}

.meal-timeline__macros span:nth-child(3) {
  color: var(--color-orange);
}

.meal-timeline__energy {
  align-items: baseline;
  color: var(--color-primary);
  display: flex;
  gap: var(--space-1);
}

.meal-timeline__energy strong {
  font-size: 20px;
  font-weight: 400;
}

.meal-timeline__energy span {
  color: var(--color-text-muted);
}

.meal-timeline__chevron {
  color: var(--color-outline);
}

@media (max-width: 760px) {
  .meal-timeline {
    gap: var(--space-6);
  }

  .meal-timeline__header {
    align-items: start;
    display: grid;
    gap: var(--space-2);
  }

  .meal-timeline__header h2 {
    flex-wrap: wrap;
  }

  .meal-timeline__header strong {
    font-size: 17px;
  }

  .meal-timeline__card {
    align-items: start;
    gap: var(--space-4);
    grid-template-columns: 72px 1fr;
    min-height: 0;
    padding: var(--space-4);
  }

  .meal-timeline__card img {
    height: 72px;
    width: 72px;
  }

  .meal-timeline__copy h3 {
    font-size: 17px;
    line-height: 24px;
  }

  .meal-timeline__copy p {
    font-size: 15px;
  }

  .meal-timeline__macros {
    flex-wrap: wrap;
    gap: var(--space-2) var(--space-4);
  }

  .meal-timeline__energy {
    grid-column: 2;
  }

  .meal-timeline__chevron {
    display: none;
  }
}
</style>
