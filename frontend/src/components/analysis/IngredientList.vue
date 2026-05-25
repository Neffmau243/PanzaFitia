<script setup lang="ts">
import { computed } from 'vue'
import type { FoodLogComponentDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'
import {
  getIngredientDisplayName,
  getIngredientIcon,
  getIngredientSourceLabel,
} from '@/utils/foodLocalization'

const props = defineProps<{
  components: FoodLogComponentDTO[]
}>()

const rows = computed(() =>
  props.components.map((component) => ({
    ...component,
    displayName: getIngredientDisplayName(component),
    description: getIngredientSourceLabel(component),
    icon: getIngredientIcon(component),
  })),
)
</script>

<template>
  <section class="card ingredient-list" aria-labelledby="ingredients-title">
    <div class="ingredient-list__header">
      <h2 id="ingredients-title" class="section-title">Ingredientes detectados</h2>
      <span>{{ rows.length }} encontrados</span>
    </div>

    <div class="ingredient-list__rows">
      <p v-if="!rows.length" class="ingredient-list__empty">
        Este registro aún no tiene componentes.
      </p>
      <article
        v-for="component in rows"
        :key="component.id ?? component.name"
        class="ingredient-list__row"
      >
        <div class="ingredient-list__icon">
          <AppIcon :name="component.icon" />
        </div>
        <div>
          <h3>{{ component.displayName }}</h3>
          <p>{{ component.description }}</p>
        </div>
        <div class="ingredient-list__amount">
          <strong>{{ component.estimated_g ?? 0 }}g</strong>
          <span>{{ component.calories }} kcal</span>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.ingredient-list {
  min-height: 780px;
  padding: var(--space-8);
}

.ingredient-list__header {
  align-items: center;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-8);
}

.ingredient-list__header span {
  background: var(--color-surface-soft);
  border-radius: 999px;
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 700;
  padding: var(--space-1) var(--space-5);
}

.ingredient-list__rows {
  display: grid;
  gap: var(--space-4);
}

.ingredient-list__empty {
  color: var(--color-text-muted);
  font-size: 16px;
}

.ingredient-list__row {
  align-items: center;
  background: var(--color-surface-soft);
  border: 1px solid rgba(26, 33, 48, 0.05);
  border-radius: var(--radius-lg);
  display: grid;
  gap: var(--space-4);
  grid-template-columns: 56px 1fr auto;
  min-height: 96px;
  padding: var(--space-4);
}

.ingredient-list__icon {
  align-items: center;
  background: rgba(4, 10, 24, 0.08);
  border-radius: var(--radius-md);
  color: var(--color-primary);
  display: flex;
  height: 56px;
  justify-content: center;
  width: 56px;
}

.ingredient-list h3 {
  color: var(--color-primary);
  font-size: 17px;
  font-weight: 600;
}

.ingredient-list p {
  color: var(--color-text);
}

.ingredient-list__amount {
  display: grid;
  justify-items: end;
}

.ingredient-list__amount strong {
  color: var(--color-primary);
  font-size: 17px;
}

.ingredient-list__amount span {
  color: var(--color-orange-dark);
  font-size: 14px;
}

@media (max-width: 760px) {
  .ingredient-list {
    min-height: 0;
    padding: var(--space-5);
  }

  .ingredient-list__header {
    align-items: start;
    display: grid;
    gap: var(--space-3);
    margin-bottom: var(--space-5);
  }

  .ingredient-list__header span {
    justify-self: start;
  }

  .ingredient-list__row {
    grid-template-columns: 48px 1fr;
    min-height: 0;
  }

  .ingredient-list__icon {
    height: 48px;
    width: 48px;
  }

  .ingredient-list__amount {
    grid-column: 2;
    justify-items: start;
  }
}
</style>
