import json
import os
from pathlib import Path

from pydantic import BaseModel, Field

from .packing import BoxType

BOX_CATALOGUE_PATH  = Path(__file__).parent / "boxes.json"


class _BoxConfig(BaseModel):
    name: str
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    length: float = Field(gt=0)
    maxWeight: float = Field(gt=0)


def load_catalogue(path: str | Path | None = None) -> list[BoxType]:
    # JSON  file with BOX_CATALOGUE_PATH
    path = Path(path or BOX_CATALOGUE_PATH)
    raw = json.loads(path.read_text())
    boxes = [_BoxConfig(**b) for b in raw]
    names = [b.name for b in boxes]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate box names in catalogue")
    return [BoxType(b.name, b.width, b.height, b.length, b.maxWeight) for b in boxes]
