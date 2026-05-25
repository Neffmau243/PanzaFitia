# Guia Frontend - Contrato Backend Panza

Fecha de mapeo: 2026-05-23

Esta guia resume las rutas actuales del backend y el contrato que debe respetar el frontend para no romper los flujos. La fuente tecnica final sigue siendo `GET /openapi.json`; este documento es el mapa funcional para pantallas, hooks/services y stores.

## Base

```txt
Base URL local: http://127.0.0.1:8000
API prefix: /api/v1
```

Headers:

```http
Content-Type: application/json
Authorization: Bearer <access_token>
```

Uploads:

```txt
multipart/form-data
field: file
allowed: image/jpeg, image/png, image/webp
```

## Errores

Todos los errores controlados tienen esta forma:

```ts
type ApiError = {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
};
```

Codes importantes:

| Status | code | Accion UI |
|---:|---|---|
| 401 | `invalid_credentials` | Intentar refresh o cerrar sesion. |
| 403 | `user_disabled` | Cerrar sesion y mostrar cuenta deshabilitada. |
| 403 | `admin_required` | Ocultar/bloquear admin. |
| 404 | `food_log_not_found` | Quitar item local o mostrar no encontrado. |
| 404 | `food_log_component_not_found` | Refrescar detalle del food log. |
| 404 | `hydration_log_not_found` | Refrescar historial de hidratacion. |
| 409 | `email_already_registered` | Mostrar email ya registrado. |
| 415 | `unsupported_image_type` | Pedir JPG, PNG o WEBP. |
| 422 | `validation_error` | Mostrar validaciones de formulario. |
| 503 | `cloudinary_not_configured` | Upload no disponible en backend. |
| 503 | `groq_not_configured` | IA no disponible en backend. |

## Enums

```ts
type UserRole = "admin" | "user";
type Sex = "male" | "female" | "other";
type Goal = "lose_fat" | "gain_muscle" | "maintain";
type ActivityLevel =
  | "sedentary"
  | "lightly_active"
  | "moderately_active"
  | "very_active"
  | "athlete";
type ConfidenceLevel = "low" | "medium" | "high";
type RecommendationSource = "ai" | "rules";
```

## Tipos Compartidos

```ts
type PaginationMeta = {
  limit: number;
  offset: number;
  total: number | null;
};

type MessageResponse = {
  message: string;
};

type UserDTO = {
  id: number;
  email: string;
  full_name: string | null;
  role: UserRole;
  is_active: boolean;
  created_at: string;
};

type TokenResponseDTO = {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
  expires_in: number;
  user: UserDTO;
};
```

## Perfil

```ts
type UserProfileDTO = {
  id: number | null;
  user_id: number;
  height_cm: number | null;
  weight_kg: number | null;
  age: number | null;
  sex: Sex | null;
  goal: Goal;
  activity_level: ActivityLevel | null;
  body_fat_percentage: number | null;
  bmr: number | null;
  tdee: number | null;
  daily_calorie_goal: number | null;
  daily_protein_goal_g: number | null;
  daily_carbs_goal_g: number | null;
  daily_fat_goal_g: number | null;
  daily_water_goal_ml: number | null;
  onboarding_completed: boolean;
  missing_onboarding_fields: string[];
  profile_photo_url: string | null;
  body_photo_url: string | null;
  updated_at: string | null;
};

type UserProfileUpdateDTO = {
  height_cm?: number;       // 80..260
  weight_kg?: number;       // 25..400
  age?: number;             // 13..120
  sex?: Sex;
  goal?: Goal;
  activity_level?: ActivityLevel;
  profile_photo_url?: string;
};
```

Contrato:

- `daily_water_goal_ml` se calcula con `weight_kg` y ajuste por `activity_level`.
- `onboarding_completed` requiere `height_cm`, `weight_kg`, `age`, `sex`, `goal`, `activity_level`.
- Si faltan datos, `bmr`, `tdee`, metas de macros o agua pueden venir `null`.

## Food

```ts
type FoodLogComponentDTO = {
  id: number | null;
  name: string;
  category: string | null;
  estimated_g: number | null;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  confidence_level: ConfidenceLevel;
  source: string;
  nutrition_food_item_id: number | null;
  nutrition_source: string | null;
  nutrition_source_id: string | null;
  adjustment_options: Record<string, unknown>[];
};

type FoodLogDTO = {
  id: number;
  photo_url: string;
  dish_name: string;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  estimated_weight_g: number | null;
  portion_size: string | null;
  portion_confidence: ConfidenceLevel | null;
  calories_min: number | null;
  calories_max: number | null;
  confidence_level: ConfidenceLevel;
  ai_model: string | null;
  analyzed_at: string;
  components: FoodLogComponentDTO[];
};

type FoodLogUpdateDTO = {
  dish_name?: string;
  calories?: number;
  protein_g?: number;
  carbs_g?: number;
  fat_g?: number;
  confidence_level?: ConfidenceLevel;
};

type FoodLogComponentCreateDTO = {
  name: string;
  category?: string | null;
  estimated_g?: number | null;
  calories?: number | null;
  protein_g?: number | null;
  carbs_g?: number | null;
  fat_g?: number | null;
  confidence_level?: ConfidenceLevel;
};

type FoodLogComponentUpdateDTO = Partial<FoodLogComponentCreateDTO>;
```

