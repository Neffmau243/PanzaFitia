import json
import re
from typing import Any

import httpx
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppError

settings = get_settings()


class GroqService:
    def _ensure_configured(self) -> None:
        if not settings.GROQ_API_KEY:
            raise AppError(
                "Groq is not configured.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                code="groq_not_configured",
            )

    async def analyze_food(self, image_url: str) -> dict[str, Any]:
        prompt = self._food_analysis_prompt()
        content = await self._vision_completion(
            prompt=prompt,
            image_url=image_url,
            system_prompt=(
                "Devuelve JSON estricto. Se honesto con la incertidumbre visual; "
                "no sustituyas platos regionales por equivalentes comunes."
            ),
        )
        return self._extract_json_object(content)

    async def refine_food_components(
        self,
        image_url: str,
        initial_result: dict[str, Any],
    ) -> dict[str, Any]:
        prompt = self._food_component_refinement_prompt(initial_result)
        content = await self._vision_completion(
            prompt=prompt,
            image_url=image_url,
            system_prompt=(
                "Devuelve JSON estricto. Tu unico trabajo es descomponer la comida visible "
                "en ingredientes buscables para bases de datos nutricionales."
            ),
        )
        return self._extract_json_object(content)

    async def validate_food_components(
        self,
        image_url: str,
        current_result: dict[str, Any],
        learning_hints: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        prompt = self._food_component_validation_prompt(current_result, learning_hints)
        content = await self._vision_completion(
            prompt=prompt,
            image_url=image_url,
            system_prompt=(
                "Devuelve JSON estricto. Tu trabajo es validar visualmente ingredientes "
                "dudosos antes de que el backend consulte bases nutricionales."
            ),
        )
        return self._extract_json_object(content)

    async def apply_food_correction(
        self,
        current_log: dict[str, Any],
        correction_text: str,
    ) -> dict[str, Any]:
        prompt = self._food_correction_prompt(current_log, correction_text)
        content = await self._text_completion(prompt=prompt)
        return self._extract_json_object(content)

    def _food_analysis_prompt(self) -> str:
        return (
            "Analiza esta imagen para una app de nutricion personal. Sigue este pipeline "
            "interno antes de responder: 1) validar si hay comida visible, 2) describir "
            "evidencia visual concreta del plato, 3) listar 2-3 candidatos de plato con "
            "confianza, 4) elegir el plato principal solo si la evidencia lo sostiene, "
            "5) desglosar componentes visibles, 6) estimar gramos visuales prudentes, "
            "7) senalar factores ocultos como aceite/salsas si aplican, 8) validar que "
            "calorias y macros tengan coherencia aproximada. "
            "No adivines un plato comun por defecto. Si hay duda entre alternativas "
            "visuales, marca confidence_level='low' o 'medium' y usa dish_candidates. "
            "Considera platos latinoamericanos y peruanos como cuy chactado, aji de "
            "gallina, lomo saltado, arroz con pollo, pollo a la brasa, ceviche, causas, "
            "anticuchos, rocoto relleno, pachamanca, seco con frejoles y chaufa. "
            "En platos peruanos revisa acompanamientos visibles como papa frita o dorada, "
            "papa sancochada, camote, choclo, habas, ensalada, arroz y salsas. Distingue "
            "habas/fava beans de frejoles/beans: no los mezcles si la forma/color no "
            "coincide. Para cuy chactado estima solo la porcion comestible; no cuentes "
            "hueso, plato ni partes no comestibles como gramos de carne. "
            "No inventes precision: usa confidence_level low, medium o high. Si no hay "
            "comida clara, food_detected=false y calorias/macros en 0. En components "
            "incluye solo alimentos visibles o muy probables por el plato. Cada component "
            "debe separar name para UI y lookup_name para busqueda: name siempre en "
            "espanol natural para mostrar al usuario, lookup_name en ingles o nombre "
            "comun de base nutricional. No uses name en ingles. Ejemplos: name='arroz "
            "cocido' con lookup_name='cooked rice', name='papa frita' con "
            "lookup_name='fried potatoes', name='huevo sancochado' con "
            "lookup_name='hard-boiled egg'. No uses una descripcion poetica. Agrega "
            "preparation "
            "(raw/cooked/fried/grilled/boiled/baked/unknown), estimated_g, min_g y max_g "
            "para cada componente. Para cada componente agrega visual_evidence "
            "(que ves), reasoning (por que eliges ese ingrediente), alternatives "
            "(opciones visuales cercanas con confidence_level y why_possible). En carnes "
            "agrega protein_type_confidence. Si no se distingue claramente piel, fibra, "
            "hueso, forma o color interno entre pollo, cerdo, cuy, res o pescado, usa "
            "confidence_level='low' o 'medium' y deja alternativas; no afirmes con high. "
            "Si ves un plato compuesto, separalo en sus componentes "
            "visibles; si no puedes separar componentes, devuelve al menos el plato como "
            "un componente con baja confianza para que el backend lo busque en proveedores. "
            "Responde exclusivamente JSON valido con este formato: "
            '{"food_detected":true, "dish":"", "calories":0, "protein_g":0, '
            '"carbs_g":0, "fat_g":0, "confidence_level":"medium", "notes":"", '
            '"visual_evidence":[], "dish_candidates":[{"name":"", '
            '"confidence_level":"medium", "visual_evidence":""}], "detected_items":[], '
            '"classification":{"main_dish":"","components":[]}, '
            '"components":[{"name":"", "lookup_name":"", "external_search_terms":[], '
            '"category":"", "preparation":"unknown", "estimated_g":0, "min_g":0, '
            '"max_g":0, "portion_size":"medium", '
            '"confidence_level":"medium", "visual_evidence":[], "reasoning":"", '
            '"alternatives":[{"name":"", "lookup_name":"", '
            '"confidence_level":"low", "why_possible":""}], '
            '"protein_type_confidence":"medium"}], '
            '"hidden_calorie_factors":[], "portion_assumption":"porcion visual estandar", '
            '"nutrition_warnings":[]}'
        )

    def _food_component_refinement_prompt(self, initial_result: dict[str, Any]) -> str:
        initial_json = json.dumps(initial_result, ensure_ascii=True, default=str)[:6000]
        return (
            "La respuesta inicial no tiene suficientes componentes nutricionales utiles. "
            "Reanaliza la misma imagen y devuelve una descomposicion de ingredientes "
            "visibles o altamente probables. No calcules macros finales: eso lo hara el "
            "backend con bases de datos alimentarias. "
            "Reglas estrictas: 1) cada componente debe ser buscable en una base alimentaria; "
            "2) name siempre debe estar en espanol para la UI; 3) usa lookup_name generico "
            "en ingles cuando ayude, por ejemplo cooked rice, fried potatoes, grilled "
            "chicken, cooked beef, vegetable oil, tomato sauce, broad beans o fava beans; "
            "4) separa plato compuesto "
            "en ingredientes; 5) incluye estimated_g, min_g, max_g y confidence_level; "
            "6) si un ingrediente no es visible pero es necesario para el plato, pon "
            "confidence_level='low'; 7) no inventes acompanamientos que no se vean o no "
            "sean necesarios; 8) revisa confusiones comunes: habas no son frejoles, papas "
            "doradas/fritas no son ensalada, y cuy chactado debe quedar como carne de cuy "
            "con peso comestible; 9) para cada componente incluye visual_evidence, "
            "reasoning y alternatives; 10) si una proteina frita/salseada puede ser pollo, "
            "cerdo, cuy, res o pescado y no hay senales claras, baja confidence_level y "
            "protein_type_confidence a low o medium. "
            f"Respuesta inicial resumida: {initial_json}. "
            "Responde exclusivamente JSON valido con este formato: "
            '{"dish":"", "components":[{"name":"", "lookup_name":"", '
            '"external_search_terms":[], "category":"", "preparation":"unknown", '
            '"estimated_g":0, "min_g":0, "max_g":0, "confidence_level":"medium", '
            '"visible":true, "visual_evidence":[], "reasoning":"", '
            '"alternatives":[{"name":"", "lookup_name":"", "confidence_level":"low", '
            '"why_possible":""}], "protein_type_confidence":"medium"}], '
            '"hidden_calorie_factors":[], "nutrition_warnings":[]}'
        )

    def _food_component_validation_prompt(
        self,
        current_result: dict[str, Any],
        learning_hints: list[dict[str, Any]] | None = None,
    ) -> str:
        current_json = json.dumps(current_result, ensure_ascii=True, default=str)[:7000]
        hints_json = json.dumps(learning_hints or [], ensure_ascii=True, default=str)[:2500]
        hints_instruction = (
            "Memoria secundaria de correcciones reales de usuarios: "
            f"{hints_json}. Estas pistas NO son la primera opcion ni son verdad por si solas. "
            "Solo usalas si la imagen actual comparte evidencia visual clara; si no coincide, "
            "ignoralas y manten baja confianza."
            if learning_hints
            else "No hay memoria secundaria relevante para esta imagen."
        )
        return (
            "Valida visualmente los componentes antes de cualquier busqueda nutricional. "
            "No calcules calorias ni macros. No uses conocimiento de bases de datos para "
            "decidir el ingrediente: solo evidencia visual de la foto. Revisa sobre todo "
            "proteinas (pollo, cerdo, cuy, res, pescado), tuberculos (papa, camote), "
            "legumbres (habas vs frejoles) y salsas/aceite. Para cada componente devuelve: "
            "1) que viste en visual_evidence, 2) por que elegiste ese ingrediente en "
            "reasoning, 3) alternatives con opciones visualmente posibles y por que, "
            "4) protein_type_confidence en carnes. Reglas para carnes: si no se ve con "
            "claridad piel de pollo, fibra/color interno, hueso/forma caracteristica o "
            "textura de pescado, no uses confidence_level high; deja alternativas como "
            "pollo/cerdo/cuy/res/pescado segun aplique. Si un componente parece mal "
            "clasificado, corrige name, lookup_name y category; si solo esta dudoso, "
            "mantén el candidato mas probable pero baja la confianza. Conserva nombres "
            "visibles en espanol y lookup_name buscable. Conserva estimated_g/min_g/max_g "
            "si siguen siendo razonables. "
            f"{hints_instruction} "
            f"Resultado actual resumido: {current_json}. "
            "Responde exclusivamente JSON valido con este formato: "
            '{"dish":"", "components":[{"name":"", "lookup_name":"", '
            '"category":"", "preparation":"unknown", "estimated_g":0, "min_g":0, '
            '"max_g":0, "confidence_level":"medium", "visual_evidence":[], '
            '"reasoning":"", "alternatives":[{"name":"", "lookup_name":"", '
            '"confidence_level":"low", "why_possible":""}], '
            '"protein_type_confidence":"medium"}], "component_validation_notes":[], '
            '"nutrition_warnings":[]}'
        )

    def _food_correction_prompt(self, current_log: dict[str, Any], correction_text: str) -> str:
        current_json = json.dumps(current_log, ensure_ascii=True, default=str)[:7000]
        return (
            "Un usuario corrigio el analisis de una comida. Convierte esa correccion en "
            "un plato y componentes nutricionales buscables. No calcules calorias ni macros: "
            "el backend lo hara con sus bases nutricionales. Usa el analisis actual para "
            "conservar porciones razonables cuando el usuario solo corrija identidad "
            "(por ejemplo, 'era pollo, no cerdo'). Si el texto agrega o quita acompanamientos, "
            "ajusta los componentes. Si el texto es ambiguo, conserva lo no contradicho y "
            "marca confidence_level low o medium. Los nombres visibles deben ir en espanol; "
            "lookup_name debe ser buscable en bases nutricionales. Genera learning_tags con "
            "terminos utiles para futuras pistas, sin datos personales. "
            f"Analisis actual resumido: {current_json}. "
            f"Correccion del usuario: {correction_text[:2000]}. "
            "Responde exclusivamente JSON valido con este formato: "
            '{"dish":"", "confidence_level":"medium", "correction_summary":"", '
            '"learning_tags":[], "components":[{"name":"", "lookup_name":"", '
            '"category":"", "preparation":"unknown", "estimated_g":0, "min_g":0, '
            '"max_g":0, "confidence_level":"medium", "visual_evidence":[], '
            '"reasoning":"correccion del usuario", "alternatives":[], '
            '"protein_type_confidence":"medium"}]}'
        )

    async def analyze_body_fat(
        self,
        image_url: str,
        profile_context: dict[str, Any],
    ) -> dict[str, Any]:
        prompt = (
            "Estima de forma aproximada el porcentaje visual de grasa corporal para una app "
            "fitness personal. Esta estimacion no es diagnostico medico. Usa el contexto "
            f"del usuario si ayuda: {json.dumps(profile_context, default=str)}. "
            "Responde exclusivamente JSON valido con este formato: "
            '{"body_fat_percentage":0, "confidence_level":"low", "visual_notes":"", '
            '"safety_note":"Estimacion visual aproximada; no reemplaza una medicion profesional."}'
        )
        content = await self._vision_completion(prompt=prompt, image_url=image_url)
        return self._extract_json_object(content)

    async def generate_recommendations(self, context: dict[str, Any]) -> dict[str, Any]:
        prompt = (
            "Eres un entrenador fitness prudente. Con el perfil, historial nutricional, "
            "metas calculadas y categorias disponibles, sugiere 3 actividades concretas "
            "para hoy alineadas al goal del usuario. Si el goal es lose_fat prioriza "
            "gasto energetico sostenible y fuerza para preservar masa muscular; si es "
            "gain_muscle prioriza fuerza progresiva y recuperacion; si es maintain "
            "prioriza equilibrio y adherencia. Todos los textos visibles "
            "(activity_name y reason) deben estar en espanol natural. category debe usar "
            "el code de una categoria disponible, sin traducirlo. Evita recomendaciones "
            "medicas. Devuelve solo JSON valido con este formato: "
            '{"recommendations":[{"activity_name":"", "category":"", '
            '"duration_minutes":30, "intensity":"moderate", "reason":""}]}. '
            f"Contexto: {json.dumps(context, default=str)}"
        )
        content = await self._text_completion(prompt=prompt)
        return self._extract_json_object(content)

    async def _vision_completion(
        self,
        *,
        prompt: str,
        image_url: str,
        system_prompt: str = "Devuelve JSON estricto y se honesto con la incertidumbre visual.",
    ) -> str:
        return await self._chat_completion(
            model=settings.GROQ_VISION_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                }
            ],
            temperature=0,
        )

    async def _text_completion(self, *, prompt: str) -> str:
        return await self._chat_completion(
            model=settings.GROQ_TEXT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Return strict JSON only. No markdown. No prose outside JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

    async def _chat_completion(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        temperature: float,
    ) -> str:
        self._ensure_configured()
        url = f"{settings.GROQ_BASE_URL.rstrip('/')}/chat/completions"
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }
        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }
        timeout = httpx.Timeout(settings.GROQ_TIMEOUT_SECONDS)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(url, json=payload, headers=headers)

        if response.status_code >= 400:
            raise AppError(
                "Groq request failed.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                code="groq_request_failed",
            )

        data = response.json()
        return data["choices"][0]["message"]["content"]

    def _extract_json_object(self, raw: str) -> dict[str, Any]:
        text = raw.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?", "", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"```$", "", text).strip()
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
            if not match:
                raise AppError(
                    "AI response was not valid JSON.",
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    code="invalid_ai_json",
                ) from None
            parsed = json.loads(match.group(0))
        if not isinstance(parsed, dict):
            raise AppError(
                "AI response JSON must be an object.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                code="invalid_ai_json",
            )
        return parsed


groq_service = GroqService()
