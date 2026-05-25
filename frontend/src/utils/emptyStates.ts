import type {
  DailySummaryDTO,
  RecommendationResponseDTO,
  UserProfileDTO,
} from '@/contracts/panzaBackend'

export function createEmptyProfile(userId = 0): UserProfileDTO {
  return {
    id: null,
    user_id: userId,
    height_cm: null,
    weight_kg: null,
    age: null,
    sex: null,
    goal: 'maintain',
    activity_level: null,
    body_fat_percentage: null,
    bmr: null,
    tdee: null,
    daily_calorie_goal: null,
    daily_protein_goal_g: null,
    daily_carbs_goal_g: null,
    daily_fat_goal_g: null,
    daily_water_goal_ml: null,
    onboarding_completed: false,
    missing_onboarding_fields: [
      'height_cm',
      'weight_kg',
      'age',
      'sex',
      'activity_level',
    ],
    profile_photo_url: null,
    body_photo_url: null,
    updated_at: null,
  }
}

export function createEmptyDailySummary(): DailySummaryDTO {
  return {
    date: new Date().toISOString().slice(0, 10),
    calories: 0,
    protein_g: 0,
    carbs_g: 0,
    fat_g: 0,
    entries: 0,
    goals_ready: false,
    missing_profile_fields: [],
    goals_message: 'Completa tu perfil para calcular tus metas diarias.',
    goals: null,
    progress: null,
  }
}

export function createEmptyRecommendations(): RecommendationResponseDTO {
  return {
    generated_for_date: new Date().toISOString().slice(0, 10),
    source: 'rules',
    items: [],
  }
}
