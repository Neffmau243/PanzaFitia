<script setup lang="ts">
import { computed, reactive, shallowRef } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import AppIcon from '@/components/ui/AppIcon.vue'
import { useAuthStore } from '@/stores/authStore'
import { getApiErrorMessage } from '@/utils/apiErrorMessages'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const form = reactive({
  fullName: '',
  email: '',
  password: '',
})

const localError = shallowRef<string | null>(null)

const isRegister = computed(() => route.name === 'register')
const title = computed(() => (isRegister.value ? 'Crea tu cuenta de Panza' : 'Bienvenido de nuevo a Panza'))
const subtitle = computed(() =>
  isRegister.value
    ? 'Empieza con tu línea base nutricional y conecta el análisis con el backend.'
    : 'Inicia sesión para continuar con tu panel nutricional.',
)

async function submitAuth() {
  localError.value = null

  try {
    if (isRegister.value) {
      await auth.register({
        email: form.email,
        password: form.password,
        fullName: form.fullName,
      })
    } else {
      await auth.login({
        email: form.email,
        password: form.password,
      })
    }

    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : auth.homePathForRole()
    await router.replace(redirect)
  } catch (error) {
    localError.value = getApiErrorMessage(error)
  }
}
</script>

<template>
  <main class="auth-view">
    <section class="auth-view__brand">
      <div class="auth-view__logo">Panza</div>
      <h1>Nutrición precisa que empieza con la sesión correcta.</h1>
      <p>
        El frontend inicia en autenticación, conserva estable la experiencia del usuario y separa
        las rutas de administración del panel principal.
      </p>

      <div class="auth-view__preview card">
        <div>
          <span class="auth-view__pulse" />
          <strong>Panel diario</strong>
          <small>Ruta protegida</small>
        </div>
        <div class="auth-view__meter">
          <span />
        </div>
        <dl>
          <div>
            <dt>Sesión</dt>
            <dd>Token bearer</dd>
          </div>
          <div>
            <dt>Rol</dt>
            <dd>Usuario/Admin</dd>
          </div>
        </dl>
      </div>
    </section>

    <section class="auth-view__panel card" aria-labelledby="auth-title">
      <div class="auth-view__panel-header">
        <span>
          <AppIcon name="lock" />
        </span>
        <div>
          <h2 id="auth-title">{{ title }}</h2>
          <p>{{ subtitle }}</p>
        </div>
      </div>

      <form class="auth-view__form" @submit.prevent="submitAuth">
        <label v-if="isRegister">
          <span>Nombre completo</span>
          <input v-model="form.fullName" autocomplete="name" required type="text" />
        </label>

        <label>
          <span>Correo electrónico</span>
          <input v-model="form.email" autocomplete="email" required type="email" />
        </label>

        <label>
          <span>Contraseña</span>
          <input
            v-model="form.password"
            autocomplete="current-password"
            minlength="8"
            required
            type="password"
          />
        </label>

        <p v-if="localError || auth.authError.value" class="auth-view__error" role="alert">
          {{ localError ?? auth.authError.value }}
        </p>

        <button class="primary-action auth-view__submit" :disabled="auth.isLoading.value" type="submit">
          <AppIcon :name="isRegister ? 'person_add' : 'login'" />
          {{ isRegister ? 'Crear cuenta' : 'Iniciar sesión' }}
        </button>
      </form>

      <p class="auth-view__switch">
        <template v-if="isRegister">
          ¿Ya tienes una cuenta?
          <RouterLink to="/auth/login">Inicia sesión</RouterLink>
        </template>
        <template v-else>
          ¿Nuevo en Panza?
          <RouterLink to="/auth/register">Crea una cuenta</RouterLink>
        </template>
      </p>
    </section>
  </main>
</template>

<style scoped>
.auth-view {
  align-items: center;
  display: grid;
  gap: var(--space-9);
  grid-template-columns: minmax(480px, 0.95fr) minmax(420px, 520px);
  min-height: 100vh;
  padding: var(--space-9);
}

.auth-view__brand {
  display: grid;
  gap: var(--space-6);
}

.auth-view__logo {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 52px;
  font-weight: 700;
  line-height: 1;
}

.auth-view__brand h1 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 54px;
  font-weight: 700;
  letter-spacing: 0;
  line-height: 62px;
  max-width: 760px;
}

