<script setup lang="ts">
import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { FoodLogDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'
import FoodCorrectionPanel from '@/components/analysis/FoodCorrectionPanel.vue'
import IngredientList from '@/components/analysis/IngredientList.vue'
import MacroMetricCard from '@/components/analysis/MacroMetricCard.vue'
import { useFoodLogDetail } from '@/composables/useFoodLogDetail'
import { parseBackendTimestamp } from '@/utils/viewMappers'

const route = useRoute()
const router = useRouter()
const detail = useFoodLogDetail()

const logId = computed(() => Number(route.params.logId))
const log = computed<FoodLogDTO | null>(() => detail.log.value as FoodLogDTO | null)
const analyzedAtLabel = computed(() => {
  if (!log.value) return ''
  return new Intl.DateTimeFormat('es-CO', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(parseBackendTimestamp(log.value.analyzed_at))
})
const calorieRangeLabel = computed(() => {
  if (!log.value?.calories_min || !log.value.calories_max) return null
  return `${log.value.calories_min} - ${log.value.calories_max} kcal`
})
const metricCards = computed(() => [
  {
    icon: 'local_fire_department',
    label: 'Calorias',
    value: log.value?.calories ?? 0,
    unit: 'kcal',
    tone: 'orange' as const,
  },
  {
    icon: 'fitness_center',
    label: 'Proteina',
    value: log.value?.protein_g ?? 0,
    unit: 'g',
    tone: 'midnight' as const,
  },
  {
    icon: 'grain',
    label: 'Carbohidratos',
    value: log.value?.carbs_g ?? 0,
    unit: 'g',
    tone: 'brown' as const,
  },
  {
    icon: 'water_drop',
    label: 'Grasas',
    value: log.value?.fat_g ?? 0,
    unit: 'g',
    tone: 'midnight' as const,
  },
])

async function goBack() {
  await router.push('/app/history')
}

async function submitCorrection(correctionText: string) {
  try {
    await detail.submitFeedback(correctionText)
  } catch {
    // El composable expone el mensaje visible.
  }
}

watch(
  logId,
  (id) => {
    if (Number.isFinite(id) && id > 0) {
      void detail.load(id)
    }
  },
  { immediate: true },
)
</script>

<template>
  <div class="food-detail">
    <button class="secondary-action food-detail__back" type="button" @click="goBack">
      <AppIcon name="arrow_back" />
      Historial
    </button>

    <section v-if="detail.isLoading.value" class="food-detail__state card" role="status">
      <AppIcon class="food-detail__spinner" name="progress_activity" :size="32" />
      <span>Cargando plato...</span>
    </section>

    <section v-else-if="detail.errorMessage.value" class="food-detail__state card" role="alert">
      <AppIcon name="error" :size="32" />
      <span>{{ detail.errorMessage.value }}</span>
    </section>

    <template v-else-if="log">
      <section class="food-detail__hero" aria-labelledby="food-detail-title">
        <div class="food-detail__photo card">
          <img :src="log.photo_url" :alt="log.dish_name" />
        </div>

        <div class="food-detail__summary">
          <span class="food-detail__eyebrow">
            <AppIcon name="restaurant" :size="18" />
            Registro nutricional
          </span>
          <h1 id="food-detail-title">{{ log.dish_name }}</h1>
          <p>{{ analyzedAtLabel }}</p>

          <div class="food-detail__meta">
            <span>Confianza: {{ log.confidence_level }}</span>
            <span v-if="calorieRangeLabel">{{ calorieRangeLabel }}</span>
            <span v-if="log.estimated_weight_g">{{ log.estimated_weight_g }}g estimados</span>
          </div>
        </div>
      </section>

      <section class="food-detail__metrics">
        <MacroMetricCard
          v-for="metric in metricCards"
          :key="metric.label"
          :icon="metric.icon"
          :label="metric.label"
          :value="metric.value"
          :unit="metric.unit"
          :tone="metric.tone"
        />
      </section>

      <section class="food-detail__details">
        <IngredientList :components="log.components" />
        <FoodCorrectionPanel
          :error-message="detail.errorMessage.value"
          :is-saving="detail.isSavingFeedback.value"
          :log="log"
          :status-message="detail.statusMessage.value"
          @submit-correction="submitCorrection"
        />
      </section>
    </template>
  </div>
</template>

<style scoped>
.food-detail {
  display: grid;
  gap: var(--space-6);
  margin-inline: auto;
  max-width: 1160px;
}

.food-detail__back {
  justify-self: start;
}

.food-detail__state {
  align-items: center;
  color: var(--color-primary);
  display: inline-flex;
  font-weight: 700;
  gap: var(--space-3);
  justify-content: center;
  min-height: 180px;
  padding: var(--space-6);
}

.food-detail__spinner {
  animation: food-detail-spin 1.1s linear infinite;
}

.food-detail__hero {
  align-items: stretch;
  display: grid;
  gap: var(--space-6);
  grid-template-columns: minmax(320px, 5fr) minmax(0, 7fr);
}

.food-detail__photo {
  aspect-ratio: 4 / 3;
  overflow: hidden;
}

.food-detail__photo img {
  height: 100%;
  object-fit: cover;
  width: 100%;
}

.food-detail__summary {
  align-content: center;
  display: grid;
  gap: var(--space-3);
}

.food-detail__eyebrow {
  align-items: center;
  color: var(--color-orange-dark);
  display: inline-flex;
  font-size: 13px;
  font-weight: 700;
  gap: var(--space-2);
  letter-spacing: 0;
  text-transform: uppercase;
}

.food-detail h1 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 36px;
  line-height: 44px;
}

.food-detail__summary p {
  color: var(--color-text);
  font-size: 18px;
}

.food-detail__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.food-detail__meta span {
  background: var(--color-surface-soft);
  border-radius: 999px;
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 700;
  padding: var(--space-2) var(--space-3);
}

.food-detail__metrics {
  display: grid;
  gap: var(--space-5);
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.food-detail__details {
  display: grid;
  gap: var(--space-6);
}

@keyframes food-detail-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 1080px) {
  .food-detail__hero,
  .food-detail__metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .food-detail__hero,
  .food-detail__metrics {
    grid-template-columns: 1fr;
  }

  .food-detail h1 {
    font-size: 28px;
    line-height: 36px;
  }
}
</style>
