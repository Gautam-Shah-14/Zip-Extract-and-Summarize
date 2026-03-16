from fastapi import APIRouter, File, UploadFile
from app.controllers.summary_controller import summarize_zip
from app.schemas.summary import SummaryResponse

router = APIRouter(prefix="/summaries", tags=["summaries"])


@router.post("/zip", response_model=SummaryResponse)
async def summarize_zip_endpoint(
    file: UploadFile = File(..., description="Zip file containing markdown/README files"),
):
    return await summarize_zip(file=file)
