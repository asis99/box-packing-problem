from fastapi import APIRouter
from fastapi import Body, FastAPI, HTTPException

from app.catalogue import load_catalogue
from app.pydantic_models.models import BoxResult, PackageIn, PackResponse
from app.packing import Item, UnpackableItemError, pack

packing_router = APIRouter(prefix='/api', tags=['packing'])

MAX_PACKAGES = 500 # To avoid compute bottle-neck for now

@packing_router.post(path='/pack')
def pack_packages(packages: list[PackageIn] = Body(..., min_length=1, max_length=MAX_PACKAGES),) -> PackResponse:
    CATALOGUE = load_catalogue()
    ids = [p.id for p in packages]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise HTTPException(422, detail=f"Duplicate package ids: {duplicates}")

    items = [Item(p.id, p.width, p.height, p.length, p.weight) for p in packages]
    try:
        boxes = pack(items, CATALOGUE)
    except UnpackableItemError as e:
        raise HTTPException(
            422, detail=f"Packages {e.item_ids} do not fit in any available box"
        )

    return PackResponse(
        boxes_needed=len(boxes),
        boxes=[
            BoxResult(
                box_type=b.box_type.name,
                package_ids=sorted(i.id for i in b.items),
                total_weight=b.total_weight,
            )
            for b in boxes
        ],
    )