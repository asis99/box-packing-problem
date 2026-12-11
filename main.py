from fastapi import Body, FastAPI, HTTPException
from app.routers.packing import packing_router

MAX_PACKAGES = 500  # packing is a heuristic with ~O(n^3) worst case; keep requests bounded

app = FastAPI(
    title="Box Packing API",
    description="API for packing packages into boxes"
)

app.include_router(packing_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