## Hidratacion

```ts
type HydrationLogDTO = {
  id: number;
  amount_ml: number;
  logged_at: string;
  note: string | null;
  created_at: string;
};

type HydrationLogCreateDTO = {
  amount_ml: number;      // 1..5000
  logged_at?: string | null;
  note?: string | null;   // max 160
};

type HydrationLogUpdateDTO = Partial<HydrationLogCreateDTO>;

type HydrationHistoryResponseDTO = {
  items: HydrationLogDTO[];
  pagination: PaginationMeta;
};

type HydrationSummaryDTO = {
  date: string;
  consumed_ml: number;
  goal_ml: number | null;
  remaining_ml: number | null;
  progress_pct: number | null;
  entries: number;
  goals_ready: boolean;
  missing_profile_fields: string[];
  goals_message: string | null;
};
```

Contrato:

- `goal_ml` depende de `profile.daily_water_goal_ml`.
- Si no hay perfil, `missing_profile_fields` puede ser `["profile"]`.
- Si falta peso, puede ser `["weight_kg"]`.
- El frontend no debe romper si `goal_ml`, `remaining_ml` o `progress_pct` vienen `null`.

## Nutricion

```ts
type NutritionFoodItemDTO = {
  id: number | null;
  source: string;
  source_id: string;
  normalized_name: string;
  display_name: string;
  category: string | null;
  brand_name: string | null;
  calories_per_100g: number;
  protein_g_per_100g: number;
  carbs_g_per_100g: number;
  fat_g_per_100g: number;
  attribution: string | null;
  source_url: string | null;
  last_synced_at: string | null;
};

type NutritionSearchResponseDTO = {
  items: NutritionFoodItemDTO[];
};

type NutritionProviderStatusDTO = {
  providers: Record<string, unknown>;
};
```

## Recomendaciones

```ts
type ActivityCategoryDTO = {
  id: number;
  code: string;
  name: string;
  description: string | null;
  target_goal: string | null;
  sort_order: number;
};

type RecommendationItemDTO = {
  activity_name: string;
  category: string | null;
  duration_minutes: number;
  intensity: string | null;
  reason: string;
};

type RecommendationResponseDTO = {
  generated_for_date: string;
  source: RecommendationSource;
  items: RecommendationItemDTO[];
};
```

## Rutas por Modulo

### Sistema

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| GET | `/` | no | nada | `{ message, docs }` |
| GET | `/health` | no | nada | `{ status, service, environment }` |
| GET | `/openapi.json` | no | nada | OpenAPI JSON |
| GET | `/docs` | no | nada | HTML Swagger |
| GET | `/redoc` | no | nada | HTML ReDoc |

### Auth

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| POST | `/api/v1/auth/register` | no | `{ email, password, full_name? }` | `TokenResponseDTO` |
| POST | `/api/v1/auth/login` | no | `{ email, password }` | `TokenResponseDTO` |
| POST | `/api/v1/auth/refresh` | no | `{ refresh_token }` | `TokenResponseDTO` |
| POST | `/api/v1/auth/logout` | no | `{ refresh_token }` | `MessageResponse` |
| GET | `/api/v1/auth/me` | bearer | nada | `UserDTO` |

Despues de `register`, `login` o `refresh`, reemplazar tokens guardados.

### Profile

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| GET | `/api/v1/profile` | bearer | nada | `UserProfileDTO` |
| PUT | `/api/v1/profile` | bearer | `UserProfileUpdateDTO` | `UserProfileDTO` |
| POST | `/api/v1/profile/photo` | bearer | `FormData(file)` | `UserProfileDTO` |
| POST | `/api/v1/profile/body-fat` | bearer | `FormData(file)` | `{ body_fat_percentage, confidence_level, visual_notes, safety_note, body_photo_url, profile }` |

### Food

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| POST | `/api/v1/food/analyze` | bearer | `FormData(file)` | `{ result, log }` |
| GET | `/api/v1/food/history?limit=20&offset=0` | bearer | query | `{ items, pagination }` |
| GET | `/api/v1/food/summary/today` | bearer | nada | resumen diario con `goals_ready`, `goals`, `progress` |
| PATCH | `/api/v1/food/{log_id}` | bearer | `FoodLogUpdateDTO` | `FoodLogDTO` |
| DELETE | `/api/v1/food/{log_id}` | bearer | nada | `MessageResponse` |

