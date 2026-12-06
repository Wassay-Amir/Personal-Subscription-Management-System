
from pydantic import BaseModel, Field


class ValidationDemo(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    age: int = Field(gt=0, le=120)
