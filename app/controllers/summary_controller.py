from fastapi import HTTPException, UploadFile
from app.services.summarize_service import summarize_zip_bytes


async def summarize_zip(file: UploadFile):
    try:
        zip_bytes = await file.read()
        if not zip_bytes:
            raise ValueError("Uploaded file is empty.")
        return await summarize_zip_bytes(zip_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
