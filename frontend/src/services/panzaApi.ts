import {
  API_ROUTES,
  type ActivityCategoryDTO,
  type AdminFoodLogDTO,
  type AdminFoodLogsResponseDTO,
  type AdminStatsDTO,
  type AdminUserCreateDTO,
  type AdminUserDTO,
  type AdminUserProfileUpdateDTO,
  type AdminUserUpdateDTO,
  type AdminUsersResponseDTO,
  type BodyFatAnalysisDTO,
  type DailySummaryDTO,
  type FoodAnalysisFeedbackCreateDTO,
  type FoodAnalysisFeedbackResponseDTO,
  type FoodAnalysisResponseDTO,
  type FoodComponentsResponseDTO,
  type FoodHistoryResponseDTO,
  type FoodLogComponentCreateDTO,
  type FoodLogComponentUpdateDTO,
  type FoodLogDTO,
  type FoodLogUpdateDTO,
  type MessageResponse,
  type NutritionProviderStatusDTO,
  type NutritionSearchResponseDTO,
  type RecommendationHistoryResponseDTO,
  type RecommendationResponseDTO,
  type TokenResponseDTO,
  type ToggleUserResponse,
  type UserDTO,
  type UserProfileDTO,
  type UserProfileUpdateDTO,
} from '@/contracts/panzaBackend'
import { apiRequest, createImageFormData, sessionStorage } from '@/services/apiClient'

type PaginationQuery = {
  limit?: number
  offset?: number
}

type AuthCredentials = {
  email: string
  password: string
}

type RegisterPayload = AuthCredentials & {
  full_name: string
}

type AdminFoodLogQuery = PaginationQuery & {
  user_id?: number
  start?: string
  end?: string
}

async function saveAuthResponse(request: Promise<TokenResponseDTO>) {
  const response = await request
  sessionStorage.setFromTokenResponse(response)
  return response
}

