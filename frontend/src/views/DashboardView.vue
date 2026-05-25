<script setup lang="ts">
import { computed } from 'vue'
import type { DailySummaryDTO } from '@/contracts/panzaBackend'
import type { DashboardSuggestion, MacroProgress, MealPreview } from '@/models/viewModels'
import CalorieRing from '@/components/dashboard/CalorieRing.vue'
import MacroBreakdown from '@/components/dashboard/MacroBreakdown.vue'
import RecentMealsPanel from '@/components/dashboard/RecentMealsPanel.vue'
import SuggestionCard from '@/components/dashboard/SuggestionCard.vue'

const props = defineProps<{
  summary: DailySummaryDTO
  macros: MacroProgress[]
  suggestions: DashboardSuggestion[]
  recentMeals: MealPreview[]
}>()

const formattedSummaryDate = computed(() =>
  new Intl.DateTimeFormat('es-CO', {
    month: 'short',
    day: 'numeric',
  }).format(new Date(`${props.summary.date}T00:00:00`)),
)
</script>

<template>
  <div class="dashboard-view">
    <header class="dashboard-view__header">
      <h1 class="page-title">Panel diario</h1>
      <p>Haz seguimiento a tus metas de hoy, {{ formattedSummaryDate }}.</p>
    </header>

    <div class="dashboard-view__top-grid">
      <CalorieRing class="dashboard-view__calories" :summary="summary" />
      <MacroBreakdown class="dashboard-view__macros" :macros="macros" />
    </div>

    <section class="dashboard-view__suggestions" aria-labelledby="suggestions-title">
      <h2 id="suggestions-title">
        Sugerencias del coach IA
      </h2>
      <div class="dashboard-view__suggestion-grid">
        <p v-if="!suggestions.length" class="dashboard-view__empty">
          Aún no hay recomendaciones disponibles.
        </p>
        <SuggestionCard
          v-for="suggestion in suggestions"
          :key="suggestion.id"
          :suggestion="suggestion"
        />
      </div>
    </section>

    <section class="dashboard-view__lower-grid">
      <RecentMealsPanel :meals="recentMeals" />
    </section>
  </div>
</template>

<style scoped>
.dashboard-view {
  position: relative;
}

.dashboard-view__header {
  margin-bottom: var(--space-8);
}

.dashboard-view__header p {
  color: var(--color-text-muted);
  font-size: 18px;
}

.dashboard-view__top-grid {
  display: grid;
  gap: var(--space-5);
  grid-template-columns: minmax(0, 7fr) minmax(380px, 5fr);
  margin-bottom: var(--space-8);
}

.dashboard-view__suggestions {
  margin-bottom: var(--space-8);
}

.dashboard-view__suggestions h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 700;
  margin-bottom: var(--space-5);
}

.dashboard-view__suggestion-grid {
  display: grid;
  gap: var(--space-5);
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.dashboard-view__empty {
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-radius: var(--radius-lg);
  color: var(--color-text-muted);
  grid-column: 1 / -1;
  padding: var(--space-5);
}

.dashboard-view__lower-grid {
  display: grid;
  gap: var(--space-6);
  grid-template-columns: 1fr;
}

@media (max-width: 1180px) {
  .dashboard-view__top-grid,
  .dashboard-view__lower-grid {
    grid-template-columns: 1fr;
  }

  .dashboard-view__suggestion-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .dashboard-view__header {
    margin-bottom: var(--space-5);
  }

  .dashboard-view__header p {
    font-size: 16px;
  }

  .dashboard-view__top-grid,
  .dashboard-view__suggestions,
  .dashboard-view__lower-grid {
    margin-bottom: var(--space-6);
  }

  .dashboard-view__suggestion-grid {
    gap: var(--space-4);
    grid-template-columns: 1fr;
  }
}

</style>
