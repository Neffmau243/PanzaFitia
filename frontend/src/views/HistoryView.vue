<script setup lang="ts">
import type { RecommendationResponseDTO } from '@/contracts/panzaBackend'
import type { HistoryDay, MacroProgress } from '@/models/viewModels'
import AppIcon from '@/components/ui/AppIcon.vue'
import DailyBalancePanel from '@/components/history/DailyBalancePanel.vue'
import MealTimeline from '@/components/history/MealTimeline.vue'
import RecommendationPanel from '@/components/history/RecommendationPanel.vue'

defineProps<{
  days: HistoryDay[]
  macros: MacroProgress[]
  recommendations: RecommendationResponseDTO
}>()
</script>

<template>
  <div class="history-view">
    <header class="history-view__header">
      <div>
        <h1 class="page-title">Historial nutricional</h1>
        <p>Revisa tu rendimiento de las últimas 48 horas.</p>
      </div>

      <div class="history-view__actions">
        <button class="secondary-action" type="button">
          <AppIcon name="calendar_today" />
          Seleccionar rango
        </button>
        <button class="primary-action" type="button">
          <AppIcon name="download" />
          Exportar PDF
        </button>
      </div>
    </header>

    <div class="history-view__grid">
      <MealTimeline :days="days" />
      <aside class="history-view__rail">
        <DailyBalancePanel :macros="macros" />
        <RecommendationPanel :recommendations="recommendations" />
      </aside>
    </div>
  </div>
</template>

<style scoped>
.history-view {
  margin-inline: auto;
  max-width: 1160px;
}

.history-view__header {
  align-items: end;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-9);
}

.history-view__header p {
  color: var(--color-text);
  font-size: 19px;
  margin-top: var(--space-1);
}

.history-view__actions {
  display: flex;
  gap: var(--space-4);
}

.history-view__actions .primary-action {
  box-shadow: none;
}

.history-view__grid {
  align-items: start;
  display: grid;
  gap: var(--space-6);
  grid-template-columns: minmax(0, 8fr) minmax(360px, 4fr);
}

.history-view__rail {
  display: grid;
  gap: var(--space-6);
}

@media (max-width: 1180px) {
  .history-view__grid {
    grid-template-columns: 1fr;
  }

  .history-view__rail {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 820px) {
  .history-view__header {
    align-items: stretch;
    display: grid;
    gap: var(--space-4);
    margin-bottom: var(--space-6);
  }

  .history-view__actions {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .history-view__rail {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 520px) {
  .history-view__header p {
    font-size: 16px;
  }

  .history-view__actions {
    grid-template-columns: 1fr;
  }
}
</style>
