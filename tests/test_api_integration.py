
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from logsage_ai.api.main import app, GoogleAPIError
from logsage_ai.investigation.schemas import InvestigationReport


client = TestClient(app)


VALID_LOG = (
    "nova-api.log 2017-05-14 19:39:01.445 25746 "
    "INFO nova.osapi_compute.wsgi.server Instance started"
)


@pytest.fixture
def investigation_payload():
    return {
        "predictions": [
            {
                "Date": "2017-05-14",
                "Time": "19:39:01.445",
                "LogLevel": "ERROR",
                "Component": "nova.compute.manager",
                "Content": "Instance failed to start",
                "Prediction": 1,
                "Anomaly_Score": 0.85,
                "Original_Log_ID": 100
            }
        ],
        "log_id": 0
    }


@pytest.fixture
def mock_report():
    return InvestigationReport(
        incident_assessment="Potential instance failure",
        event_timeline=["Instance failed to start"],
        affected_components=["nova.compute.manager"],
        possible_root_cause="Insufficient evidence",
        supporting_evidence=["Log ID 100"],
        recommended_actions=["Inspect instance logs"],
        limitations=["Limited log evidence"]
    )


# -------------------------
# Health endpoint
# -------------------------

def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "LogSage AI"


# -------------------------
# Prediction endpoint
# -------------------------

def test_valid_log_upload():

    response = client.post(
        "/predict",
        files={"file": ("sample.log", VALID_LOG, "text/plain")}
    )

    assert response.status_code == 200
    assert response.json()["total_valid_logs"] == 1


