from typing import List

from fastapi import APIRouter
from app.controllers.log_controller import get_logs
from app.schemas.logs import LogEntry

router = APIRouter(prefix="/logs", tags=["logs"])


@router.get("", response_model=List[LogEntry])
def list_logs():
    return get_logs()
