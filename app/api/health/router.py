from fastapi import APIRouter

from app.api.health.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> HealthResponse:
    """Liveness only: the process is up and answering requests."""
    return HealthResponse(status="ok")
