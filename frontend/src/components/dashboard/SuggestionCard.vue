<script setup lang="ts">
import type { DashboardSuggestion } from '@/models/viewModels'
import AppIcon from '@/components/ui/AppIcon.vue'

defineProps<{
  suggestion: DashboardSuggestion
}>()
</script>

<template>
  <article class="suggestion-card">
    <div class="suggestion-card__icon" :class="`suggestion-card__icon--${suggestion.tone}`">
      <AppIcon :name="suggestion.icon" />
    </div>

    <div>
      <h3>{{ suggestion.title }}</h3>
      <p>{{ suggestion.body }}</p>
    </div>

    <button class="suggestion-card__action" type="button">
      {{ suggestion.action }}
      <AppIcon name="chevron_right" :size="20" />
    </button>
  </article>
</template>

<style scoped>
.suggestion-card {
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  display: grid;
  gap: var(--space-4);
  min-height: 255px;
  padding: var(--space-6);
  transition:
    border-color 180ms ease,
    transform 180ms ease,
    box-shadow 180ms ease;
}

.suggestion-card:hover {
  border-color: rgba(254, 95, 0, 0.34);
  box-shadow: 0 10px 30px rgba(4, 10, 24, 0.07);
  transform: translateY(-1px);
}

.suggestion-card__icon {
  align-items: center;
  border-radius: var(--radius-lg);
  display: flex;
  height: 56px;
  justify-content: center;
  width: 56px;
}

.suggestion-card__icon--orange,
.suggestion-card__icon--peach {
  background: var(--color-orange-soft);
  color: var(--color-orange-dark);
}

.suggestion-card__icon--blue {
  background: #dce2f7;
  color: var(--color-primary);
}

.suggestion-card h3 {
  color: var(--color-primary);
  font-size: 19px;
  font-weight: 400;
  line-height: 26px;
}

.suggestion-card p {
  color: var(--color-text);
  font-size: 17px;
  line-height: 26px;
  margin-top: var(--space-1);
}

.suggestion-card__action {
  align-items: center;
  align-self: end;
  background: transparent;
  color: var(--color-orange-dark);
  display: inline-flex;
  font-weight: 400;
  gap: var(--space-1);
  justify-self: start;
  padding: 0;
}

@media (max-width: 760px) {
  .suggestion-card {
    gap: var(--space-3);
    min-height: 0;
    padding: var(--space-5);
  }

  .suggestion-card__icon {
    height: 48px;
    width: 48px;
  }

  .suggestion-card h3 {
    font-size: 18px;
  }

  .suggestion-card p {
    font-size: 15px;
    line-height: 24px;
  }

  .suggestion-card__action {
    min-height: 44px;
  }
}
</style>
