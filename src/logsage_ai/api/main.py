
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import tempfile
import pandas as pd

from langchain_google_genai.chat_models import GoogleAPIError

from logsage_ai.inference.batch_predictor import batch_predict
from logsage_ai.investigation.investigator import investigate
from logsage_ai.api.schemas import InvestigationRequest


app = FastAPI(
    title="LogSage AI",
    description="Intelligent Incident Investigation Assistant",
    version="1.0.0"
)


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "LogSage AI"
    }


@app.post("/predict")
def predict(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".log"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a .log file"
        )

    with tempfile.TemporaryDirectory() as temp_dir:

        file_path = Path(temp_dir) / "uploaded.log"

        with open(file_path, "wb") as buffer:
            buffer.write(file.file.read())

        try:
            results = batch_predict(file_path)

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        suspicious_logs = results[
            results["Prediction"] == 1
        ]

        return {
            "filename": file.filename,
            "total_valid_logs": len(results),
            "suspicious_logs": len(suspicious_logs),
            "not_flagged_logs": len(results) - len(suspicious_logs),
            "predictions": results.to_dict(orient="records")
        }


@app.post("/investigate")
def investigate_log(request: InvestigationRequest):

    # Convert validated Pydantic objects into dictionaries
    records = [
        record.model_dump(exclude_none=True)
        for record in request.predictions
    ]

    df = pd.DataFrame(records)

    # Validate selected log ID
    if not 0 <= request.log_id < len(df):
        raise HTTPException(
            status_code=400,
            detail="Invalid log ID"
        )

    # Restore original log IDs
    if "Original_Log_ID" in df.columns:

        if (
            df["Original_Log_ID"].isna().any()
            or not df["Original_Log_ID"].is_unique
            or not pd.api.types.is_integer_dtype(df["Original_Log_ID"])
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid original log IDs"
            )

        df = df.set_index("Original_Log_ID")

    # Create and validate timestamps
    df["Timestamp"] = pd.to_datetime(
        df["Date"] + " " + df["Time"],
        errors="coerce"
    )

    if df["Timestamp"].isna().any():
        raise HTTPException(
            status_code=400,
            detail="Invalid log timestamp"
        )

    # Allow investigation of flagged and unflagged logs
    selected_log = df.iloc[request.log_id]

    df = df.sort_values("Timestamp")

    print("Investigation records received:", len(df))
    print("Selected original log ID:", selected_log.name)
    print("ML Prediction:", selected_log["Prediction"])

    # Run AI investigation
    try:
        report = investigate(df, selected_log)

    except GoogleAPIError as error:

        if "503" in str(error):
            raise HTTPException(
                status_code=503,
                detail="AI investigation is temporarily unavailable. Please try again later."
            ) from error

        raise HTTPException(
            status_code=502,
            detail="AI service request failed."
        ) from error

    return {
        "log_id": int(selected_log.name),
        "report": report.model_dump()
    }
