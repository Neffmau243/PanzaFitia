<script setup lang="ts">
import AppIcon from '@/components/ui/AppIcon.vue'

defineProps<{
  icon: string
  label: string
  value: number
  unit: string
  tone: 'orange' | 'midnight' | 'brown'
}>()
</script>

<template>
  <article class="metric-card" :class="`metric-card--${tone}`">
    <div>
      <AppIcon :name="icon" />
      <h3>{{ label }}</h3>
    </div>
    <p>
      <strong class="metric-number">{{ value }}</strong>
      <span>{{ unit }}</span>
    </p>
  </article>
</template>

<style scoped>
.metric-card {
  background: var(--color-surface);
  border: 1px solid rgba(26, 33, 48, 0.1);
  border-left: 4px solid var(--metric-border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  display: flex;
  flex-direction: column;
  height: 184px;
  justify-content: space-between;
  padding: var(--space-6);
}

.metric-card--orange {
  --metric-border: var(--color-orange);
  color: var(--color-orange-dark);
}

.metric-card--midnight {
  --metric-border: var(--color-primary);
  color: var(--color-primary);
}

.metric-card--brown {
  --metric-border: var(--color-orange-dark);
  color: var(--color-orange-dark);
}

.metric-card h3 {
  color: var(--color-text);
  font-size: 18px;
  font-weight: 400;
  margin-top: var(--space-2);
}

.metric-card p {
  align-items: baseline;
  color: var(--color-primary);
  display: flex;
  gap: var(--space-1);
}

.metric-card strong {
  font-size: 32px;
  line-height: 40px;
}

.metric-card span {
  color: var(--color-text-muted);
  font-size: 13px;
  font-weight: 700;
}

@media (max-width: 760px) {
  .metric-card {
    height: auto;
    min-height: 132px;
    padding: var(--space-5);
  }

  .metric-card h3 {
    font-size: 16px;
  }

  .metric-card strong {
    font-size: 28px;
    line-height: 36px;
  }
}
</style>
