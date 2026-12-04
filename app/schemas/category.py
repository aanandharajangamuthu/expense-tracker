from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

CategoryType = Literal["income", "expense"]


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    category_type: CategoryType


class CategoryUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )
    category_type: CategoryType | None = None


class CategoryResponse(BaseModel):
    id: int
    user_id: int
    name: str
    category_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)