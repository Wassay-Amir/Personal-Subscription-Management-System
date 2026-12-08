from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RecordIn(BaseModel):
    """Body for creating or updating a subscription."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    billing_cycle: Literal["weekly", "monthly", "yearly"]
    renewal_date: date  # "YYYY-MM-DD", must be a real date
    status: Literal["active", "cancelled", "expired"] = "active"
    phone: str = Field(pattern=r"^\+?\d{7,15}$")  # stored encrypted
