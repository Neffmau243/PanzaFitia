# Guia Frontend - Contrato del Backend Panza

Fecha de mapeo: 2026-05-22

Esta guia resume las rutas actuales del backend, que debe enviar el frontend, que debe esperar como respuesta y que contratos conviene respetar para no romper el flujo. La fuente tecnica final sigue siendo `GET /openapi.json`, pero este archivo sirve como mapa funcional para construir pantallas, services/hooks y stores.

## Base API

Base local sugerida:

```txt
http://127.0.0.1:8000
```

Prefijo de API:

```txt
/api/v1
```

Headers generales:

```http
Content-Type: application/json
Authorization: Bearer <access_token>
```

Para endpoints con imagen usar `multipart/form-data` y enviar exactamente el campo:

```txt
file
```

Tipos de imagen permitidos:

```txt
image/jpeg
image/png
image/webp
```

## Reglas de Integracion

- Guardar `access_token` y `refresh_token` despues de `register`, `login` o `refresh`.
- Enviar `Authorization: Bearer <access_token>` en todas las rutas privadas.
- Si llega `401 invalid_credentials`, limpiar sesion o intentar refresh si todavia hay refresh token.
- Si llega `403 admin_required`, ocultar o bloquear UI admin.
- Si llega `403 user_disabled`, cerrar sesion y mostrar cuenta deshabilitada.
- No depender de texto exacto de mensajes para logica de UI; usar `error.code`.
- Para paginacion usar `limit` y `offset`; `limit` maximo actual es `100`.
- Para fechas admin usar ISO date-time, por ejemplo `2026-05-01T00:00:00Z`.
- Los campos con `null` son validos cuando el backend aun no tiene datos calculados o externos.
- Las rutas de imagen pueden fallar si Cloudinary o Groq no estan configurados.

## Enums Compartidos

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

## Forma de Errores

Errores controlados:

```ts
type ApiError = {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
};
```

Errores importantes para frontend:

| Status | code | Uso frontend |
|---:|---|---|
| 401 | `invalid_credentials` | Token invalido o expirado. Intentar refresh o cerrar sesion. |
| 403 | `user_disabled` | Cuenta deshabilitada. Cerrar sesion. |
| 403 | `admin_required` | Usuario sin rol admin. Bloquear panel admin. |
| 409 | `email_already_registered` | Mostrar email ya registrado. |
| 404 | `user_not_found` | Recurso admin no existe. |
| 404 | `food_log_not_found` | Food log no existe o no pertenece al usuario. |
| 404 | `food_log_component_not_found` | Componente no existe en ese food log. |
| 413 | `image_too_large` | Imagen excede `MAX_IMAGE_SIZE_MB`. |
| 415 | `unsupported_image_type` | El archivo no es JPG, PNG o WEBP. |
| 422 | `validation_error` | Body/query/path invalido. Mostrar validaciones. |
| 500 | `database_error` | Error de base de datos. Mostrar error generico. |
| 503 | `cloudinary_not_configured` | Backend sin Cloudinary. |
| 503 | `groq_not_configured` | Backend sin Groq. |

## Tipos Base para Frontend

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
  onboarding_completed: boolean;
  missing_onboarding_fields: string[];
  profile_photo_url: string | null;
  body_photo_url: string | null;
  updated_at: string | null;
};

type UserProfileUpdateDTO = {
  height_cm?: number;        // 80..260
  weight_kg?: number;        // 25..400
  age?: number;              // 13..120
  sex?: Sex;
  goal?: Goal;
  activity_level?: ActivityLevel;
  profile_photo_url?: string;
};
```

## Food y Componentes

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
```

## Flujo Recomendado de App

