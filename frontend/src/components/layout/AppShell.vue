<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import type { UserDTO, UserProfileDTO } from '@/contracts/panzaBackend'
import type { NavItem, ViewId } from '@/models/viewModels'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = defineProps<{
  activeView: ViewId
  navItems: NavItem[]
  user: UserDTO
  profile: UserProfileDTO
}>()

const emit = defineEmits<{
  navigate: [view: ViewId]
  logout: []
}>()

const topTabs = computed(() => props.navItems.filter((item) => item.topLevel))
const isSidebarOpen = shallowRef(false)
const userInitials = computed(() => {
  const displayName = props.user.full_name?.trim() || props.user.email
  return displayName
    .split(/\s|@/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join('')
})

function navigate(view: ViewId) {
  isSidebarOpen.value = false
  emit('navigate', view)
}

function toggleSidebar() {
  isSidebarOpen.value = !isSidebarOpen.value
}
</script>

<template>
  <div class="app-shell" :class="{ 'app-shell--sidebar-open': isSidebarOpen }">
    <header class="topbar">
      <div class="topbar__left">
        <button
          class="topbar__menu icon-button"
          type="button"
          aria-controls="app-sidebar"
          :aria-expanded="isSidebarOpen"
          aria-label="Abrir navegación"
          @click="toggleSidebar"
        >
          <AppIcon :name="isSidebarOpen ? 'close' : 'menu'" />
        </button>

        <button
          class="topbar__brand"
          type="button"
          aria-label="Ir al panel"
          @click="navigate('dashboard')"
        >
          Panza
        </button>

        <nav v-if="topTabs.length" class="topbar__nav" aria-label="Principal">
          <button
            v-for="item in topTabs"
            :key="`${item.id}-${item.label}`"
            class="topbar__tab"
            :class="{ 'topbar__tab--active': item.id === activeView }"
            type="button"
            @click="navigate(item.id)"
          >
            {{ item.label }}
          </button>
        </nav>
      </div>

      <div class="topbar__actions">
        <button
          v-if="activeView !== 'nutrition'"
          class="topbar__analyze"
          type="button"
          @click="navigate('nutrition')"
        >
          <AppIcon name="restaurant" :size="21" />
          Analizar comida
        </button>

        <button class="icon-button" type="button" aria-label="Notificaciones">
          <AppIcon name="notifications" />
        </button>

        <button class="icon-button" type="button" aria-label="Cerrar sesión" @click="emit('logout')">
          <AppIcon name="logout" />
        </button>

        <button class="topbar__avatar" type="button" aria-label="Abrir perfil" @click="navigate('profile')">
          <img
            v-if="profile.profile_photo_url"
            :src="profile.profile_photo_url ?? ''"
            :alt="`Avatar de ${user.full_name ?? 'usuario Panza'}`"
          />
          <span v-else>{{ userInitials }}</span>
        </button>
      </div>
    </header>

    <button
      v-if="isSidebarOpen"
      class="app-shell__scrim"
      type="button"
      aria-label="Cerrar navegación"
      @click="isSidebarOpen = false"
    />

    <aside id="app-sidebar" class="sidebar" aria-label="Navegación del espacio de trabajo">
      <div class="sidebar__brand">
        <strong>Panza</strong>
        <span>Nutrición precisa</span>
      </div>

      <nav class="sidebar__nav">
        <button
          v-for="item in navItems"
          :key="item.id"
          class="sidebar__item"
          :class="{ 'sidebar__item--active': item.id === activeView }"
          type="button"
          @click="navigate(item.id)"
        >
          <AppIcon :name="item.icon" />
          <span>{{ item.label }}</span>
        </button>
      </nav>

      <div class="sidebar__upgrade">
        <button class="primary-action sidebar__upgrade-button" type="button">Mejorar a Pro</button>
      </div>
    </aside>

    <main class="app-shell__content">
      <slot />
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
}

.topbar {
  align-items: center;
  background: rgba(248, 250, 251, 0.96);
  box-shadow: var(--shadow-card);
  display: flex;
  height: var(--layout-topbar-height);
  justify-content: space-between;
  left: 0;
  padding: 0 var(--space-8);
  position: fixed;
  right: 0;
  top: 0;
  z-index: 30;
}

.topbar__menu {
  display: none;
}

.topbar__left,
.topbar__actions,
.topbar__nav {
  align-items: center;
  display: flex;
}

.topbar__left {
  gap: var(--space-7);
}

.topbar__nav {
  gap: var(--space-5);
  height: 100%;
}

.topbar__brand {
  background: transparent;
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 0;
  padding: 0;
}

.topbar__tab {
  align-items: center;
  align-self: stretch;
  background: transparent;
  border-bottom: 2px solid transparent;
  color: var(--color-text);
  display: flex;
  font-size: 18px;
  font-weight: 400;
  padding: 0 var(--space-1);
  transition:
    background-color 180ms ease,
    color 180ms ease,
    border-color 180ms ease;
}

.topbar__tab:hover {
  background: var(--color-surface-soft);
}

.topbar__tab--active {
  border-color: var(--color-orange-dark);
  color: var(--color-orange-dark);
  font-weight: 700;
}

.topbar__actions {
  gap: var(--space-4);
}

