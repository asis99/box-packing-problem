from pydantic import BaseModel, Field



# model to validate packages in the incoming request 
class PackageIn(BaseModel):
    id: int
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    length: float = Field(gt=0)
    weight: float = Field(gt=0)


# model t0 capture the final output 
class BoxResult(BaseModel):
    box_type: str
    package_ids: list[int]
    total_weight: float


# parent model to capture the required box to pack tht items
class PackResponse(BaseModel):
    boxes_needed: int
    boxes: list[BoxResult]