1. App inicia.
2. Si hay `access_token`, llamar `GET /api/v1/auth/me`.
3. Si falla por `401`, llamar `POST /api/v1/auth/refresh`.
4. Si refresh falla, limpiar sesion.
5. Con sesion valida, cargar `GET /api/v1/profile`.
6. Si `profile.onboarding_completed` es `false`, mostrar onboarding de perfil.
7. Despues del onboarding, cargar `GET /api/v1/food/summary/today`.
8. En la pantalla de comida, usar `POST /api/v1/food/analyze` para analizar imagen.
9. Guardar `food_log.id` para navegar a detalle.
10. En detalle, usar componentes para ajustes finos de porcion/macros.
11. En recomendaciones, usar `GET /api/v1/recommendations`; usar `POST /regenerate` solo cuando el usuario pida regenerar.
12. Mostrar admin solo si `user.role === "admin"`.

## Rutas Publicas y Sistema

| Metodo | Ruta | Frontend envia | Frontend espera | Uso |
|---|---|---|---|---|
| GET | `/` | nada | `{ message, docs }` | Smoke test simple. |
| GET | `/health` | nada | `{ status, service, environment }` | Healthcheck. |
| GET | `/openapi.json` | nada | OpenAPI JSON | Fuente de contrato tecnico. |
| GET | `/docs` | nada | HTML | Swagger UI, no usar como API JSON. |
| GET | `/redoc` | nada | HTML | Documentacion visual. |

## Auth

### POST `/api/v1/auth/register`

Auth: no.

Request:

```json
{
  "email": "user@panza.app",
  "password": "Postman123!",
  "full_name": "Nombre Usuario"
}
```

Response `201`: `TokenResponseDTO`.

Frontend debe guardar:

```ts
access_token
refresh_token
user
```

### POST `/api/v1/auth/login`

Auth: no.

Request:

```json
{
  "email": "user@panza.app",
  "password": "Postman123!"
}
```

Response `200`: `TokenResponseDTO`.

### POST `/api/v1/auth/refresh`

Auth: no.

Request:

```json
{
  "refresh_token": "<refresh_token>"
}
```

Response `200`: `TokenResponseDTO`.

Nota: reemplazar ambos tokens guardados.

### POST `/api/v1/auth/logout`

Auth: no.

Request:

```json
{
  "refresh_token": "<refresh_token>"
}
```

Response:

```json
{
  "message": "Logged out."
}
```

### GET `/api/v1/auth/me`

Auth: bearer user/admin.

Response `200`: `UserDTO`.

Uso: validar sesion al recargar app.

## Profile

### GET `/api/v1/profile`

Auth: bearer user/admin.

Response `200`: `UserProfileDTO`.

Uso frontend:

- Mostrar perfil.
- Saber si onboarding esta completo.
- Leer metas calculadas: `bmr`, `tdee`, `daily_calorie_goal`, macros diarios.

### PUT `/api/v1/profile`

Auth: bearer user/admin.

Request:

```json
{
  "height_cm": 175,
  "weight_kg": 72.5,
  "age": 30,
  "sex": "other",
  "goal": "maintain",
  "activity_level": "moderately_active",
  "profile_photo_url": "https://example.com/profile.jpg"
}
```

Response `200`: `UserProfileDTO`.

Contrato de flujo:

- Si se envian `height_cm`, `weight_kg`, `age`, `sex`, `goal`, `activity_level`, el backend calcula `bmr`, `tdee` y metas diarias.
- Si falta alguno, `onboarding_completed` puede ser `false`.

### POST `/api/v1/profile/photo`

Auth: bearer user/admin.

Request: `multipart/form-data`

```txt
file=<jpg/png/webp>
```

Response `200`: `UserProfileDTO` con `profile_photo_url`.

### POST `/api/v1/profile/body-fat`

Auth: bearer user/admin.

Request: `multipart/form-data`

```txt
file=<jpg/png/webp>
```

Response:

```ts
type BodyFatAnalysisDTO = {
  body_fat_percentage: number;
  confidence_level: string;
  visual_notes: string | null;
  safety_note: string | null;
  body_photo_url: string;
  profile: UserProfileDTO;
};
```

