from app.dtos.hydration_dto import HydrationLogDTO
from app.entities.hydration import HydrationLog


def to_hydration_log_dto(hydration_log: HydrationLog) -> HydrationLogDTO:
    return HydrationLogDTO.model_validate(hydration_log)
