<script setup lang="ts">
import { computed, onMounted, shallowRef } from 'vue'
import { useRouter } from 'vue-router'
import type { AdminStatsDTO } from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'
import { useAuthStore } from '@/stores/authStore'
import { panzaApi } from '@/services/panzaApi'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

const router = useRouter()
const auth = useAuthStore()
const stats = shallowRef<AdminStatsDTO | null>(null)
const errorMessage = shallowRef<string | null>(null)
const isLoading = shallowRef(false)

const topDishLabel = computed(() => stats.value?.top_dishes[0]?.dish_name ?? '--')

async function logout() {
  await auth.logout()
  await router.replace('/auth/login')
}

async function loadStats() {
  errorMessage.value = null
  isLoading.value = true

  try {
    stats.value = await panzaApi.admin.stats()
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error)
  } finally {
    isLoading.value = false
  }
}

onMounted(() => {
  void loadStats()
})
</script>

<template>
  <main class="admin-view">
    <header class="admin-view__topbar">
      <button class="admin-view__brand" type="button">Admin Panza</button>
      <button class="secondary-action" type="button" @click="logout">
        <AppIcon name="logout" />
        Cerrar sesión
      </button>
    </header>

    <section class="admin-view__hero">
      <span>Ruta admin</span>
      <h1>Resumen operativo</h1>
      <p>
        Esta ruta está protegida para usuarios administradores. El contrato del backend está listo
        para estadísticas, usuarios y moderación de registros de comida.
      </p>
    </section>

    <p v-if="errorMessage" class="admin-view__error" role="alert">{{ errorMessage }}</p>

    <section class="admin-view__grid">
      <article class="card">
        <AppIcon name="group" />
        <span>Usuarios totales</span>
        <strong>{{ isLoading ? '--' : (stats?.total_users ?? '--') }}</strong>
      </article>
      <article class="card">
        <AppIcon name="analytics" />
        <span>Análisis de comida hoy</span>
        <strong>{{ isLoading ? '--' : (stats?.food_analyses_today ?? '--') }}</strong>
      </article>
      <article class="card">
        <AppIcon name="restaurant" />
        <span>Plato más frecuente</span>
        <strong>{{ isLoading ? '--' : topDishLabel }}</strong>
      </article>
    </section>
  </main>
</template>

<style scoped>
.admin-view {
  min-height: 100vh;
  padding: var(--space-8);
}

.admin-view__topbar {
  align-items: center;
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-9);
}

.admin-view__brand {
  background: transparent;
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 700;
}

.admin-view__hero {
  background: var(--color-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card-strong);
  color: #ffffff;
  margin-bottom: var(--space-7);
  padding: var(--space-9);
}

.admin-view__hero span {
  color: var(--color-orange-soft);
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
}

.admin-view__hero h1 {
  font-family: var(--font-display);
  font-size: 48px;
  line-height: 56px;
  margin-top: var(--space-3);
}

.admin-view__hero p {
  color: rgba(255, 255, 255, 0.72);
  font-size: 19px;
  line-height: 31px;
  margin-top: var(--space-3);
  max-width: 760px;
}

.admin-view__grid {
  display: grid;
  gap: var(--space-6);
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.admin-view__error {
  background: var(--color-orange-soft);
  border-radius: var(--radius-lg);
  color: var(--color-orange-dark);
  font-weight: 700;
  margin-bottom: var(--space-5);
  padding: var(--space-4) var(--space-5);
}

.admin-view__grid .card {
  display: grid;
  gap: var(--space-3);
  padding: var(--space-7);
}

.admin-view__grid .app-icon {
  color: var(--color-orange);
}

.admin-view__grid span {
  color: var(--color-text-muted);
  font-weight: 700;
}

.admin-view__grid strong {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 32px;
}

@media (max-width: 900px) {
  .admin-view {
    padding: var(--space-5);
  }

  .admin-view__topbar {
    margin-bottom: var(--space-6);
  }

  .admin-view__hero {
    padding: var(--space-7);
  }

  .admin-view__hero h1 {
    font-size: 38px;
    line-height: 46px;
  }

  .admin-view__grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .admin-view {
    padding: var(--space-4);
  }

  .admin-view__topbar {
    align-items: stretch;
    display: grid;
    gap: var(--space-3);
  }

  .admin-view__topbar .secondary-action {
    justify-self: start;
  }

  .admin-view__hero {
    padding: var(--space-5);
  }

  .admin-view__hero h1 {
    font-size: 31px;
    line-height: 39px;
  }

  .admin-view__hero p {
    font-size: 16px;
    line-height: 26px;
  }
}
</style>