## Food Logs

### POST `/api/v1/food/analyze`

Auth: bearer user/admin.

Request: `multipart/form-data`

```txt
file=<jpg/png/webp>
```

Response:

```ts
type FoodAnalysisResponseDTO = {
  result: {
    food_detected: boolean;
    dish: string;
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
    notes: string | null;
    detected_items: string[];
    portion_assumption: string | null;
    nutrition_warnings: string[];
    adjustment_options: Record<string, unknown>[];
    components: FoodLogComponentDTO[];
  };
  log: FoodLogDTO;
};
```

Frontend debe guardar `log.id` para detalle, edicion, componentes y delete.

### GET `/api/v1/food/history?limit=20&offset=0`

Auth: bearer user/admin.

Response:

```ts
type FoodHistoryResponseDTO = {
  items: FoodLogDTO[];
  pagination: PaginationMeta;
};
```

Uso: listado/historial de comidas.

### GET `/api/v1/food/summary/today`

Auth: bearer user/admin.

Response:

```ts
type DailySummaryDTO = {
  date: string;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  entries: number;
  goals_ready: boolean;
  missing_profile_fields: string[];
  goals_message: string | null;
  goals: {
    calories: number | null;
    protein_g: number | null;
    carbs_g: number | null;
    fat_g: number | null;
    bmr: number | null;
    tdee: number | null;
  } | null;
  progress: {
    calories_pct: number | null;
    protein_pct: number | null;
    carbs_pct: number | null;
    fat_pct: number | null;
    remaining_calories: number | null;
  } | null;
};
```

Contrato UI:

- Si `goals_ready` es `false`, mostrar `goals_message` y pedir completar perfil.
- Si `goals` o `progress` es `null`, no romper graficas; mostrar estado incompleto.

### PATCH `/api/v1/food/{log_id}`

Auth: bearer user/admin propietario.

Request:

```json
{
  "dish_name": "QA corrected bowl",
  "calories": 640,
  "protein_g": 38,
  "carbs_g": 72,
  "fat_g": 18,
  "confidence_level": "high"
}
```

Response `200`: `FoodLogDTO`.

### DELETE `/api/v1/food/{log_id}`

Auth: bearer user/admin propietario.

Response:

```json
{
  "message": "Food log deleted."
}
```

## Food Components

Los componentes son ingredientes o partes de un plato. La UI puede permitir ajustar gramos, quitar ingredientes o agregar ingredientes. El backend recalcula macros del `FoodLogDTO` despues de cambios.

### GET `/api/v1/food/{log_id}/components`

Auth: bearer user/admin propietario.

Response:

```ts
type FoodComponentsResponseDTO = {
  items: FoodLogComponentDTO[];
};
```

Guardar `component.id` para editar/eliminar.

### POST `/api/v1/food/{log_id}/components`

Auth: bearer user/admin propietario.

Request:

```json
{
  "name": "arroz blanco",
  "category": "white_rice",
  "estimated_g": 160,
  "calories": 208,
  "protein_g": 4.3,
  "carbs_g": 45,
  "fat_g": 0.4,
  "confidence_level": "medium"
}
```

Response `200`: `FoodLogDTO` recalculado.

### PATCH `/api/v1/food/{log_id}/components/{component_id}`

Auth: bearer user/admin propietario.

Request:

```json
{
  "name": "arroz blanco",
  "category": "white_rice",
  "estimated_g": 120,
  "confidence_level": "high"
}
```

Response `200`: `FoodLogDTO` recalculado.

### DELETE `/api/v1/food/{log_id}/components/{component_id}`

Auth: bearer user/admin propietario.

Response `200`: `FoodLogDTO` recalculado.

Contrato UI:

- Despues de agregar/editar/borrar componente, reemplazar el food log local por la respuesta.
- Si `components` queda vacio, el backend puede devolver macros en cero o recalculados segun estado actual.
- `adjustment_options` es para botones dinamicos como "Mas arroz blanco", "Sin arroz blanco", etc. No asumir una lista fija.

