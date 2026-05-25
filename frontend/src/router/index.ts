import { createRouter, createWebHistory, type RouteLocationNormalized } from 'vue-router'
import AdminDashboardView from '@/views/AdminDashboardView.vue'
import AuthView from '@/views/AuthView.vue'
import UserAppLayout from '@/views/UserAppLayout.vue'
import DashboardView from '@/views/DashboardView.vue'
import FoodAnalysisView from '@/views/FoodAnalysisView.vue'
import FoodLogDetailView from '@/views/FoodLogDetailView.vue'
import HistoryView from '@/views/HistoryView.vue'
import ProfileView from '@/views/ProfileView.vue'
import RecommendationsView from '@/views/RecommendationsView.vue'
import { useAuthStore } from '@/stores/authStore'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    guestOnly?: boolean
    role?: 'admin' | 'user'
  }
}

function routeForAuthenticatedUser(to: RouteLocationNormalized) {
  const auth = useAuthStore()

  if (to.path === '/') {
    return auth.isAuthenticated.value ? auth.homePathForRole() : '/auth/login'
  }

  if (to.meta.guestOnly && auth.isAuthenticated.value) {
    return auth.homePathForRole()
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated.value) {
    return {
      path: '/auth/login',
      query: { redirect: to.fullPath },
    }
  }

  if (to.meta.role === 'admin' && auth.user.value?.role !== 'admin') {
    return '/app/dashboard'
  }

  if (to.meta.role === 'user' && auth.user.value?.role === 'admin') {
    return '/admin'
  }

  if (
    to.meta.role === 'user' &&
    auth.user.value?.role === 'user' &&
    auth.profile.value.onboarding_completed === false &&
    to.name !== 'profile'
  ) {
    return {
      path: '/app/profile',
      query: { redirect: to.fullPath, onboarding: '1' },
    }
  }

  return true
}

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'root',
      component: AuthView,
    },
    {
      path: '/auth/login',
      name: 'login',
      component: AuthView,
      meta: { guestOnly: true },
    },
    {
      path: '/auth/register',
      name: 'register',
      component: AuthView,
      meta: { guestOnly: true },
    },
    {
      path: '/app',
      component: UserAppLayout,
      meta: { requiresAuth: true, role: 'user' },
      children: [
        {
          path: '',
          redirect: '/app/dashboard',
        },
        {
          path: 'dashboard',
          name: 'dashboard',
          component: DashboardView,
        },
        {
          path: 'history',
          name: 'history',
          component: HistoryView,
        },
        {
          path: 'history/:logId',
          name: 'food-detail',
          component: FoodLogDetailView,
        },
        {
          path: 'nutrition-search',
          name: 'nutrition',
          component: FoodAnalysisView,
        },
        {
          path: 'recommendations',
          name: 'recommendations',
          component: RecommendationsView,
        },
        {
          path: 'profile',
          name: 'profile',
          component: ProfileView,
        },
      ],
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminDashboardView,
      meta: { requiresAuth: true, role: 'admin' },
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  await auth.bootstrap()
  return routeForAuthenticatedUser(to)
})
