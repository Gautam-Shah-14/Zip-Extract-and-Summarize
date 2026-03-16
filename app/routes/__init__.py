from fastapi import APIRouter
from app.routes.summary_routes import router as summary_router
from app.routes.log_routes import router as log_router

api_router = APIRouter()
api_router.include_router(summary_router)
api_router.include_router(log_router)
