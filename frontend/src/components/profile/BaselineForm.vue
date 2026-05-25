<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import type {
  ActivityLevel,
  Goal,
  Sex,
  UserProfileDTO,
  UserProfileUpdateDTO,
} from '@/contracts/panzaBackend'
import AppIcon from '@/components/ui/AppIcon.vue'

const props = withDefaults(
  defineProps<{
    profile: UserProfileDTO
    isSaving?: boolean
  }>(),
  {
    isSaving: false,
  },
)

const emit = defineEmits<{
  submit: [payload: UserProfileUpdateDTO]
}>()

const form = reactive({
  height_cm: 180,
  weight_kg: 75,
  age: 28,
  sex: '' as Sex | '',
  goal: 'maintain' as Goal,
  activity_level: 'moderately_active' as ActivityLevel,
})

const planMetrics = computed(() =>
  [
    {
      label: 'Calorías',
      value: props.profile.daily_calorie_goal
        ? `${props.profile.daily_calorie_goal.toLocaleString()} kcal`
        : null,
    },
    {
      label: 'Proteína',
      value: props.profile.daily_protein_goal_g
        ? `${Math.round(props.profile.daily_protein_goal_g)} g`
        : null,
    },
    {
      label: 'Carbohidratos',
      value: props.profile.daily_carbs_goal_g
        ? `${Math.round(props.profile.daily_carbs_goal_g)} g`
        : null,
    },
    {
      label: 'Grasas',
      value: props.profile.daily_fat_goal_g ? `${Math.round(props.profile.daily_fat_goal_g)} g` : null,
    },
  ].filter((metric): metric is { label: string; value: string } => Boolean(metric.value)),
)

function syncForm(profile: UserProfileDTO) {
  form.height_cm = profile.height_cm ?? 180
  form.weight_kg = profile.weight_kg ?? 75
  form.age = profile.age ?? 28
  form.sex = profile.sex ?? ''
  form.goal = profile.goal ?? 'maintain'
  form.activity_level = profile.activity_level ?? 'moderately_active'
}

function submitForm() {
  emit('submit', {
    height_cm: form.height_cm,
    weight_kg: form.weight_kg,
    age: form.age,
    sex: form.sex ? (form.sex as Sex) : undefined,
    goal: form.goal as Goal,
    activity_level: form.activity_level as ActivityLevel,
  })
}

watch(() => props.profile, syncForm, { immediate: true })
</script>

<template>
  <section class="card baseline-form" aria-labelledby="baseline-title">
    <div class="baseline-form__intro">
      <h1 id="baseline-title">Definamos tu línea base</h1>
      <p>Las medidas precisas ayudan a que tu plan nutricional se ajuste mejor a tus metas.</p>
    </div>

    <form @submit.prevent="submitForm">
      <div class="baseline-form__grid">
        <label>
          <span>Estatura (cm)</span>
          <div class="baseline-form__field">
            <input v-model.number="form.height_cm" min="80" max="260" type="number" />
            <em>cm</em>
          </div>
        </label>

        <label>
          <span>Peso (kg)</span>
          <div class="baseline-form__field">
            <input v-model.number="form.weight_kg" min="25" max="400" step="0.1" type="number" />
            <em>kg</em>
          </div>
        </label>

        <label>
          <span>Edad</span>
          <div class="baseline-form__field">
            <input v-model.number="form.age" min="13" max="120" type="number" />
          </div>
        </label>

        <label>
          <span>Sexo biológico</span>
          <div class="baseline-form__field baseline-form__select">
            <select v-model="form.sex">
              <option value="">Selecciona sexo</option>
              <option value="male">Masculino</option>
              <option value="female">Femenino</option>
              <option value="other">Otro</option>
            </select>
            <AppIcon name="keyboard_arrow_down" />
          </div>
        </label>

        <label>
          <span>Meta</span>
          <div class="baseline-form__field baseline-form__select">
            <select v-model="form.goal">
              <option value="lose_fat">Perder grasa</option>
              <option value="gain_muscle">Ganar músculo</option>
              <option value="maintain">Mantener</option>
            </select>
            <AppIcon name="keyboard_arrow_down" />
          </div>
        </label>

        <label>
          <span>Nivel de actividad</span>
          <div class="baseline-form__field baseline-form__select">
            <select v-model="form.activity_level">
              <option value="sedentary">Sedentario</option>
              <option value="lightly_active">Ligeramente activo</option>
              <option value="moderately_active">Moderadamente activo</option>
              <option value="very_active">Muy activo</option>
              <option value="athlete">Atleta</option>
            </select>
            <AppIcon name="keyboard_arrow_down" />
          </div>
        </label>
      </div>

      <aside class="baseline-form__note">
        <AppIcon name="info" />
        <p>
          <strong>Por qué lo pedimos:</strong> los factores biológicos influyen en la tasa
          metabólica basal (BMR), el gasto diario y la distribución de macros.
        </p>
      </aside>

      <section v-if="planMetrics.length" class="baseline-form__plan" aria-labelledby="plan-title">
        <h2 id="plan-title">Plan nutricional calculado</h2>
        <dl>
          <div v-for="metric in planMetrics" :key="metric.label">
            <dt>{{ metric.label }}</dt>
            <dd>{{ metric.value }}</dd>
          </div>
        </dl>
      </section>

      <div class="baseline-form__actions">
        <button class="primary-action" type="submit" :disabled="isSaving">
          {{ isSaving ? 'Guardando...' : 'Guardar y actualizar plan' }}
          <AppIcon name="arrow_forward" />
        </button>
      </div>
    </form>
  </section>
