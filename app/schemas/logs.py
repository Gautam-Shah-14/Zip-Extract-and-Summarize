from typing import Dict, Optional

from pydantic import BaseModel, Field


class LogEntry(BaseModel):
    timestamp: Optional[str] = Field(None, description="UTC timestamp in ISO format")
    file: Optional[str] = Field(None, description="Log file name")
    model: str = Field(..., description="Model used for generation")
    temperature: float = Field(..., description="Generation temperature")
    ai_agents: Dict[str, str] = Field(..., description="Agent name to response mapping")

    class Config:
        extra = "allow"
