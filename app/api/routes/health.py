from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()


@router.get("/health")
def healthcheck():
    return JSONResponse({"status": "ok"})

