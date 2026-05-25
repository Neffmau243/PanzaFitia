# Panza API

Backend FastAPI para una app personal tipo Fitia: autenticacion, perfiles, analisis de comida por imagen, estimacion visual corporal, recomendaciones de actividad y panel admin.

## Stack

- FastAPI async
- SQLAlchemy 2 async
- MySQL con `aiomysql`
- Alembic para migraciones
- Groq para analisis IA
- Cloudinary para imagenes

## Primer arranque

1. Crear entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

2. Editar `.env` con `DATABASE_URL`, secretos JWT, Cloudinary y Groq.
   Para nutricion externa puedes empezar con `USDA_FDC_API_KEY=DEMO_KEY`.
   Para produccion conviene crear una key USDA propia y ajustar
   `OPEN_FOOD_FACTS_USER_AGENT` con un contacto real del proyecto.
   Edamam queda apagado por defecto para evitar cargos accidentales: solo se usa
   si defines `EDAMAM_ENABLED=true` y un `EDAMAM_DAILY_LIMIT` mayor a `0`.
   Con el valor por defecto (`EDAMAM_ENABLED=false`) Panza tampoco reutiliza
   datos cacheados previamente desde Edamam.

3. Crear tablas con Alembic:

```powershell
alembic upgrade head
```

4. Seed inicial de categorias y admin:

```powershell
python scripts/seed.py
```

5. Ejecutar API:

```powershell
uvicorn app.main:app --reload
```

La API queda en `http://127.0.0.1:8000`, docs en `http://127.0.0.1:8000/docs`.

## Endpoints principales

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/profile`
- `PUT /api/v1/profile`
- `POST /api/v1/profile/photo`
- `POST /api/v1/profile/body-fat`
- `POST /api/v1/food/analyze`
- `GET /api/v1/food/history`
- `GET /api/v1/food/summary/today`
- `GET /api/v1/food/{log_id}`
- `POST /api/v1/food/{log_id}/feedback`
- `GET /api/v1/food/{log_id}/components`
- `POST /api/v1/food/{log_id}/components`
- `PATCH /api/v1/food/{log_id}/components/{component_id}`
- `DELETE /api/v1/food/{log_id}/components/{component_id}`
- `PATCH /api/v1/food/{log_id}`
- `DELETE /api/v1/food/{log_id}`
- `POST /api/v1/hydration/logs`
- `GET /api/v1/hydration/history`
- `GET /api/v1/hydration/summary/today`
- `PATCH /api/v1/hydration/logs/{log_id}`
- `DELETE /api/v1/hydration/logs/{log_id}`
- `GET /api/v1/nutrition/providers`
- `GET /api/v1/nutrition/search?query=arroz%20blanco`
- `GET /api/v1/nutrition/barcode/{barcode}`
- `GET /api/v1/recommendations`
- `POST /api/v1/recommendations/regenerate`
- `GET /api/v1/recommendations/history`
- `GET /api/v1/recommendations/categories`
- `GET /api/v1/admin/stats`
- `POST /api/v1/admin/users`
- `GET /api/v1/admin/users`
- `GET /api/v1/admin/users/{user_id}`
- `PUT /api/v1/admin/users/{user_id}`
- `PUT /api/v1/admin/users/{user_id}/profile`
- `PATCH /api/v1/admin/users/{user_id}/toggle-active`
- `GET /api/v1/admin/food-logs`
- `PATCH /api/v1/admin/food-logs/{log_id}`
