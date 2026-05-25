from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi import UploadFile
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.domain.enums import ConfidenceLevel
from app.domain.food_nutrition_catalog import (
    find_dish_template,
    find_nutrition_entry,
    normalize_food_text,
)
from app.dtos.common import MessageResponse, PaginationMeta
from app.dtos.food_dto import (
    DailyMacroProgressDTO,
    DailySummaryDTO,
    FoodAnalysisFeedbackCreateDTO,
    FoodAnalysisFeedbackDTO,
    FoodAnalysisFeedbackResponseDTO,
    FoodAnalysisResponseDTO,
    FoodAnalysisResultDTO,
    FoodComponentsResponseDTO,
    FoodHistoryResponseDTO,
    FoodLogComponentCreateDTO,
    FoodLogComponentUpdateDTO,
    FoodLogDTO,
    FoodLogUpdateDTO,
    NutritionGoalsDTO,
)
from app.entities.food import FoodAnalysisFeedback, FoodLog, FoodLogComponent
from app.entities.user import User
from app.mappers.food_mapper import to_food_log_component_dto, to_food_log_dto
from app.mappers.user_mapper import missing_onboarding_fields
from app.repositories.food_analysis_feedback_repository import food_analysis_feedback_repository
from app.repositories.food_log_repository import food_log_repository
from app.repositories.profile_repository import profile_repository
from app.services.external.cloudinary_service import cloudinary_service
from app.services.external.groq_service import groq_service
from app.services.food_component_service import food_component_service
from app.services.image_validation_service import read_valid_image

PROTEIN_COMPONENT_CATEGORIES = {
    "beef",
    "chicken",
    "fish",
    "guinea_pig",
    "meat_unknown",
    "pork",
    "seafood",
}
VISUALLY_SENSITIVE_COMPONENT_CATEGORIES = {
    *PROTEIN_COMPONENT_CATEGORIES,
    "beans",
    "boiled_potato",
    "broad_beans",
    "cooking_oil",
    "fried_potato",
    "salad",
    "sweet_potato",
    "vegetable_sauce",
}
PROTEIN_COMPONENT_TERMS = {
    "beef",
    "carne",
    "cerdo",
    "chicken",
    "cuy",
    "fish",
    "guinea",
    "pescado",
    "pollo",
    "pork",
    "res",
}
CONFIDENCE_RANK = {
    ConfidenceLevel.LOW.value: 0,
    ConfidenceLevel.MEDIUM.value: 1,
    ConfidenceLevel.HIGH.value: 2,
}