### Food Components

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| GET | `/api/v1/food/{log_id}/components` | bearer | nada | `{ items: FoodLogComponentDTO[] }` |
| POST | `/api/v1/food/{log_id}/components` | bearer | `FoodLogComponentCreateDTO` | `FoodLogDTO` recalculado |
| PATCH | `/api/v1/food/{log_id}/components/{component_id}` | bearer | `FoodLogComponentUpdateDTO` | `FoodLogDTO` recalculado |
| DELETE | `/api/v1/food/{log_id}/components/{component_id}` | bearer | nada | `FoodLogDTO` recalculado |

Regla UI: despues de agregar/editar/borrar componente, reemplazar el food log local con la respuesta.

### Hidratacion

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| POST | `/api/v1/hydration/logs` | bearer | `HydrationLogCreateDTO` | `HydrationLogDTO` |
| GET | `/api/v1/hydration/history?limit=20&offset=0` | bearer | query | `HydrationHistoryResponseDTO` |
| GET | `/api/v1/hydration/summary/today` | bearer | nada | `HydrationSummaryDTO` |
| PATCH | `/api/v1/hydration/logs/{log_id}` | bearer | `HydrationLogUpdateDTO` | `HydrationLogDTO` |
| DELETE | `/api/v1/hydration/logs/{log_id}` | bearer | nada | `MessageResponse` |

Ejemplo crear log:

```json
{
  "amount_ml": 500,
  "note": "Vaso de agua"
}
```

`logged_at` es opcional; si se omite, backend usa el momento actual.

### Nutricion

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| GET | `/api/v1/nutrition/providers` | bearer | nada | `NutritionProviderStatusDTO` |
| GET | `/api/v1/nutrition/search?query=lomo%20saltado&category=beef` | bearer | query | `NutritionSearchResponseDTO` |
| GET | `/api/v1/nutrition/barcode/{barcode}` | bearer | path | `NutritionFoodItemDTO` |

Si barcode no se encuentra, puede responder `display_name: "Unknown product"` y macros en cero.

### Recomendaciones

| Metodo | Ruta | Auth | Envia | Espera |
|---|---|---|---|---|
| GET | `/api/v1/recommendations/categories` | no | nada | `ActivityCategoryDTO[]` |
| GET | `/api/v1/recommendations` | bearer | nada | `RecommendationResponseDTO` |
| POST | `/api/v1/recommendations/regenerate` | bearer | nada | `RecommendationResponseDTO` |
| GET | `/api/v1/recommendations/history?limit=20&offset=0` | bearer | query | `{ items, pagination }` |

`source` puede ser `rules` si la IA no esta disponible.

### Admin

Todas las rutas admin requieren bearer con `user.role === "admin"`.

| Metodo | Ruta | Envia | Espera |
|---|---|---|---|
| GET | `/api/v1/admin/stats` | nada | stats de usuarios/comidas |
| GET | `/api/v1/admin/users?limit=20&offset=0` | query | `{ items, pagination }` |
| POST | `/api/v1/admin/users` | `{ email, password, full_name?, role, is_active }` | `{ user, profile }` |
| GET | `/api/v1/admin/users/{user_id}` | path | `{ user, profile }` |
| PUT | `/api/v1/admin/users/{user_id}` | campos parciales usuario | `{ user, profile }` |
| PUT | `/api/v1/admin/users/{user_id}/profile` | campos perfil admin | `{ user, profile }` |
| PATCH | `/api/v1/admin/users/{user_id}/toggle-active` | nada | `{ user_id, is_active }` |
| GET | `/api/v1/admin/food-logs` | `limit`, `offset`, `user_id?`, `start?`, `end?` | `{ items, pagination }` |
| PATCH | `/api/v1/admin/food-logs/{log_id}` | `FoodLogUpdateDTO` | admin food log |

## Flujos UI Recomendados

1. Bootstrap: `GET /auth/me`; si 401, `POST /auth/refresh`; si falla, logout local.
2. Onboarding: `GET /profile`; si `onboarding_completed=false`, pedir datos y enviar `PUT /profile`.
3. Dashboard diario: cargar `GET /food/summary/today`, `GET /hydration/summary/today` y `GET /recommendations`.
4. Analisis comida: `POST /food/analyze`, guardar `log.id`, abrir detalle.
5. Detalle comida: editar `FoodLogDTO` y componentes; siempre reemplazar estado por la respuesta del backend.
6. Hidratacion: crear logs rapidos con `POST /hydration/logs`, refrescar resumen del dia.
7. Nutricion: usar `/nutrition/search` para sugerencias y `/nutrition/barcode/{barcode}` para scanner.
8. Admin: mostrar solo si `user.role === "admin"`.

## Checklist de Integracion

- No usar emails `@panza.local`; Pydantic los rechaza por dominio reservado.
- En uploads, enviar `FormData` con key exacta `file`.
- No asumir que `goals`, `progress`, `goal_ml` o `progress_pct` existen; pueden ser `null`.
- Guardar IDs retornados: `user.id`, `foodLog.id`, `component.id`, `hydrationLog.id`.
- Usar `error.code`, no `message`, para logica.
- Mantener `limit <= 100`.
- Reemplazar ambos tokens despues de refresh.
- Ocultar admin si el rol no es `admin`.