## Nutrition

### GET `/api/v1/nutrition/providers`

Auth: bearer user/admin.

Response:

```ts
type NutritionProviderStatusDTO = {
  providers: Record<string, unknown>;
};
```

Uso: pantalla de diagnostico o debug. Puede mostrar si USDA, Open Food Facts, Edamam o FatSecret estan configurados.

### GET `/api/v1/nutrition/search?query=lomo%20saltado&category=beef`

Auth: bearer user/admin.

Query:

| Param | Requerido | Regla |
|---|---:|---|
| `query` | si | string 2..120 |
| `category` | no | string max 80 |

Response:

```ts
type NutritionSearchResponseDTO = {
  items: NutritionFoodItemDTO[];
};
```

### GET `/api/v1/nutrition/barcode/{barcode}`

Auth: bearer user/admin.

Response `200`: `NutritionFoodItemDTO`.

Nota: si no se encuentra producto, puede devolver un item con:

```json
{
  "source": "none",
  "display_name": "Unknown product",
  "calories_per_100g": 0
}
```

## Recommendations

### GET `/api/v1/recommendations/categories`

Auth: no.

Response:

```ts
type ActivityCategoryDTO = {
  id: number;
  code: string;
  name: string;
  description: string | null;
  target_goal: string | null;
  sort_order: number;
};
```

### GET `/api/v1/recommendations`

Auth: bearer user/admin.

Response:

```ts
type RecommendationResponseDTO = {
  generated_for_date: string;
  source: "ai" | "rules";
  items: {
    activity_name: string;
    category: string | null;
    duration_minutes: number;
    intensity: string | null;
    reason: string;
  }[];
};
```

Contrato UI:

- Puede devolver recomendaciones existentes del dia.
- `source` puede ser `rules` si Groq falla o no esta configurado.

### POST `/api/v1/recommendations/regenerate`

Auth: bearer user/admin.

Response `200`: `RecommendationResponseDTO`.

Uso: boton "regenerar".

### GET `/api/v1/recommendations/history?limit=20&offset=0`

Auth: bearer user/admin.

Response:

```ts
type RecommendationHistoryResponseDTO = {
  items: {
    id: number;
    activity_name: string;
    duration_minutes: number;
    intensity: string | null;
    reason: string;
    source: string;
    category: ActivityCategoryDTO | null;
    created_at: string;
  }[];
  pagination: PaginationMeta;
};
```

## Admin

Todas las rutas admin requieren:

```http
Authorization: Bearer <admin_access_token>
```

Si el usuario no es admin, respuesta esperada:

```json
{
  "error": {
    "code": "admin_required",
    "message": "Admin role required."
  }
}
```

### GET `/api/v1/admin/stats`

Response:

```ts
type AdminStatsDTO = {
  total_users: number;
  active_users: number;
  food_analyses_today: number;
  food_analyses_this_week: number;
  food_analyses_this_month: number;
  top_dishes: { dish_name: string; total: number }[];
  registrations_by_day: { date: string; total: number }[];
};
```

### GET `/api/v1/admin/users?limit=20&offset=0`

Response:

```ts
type AdminUsersResponseDTO = {
  items: { user: UserDTO; profile: UserProfileDTO | null }[];
  pagination: PaginationMeta;
};
```

### POST `/api/v1/admin/users`

Request:

```json
{
  "email": "newuser@panza.app",
  "password": "Postman123!",
  "full_name": "Admin Created QA",
  "role": "user",
  "is_active": true
}
```

Response `201`:

```ts
type AdminUserDTO = {
  user: UserDTO;
  profile: UserProfileDTO | null;
};
```

### GET `/api/v1/admin/users/{user_id}`

Response `200`: `AdminUserDTO`.

### PUT `/api/v1/admin/users/{user_id}`

Request:

```json
{
  "email": "updated@panza.app",
  "password": "NewPassword123!",
  "full_name": "Updated Name",
  "role": "user",
  "is_active": true
}
```

Todos los campos son opcionales. Response `200`: `AdminUserDTO`.

### PUT `/api/v1/admin/users/{user_id}/profile`

Request:

```json
{
  "height_cm": 168,
  "weight_kg": 66,
  "age": 28,
  "sex": "female",
  "goal": "lose_fat",
  "activity_level": "lightly_active",
  "body_fat_percentage": 24,
  "profile_photo_url": "https://example.com/admin-profile.jpg",
  "body_photo_url": "https://example.com/admin-body.jpg"
}
```

Response `200`: `AdminUserDTO`.

### PATCH `/api/v1/admin/users/{user_id}/toggle-active`

Response:

```ts
type ToggleUserResponse = {
  user_id: number;
  is_active: boolean;
};
```

### GET `/api/v1/admin/food-logs`

Query:

| Param | Requerido | Regla |
|---|---:|---|
| `limit` | no | 1..100, default 20 |
| `offset` | no | min 0, default 0 |
| `user_id` | no | number |
| `start` | no | ISO date-time |
| `end` | no | ISO date-time |

Response:

```ts
type AdminFoodLogDTO = FoodLogDTO & {
  user_id: number;
  user_email: string | null;
  created_at: string;
};

type AdminFoodLogsResponseDTO = {
  items: AdminFoodLogDTO[];
  pagination: PaginationMeta;
};
```

### PATCH `/api/v1/admin/food-logs/{log_id}`

Request:

```json
{
  "dish_name": "Admin corrected food",
  "calories": 700,
  "protein_g": 42,
  "carbs_g": 80,
  "fat_g": 20,
  "confidence_level": "medium"
}
```

Response `200`: `AdminFoodLogDTO`.

## Pantallas Sugeridas y Rutas que Consumen

| Pantalla frontend | Rutas backend |
|---|---|
| Login/Register | `POST /auth/login`, `POST /auth/register` |
| Bootstrap de sesion | `GET /auth/me`, `POST /auth/refresh` |
| Onboarding perfil | `GET /profile`, `PUT /profile` |
| Perfil usuario | `GET /profile`, `PUT /profile`, `POST /profile/photo`, `POST /profile/body-fat` |
| Dashboard diario | `GET /food/summary/today`, `GET /recommendations` |
| Analizar comida | `POST /food/analyze` |
| Historial comida | `GET /food/history` |
| Detalle comida | `GET /food/{log_id}/components`, `PATCH /food/{log_id}` |
| Editor componentes | `POST/PATCH/DELETE /food/{log_id}/components...` |
| Buscador nutricional | `GET /nutrition/search`, `GET /nutrition/barcode/{barcode}` |
| Recomendaciones | `GET /recommendations`, `POST /recommendations/regenerate`, `GET /recommendations/history` |
| Admin dashboard | `GET /admin/stats` |
| Admin usuarios | `GET/POST/PUT /admin/users...`, `PATCH /toggle-active` |
| Admin food logs | `GET /admin/food-logs`, `PATCH /admin/food-logs/{log_id}` |

## Checklist para No Romper Flujo

- Usar siempre los enums exactos de esta guia.
- No usar `.local` como dominio de emails de prueba; `EmailStr` lo rechaza.
- En uploads, no mandar ruta de archivo como texto; usar `FormData` con key `file`.
- En errores, ramificar por `error.code`.
- Reemplazar tokens despues de cada refresh.
- Guardar IDs que vienen del backend: `user.id`, `foodLog.id`, `component.id`.
- Despues de modificar componentes, usar el `FoodLogDTO` de respuesta como verdad.
- No asumir que `components` siempre existe con items; puede ser `[]`.
- No asumir que `goals` o `progress` existen; pueden ser `null` hasta completar perfil.
- No mostrar panel admin si `user.role !== "admin"`.
