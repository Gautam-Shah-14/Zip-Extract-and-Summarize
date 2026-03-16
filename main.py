import logging

from fastapi import FastAPI
from app.routes import api_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(title="Zip README Summarizer")
app.include_router(api_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