def test_prediction_response():

    response = client.post(
        "/predict",
        files={"file": ("sample.log", VALID_LOG, "text/plain")}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "sample.log"
    assert len(data["predictions"]) == data["total_valid_logs"]

    assert (
        data["suspicious_logs"] + data["not_flagged_logs"]
        == data["total_valid_logs"]
    )

    prediction = data["predictions"][0]

    assert prediction["Prediction"] in [0, 1]
    assert 0 <= prediction["Anomaly_Score"] <= 1


def test_unsupported_file_format():

    response = client.post(
        "/predict",
        files={"file": ("sample.txt", VALID_LOG, "text/plain")}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Please upload a .log file"


def test_empty_log_file():

    response = client.post(
        "/predict",
        files={"file": ("empty.log", "", "text/plain")}
    )

    assert response.status_code == 400


def test_invalid_log_file():

    response = client.post(
        "/predict",
        files={"file": ("invalid.log", "Invalid log", "text/plain")}
    )

    assert response.status_code == 400


def test_missing_upload_file():

    response = client.post("/predict")

    assert response.status_code == 422


# -------------------------
# Investigation endpoint
# -------------------------

def test_valid_investigation(investigation_payload, mock_report):

    with patch(
        "logsage_ai.api.main.investigate",
        return_value=mock_report
    ) as mock_investigate:

        response = client.post(
            "/investigate",
            json=investigation_payload
        )

        assert response.status_code == 200
        assert response.json()["report"] == mock_report.model_dump()

        mock_investigate.assert_called_once()


def test_invalid_log_id(investigation_payload):

    investigation_payload["log_id"] = 10

    response = client.post(
        "/investigate",
        json=investigation_payload
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid log ID"


def test_duplicate_original_log_ids(investigation_payload):

    duplicate = investigation_payload["predictions"][0].copy()
    investigation_payload["predictions"].append(duplicate)

    response = client.post(
        "/investigate",
        json=investigation_payload
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid original log IDs"


def test_invalid_timestamp(investigation_payload):

    investigation_payload["predictions"][0]["Date"] = "invalid-date"

    response = client.post(
        "/investigate",
        json=investigation_payload
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid log timestamp"


# Manual investigation of an unflagged log
def test_not_flagged_log(investigation_payload, mock_report):

    investigation_payload["predictions"][0]["Prediction"] = 0
    investigation_payload["predictions"][0]["Anomaly_Score"] = 0.40

    with patch(
        "logsage_ai.api.main.investigate",
        return_value=mock_report
    ) as mock_investigate:

        response = client.post(
            "/investigate",
            json=investigation_payload
        )

        assert response.status_code == 200
        assert response.json()["log_id"] == 100
        assert response.json()["report"] == mock_report.model_dump()

        mock_investigate.assert_called_once()

        df, selected_log = mock_investigate.call_args.args

        assert selected_log["Prediction"] == 0
        assert selected_log["Anomaly_Score"] == 0.40
        assert selected_log.name == 100


def test_original_log_id_preservation(
    investigation_payload, mock_report
):

    with patch(
        "logsage_ai.api.main.investigate",
        return_value=mock_report
    ) as mock_investigate:

        response = client.post(
            "/investigate",
            json=investigation_payload
        )

        assert response.status_code == 200
        assert response.json()["log_id"] == 100

        df, selected_log = mock_investigate.call_args.args

        assert selected_log.name == 100
        assert 100 in df.index


# Verify correct selection when multiple logs are provided
def test_manual_log_selection(
    investigation_payload, mock_report
):

    investigation_payload["predictions"].append({
        "Date": "2017-05-14",
        "Time": "19:39:00.445",
        "LogLevel": "WARNING",
        "Component": "nova.virt.libvirt.driver",
        "Content": "CPU affinity is not supported",
        "Prediction": 0,
        "Anomaly_Score": 0.40,
        "Original_Log_ID": 1578
    })

    investigation_payload["log_id"] = 1

    with patch(
        "logsage_ai.api.main.investigate",
        return_value=mock_report
    ) as mock_investigate:

        response = client.post(
            "/investigate",
            json=investigation_payload
        )

        assert response.status_code == 200
        assert response.json()["log_id"] == 1578

        mock_investigate.assert_called_once()

        df, selected_log = mock_investigate.call_args.args

        assert len(df) == 2
        assert selected_log.name == 1578
        assert selected_log["Prediction"] == 0
        assert selected_log["LogLevel"] == "WARNING"
        assert selected_log["Content"] == "CPU affinity is not supported"
        assert df["Timestamp"].is_monotonic_increasing


# -------------------------
# AI service error handling
# -------------------------

def test_ai_service_unavailable(investigation_payload):

    error = GoogleAPIError(
        503,
        {
            "error": {
                "code": 503,
                "message": "Service Unavailable",
                "status": "UNAVAILABLE"
            }
        }
    )

    with patch(
        "logsage_ai.api.main.investigate",
        side_effect=error
    ):

        response = client.post(
            "/investigate",
            json=investigation_payload
        )

    assert response.status_code == 503


def test_ai_service_failure(investigation_payload):

    error = GoogleAPIError(
        500,
        {
            "error": {
                "code": 500,
                "message": "AI request failed",
                "status": "INTERNAL"
            }
        }
    )

    with patch(
        "logsage_ai.api.main.investigate",
        side_effect=error
    ):

        response = client.post(
            "/investigate",
            json=investigation_payload
        )

    assert response.status_code == 502


# -------------------------
# Pydantic schema validation
# -------------------------

@pytest.mark.parametrize(
    "field, value",
    [
        ("LogLevel", "UNKNOWN"),
        ("Prediction", 2),
        ("Anomaly_Score", 1.5),
        ("Anomaly_Score", -0.5),
        ("Component", ""),
        ("Original_Log_ID", -1)
    ]
)
def test_invalid_prediction_fields(
    investigation_payload, field, value
):

    investigation_payload["predictions"][0][field] = value

    response = client.post(
        "/investigate",
        json=investigation_payload
    )

    assert response.status_code == 422


def test_empty_investigation_records():

    response = client.post(
        "/investigate",
        json={"predictions": [], "log_id": 0}
    )

    assert response.status_code == 422


def test_negative_log_id(investigation_payload):

    investigation_payload["log_id"] = -1

    response = client.post(
        "/investigate",
        json=investigation_payload
    )

    assert response.status_code == 422
