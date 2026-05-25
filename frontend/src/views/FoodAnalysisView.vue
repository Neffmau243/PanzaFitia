<script setup lang="ts">
import { computed } from 'vue'
import type { FoodLogDTO } from '@/contracts/panzaBackend'
import FoodCorrectionPanel from '@/components/analysis/FoodCorrectionPanel.vue'
import FoodPhotoAnalyzer from '@/components/analysis/FoodPhotoAnalyzer.vue'
import IngredientList from '@/components/analysis/IngredientList.vue'
import MacroMetricCard from '@/components/analysis/MacroMetricCard.vue'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = defineProps<{
  errorMessage: string | null
  isAnalyzing: boolean
  isSavingCorrection: boolean
  log: FoodLogDTO | null
  correctionStatusMessage: string | null
}>()

const emit = defineEmits<{
  analyzeFood: [file: File]
  submitCorrection: [correctionText: string]
}>()

const hasAnalysis = computed(() => props.log !== null)

const metricCards = computed(() => [
  {
    icon: 'local_fire_department',
    label: 'Calorías',
    value: props.log?.calories ?? 0,
    unit: 'kcal',
    tone: 'orange' as const,
  },
  {
    icon: 'fitness_center',
    label: 'Proteína',
    value: props.log?.protein_g ?? 0,
    unit: 'g',
    tone: 'midnight' as const,
  },
  {
    icon: 'grain',
    label: 'Carbohidratos',
    value: props.log?.carbs_g ?? 0,
    unit: 'g',
    tone: 'brown' as const,
  },
  {
    icon: 'water_drop',
    label: 'Grasas',
    value: props.log?.fat_g ?? 0,
    unit: 'g',
    tone: 'midnight' as const,
  },
])

function handleAnalyzeFood(file: File) {
  emit('analyzeFood', file)
}

function handleSubmitCorrection(correctionText: string) {
  emit('submitCorrection', correctionText)
}
</script>

<template>
  <div class="analysis-view">
    <FoodPhotoAnalyzer
      :error-message="errorMessage"
      :has-result="hasAnalysis"
      :is-loading="isAnalyzing"
      @select-file="handleAnalyzeFood"
    />

    <section v-if="!log" class="analysis-view__empty card" aria-labelledby="analysis-empty-title">
      <AppIcon class="analysis-view__empty-icon" name="photo_camera" :size="40" />
      <h2 id="analysis-empty-title">Aún no hay análisis de comida</h2>
      <p>Tu foto seleccionada aparecerá aquí cuando el backend termine de analizarla.</p>
    </section>

    <section v-else class="analysis-view__hero" aria-labelledby="analysis-title">
      <div class="analysis-view__photo card">
        <img :src="log.photo_url" :alt="log.dish_name" />
        <div class="analysis-view__photo-copy">
          <h1 id="analysis-title">{{ log.dish_name }}</h1>
          <p>Analizado con precisión mediante {{ log.ai_model ?? 'análisis del backend' }}</p>
        </div>
      </div>

      <div class="analysis-view__metrics">
        <MacroMetricCard
          v-for="metric in metricCards"
          :key="metric.label"
          :icon="metric.icon"
          :label="metric.label"
          :value="metric.value"
          :unit="metric.unit"
          :tone="metric.tone"
        />
      </div>
    </section>

    <section v-if="log" class="analysis-view__details">
      <IngredientList :components="log.components" />
      <FoodCorrectionPanel
        :error-message="errorMessage"
        :is-saving="isSavingCorrection"
        :log="log"
        :status-message="correctionStatusMessage"
        @submit-correction="handleSubmitCorrection"
      />
    </section>
  </div>
</template>

<style scoped>
.analysis-view {
  display: grid;
  gap: var(--space-8);
  margin-inline: auto;
  max-width: 1160px;
}

.analysis-view__empty {
  display: grid;
  gap: var(--space-4);
  min-height: 260px;
  place-content: center;
  padding: var(--space-7);
  text-align: center;
}

.analysis-view__empty-icon {
  color: var(--color-orange);
  justify-self: center;
}

.analysis-view__empty h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 24px;
  line-height: 32px;
}

.analysis-view__empty p {
  color: var(--color-text-muted);
  font-size: 17px;
}

.analysis-view__hero {
  align-items: start;
  display: grid;
  gap: var(--space-6);
  grid-template-columns: minmax(0, 7fr) minmax(380px, 5fr);
}

.analysis-view__photo {
  aspect-ratio: 1.12;
  min-height: 500px;
  overflow: hidden;
  position: relative;
}

.analysis-view__photo img {
  height: 100%;
  object-fit: cover;
  width: 100%;
}

.analysis-view__photo::after {
  background: linear-gradient(180deg, rgba(4, 10, 24, 0) 35%, rgba(4, 10, 24, 0.88) 100%);
  content: '';
  inset: 0;
  position: absolute;
}

.analysis-view__photo-copy {
  bottom: var(--space-8);
  color: #ffffff;
  left: var(--space-8);
  position: absolute;
  z-index: 1;
}

.analysis-view__photo-copy h1 {
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 700;
  line-height: 40px;
}

.analysis-view__photo-copy p {
  color: rgba(255, 255, 255, 0.86);
  font-size: 18px;
  margin-top: var(--space-1);
}

.analysis-view__metrics {
  display: grid;
  gap: var(--space-5);
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.analysis-view__details {
  align-items: start;
  display: grid;
  gap: var(--space-6);
  grid-template-columns: 1fr;
}

@media (max-width: 1180px) {
  .analysis-view__hero,
  .analysis-view__details {
    grid-template-columns: 1fr;
  }

  .analysis-view__photo {
    min-height: 420px;
  }
}

@media (max-width: 760px) {
  .analysis-view {
    gap: var(--space-5);
  }

  .analysis-view__photo {
    aspect-ratio: 4 / 3;
    min-height: 280px;
  }

  .analysis-view__photo-copy {
    bottom: var(--space-5);
    left: var(--space-5);
    right: var(--space-5);
  }

  .analysis-view__photo-copy h1 {
    font-size: 27px;
    line-height: 34px;
  }

  .analysis-view__photo-copy p {
    font-size: 16px;
  }

  .analysis-view__metrics {
    gap: var(--space-4);
  }
}

@media (max-width: 520px) {
  .analysis-view__metrics {
    grid-template-columns: 1fr;
  }
}
</style>
