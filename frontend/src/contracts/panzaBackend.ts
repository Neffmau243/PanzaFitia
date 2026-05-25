export const API_PREFIX = '/api/v1'

export const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000'

export const IMAGE_UPLOAD_FIELD = 'file'

export const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp'] as const

export type UserRole = 'admin' | 'user'
export type Sex = 'male' | 'female' | 'other'
export type Goal = 'lose_fat' | 'gain_muscle' | 'maintain'
export type ActivityLevel =
  | 'sedentary'
  | 'lightly_active'
  | 'moderately_active'
  | 'very_active'
  | 'athlete'
export type ConfidenceLevel = 'low' | 'medium' | 'high'
export type RecommendationSource = 'ai' | 'rules'

export type ApiError = {
  error: {
    code: string
    message: string
    details?: unknown
  }
}

export type PaginationMeta = {
  limit: number
  offset: number
  total: number | null
}

export type MessageResponse = {
  message: string
}

export type UserDTO = {
  id: number
  email: string
  full_name: string | null
  role: UserRole
  is_active: boolean
  created_at: string
}

export type TokenResponseDTO = {
  access_token: string
  refresh_token: string
  token_type: 'bearer'
  expires_in: number
  user: UserDTO
}

export type UserProfileDTO = {
  id: number | null
  user_id: number
  height_cm: number | null
  weight_kg: number | null
  age: number | null
  sex: Sex | null
  goal: Goal
  activity_level: ActivityLevel | null
  body_fat_percentage: number | null
  bmr: number | null
  tdee: number | null
  daily_calorie_goal: number | null
  daily_protein_goal_g: number | null
  daily_carbs_goal_g: number | null
  daily_fat_goal_g: number | null
  daily_water_goal_ml: number | null
  onboarding_completed: boolean
  missing_onboarding_fields: string[]
  profile_photo_url: string | null
  body_photo_url: string | null
  updated_at: string | null
}

export type UserProfileUpdateDTO = {
  height_cm?: number
  weight_kg?: number
  age?: number
  sex?: Sex
  goal?: Goal
  activity_level?: ActivityLevel
  profile_photo_url?: string
}

export type BodyFatAnalysisDTO = {
  body_fat_percentage: number
  confidence_level: string
  visual_notes: string | null
  safety_note: string | null
  body_photo_url: string
  profile: UserProfileDTO
}

export type FoodLogComponentDTO = {
  id: number | null
  name: string
  lookup_name: string | null
  preparation: string | null
  category: string | null
  estimated_g: number | null
  estimated_g_min: number | null
  estimated_g_max: number | null
  calories: number
  protein_g: number
  carbs_g: number
  fat_g: number
  confidence_level: ConfidenceLevel
  source: string
  nutrition_food_item_id: number | null
  nutrition_source: string | null
  nutrition_source_id: string | null
  nutrition_lookup_status: string | null
  nutrition_match_name: string | null
  nutrition_attribution: string | null
  nutrition_source_url: string | null
  visual_evidence: string[]
  reasoning: string | null
  alternatives: Record<string, unknown>[]
  protein_type_confidence: string | null
  adjustment_options: Record<string, unknown>[]
}

export type FoodLogDTO = {
  id: number
  photo_url: string
  dish_name: string
  calories: number
  protein_g: number
  carbs_g: number
  fat_g: number
  estimated_weight_g: number | null
  portion_size: string | null
  portion_confidence: ConfidenceLevel | null
  calories_min: number | null
  calories_max: number | null
  confidence_level: ConfidenceLevel
  ai_model: string | null
  analyzed_at: string
  components: FoodLogComponentDTO[]
}

export type FoodLogUpdateDTO = {
  dish_name?: string
  calories?: number
  protein_g?: number
  carbs_g?: number
  fat_g?: number
  confidence_level?: ConfidenceLevel
}

export type FoodLogComponentCreateDTO = {
  name: string
  category?: string | null
  estimated_g?: number | null
  calories?: number | null
  protein_g?: number | null
  carbs_g?: number | null
  fat_g?: number | null
  confidence_level?: ConfidenceLevel
}

export type FoodLogComponentUpdateDTO = Partial<FoodLogComponentCreateDTO>

export type FoodAnalysisFeedbackCreateDTO = {
  correction_text: string
}

export type FoodAnalysisFeedbackDTO = {
  id: number
  food_log_id: number | null
  correction_text: string
  corrected_dish_name: string | null
  original_dish_name: string | null
  status: string
  learning_terms: string | null
  created_at: string
}

export type FoodAnalysisFeedbackResponseDTO = {
  log: FoodLogDTO
  feedback: FoodAnalysisFeedbackDTO
  message: string
}

export type FoodAnalysisResponseDTO = {
  result: {
    food_detected: boolean
    dish: string
    calories: number
    protein_g: number
    carbs_g: number
    fat_g: number
    estimated_weight_g: number | null
    portion_size: string | null
    portion_confidence: ConfidenceLevel | null
    calories_min: number | null
    calories_max: number | null
    confidence_level: ConfidenceLevel
    notes: string | null
    detected_items: string[]
    portion_assumption: string | null
    nutrition_warnings: string[]
    adjustment_options: Record<string, unknown>[]
    components: FoodLogComponentDTO[]
  }
  log: FoodLogDTO
}

export type FoodHistoryResponseDTO = {
  items: FoodLogDTO[]
  pagination: PaginationMeta
}