</template>

<style scoped>
.baseline-form {
  min-height: 814px;
  padding: var(--space-9);
}

.baseline-form__intro {
  margin-bottom: var(--space-7);
}

.baseline-form__intro h1 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 40px;
  font-weight: 700;
  line-height: 48px;
}

.baseline-form__intro p {
  color: var(--color-text);
  font-size: 19px;
  margin-top: var(--space-2);
}

.baseline-form__grid {
  display: grid;
  gap: var(--space-7) var(--space-6);
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.baseline-form label {
  display: grid;
  gap: var(--space-2);
}

.baseline-form label > span {
  color: var(--color-primary);
  font-size: 16px;
  font-weight: 700;
}

.baseline-form__field {
  align-items: center;
  background: var(--color-background);
  border: 1px solid rgba(118, 119, 125, 0.32);
  border-radius: var(--radius-lg);
  display: flex;
  min-height: 64px;
  padding: 0 var(--space-5);
  transition:
    border-color 180ms ease,
    box-shadow 180ms ease;
}

.baseline-form__field:focus-within {
  border-color: var(--color-orange);
  box-shadow: 0 0 0 4px rgba(254, 95, 0, 0.12);
}

.baseline-form input,
.baseline-form select {
  background: transparent;
  border: 0;
  color: var(--color-text);
  flex: 1;
  font-size: 18px;
  min-width: 0;
  outline: 0;
}

.baseline-form select {
  appearance: none;
  cursor: pointer;
}

.baseline-form em {
  color: var(--color-text);
  font-style: normal;
}

.baseline-form__select {
  padding-right: var(--space-4);
}

.baseline-form__note {
  align-items: flex-start;
  background: rgba(224, 242, 242, 0.55);
  border: 1px solid rgba(0, 128, 128, 0.15);
  border-radius: var(--radius-lg);
  color: var(--color-teal);
  display: flex;
  gap: var(--space-4);
  margin-top: var(--space-7);
  padding: var(--space-5);
}

.baseline-form__note p {
  font-size: 17px;
  line-height: 25px;
}

.baseline-form__plan {
  background: var(--color-surface-soft);
  border: 1px solid rgba(26, 33, 48, 0.08);
  border-radius: var(--radius-lg);
  margin-top: var(--space-5);
  padding: var(--space-5);
}

.baseline-form__plan h2 {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 22px;
  line-height: 30px;
}

.baseline-form__plan dl {
  display: grid;
  gap: var(--space-4);
  grid-template-columns: repeat(4, minmax(0, 1fr));
  margin-top: var(--space-4);
}

.baseline-form__plan dt {
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.baseline-form__plan dd {
  color: var(--color-primary);
  font-family: var(--font-display);
  font-size: 22px;
  font-weight: 700;
  margin-top: var(--space-1);
}

.baseline-form__actions {
  display: flex;
  justify-content: flex-end;
  margin-top: var(--space-7);
}

.baseline-form .primary-action {
  background: var(--color-orange-dark);
  box-shadow: 0 10px 24px rgba(166, 59, 0, 0.22);
  min-width: 236px;
}

@media (max-width: 900px) {
  .baseline-form {
    min-height: 0;
    padding: var(--space-7);
  }

  .baseline-form__plan dl {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 680px) {
  .baseline-form {
    padding: var(--space-5);
  }

  .baseline-form__intro {
    margin-bottom: var(--space-5);
  }

  .baseline-form__intro h1 {
    font-size: 30px;
    line-height: 38px;
  }

  .baseline-form__intro p {
    font-size: 16px;
  }

  .baseline-form__grid {
    gap: var(--space-4);
    grid-template-columns: 1fr;
  }

  .baseline-form__field {
    min-height: 56px;
    padding-inline: var(--space-4);
  }

  .baseline-form input,
  .baseline-form select {
    font-size: 16px;
  }

  .baseline-form__note {
    gap: var(--space-3);
    margin-top: var(--space-5);
    padding: var(--space-4);
  }

  .baseline-form__note p {
    font-size: 15px;
    line-height: 24px;
  }

  .baseline-form__plan dl {
    grid-template-columns: 1fr;
  }

  .baseline-form__actions {
    display: grid;
    gap: var(--space-3);
    margin-top: var(--space-6);
  }

  .baseline-form .primary-action {
    justify-content: center;
    width: 100%;
  }
}
</style>
