from pydantic import BaseModel, Field
from typing import Dict


class SummaryResponse(BaseModel):
    per_readme: Dict[str, str] = Field(..., description="Summary per README/markdown file")
    overall: str = Field(..., description="Overall summary across all files")