class FoodService:
    async def analyze_food(
        self,
        db: AsyncSession,
        user: User,
        file: UploadFile,
    ) -> FoodAnalysisResponseDTO:
        content, content_type = await read_valid_image(file)
        upload = await cloudinary_service.upload_image(
            content=content,
            filename=file.filename or "food-photo.jpg",
            content_type=content_type,
            subfolder="food",
        )
        ai_result = await groq_service.analyze_food(upload.secure_url)
        ai_result = await self._refine_components_if_needed(
            image_url=upload.secure_url,
            ai_result=ai_result,
        )
        learning_hints = await self._learning_hints_for_ai_result(db, ai_result)
        ai_result = await self._validate_components_if_needed(
            image_url=upload.secure_url,
            ai_result=ai_result,
            learning_hints=learning_hints,
        )
        dish_name = self._resolve_dish_name(ai_result)
        normalized_ai_result = {**ai_result, "dish": dish_name}
        breakdown = await food_component_service.build_breakdown(db, normalized_ai_result)
        pipeline_metadata = self._pipeline_metadata(
            filename=file.filename,
            content_type=content_type,
            size_bytes=len(content),
            image_url=upload.secure_url,
            ai_result=normalized_ai_result,
            component_count=len(breakdown.components),
        )
        try:
            parsed = FoodAnalysisResultDTO(
                food_detected=bool(normalized_ai_result.get("food_detected", True)),
                dish=dish_name,
                calories=breakdown.calories
                if breakdown.components
                else self._safe_int(normalized_ai_result.get("calories"), upper=5000),
                protein_g=breakdown.protein_g
                if breakdown.components
                else self._safe_float(normalized_ai_result.get("protein_g"), upper=500),
                carbs_g=breakdown.carbs_g
                if breakdown.components
                else self._safe_float(normalized_ai_result.get("carbs_g"), upper=800),
                fat_g=breakdown.fat_g
                if breakdown.components
                else self._safe_float(normalized_ai_result.get("fat_g"), upper=500),
                estimated_weight_g=breakdown.estimated_weight_g,
                portion_size=breakdown.portion_size,
                portion_confidence=breakdown.portion_confidence,
                calories_min=breakdown.calories_min,
                calories_max=breakdown.calories_max,
                confidence_level=self._normalize_confidence(
                    normalized_ai_result.get("confidence_level")
                ),
                notes=normalized_ai_result.get("notes"),
                detected_items=self._normalize_items(normalized_ai_result.get("detected_items")),
                portion_assumption=normalized_ai_result.get("portion_assumption"),
                nutrition_warnings=self._nutrition_warnings(normalized_ai_result)
                + breakdown.warnings,
                adjustment_options=breakdown.adjustment_options,
            )
        except ValidationError as exc:
            raise AppError(
                "AI food response could not be normalized.",
                status_code=502,
                code="invalid_food_ai_payload",
            ) from exc
        food_log = FoodLog(
            user_id=user.id,
            photo_url=upload.secure_url,
            dish_name=parsed.dish,
            calories=parsed.calories,
            protein_g=Decimal(str(parsed.protein_g)),
            carbs_g=Decimal(str(parsed.carbs_g)),
            fat_g=Decimal(str(parsed.fat_g)),
            estimated_weight_g=self._decimal_or_none(parsed.estimated_weight_g),
            portion_size=parsed.portion_size,
            portion_confidence=self._normalize_confidence(parsed.portion_confidence),
            calories_min=parsed.calories_min,
            calories_max=parsed.calories_max,
            confidence_level=self._normalize_confidence(parsed.confidence_level),
            ai_model=groq_service_model_name(),
            raw_ai_response={
                **normalized_ai_result,
                "backend_dish_resolution": {
                    "original_dish": ai_result.get("dish") or ai_result.get("dish_name"),
                    "resolved_dish": dish_name,
                    "candidates": self._dish_name_candidates(ai_result),
                },
                "backend_pipeline": pipeline_metadata,
                "backend_component_breakdown": {
                    "calories": breakdown.calories,
                    "protein_g": breakdown.protein_g,
                    "carbs_g": breakdown.carbs_g,
                    "fat_g": breakdown.fat_g,
                    "calories_min": breakdown.calories_min,
                    "calories_max": breakdown.calories_max,
                    "component_count": len(breakdown.components),
                },
            },
            components=[
                self._component_entity(component, index)
                for index, component in enumerate(breakdown.components)
            ],
        )
        db.add(food_log)
        await db.flush()
        await db.refresh(food_log)
        await db.refresh(food_log, attribute_names=["components"])
        log = to_food_log_dto(food_log)
        parsed = parsed.model_copy(update={"components": log.components})
        return FoodAnalysisResponseDTO(result=parsed, log=log)

    async def history(
        self,
        db: AsyncSession,
        user: User,
        *,
        limit: int,
        offset: int,
    ) -> FoodHistoryResponseDTO:
        items = await food_log_repository.list_by_user(
            db,
            user_id=user.id,
            limit=limit,
            offset=offset,
        )
        total = await food_log_repository.count_by_user(db, user_id=user.id)
        return FoodHistoryResponseDTO(
            items=[to_food_log_dto(item) for item in items],
            pagination=PaginationMeta(limit=limit, offset=offset, total=total),
        )

    async def get_food_log(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
    ) -> FoodLogDTO:
        food_log = await self._get_owned_log(db, user_id=user.id, log_id=log_id)
        return to_food_log_dto(food_log)

    async def submit_analysis_feedback(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
        payload: FoodAnalysisFeedbackCreateDTO,
    ) -> FoodAnalysisFeedbackResponseDTO:
        food_log = await self._get_owned_log(db, user_id=user.id, log_id=log_id)
        correction_text = payload.correction_text.strip()
        original_prediction = self._food_log_ai_snapshot(food_log)
        feedback = FoodAnalysisFeedback(
            user_id=user.id,
            food_log_id=food_log.id,
            correction_text=correction_text,
            original_dish_name=food_log.dish_name,
            original_confidence_level=food_log.confidence_level,
            status="stored",
            learning_terms=self._learning_terms(
                correction_text,
                food_log.dish_name,
                [component.name for component in food_log.components],
            ),
            confirmed_components=[],
            original_prediction=original_prediction,
            correction_result={},
        )
        db.add(feedback)
        await db.flush()

        try:
            correction_result = await groq_service.apply_food_correction(
                original_prediction,
                correction_text,
            )
        except AppError as exc:
            feedback.correction_result = {"error": exc.code}
            self._record_text_feedback(
                food_log,
                feedback_id=feedback.id,
                correction_text=correction_text,
                status="stored",
                correction_result=feedback.correction_result,
            )
            await db.flush()
            await db.refresh(food_log)
            await db.refresh(food_log, attribute_names=["components"])
            await db.refresh(feedback)
            return FoodAnalysisFeedbackResponseDTO(
                log=to_food_log_dto(food_log),
                feedback=FoodAnalysisFeedbackDTO.model_validate(feedback),
                message=(
                    "Correccion guardada para mejorar Panza. No se pudo recalcular "
                    "automaticamente este plato ahora."
                ),
            )

        raw_components = self._raw_components(correction_result)
        feedback.corrected_dish_name = str(
            correction_result.get("dish") or food_log.dish_name
        )[:180]
        feedback.confirmed_components = raw_components
        feedback.correction_result = correction_result
        feedback.learning_terms = self._learning_terms(
            correction_text,
            feedback.corrected_dish_name,
            [
                self._component_text(component, "name", "lookup_name")
                for component in raw_components
            ],
            correction_result.get("learning_tags"),
        )

        if raw_components:
            breakdown = await self._build_user_corrected_breakdown(db, correction_result)
            self._apply_feedback_breakdown(food_log, correction_result, breakdown)
            feedback.status = "applied"
            message = "Correccion aplicada y guardada como aprendizaje de Panza."
        else:
            feedback.status = "stored"
            message = "Correccion guardada como aprendizaje de Panza."

        self._record_text_feedback(
            food_log,
            feedback_id=feedback.id,
            correction_text=correction_text,
            status=feedback.status,
            correction_result=correction_result,
        )
        await db.flush()
        await db.refresh(food_log)
        await db.refresh(food_log, attribute_names=["components"])
        await db.refresh(feedback)
        return FoodAnalysisFeedbackResponseDTO(
            log=to_food_log_dto(food_log),
            feedback=FoodAnalysisFeedbackDTO.model_validate(feedback),
            message=message,
        )

    async def today_summary(self, db: AsyncSession, user: User) -> DailySummaryDTO:
        now = datetime.now(UTC)
        start = datetime(now.year, now.month, now.day, tzinfo=UTC)
        end = start + timedelta(days=1)
        summary = await food_log_repository.summary_between(
            db,
            user_id=user.id,
            start=start,
            end=end,
        )
        profile = await profile_repository.get_by_user_id(db, user.id)
        goals = self._goals_from_profile(profile)
        progress = self._progress_from_summary(summary, goals)
        missing_fields = missing_onboarding_fields(profile) if profile else ["profile"]
        goals_ready = bool(goals and goals.calories is not None and not missing_fields)
        return DailySummaryDTO(
            date=start.date().isoformat(),
            **summary,
            goals_ready=goals_ready,
            missing_profile_fields=missing_fields,
            goals_message=self._goals_message(goals_ready, missing_fields),
            goals=goals,
            progress=progress,
        )

    async def update_food_log(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
        payload: FoodLogUpdateDTO,
    ) -> FoodLogDTO:
        food_log = await food_log_repository.get_owned(db, user_id=user.id, food_log_id=log_id)
        if not food_log:
            raise AppError("Food log not found.", status_code=404, code="food_log_not_found")

        previous_values = {
            "dish_name": food_log.dish_name,
            "calories": food_log.calories,
            "protein_g": float(food_log.protein_g),
            "carbs_g": float(food_log.carbs_g),
            "fat_g": float(food_log.fat_g),
            "confidence_level": food_log.confidence_level,
        }
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field in {"protein_g", "carbs_g", "fat_g"} and value is not None:
                value = Decimal(str(value))
            setattr(food_log, field, value)

        raw_ai_response = dict(food_log.raw_ai_response or {})
        raw_ai_response["user_correction"] = {
            "corrected_at": datetime.now(UTC).isoformat(),
            "previous_values": previous_values,
            "new_values": payload.model_dump(exclude_unset=True),
        }
        food_log.raw_ai_response = raw_ai_response
        await db.flush()
        await db.refresh(food_log)
        await db.refresh(food_log, attribute_names=["components"])
        return to_food_log_dto(food_log)

    async def delete_food_log(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
    ) -> MessageResponse:
        food_log = await food_log_repository.get_owned(db, user_id=user.id, food_log_id=log_id)
        if not food_log:
            raise AppError("Food log not found.", status_code=404, code="food_log_not_found")
        await db.delete(food_log)
        await db.flush()
        return MessageResponse(message="Food log deleted.")

    async def components(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
    ) -> FoodComponentsResponseDTO:
        food_log = await self._get_owned_log(db, user_id=user.id, log_id=log_id)
        return FoodComponentsResponseDTO(
            items=[to_food_log_component_dto(component) for component in food_log.components]
        )

    async def add_component(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
        payload: FoodLogComponentCreateDTO,
    ) -> FoodLogDTO:
        food_log = await self._get_owned_log(db, user_id=user.id, log_id=log_id)
        sort_order = self._next_component_sort_order(food_log)
        component_data = payload.model_dump(exclude_none=True)
        normalized = await food_component_service.normalize_component(
            db,
            component_data,
            source="user_corrected",
            sort_order=sort_order,
        )
        component = self._component_entity(normalized, sort_order)
        self._apply_manual_nutrition(component, component_data)
        food_log.components.append(component)
        await db.flush()
        self._recalculate_from_components(food_log)
        self._record_component_correction(
            food_log,
            action="add",
            previous_values=None,
            new_values=self._component_snapshot(component),
        )
        await db.flush()
        await db.refresh(food_log)
        await db.refresh(food_log, attribute_names=["components"])
        return to_food_log_dto(food_log)

    async def update_component(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
        component_id: int,
        payload: FoodLogComponentUpdateDTO,
    ) -> FoodLogDTO:
        food_log = await self._get_owned_log(db, user_id=user.id, log_id=log_id)
        component = self._component_in_log(food_log, component_id)
        previous_values = self._component_snapshot(component)
        update_data = payload.model_dump(exclude_unset=True, exclude_none=True)
        merged_data = {
            "name": update_data.get("name", component.name),
            "category": update_data.get("category", component.category),
            "estimated_g": update_data.get(
                "estimated_g",
                float(component.estimated_g) if component.estimated_g is not None else None,
            ),
            "confidence_level": update_data.get("confidence_level", component.confidence_level),
            "calories": update_data.get("calories"),
            "protein_g": update_data.get("protein_g"),
            "carbs_g": update_data.get("carbs_g"),
            "fat_g": update_data.get("fat_g"),
        }
        normalized = await food_component_service.normalize_component(
            db,
            merged_data,
            source="user_corrected",
            sort_order=component.sort_order,
        )
        self._apply_component_values(component, normalized)
        self._apply_manual_nutrition(component, update_data)
        await db.flush()
        self._recalculate_from_components(food_log)
        self._record_component_correction(
            food_log,
            action="update",
            previous_values=previous_values,
            new_values=self._component_snapshot(component),
        )
        await db.flush()
        await db.refresh(food_log)
        await db.refresh(food_log, attribute_names=["components"])
        return to_food_log_dto(food_log)

    async def delete_component(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
        component_id: int,
    ) -> FoodLogDTO:
        food_log = await self._get_owned_log(db, user_id=user.id, log_id=log_id)
        component = self._component_in_log(food_log, component_id)
        previous_values = self._component_snapshot(component)
        food_log.components.remove(component)
        await db.flush()
        self._recalculate_from_components(food_log)
        self._record_component_correction(
            food_log,
            action="delete",
            previous_values=previous_values,
            new_values=None,
        )
        await db.flush()
        await db.refresh(food_log)
        await db.refresh(food_log, attribute_names=["components"])
        return to_food_log_dto(food_log)

    async def _build_user_corrected_breakdown(
        self,
        db: AsyncSession,
        correction_result: dict,
    ):
        normalized = []
        for index, component in enumerate(self._raw_components(correction_result)):
            normalized.append(
                await food_component_service.normalize_component(
                    db,
                    component,
                    source="user_corrected",
                    sort_order=index,
                )
            )
        normalized = [component for component in normalized if component.name]
        return food_component_service.summarize(normalized)

    def _apply_feedback_breakdown(
        self,
        food_log: FoodLog,
        correction_result: dict,
        breakdown,
    ) -> None:
        dish_name = str(correction_result.get("dish") or food_log.dish_name).strip()
        if dish_name:
            food_log.dish_name = dish_name[:180]
        food_log.calories = breakdown.calories
        food_log.protein_g = Decimal(str(breakdown.protein_g))
        food_log.carbs_g = Decimal(str(breakdown.carbs_g))
        food_log.fat_g = Decimal(str(breakdown.fat_g))
        food_log.estimated_weight_g = self._decimal_or_none(breakdown.estimated_weight_g)
        food_log.portion_size = breakdown.portion_size
        food_log.portion_confidence = breakdown.portion_confidence
        food_log.calories_min = breakdown.calories_min
        food_log.calories_max = breakdown.calories_max
        food_log.confidence_level = self._normalize_confidence(
            correction_result.get("confidence_level") or breakdown.portion_confidence
        )
        food_log.components.clear()
        food_log.components.extend(
            self._component_entity(component, index)
            for index, component in enumerate(breakdown.components)
        )

    def _food_log_ai_snapshot(self, food_log: FoodLog) -> dict:
        return {
            "id": food_log.id,
            "dish": food_log.dish_name,
            "confidence_level": food_log.confidence_level,
            "calories": food_log.calories,
            "protein_g": float(food_log.protein_g),
            "carbs_g": float(food_log.carbs_g),
            "fat_g": float(food_log.fat_g),
            "estimated_weight_g": (
                float(food_log.estimated_weight_g)
                if food_log.estimated_weight_g is not None
                else None
            ),
            "calories_min": food_log.calories_min,
            "calories_max": food_log.calories_max,
            "components": [
                self._component_snapshot(component) for component in food_log.components
            ],
            "raw_ai_response": food_log.raw_ai_response or {},
        }

    def _record_text_feedback(
        self,
        food_log: FoodLog,
        *,
        feedback_id: int | None,
        correction_text: str,
        status: str,
        correction_result: dict,
    ) -> None:
        raw_ai_response = dict(food_log.raw_ai_response or {})
        corrections = list(raw_ai_response.get("text_corrections") or [])
        corrections.append(
            {
                "feedback_id": feedback_id,
                "corrected_at": datetime.now(UTC).isoformat(),
                "correction_text": correction_text,
                "status": status,
                "correction_result": correction_result,
            }
        )
        raw_ai_response["text_corrections"] = corrections[-20:]
        food_log.raw_ai_response = raw_ai_response

    async def _get_owned_log(self, db: AsyncSession, *, user_id: int, log_id: int) -> FoodLog:
        food_log = await food_log_repository.get_owned(db, user_id=user_id, food_log_id=log_id)
        if not food_log:
            raise AppError("Food log not found.", status_code=404, code="food_log_not_found")
        return food_log

    def _component_entity(self, component, sort_order: int) -> FoodLogComponent:
        return FoodLogComponent(
            sort_order=sort_order,
            nutrition_food_item_id=component.nutrition_food_item_id,
            name=component.name,
            category=component.category,
            estimated_g=self._decimal_or_none(component.estimated_g),
            calories=component.calories,
            protein_g=Decimal(str(component.protein_g)),
            carbs_g=Decimal(str(component.carbs_g)),
            fat_g=Decimal(str(component.fat_g)),
            confidence_level=self._normalize_confidence(component.confidence_level),
            source=component.source,
            nutrition_source=component.nutrition_source,
            nutrition_source_id=component.nutrition_source_id,
            adjustment_options=component.adjustment_options,
            raw_component=component.raw_component,
        )

    def _apply_component_values(self, target: FoodLogComponent, component) -> None:
        target.nutrition_food_item_id = component.nutrition_food_item_id
        target.name = component.name
        target.category = component.category
        target.estimated_g = self._decimal_or_none(component.estimated_g)
        target.calories = component.calories
        target.protein_g = Decimal(str(component.protein_g))
        target.carbs_g = Decimal(str(component.carbs_g))
        target.fat_g = Decimal(str(component.fat_g))
        target.confidence_level = self._normalize_confidence(component.confidence_level)
        target.source = component.source
        target.nutrition_source = component.nutrition_source
        target.nutrition_source_id = component.nutrition_source_id
        target.adjustment_options = component.adjustment_options
        target.raw_component = component.raw_component

    def _apply_manual_nutrition(self, component: FoodLogComponent, data: dict) -> None:
        if data.get("calories") is not None:
            component.calories = self._safe_int(data.get("calories"), upper=5000)
        if data.get("protein_g") is not None:
            component.protein_g = Decimal(str(self._safe_float(data.get("protein_g"), upper=500)))
        if data.get("carbs_g") is not None:
            component.carbs_g = Decimal(str(self._safe_float(data.get("carbs_g"), upper=800)))
        if data.get("fat_g") is not None:
            component.fat_g = Decimal(str(self._safe_float(data.get("fat_g"), upper=500)))

    def _recalculate_from_components(self, food_log: FoodLog) -> None:
        components = sorted(food_log.components, key=lambda component: component.sort_order)
        calories = min(sum(component.calories for component in components), 5000)
        protein_g = sum((component.protein_g for component in components), Decimal("0"))
        carbs_g = sum((component.carbs_g for component in components), Decimal("0"))
        fat_g = sum((component.fat_g for component in components), Decimal("0"))
        estimated_weight_g = sum(
            (
                component.estimated_g
                for component in components
                if component.estimated_g is not None
            ),
            Decimal("0"),
        )
        portion_confidence = self._components_confidence(components)
        calories_min, calories_max = self._calorie_range(calories, portion_confidence)

        food_log.calories = min(calories, 5000)
        food_log.protein_g = min(protein_g, Decimal("500"))
        food_log.carbs_g = min(carbs_g, Decimal("800"))
        food_log.fat_g = min(fat_g, Decimal("500"))
        food_log.estimated_weight_g = estimated_weight_g if components else None
        food_log.portion_size = (
            self._portion_size(float(estimated_weight_g)) if components else None
        )
        food_log.portion_confidence = portion_confidence
        food_log.calories_min = calories_min
        food_log.calories_max = calories_max

    def _component_in_log(self, food_log: FoodLog, component_id: int) -> FoodLogComponent:
        for component in food_log.components:
            if component.id == component_id:
                return component
        raise AppError(
            "Food log component not found.",
            status_code=404,
            code="food_log_component_not_found",
        )

    def _next_component_sort_order(self, food_log: FoodLog) -> int:
        if not food_log.components:
            return 0
        return max(component.sort_order for component in food_log.components) + 1

    def _component_snapshot(self, component: FoodLogComponent) -> dict:
        raw_component = dict(component.raw_component or {})
        return {
            "id": component.id,
            "name": component.name,
            "lookup_name": raw_component.get("lookup_name"),
            "category": component.category,
            "estimated_g": (
                float(component.estimated_g) if component.estimated_g is not None else None
            ),
            "estimated_g_min": raw_component.get("estimated_g_min"),
            "estimated_g_max": raw_component.get("estimated_g_max"),
            "calories": component.calories,
            "protein_g": float(component.protein_g),
            "carbs_g": float(component.carbs_g),
            "fat_g": float(component.fat_g),
            "confidence_level": component.confidence_level,
            "visual_evidence": raw_component.get("visual_evidence") or [],
            "reasoning": raw_component.get("reasoning"),
            "alternatives": raw_component.get("alternatives") or [],
            "protein_type_confidence": raw_component.get("protein_type_confidence"),
            "source": component.source,
            "nutrition_source": component.nutrition_source,
            "nutrition_source_id": component.nutrition_source_id,
            "nutrition_food_item_id": component.nutrition_food_item_id,
        }

    def _record_component_correction(
        self,
        food_log: FoodLog,
        *,
        action: str,
        previous_values: dict | None,
        new_values: dict | None,
    ) -> None:
        raw_ai_response = dict(food_log.raw_ai_response or {})
        corrections = list(raw_ai_response.get("component_corrections") or [])
        corrections.append(
            {
                "action": action,
                "corrected_at": datetime.now(UTC).isoformat(),
                "previous_values": previous_values,
                "new_values": new_values,
            }
        )
        raw_ai_response["component_corrections"] = corrections[-20:]
        food_log.raw_ai_response = raw_ai_response

    def _components_confidence(self, components: list[FoodLogComponent]) -> str:
        if not components:
            return ConfidenceLevel.LOW.value
        values = [component.confidence_level for component in components]
        if ConfidenceLevel.LOW.value in values:
            return ConfidenceLevel.LOW.value
        if ConfidenceLevel.MEDIUM.value in values:
            return ConfidenceLevel.MEDIUM.value
        return ConfidenceLevel.HIGH.value

    def _calorie_range(self, calories: int, confidence: str) -> tuple[int, int]:
        if calories <= 0:
            return 0, 0
        margins = {
            ConfidenceLevel.HIGH.value: Decimal("0.10"),
            ConfidenceLevel.MEDIUM.value: Decimal("0.18"),
            ConfidenceLevel.LOW.value: Decimal("0.28"),
        }
        margin = margins.get(confidence, Decimal("0.20"))
        value = Decimal(calories)
        lower = int(value * (Decimal("1") - margin))
        upper = min(int(value * (Decimal("1") + margin)), 5000)
        return lower, upper

    def _portion_size(self, estimated_weight_g: float | None) -> str | None:
        if estimated_weight_g is None:
            return None
        if estimated_weight_g < 300:
            return "small"
        if estimated_weight_g < 650:
            return "medium"
        return "large"

    def _decimal_or_none(self, value: object) -> Decimal | None:
        if value is None:
            return None
        return Decimal(str(value))

    def _safe_float(self, value: object, *, upper: float) -> float:
        try:
            parsed = float(value or 0)
        except (TypeError, ValueError):
            parsed = 0
        return max(0, min(parsed, upper))

    def _safe_int(self, value: object, *, upper: int) -> int:
        return int(round(self._safe_float(value, upper=float(upper))))

    def _normalize_confidence(self, value: object) -> str:
        parsed = str(value or ConfidenceLevel.MEDIUM.value).lower()
        allowed = {item.value for item in ConfidenceLevel}
        return parsed if parsed in allowed else ConfidenceLevel.MEDIUM.value

    def _normalize_items(self, value: object) -> list[str]:
        if not isinstance(value, list):
            return []
        return [str(item)[:120] for item in value if item]

    async def _learning_hints_for_ai_result(
        self,
        db: AsyncSession,
        ai_result: dict,
    ) -> list[dict]:
        if not self._should_consider_learning_hints(ai_result):
            return []

        feedback_items = await food_analysis_feedback_repository.learning_hints(
            db,
            terms=self._analysis_learning_terms(ai_result),
            limit=6,
        )
        return [self._feedback_hint(item) for item in feedback_items]

    def _should_consider_learning_hints(self, ai_result: dict) -> bool:
        if not bool(ai_result.get("food_detected", True)):
            return False
        confidence = self._normalize_confidence(ai_result.get("confidence_level"))
        if confidence != ConfidenceLevel.HIGH.value:
            return True
        return self._needs_component_validation(ai_result) or self._needs_component_refinement(
            ai_result
        )

    def _analysis_learning_terms(self, ai_result: dict) -> list[str]:
        values = [
            ai_result.get("dish"),
            ai_result.get("dish_name"),
            *self._normalize_items(ai_result.get("detected_items")),
        ]
        for component in self._raw_components(ai_result):
            values.extend(
                [
                    self._component_text(component, "name", "component", "item", "ingredient"),
                    self._component_text(component, "lookup_name", "search_term"),
                    self._component_text(component, "category"),
                ]
            )
        return self._learning_terms(*values).split()

    def _learning_terms(self, *values: object) -> str:
        stop_words = {
            "con",
            "del",
            "las",
            "los",
            "the",
            "and",
            "food",
            "plato",
            "comida",
            "frito",
            "frita",
            "cooked",
            "fried",
        }
        terms: list[str] = []
        seen: set[str] = set()

        def add_text(value: object) -> None:
            if isinstance(value, list):
                for item in value:
                    add_text(item)
                return
            if isinstance(value, dict):
                for item in value.values():
                    add_text(item)
                return
            normalized = normalize_food_text(str(value or ""))
            for term in normalized.replace("_", " ").split():
                if len(term) < 3 or term in stop_words or term in seen:
                    continue
                seen.add(term)
                terms.append(term)

        for value in values:
            add_text(value)
        return " ".join(terms)[:500]

    def _feedback_hint(self, feedback: FoodAnalysisFeedback) -> dict:
        return {
            "corrected_dish_name": feedback.corrected_dish_name,
            "correction_text": feedback.correction_text[:300],
            "confirmed_components": feedback.confirmed_components[:8]
            if isinstance(feedback.confirmed_components, list)
            else [],
            "learning_terms": feedback.learning_terms,
        }

    async def _refine_components_if_needed(
        self,
        *,
        image_url: str,
        ai_result: dict,
    ) -> dict:
        if not self._needs_component_refinement(ai_result):
            return {
                **ai_result,
                "backend_component_refinement": {
                    "attempted": False,
                    "reason": "initial_components_sufficient",
                },
            }

        try:
            refinement = await groq_service.refine_food_components(image_url, ai_result)
        except AppError as exc:
            return {
                **ai_result,
                "nutrition_warnings": [
                    *self._normalize_items(ai_result.get("nutrition_warnings")),
                    "Ingredient decomposition retry failed; initial analysis was used.",
                ],
                "backend_component_refinement": {
                    "attempted": True,
                    "status": "failed",
                    "code": exc.code,
                },
            }

        merged = self._merge_component_refinement(ai_result, refinement)
        return {
            **merged,
            "backend_component_refinement": {
                "attempted": True,
                "status": "merged" if merged is not ai_result else "no_useful_components",
                "component_count": len(self._raw_components(merged)),
            },
        }

    async def _validate_components_if_needed(
        self,
        *,
        image_url: str,
        ai_result: dict,
        learning_hints: list[dict] | None = None,
    ) -> dict:
        ai_result = self._apply_component_uncertainty_rules(ai_result)
        if not self._needs_component_validation(ai_result):
            return {
                **ai_result,
                "backend_component_validation": {
                    "attempted": False,
                    "reason": "component_visual_evidence_sufficient",
                    "learning_hint_count": len(learning_hints or []),
                },
            }

        try:
            validation = await groq_service.validate_food_components(
                image_url,
                ai_result,
                learning_hints=learning_hints,
            )
        except AppError as exc:
            return {
                **ai_result,
                "nutrition_warnings": [
                    *self._normalize_items(ai_result.get("nutrition_warnings")),
                    "Component visual validation failed; uncertainty rules were applied.",
                ],
                "backend_component_validation": {
                    "attempted": True,
                    "status": "failed",
                    "code": exc.code,
                    "learning_hint_count": len(learning_hints or []),
                },
            }

        merged = self._merge_component_validation(ai_result, validation)
        merged = self._apply_component_uncertainty_rules(merged)
        return {
            **merged,
            "backend_component_validation": {
                "attempted": True,
                "status": "merged" if merged is not ai_result else "no_useful_validation",
                "component_count": len(self._raw_components(merged)),
                "learning_hint_count": len(learning_hints or []),
            },
        }

    def _needs_component_refinement(self, ai_result: dict) -> bool:
        if not bool(ai_result.get("food_detected", True)):
            return False

        components = self._raw_components(ai_result)
        if not components:
            return True

        weak_components = sum(1 for component in components if self._is_weak_component(component))
        if weak_components == len(components):
            return True
        if self._regional_template_needs_visual_review(ai_result, components):
            return True
        return len(components) == 1 and self._single_component_matches_dish(
            ai_result,
            components[0],
        )

    def _needs_component_validation(self, ai_result: dict) -> bool:
        if not bool(ai_result.get("food_detected", True)):
            return False

        components = self._raw_components(ai_result)
        if not components:
            return False

        return any(self._component_needs_visual_validation(component) for component in components)

    def _component_needs_visual_validation(self, component: dict) -> bool:
        if not self._is_visually_sensitive_component(component):
            return False

        confidence = self._normalize_confidence(component.get("confidence_level"))
        protein_confidence = self._normalize_optional_confidence(
            component.get("protein_type_confidence")
        )
        if (
            self._is_protein_component(component)
            and protein_confidence != ConfidenceLevel.HIGH.value
        ):
            return True
        if confidence != ConfidenceLevel.HIGH:
            return True
        return not self._component_has_visual_reasoning(component)

    def _merge_component_validation(self, ai_result: dict, validation: dict) -> dict:
        current_components = self._raw_components(ai_result)
        merged_components = []
        for index, validated_component in enumerate(self._raw_components(validation)):
            current_component = (
                current_components[index] if index < len(current_components) else {}
            )
            merged_component = self._merge_component_metadata(
                current_component,
                validated_component,
            )
            if not self._is_weak_component(merged_component):
                merged_components.append(merged_component)

        if not merged_components:
            return ai_result

        merged = {**ai_result, "components": merged_components}
        if validation.get("dish"):
            merged["dish"] = validation["dish"]

        classification = dict(merged.get("classification") or {})
        classification["components"] = merged_components
        if validation.get("dish") and not classification.get("main_dish"):
            classification["main_dish"] = validation["dish"]
        merged["classification"] = classification

        for key in ("component_validation_notes", "nutrition_warnings"):
            if isinstance(validation.get(key), list):
                merged[key] = validation[key]
        return merged

    def _merge_component_metadata(self, current: dict, validated: dict) -> dict:
        merged = {**current, **validated}
        for key in ("estimated_g", "grams", "weight_g", "portion_g", "min_g", "max_g"):
            if merged.get(key) in (None, "", 0) and current.get(key) not in (None, ""):
                merged[key] = current[key]
        if not merged.get("lookup_name") and current.get("lookup_name"):
            merged["lookup_name"] = current["lookup_name"]
        merged["visual_validation"] = {
            "validated": True,
            "previous_name": current.get("name") or current.get("component"),
            "previous_lookup_name": current.get("lookup_name"),
        }
        return merged

    def _apply_component_uncertainty_rules(self, ai_result: dict) -> dict:
        components = self._raw_components(ai_result)
        if not components:
            return ai_result

        changed = False
        updated_components = []
        for component in components:
            updated = dict(component)
            if self._is_protein_component(updated):
                protein_confidence = self._normalize_optional_confidence(
                    updated.get("protein_type_confidence")
                )
                if protein_confidence is None:
                    protein_confidence = (
                        ConfidenceLevel.MEDIUM.value
                        if self._component_has_visual_reasoning(updated)
                        else ConfidenceLevel.LOW.value
                    )
                    updated["protein_type_confidence"] = protein_confidence
                    changed = True
                current_confidence = self._normalize_confidence(
                    updated.get("confidence_level")
                )
                if CONFIDENCE_RANK[protein_confidence] < CONFIDENCE_RANK[current_confidence]:
                    updated["confidence_level"] = protein_confidence
                    changed = True
            updated_components.append(updated)

        if not changed:
            return ai_result

        merged = {**ai_result, "components": updated_components}
        classification = dict(merged.get("classification") or {})
        classification["components"] = updated_components
        merged["classification"] = classification
        return merged

    def _regional_template_needs_visual_review(
        self,
        ai_result: dict,
        components: list[dict],
    ) -> bool:
        template = find_dish_template(ai_result.get("dish") or ai_result.get("dish_name"))
        if not template or len(components) > 4:
            return False

        expected_categories = {
            component.category
            for component in template.components
            if component.category != "cooking_oil"
        }
        detected_categories = set()
        for component in components:
            category = self._component_category(component)
            if category:
                detected_categories.add(category)
        return bool(expected_categories - detected_categories)

    def _component_category(self, component: dict) -> str | None:
        category = normalize_food_text(str(component.get("category") or ""))
        name = self._component_text(component, "name", "component", "item", "ingredient")
        lookup_name = self._component_text(
            component,
            "lookup_name",
            "search_term",
            "external_search_term",
            "database_query",
        )
        entry = find_nutrition_entry(lookup_name or name, category)
        if entry:
            return entry.category
        return category or None

    def _is_visually_sensitive_component(self, component: dict) -> bool:
        category = self._component_category(component)
        if category in VISUALLY_SENSITIVE_COMPONENT_CATEGORIES:
            return True
        text = normalize_food_text(
            " ".join(
                item
                for item in (
                    self._component_text(component, "name", "component", "item", "ingredient"),
                    self._component_text(
                        component,
                        "lookup_name",
                        "search_term",
                        "external_search_term",
                        "database_query",
                    ),
                )
                if item
            )
        )
        sensitive_terms = PROTEIN_COMPONENT_TERMS | {
            "aceite",
            "camote",
            "frejol",
            "habas",
            "papa",
            "salsa",
        }
        return any(term in text for term in sensitive_terms)

    def _is_protein_component(self, component: dict) -> bool:
        category = self._component_category(component)
        if category in PROTEIN_COMPONENT_CATEGORIES:
            return True
        text = normalize_food_text(
            " ".join(
                item
                for item in (
                    self._component_text(component, "name", "component", "item", "ingredient"),
                    self._component_text(
                        component,
                        "lookup_name",
                        "search_term",
                        "external_search_term",
                        "database_query",
                    ),
                )
                if item
            )
        )
        return any(term in text for term in PROTEIN_COMPONENT_TERMS)

    def _component_has_visual_reasoning(self, component: dict) -> bool:
        evidence = component.get("visual_evidence")
        if isinstance(evidence, list):
            has_evidence = any(str(item).strip() for item in evidence)
        else:
            has_evidence = bool(str(evidence or "").strip())
        reasoning = str(
            component.get("reasoning")
            or component.get("decision_reason")
            or component.get("why_this_component")
            or ""
        ).strip()
        return has_evidence and bool(reasoning)

    def _normalize_optional_confidence(self, value: object) -> str | None:
        if value in (None, ""):
            return None
        return self._normalize_confidence(value)

    def _is_weak_component(self, component: dict) -> bool:
        name = self._component_text(component, "name", "component", "item", "ingredient")
        lookup_name = self._component_text(
            component,
            "lookup_name",
            "search_term",
            "external_search_term",
            "database_query",
        )
        has_portion = any(
            self._safe_float(component.get(key), upper=5000) > 0
            for key in ("estimated_g", "grams", "weight_g", "portion_g", "min_g", "max_g")
        )
        return not name or not (lookup_name or name) or not has_portion

    def _single_component_matches_dish(self, ai_result: dict, component: dict) -> bool:
        dish = normalize_food_text(ai_result.get("dish") or ai_result.get("dish_name"))
        name = normalize_food_text(
            self._component_text(component, "name", "component", "item", "ingredient")
        )
        if not dish or not name:
            return False
        return dish == name or dish in name or name in dish

    def _merge_component_refinement(self, ai_result: dict, refinement: dict) -> dict:
        refined_components = self._raw_components(refinement)
        useful_components = [
            component for component in refined_components if not self._is_weak_component(component)
        ]
        if not useful_components:
            return ai_result

        merged = {**ai_result, "components": useful_components}
        if refinement.get("dish"):
            merged["dish"] = refinement["dish"]

        classification = dict(merged.get("classification") or {})
        classification["components"] = useful_components
        if refinement.get("dish") and not classification.get("main_dish"):
            classification["main_dish"] = refinement["dish"]
        merged["classification"] = classification

        for key in ("hidden_calorie_factors", "nutrition_warnings"):
            if isinstance(refinement.get(key), list):
                merged[key] = refinement[key]
        return merged

    def _raw_components(self, ai_result: dict) -> list[dict]:
        raw_components = ai_result.get("components")
        if raw_components is None:
            classification = ai_result.get("classification")
            if isinstance(classification, dict):
                raw_components = classification.get("components")
        if not isinstance(raw_components, list):
            return []
        return [item for item in raw_components if isinstance(item, dict)]

    def _component_text(self, component: dict, *keys: str) -> str:
        for key in keys:
            value = component.get(key)
            if value not in (None, ""):
                return str(value).strip()
        aliases = component.get("external_search_terms")
        if isinstance(aliases, list):
            for alias in aliases:
                if alias not in (None, ""):
                    return str(alias).strip()
        return ""

    def _resolve_dish_name(self, ai_result: dict) -> str:
        preferred_candidate = self._preferred_dish_candidate(ai_result)
        if preferred_candidate:
            return preferred_candidate[:180]
        candidates = self._dish_name_candidates(ai_result)
        if candidates:
            return candidates[0][:180]
        return "Unknown food"

    def _preferred_dish_candidate(self, ai_result: dict) -> str | None:
        dish_candidates = ai_result.get("dish_candidates")
        if not isinstance(dish_candidates, list):
            return None

        ranked_candidates: list[tuple[int, str]] = []
        confidence_rank = {
            ConfidenceLevel.HIGH.value: 0,
            ConfidenceLevel.MEDIUM.value: 1,
            ConfidenceLevel.LOW.value: 2,
        }
        for index, item in enumerate(dish_candidates):
            if isinstance(item, dict):
                name = item.get("name") or item.get("dish") or item.get("main_dish")
                confidence = self._normalize_confidence(item.get("confidence_level"))
            else:
                name = item
                confidence = ConfidenceLevel.MEDIUM.value
            normalized_name = normalize_food_text(str(name or ""))
            if normalized_name:
                ranked_candidates.append(
                    (confidence_rank.get(confidence, 1) * 100 + index, str(name).strip())
                )
        if not ranked_candidates:
            return None
        return min(ranked_candidates, key=lambda candidate: candidate[0])[1]

    def _dish_name_candidates(self, ai_result: dict) -> list[str]:
        candidates: list[str] = []
        seen: set[str] = set()

        def add(value: object) -> None:
            if not value:
                return
            candidate = str(value).strip()
            normalized = normalize_food_text(candidate)
            if not normalized or normalized in seen:
                return
            seen.add(normalized)
            candidates.append(candidate[:180])

        add(ai_result.get("dish"))
        add(ai_result.get("dish_name"))

        classification = ai_result.get("classification")
        if isinstance(classification, dict):
            add(classification.get("main_dish"))

        dish_candidates = ai_result.get("dish_candidates")
        if isinstance(dish_candidates, list):
            for item in dish_candidates:
                if isinstance(item, dict):
                    add(item.get("name") or item.get("dish") or item.get("main_dish"))
                else:
                    add(item)

        detected_items = ai_result.get("detected_items")
        if isinstance(detected_items, list):
            for item in detected_items:
                add(item)

        components = ai_result.get("components")
        if isinstance(components, list):
            for component in components:
                if isinstance(component, dict):
                    add(
                        component.get("name")
                        or component.get("component")
                        or component.get("item")
                        or component.get("ingredient")
                    )
                else:
                    add(component)

        return candidates

    def _pipeline_metadata(
        self,
        *,
        filename: str | None,
        content_type: str,
        size_bytes: int,
        image_url: str,
        ai_result: dict,
        component_count: int,
    ) -> dict:
        return {
            "image_validation": {
                "accepted": True,
                "filename": filename,
                "content_type": content_type,
                "size_bytes": size_bytes,
            },
            "preprocessing": {
                "storage": "cloudinary",
                "image_url": image_url,
                "note": "Image is validated and stored before Groq vision analysis.",
            },
            "food_detection": {
                "food_detected": bool(ai_result.get("food_detected", True)),
                "detected_items": self._normalize_items(ai_result.get("detected_items")),
                "component_count": component_count,
            },
            "nutrition_validation": {
                "warnings": self._nutrition_warnings(ai_result),
            },
        }

    def _nutrition_warnings(self, ai_result: dict) -> list[str]:
        warnings = []
        calories = self._safe_float(ai_result.get("calories"), upper=5000)
        protein = self._safe_float(ai_result.get("protein_g"), upper=500)
        carbs = self._safe_float(ai_result.get("carbs_g"), upper=800)
        fat = self._safe_float(ai_result.get("fat_g"), upper=500)
        macro_calories = protein * 4 + carbs * 4 + fat * 9
        if calories and abs(macro_calories - calories) / max(calories, 1) > 0.35:
            warnings.append("Calories and macros are not tightly aligned; treat as estimate.")
        raw_warnings = ai_result.get("nutrition_warnings")
        if isinstance(raw_warnings, list):
            warnings.extend(str(item)[:160] for item in raw_warnings if item)
        return warnings

    def _goals_from_profile(self, profile) -> NutritionGoalsDTO | None:
        if profile is None:
            return None
        return NutritionGoalsDTO(
            calories=profile.daily_calorie_goal,
            protein_g=profile.daily_protein_goal_g,
            carbs_g=profile.daily_carbs_goal_g,
            fat_g=profile.daily_fat_goal_g,
            bmr=profile.bmr,
            tdee=profile.tdee,
        )

    def _progress_from_summary(
        self,
        summary: dict,
        goals: NutritionGoalsDTO | None,
    ) -> DailyMacroProgressDTO | None:
        if goals is None or goals.calories is None:
            return None
        return DailyMacroProgressDTO(
            calories_pct=self._pct(summary["calories"], goals.calories),
            protein_pct=self._pct(summary["protein_g"], goals.protein_g),
            carbs_pct=self._pct(summary["carbs_g"], goals.carbs_g),
            fat_pct=self._pct(summary["fat_g"], goals.fat_g),
            remaining_calories=goals.calories - summary["calories"],
        )

    def _pct(self, value: float, goal: float | None) -> float | None:
        if goal in (None, 0):
            return None
        return round((float(value) / float(goal)) * 100, 2)

    def _goals_message(self, goals_ready: bool, missing_fields: list[str]) -> str:
        if goals_ready:
            return "Daily nutrition goals are ready."
        if missing_fields == ["profile"]:
            return "Create your profile to calculate daily nutrition goals."
        return "Complete your profile to calculate daily nutrition goals."


def groq_service_model_name() -> str:
    from app.core.config import get_settings

    return get_settings().GROQ_VISION_MODEL


food_service = FoodService()
