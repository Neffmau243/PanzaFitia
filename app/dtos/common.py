from pydantic import BaseModel, ConfigDict


class DTO(BaseModel):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class MessageResponse(DTO):
    message: str


class PaginationMeta(DTO):
    limit: int
    offset: int
    total: int | None = None