.auth-view__brand p {
  color: var(--color-text-muted);
  font-size: 19px;
  line-height: 31px;
  max-width: 650px;
}

.auth-view__preview {
  display: grid;
  gap: var(--space-6);
  max-width: 560px;
  padding: var(--space-7);
}

.auth-view__preview > div:first-child {
  align-items: center;
  display: grid;
  gap: var(--space-2) var(--space-4);
  grid-template-columns: 18px 1fr;
}

.auth-view__pulse {
  background: var(--color-orange);
  border-radius: 999px;
  box-shadow: 0 0 0 8px rgba(254, 95, 0, 0.12);
  display: block;
  height: 14px;
  width: 14px;
}

.auth-view__preview strong {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 24px;
}

.auth-view__preview small {
  color: var(--color-text-muted);
  grid-column: 2;
}

.auth-view__meter {
  background: rgba(4, 10, 24, 0.1);
  border-radius: 999px;
  height: 13px;
  overflow: hidden;
}

.auth-view__meter span {
  background: var(--color-orange);
  display: block;
  height: 100%;
  width: 68%;
}

.auth-view__preview dl {
  display: grid;
  gap: var(--space-4);
  grid-template-columns: repeat(2, 1fr);
}

.auth-view__preview dt {
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.auth-view__preview dd {
  color: var(--color-primary);
  font-weight: 700;
  margin-top: var(--space-1);
}

.auth-view__panel {
  padding: var(--space-8);
}

.auth-view__panel-header {
  display: flex;
  gap: var(--space-4);
  margin-bottom: var(--space-7);
}

.auth-view__panel-header > span {
  align-items: center;
  background: var(--color-primary);
  border-radius: var(--radius-lg);
  color: #ffffff;
  display: flex;
  flex: 0 0 52px;
  height: 52px;
  justify-content: center;
}

.auth-view__panel h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 32px;
  line-height: 40px;
}

.auth-view__panel p {
  color: var(--color-text-muted);
  margin-top: var(--space-1);
}

.auth-view__form {
  display: grid;
  gap: var(--space-5);
}

.auth-view__form label {
  display: grid;
  gap: var(--space-2);
}

.auth-view__form label span {
  color: var(--color-primary);
  font-weight: 700;
}

.auth-view__form input {
  background: var(--color-background);
  border: 1px solid rgba(118, 119, 125, 0.32);
  border-radius: var(--radius-lg);
  color: var(--color-primary);
  min-height: 56px;
  outline: 0;
  padding: 0 var(--space-4);
  transition:
    border-color 180ms ease,
    box-shadow 180ms ease;
}

.auth-view__form input:focus {
  border-color: var(--color-orange);
  box-shadow: 0 0 0 4px rgba(254, 95, 0, 0.12);
}

.auth-view__error {
  background: var(--color-orange-soft);
  border-radius: var(--radius-lg);
  color: var(--color-orange-dark) !important;
  padding: var(--space-3) var(--space-4);
}

.auth-view__submit {
  width: 100%;
}

.auth-view__switch {
  color: var(--color-text-muted);
  margin-top: var(--space-6);
  text-align: center;
}

.auth-view__switch a {
  color: var(--color-orange-dark);
  font-weight: 700;
}

@media (max-width: 1080px) {
  .auth-view {
    align-items: start;
    gap: var(--space-6);
    grid-template-columns: 1fr;
    padding: var(--space-7);
  }

  .auth-view__brand h1,
  .auth-view__brand p,
  .auth-view__preview {
    max-width: 760px;
  }
}

@media (max-width: 640px) {
  .auth-view {
    gap: var(--space-5);
    min-height: 100dvh;
    padding: var(--space-4);
  }

  .auth-view__brand {
    gap: var(--space-4);
  }

  .auth-view__logo {
    font-size: 40px;
  }

  .auth-view__brand h1 {
    font-size: 34px;
    line-height: 42px;
  }

  .auth-view__brand p {
    font-size: 16px;
    line-height: 26px;
  }

  .auth-view__preview {
    display: none;
  }

  .auth-view__panel {
    padding: var(--space-5);
  }

  .auth-view__panel-header {
    gap: var(--space-3);
    margin-bottom: var(--space-5);
  }

  .auth-view__panel-header > span {
    flex-basis: 48px;
    height: 48px;
  }

  .auth-view__panel h2 {
    font-size: 27px;
    line-height: 34px;
  }

}
</style>