export const panzaApi = {
  auth: {
    register(payload: RegisterPayload) {
      return saveAuthResponse(
        apiRequest<TokenResponseDTO>(API_ROUTES.auth.register, {
          method: 'POST',
          body: payload,
          skipAuth: true,
        }),
      )
    },

    login(payload: AuthCredentials) {
      return saveAuthResponse(
        apiRequest<TokenResponseDTO>(API_ROUTES.auth.login, {
          method: 'POST',
          body: payload,
          skipAuth: true,
        }),
      )
    },

    refresh(refreshToken: string) {
      return saveAuthResponse(
        apiRequest<TokenResponseDTO>(API_ROUTES.auth.refresh, {
          method: 'POST',
          body: { refresh_token: refreshToken },
          skipAuth: true,
        }),
      )
    },

    logout(refreshToken: string) {
      return apiRequest<MessageResponse>(API_ROUTES.auth.logout, {
        method: 'POST',
        body: { refresh_token: refreshToken },
        skipAuth: true,
      })
    },

    me() {
      return apiRequest<UserDTO>(API_ROUTES.auth.me)
    },
  },

  profile: {
    get() {
      return apiRequest<UserProfileDTO>(API_ROUTES.profile.self)
    },

    update(payload: UserProfileUpdateDTO) {
      return apiRequest<UserProfileDTO>(API_ROUTES.profile.self, {
        method: 'PUT',
        body: payload,
      })
    },

    uploadPhoto(file: File) {
      return apiRequest<UserProfileDTO>(API_ROUTES.profile.photo, {
        method: 'POST',
        body: createImageFormData(file),
      })
    },

    analyzeBodyFat(file: File) {
      return apiRequest<BodyFatAnalysisDTO>(API_ROUTES.profile.bodyFat, {
        method: 'POST',
        body: createImageFormData(file),
      })
    },
  },

  food: {
    analyze(file: File) {
      return apiRequest<FoodAnalysisResponseDTO>(API_ROUTES.food.analyze, {
        method: 'POST',
        body: createImageFormData(file),
      })
    },

    history(query: PaginationQuery = {}) {
      return apiRequest<FoodHistoryResponseDTO>(API_ROUTES.food.history, {
        query: {
          limit: query.limit ?? 20,
          offset: query.offset ?? 0,
        },
      })
    },

    todaySummary() {
      return apiRequest<DailySummaryDTO>(API_ROUTES.food.todaySummary)
    },

    get(logId: number) {
      return apiRequest<FoodLogDTO>(API_ROUTES.food.log(logId))
    },

    update(logId: number, payload: FoodLogUpdateDTO) {
      return apiRequest<FoodLogDTO>(API_ROUTES.food.log(logId), {
        method: 'PATCH',
        body: payload,
      })
    },

    delete(logId: number) {
      return apiRequest<MessageResponse>(API_ROUTES.food.log(logId), {
        method: 'DELETE',
      })
    },

    submitFeedback(logId: number, payload: FoodAnalysisFeedbackCreateDTO) {
      return apiRequest<FoodAnalysisFeedbackResponseDTO>(API_ROUTES.food.feedback(logId), {
        method: 'POST',
        body: payload,
      })
    },

    components(logId: number) {
      return apiRequest<FoodComponentsResponseDTO>(API_ROUTES.food.components(logId))
    },

    addComponent(logId: number, payload: FoodLogComponentCreateDTO) {
      return apiRequest<FoodLogDTO>(API_ROUTES.food.components(logId), {
        method: 'POST',
        body: payload,
      })
    },

    updateComponent(logId: number, componentId: number, payload: FoodLogComponentUpdateDTO) {
      return apiRequest<FoodLogDTO>(API_ROUTES.food.component(logId, componentId), {
        method: 'PATCH',
        body: payload,
      })
    },

    deleteComponent(logId: number, componentId: number) {
      return apiRequest<FoodLogDTO>(API_ROUTES.food.component(logId, componentId), {
        method: 'DELETE',
      })
    },
  },

  nutrition: {
    providers() {
      return apiRequest<NutritionProviderStatusDTO>(API_ROUTES.nutrition.providers)
    },

    search(query: string, category?: string) {
      return apiRequest<NutritionSearchResponseDTO>(API_ROUTES.nutrition.search, {
        query: { query, category },
      })
    },

    barcode(barcode: string) {
      return apiRequest<NutritionSearchResponseDTO['items'][number]>(
        API_ROUTES.nutrition.barcode(barcode),
      )
    },
  },

  recommendations: {
    categories() {
      return apiRequest<ActivityCategoryDTO[]>(API_ROUTES.recommendations.categories, {
        skipAuth: true,
      })
    },

    current() {
      return apiRequest<RecommendationResponseDTO>(API_ROUTES.recommendations.current)
    },

    regenerate() {
      return apiRequest<RecommendationResponseDTO>(API_ROUTES.recommendations.regenerate, {
        method: 'POST',
      })
    },

    history(query: PaginationQuery = {}) {
      return apiRequest<RecommendationHistoryResponseDTO>(API_ROUTES.recommendations.history, {
        query: {
          limit: query.limit ?? 20,
          offset: query.offset ?? 0,
        },
      })
    },
  },

  admin: {
    stats() {
      return apiRequest<AdminStatsDTO>(API_ROUTES.admin.stats)
    },

    users(query: PaginationQuery = {}) {
      return apiRequest<AdminUsersResponseDTO>(API_ROUTES.admin.users, {
        query: {
          limit: query.limit ?? 20,
          offset: query.offset ?? 0,
        },
      })
    },

    createUser(payload: AdminUserCreateDTO) {
      return apiRequest<AdminUserDTO>(API_ROUTES.admin.users, {
        method: 'POST',
        body: payload,
      })
    },

    user(userId: number) {
      return apiRequest<AdminUserDTO>(API_ROUTES.admin.user(userId))
    },

    updateUser(userId: number, payload: AdminUserUpdateDTO) {
      return apiRequest<AdminUserDTO>(API_ROUTES.admin.user(userId), {
        method: 'PUT',
        body: payload,
      })
    },

    updateUserProfile(userId: number, payload: AdminUserProfileUpdateDTO) {
      return apiRequest<AdminUserDTO>(API_ROUTES.admin.userProfile(userId), {
        method: 'PUT',
        body: payload,
      })
    },

    toggleUser(userId: number) {
      return apiRequest<ToggleUserResponse>(API_ROUTES.admin.toggleUser(userId), {
        method: 'PATCH',
      })
    },

    foodLogs(query: AdminFoodLogQuery = {}) {
      return apiRequest<AdminFoodLogsResponseDTO>(API_ROUTES.admin.foodLogs, {
        query: {
          limit: query.limit ?? 20,
          offset: query.offset ?? 0,
          user_id: query.user_id,
          start: query.start,
          end: query.end,
        },
      })
    },

    updateFoodLog(logId: number, payload: FoodLogUpdateDTO) {
      return apiRequest<AdminFoodLogDTO>(API_ROUTES.admin.foodLog(logId), {
        method: 'PATCH',
        body: payload,
      })
    },
  },
}
