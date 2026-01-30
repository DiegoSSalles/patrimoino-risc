
from pydantic import BaseModel

__all__ = ["MetaData"]


class MetaData(BaseModel):
    total_items: int