export type DailySummaryDTO = {
  date: string
  calories: number
  protein_g: number
  carbs_g: number
  fat_g: number
  entries: number
  goals_ready: boolean
  missing_profile_fields: string[]
  goals_message: string | null
  goals: {
    calories: number | null
    protein_g: number | null
    carbs_g: number | null
    fat_g: number | null
    bmr: number | null
    tdee: number | null
  } | null
  progress: {
    calories_pct: number | null
    protein_pct: number | null
    carbs_pct: number | null
    fat_pct: number | null
    remaining_calories: number | null
  } | null
}

export type FoodComponentsResponseDTO = {
  items: FoodLogComponentDTO[]
}

export type NutritionFoodItemDTO = {
  id: number | null
  source: string
  source_id: string
  normalized_name: string
  display_name: string
  category: string | null
  brand_name: string | null
  calories_per_100g: number
  protein_g_per_100g: number
  carbs_g_per_100g: number
  fat_g_per_100g: number
  attribution: string | null
  source_url: string | null
  last_synced_at: string | null
}

export type NutritionProviderStatusDTO = {
  providers: Record<string, unknown>
}

export type NutritionSearchResponseDTO = {
  items: NutritionFoodItemDTO[]
}

export type ActivityCategoryDTO = {
  id: number
  code: string
  name: string
  description: string | null
  target_goal: string | null
  sort_order: number
}

export type RecommendationResponseDTO = {
  generated_for_date: string
  source: RecommendationSource
  items: {
    activity_name: string
    category: string | null
    duration_minutes: number
    intensity: string | null
    reason: string
  }[]
}

export type RecommendationHistoryResponseDTO = {
  items: {
    id: number
    activity_name: string
    duration_minutes: number
    intensity: string | null
    reason: string
    source: string
    category: ActivityCategoryDTO | null
    created_at: string
  }[]
  pagination: PaginationMeta
}

export type AdminStatsDTO = {
  total_users: number
  active_users: number
  food_analyses_today: number
  food_analyses_this_week: number
  food_analyses_this_month: number
  top_dishes: { dish_name: string; total: number }[]
  registrations_by_day: { date: string; total: number }[]
}

export type AdminUserDTO = {
  user: UserDTO
  profile: UserProfileDTO | null
}

export type AdminUsersResponseDTO = {
  items: AdminUserDTO[]
  pagination: PaginationMeta
}

export type AdminUserCreateDTO = {
  email: string
  password: string
  full_name: string
  role: UserRole
  is_active: boolean
}

export type AdminUserUpdateDTO = Partial<AdminUserCreateDTO>

export type AdminUserProfileUpdateDTO = UserProfileUpdateDTO & {
  body_fat_percentage?: number
  body_photo_url?: string
}

export type AdminFoodLogDTO = FoodLogDTO & {
  user_id: number
  user_email: string | null
  created_at: string
}

export type AdminFoodLogsResponseDTO = {
  items: AdminFoodLogDTO[]
  pagination: PaginationMeta
}

export type ToggleUserResponse = {
  user_id: number
  is_active: boolean
}

export const API_ROUTES = {
  system: {
    root: '/',
    health: '/health',
    openapi: '/openapi.json',
  },
  auth: {
    register: `${API_PREFIX}/auth/register`,
    login: `${API_PREFIX}/auth/login`,
    refresh: `${API_PREFIX}/auth/refresh`,
    logout: `${API_PREFIX}/auth/logout`,
    me: `${API_PREFIX}/auth/me`,
  },
  profile: {
    self: `${API_PREFIX}/profile`,
    photo: `${API_PREFIX}/profile/photo`,
    bodyFat: `${API_PREFIX}/profile/body-fat`,
  },
  food: {
    analyze: `${API_PREFIX}/food/analyze`,
    history: `${API_PREFIX}/food/history`,
    todaySummary: `${API_PREFIX}/food/summary/today`,
    log: (logId: number) => `${API_PREFIX}/food/${logId}`,
    feedback: (logId: number) => `${API_PREFIX}/food/${logId}/feedback`,
    components: (logId: number) => `${API_PREFIX}/food/${logId}/components`,
    component: (logId: number, componentId: number) =>
      `${API_PREFIX}/food/${logId}/components/${componentId}`,
  },
  nutrition: {
    providers: `${API_PREFIX}/nutrition/providers`,
    search: `${API_PREFIX}/nutrition/search`,
    barcode: (barcode: string) => `${API_PREFIX}/nutrition/barcode/${barcode}`,
  },
  recommendations: {
    categories: `${API_PREFIX}/recommendations/categories`,
    current: `${API_PREFIX}/recommendations`,
    regenerate: `${API_PREFIX}/recommendations/regenerate`,
    history: `${API_PREFIX}/recommendations/history`,
  },
  admin: {
    stats: `${API_PREFIX}/admin/stats`,
    users: `${API_PREFIX}/admin/users`,
    user: (userId: number) => `${API_PREFIX}/admin/users/${userId}`,
    userProfile: (userId: number) => `${API_PREFIX}/admin/users/${userId}/profile`,
    toggleUser: (userId: number) => `${API_PREFIX}/admin/users/${userId}/toggle-active`,
    foodLogs: `${API_PREFIX}/admin/food-logs`,
    foodLog: (logId: number) => `${API_PREFIX}/admin/food-logs/${logId}`,
  },
} as const
