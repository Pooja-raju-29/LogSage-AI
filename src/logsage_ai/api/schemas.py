from pydantic import BaseModel, Field
from typing import Literal


class PredictionRecord(BaseModel):

    Date: str
    Time: str
    LogLevel: Literal[
        "INFO", "DEBUG", "WARNING",
        "WARN", "ERROR", "CRITICAL"
    ]
    Component: str = Field(min_length=1)
    Content: str
    Prediction: Literal[0, 1]
    Anomaly_Score: float = Field(ge=0, le=1)
    Original_Log_ID: int | None = Field(default=None, ge=0)


class InvestigationRequest(BaseModel):

    predictions: list[PredictionRecord] = Field(min_length=1)
    log_id: int = Field(ge=0)