.topbar__analyze {
  align-items: center;
  background: var(--color-primary-container);
  border-radius: var(--radius-lg);
  color: #ffffff;
  display: inline-flex;
  font-weight: 600;
  gap: var(--space-2);
  min-height: 52px;
  padding: 0 var(--space-5);
  transition:
    filter 180ms ease,
    transform 180ms ease;
}

.topbar__analyze:hover {
  filter: brightness(1.08);
}

.topbar__analyze:active {
  transform: scale(0.98);
}

.topbar__avatar {
  background: var(--color-surface-high);
  border: 2px solid rgba(26, 33, 48, 0.1);
  border-radius: 999px;
  height: 44px;
  overflow: hidden;
  padding: 0;
  width: 44px;
}

.topbar__avatar img {
  height: 100%;
  object-fit: cover;
  width: 100%;
}

.topbar__avatar span {
  align-items: center;
  color: var(--color-primary);
  display: flex;
  font-family: var(--font-display);
  font-size: 14px;
  font-weight: 700;
  height: 100%;
  justify-content: center;
  width: 100%;
}

.sidebar {
  background: var(--color-background);
  border-right: 1px solid rgba(26, 33, 48, 0.1);
  bottom: 0;
  display: flex;
  flex-direction: column;
  left: 0;
  padding: calc(var(--layout-topbar-height) + var(--space-7)) var(--space-4) var(--space-8);
  position: fixed;
  top: 0;
  width: var(--layout-sidebar-width);
  z-index: 20;
}

.sidebar__brand {
  display: grid;
  gap: var(--space-1);
  margin-bottom: var(--space-7);
  padding: 0 var(--space-2);
}

.sidebar__brand strong {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 24px;
  line-height: 32px;
}

.sidebar__brand span {
  color: var(--color-text-muted);
}

.sidebar__nav {
  display: grid;
  gap: var(--space-2);
}

.sidebar__item {
  align-items: center;
  background: transparent;
  border-radius: var(--radius-lg);
  color: var(--color-text-muted);
  display: flex;
  font-size: 18px;
  gap: var(--space-4);
  min-height: 56px;
  padding: 0 var(--space-4);
  text-align: left;
  transition:
    background-color 180ms ease,
    color 180ms ease,
    transform 180ms ease;
}

.sidebar__item:hover {
  background: var(--color-surface-muted);
  color: var(--color-primary);
}

.sidebar__item--active {
  background: var(--color-primary);
  color: #ffffff;
  transform: translateX(4px);
}

.sidebar__upgrade {
  margin-top: auto;
  padding: 0 var(--space-1);
}

.sidebar__upgrade-button {
  border-radius: var(--radius-lg);
  width: 100%;
}

.app-shell__content {
  margin-left: var(--layout-sidebar-width);
  min-height: 100vh;
  padding: calc(var(--layout-topbar-height) + var(--space-5)) var(--space-8) var(--space-9);
}

.app-shell__scrim {
  background: rgba(4, 10, 24, 0.46);
  bottom: 0;
  display: none;
  left: 0;
  position: fixed;
  right: 0;
  top: 0;
  z-index: 40;
}

@media (max-width: 1240px) {
  .topbar {
    padding-inline: var(--space-5);
  }

  .topbar__left {
    gap: var(--space-5);
  }

  .topbar__nav {
    display: none;
  }
}

@media (max-width: 1023px) {
  .topbar {
    height: 72px;
    padding-inline: max(var(--space-4), env(safe-area-inset-left)) max(var(--space-4), env(safe-area-inset-right));
  }

  .topbar__menu {
    display: inline-flex;
  }

  .topbar__left {
    gap: var(--space-3);
    min-width: 0;
  }

  .topbar__brand {
    font-size: 20px;
  }

  .topbar__actions {
    gap: var(--space-2);
  }

  .topbar__analyze {
    min-height: 44px;
    padding-inline: var(--space-3);
  }

  .sidebar {
    box-shadow: var(--shadow-card-strong);
    padding-top: calc(72px + var(--space-6));
    transform: translateX(-105%);
    transition: transform 220ms ease;
    width: min(82vw, 312px);
    z-index: 50;
  }

  .app-shell--sidebar-open .sidebar {
    transform: translateX(0);
  }

  .app-shell--sidebar-open .app-shell__scrim {
    display: block;
  }

  .app-shell__content {
    margin-left: 0;
    padding: calc(72px + var(--space-5)) var(--space-5) var(--space-8);
  }
}

@media (max-width: 640px) {
  .topbar {
    height: 64px;
    padding-inline: var(--space-3);
  }

  .topbar__analyze {
    width: 44px;
  }

  .topbar__analyze :deep(.app-icon) {
    margin: 0;
  }

  .topbar__analyze {
    font-size: 0;
    gap: 0;
    padding-inline: 0;
  }

  .topbar__actions .icon-button[aria-label='Notificaciones'] {
    display: none;
  }

  .topbar__avatar {
    height: 40px;
    width: 40px;
  }

  .sidebar {
    padding: calc(64px + var(--space-5)) var(--space-4) var(--space-6);
    width: min(88vw, 304px);
  }

  .sidebar__item {
    min-height: 52px;
  }

  .app-shell__content {
    padding: calc(64px + var(--space-4)) var(--space-3) var(--space-7);
  }
}

</style>
