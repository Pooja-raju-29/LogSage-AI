
import pytest
import pandas as pd
from unittest.mock import patch

from logsage_ai.investigation.workflow import workflow
from logsage_ai.investigation.investigator import investigate
from logsage_ai.investigation.schemas import InvestigationReport


@pytest.fixture
def sample_logs():

    request_id = "req-12345678-1234-1234-1234-123456789abc"

    df = pd.DataFrame([
        {
            "Timestamp": "2017-05-14 19:39:00",
            "LogLevel": "ERROR",
            "Component": "nova.compute.manager",
            "Content": f"[{request_id}] Instance failed at 192.168.1.10",
            "Prediction": 1,
            "Anomaly_Score": 0.85
        },
        {
            "Timestamp": "2017-05-14 19:39:10",
            "LogLevel": "WARNING",
            "Component": "nova.compute.manager",
            "Content": f"[{request_id}] Instance retry initiated",
            "Prediction": 0,
            "Anomaly_Score": 0.30
        },
        {
            "Timestamp": "2017-05-14 19:39:15",
            "LogLevel": "INFO",
            "Component": "nova.scheduler.host_manager",
            "Content": "Unrelated scheduler event",
            "Prediction": 0,
            "Anomaly_Score": 0.10
        },
        {
            "Timestamp": "2017-05-14 19:41:00",
            "LogLevel": "INFO",
            "Component": "nova.compute.manager",
            "Content": f"[{request_id}] Event outside time window",
            "Prediction": 0,
            "Anomaly_Score": 0.20
        }
    ])

    df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    return df


@pytest.fixture
def mock_report():

    return InvestigationReport(
        incident_assessment="Potential instance failure",
        event_timeline=[
            "Instance failed",
            "Instance retry initiated"
        ],
        affected_components=["nova.compute.manager"],
        possible_root_cause="Insufficient evidence",
        supporting_evidence=["Log ID 0", "Log ID 1"],
        recommended_actions=["Inspect instance logs"],
        limitations=["Limited evidence"]
    )


@pytest.fixture
def workflow_result(sample_logs, mock_report):

    with patch(
        "logsage_ai.investigation.workflow.generate_response",
        return_value=mock_report
    ):

        result = workflow.invoke({
            "df": sample_logs,
            "selected_log": sample_logs.iloc[0]
        })

    return result


# -------------------------
# Complete workflow
# -------------------------

def test_complete_workflow(workflow_result):

    assert "evidence" in workflow_result
    assert "safe_evidence" in workflow_result
    assert "report" in workflow_result


# -------------------------
# Evidence collection
# -------------------------

def test_evidence_time_window(workflow_result):

    evidence = workflow_result["evidence"]

    assert 0 in evidence.index
    assert 1 in evidence.index
    assert 3 not in evidence.index


def test_relevant_evidence_filtering(workflow_result):

    evidence = workflow_result["evidence"]

    assert len(evidence) == 2
    assert evidence.index.tolist() == [0, 1]
    assert 2 not in evidence.index


# -------------------------
# Evidence preparation
# -------------------------

def test_evidence_formatting(workflow_result):

    safe_evidence = workflow_result["safe_evidence"]

    assert isinstance(safe_evidence, str)
    assert "Log ID: 0" in safe_evidence
    assert "Log ID: 1" in safe_evidence
    assert "Instance failed" in safe_evidence
    assert "Instance retry initiated" in safe_evidence


def test_sensitive_data_redaction(workflow_result):

    safe_evidence = workflow_result["safe_evidence"]

    assert "192.168.1.10" not in safe_evidence
    assert "[REDACTED_IP]" in safe_evidence

    assert (
        "req-12345678-1234-1234-1234-123456789abc"
        in safe_evidence
    )


# -------------------------
# Prompt generation
# -------------------------

def test_prompt_generation(sample_logs, mock_report):

    with patch(
        "logsage_ai.investigation.workflow.generate_response",
        return_value=mock_report
    ) as mock_generate:

        workflow.invoke({
            "df": sample_logs,
            "selected_log": sample_logs.iloc[0]
        })

        mock_generate.assert_called_once()

        prompt = mock_generate.call_args.args[0]

        prompt_text = prompt.to_string()

        assert "Instance failed" in prompt_text
        assert "Instance retry initiated" in prompt_text
        assert "[REDACTED_IP]" in prompt_text

        assert "192.168.1.10" not in prompt_text
        assert "Unrelated scheduler event" not in prompt_text
        assert "Event outside time window" not in prompt_text


# -------------------------
# Structured report
# -------------------------

def test_structured_report(workflow_result, mock_report):

    report = workflow_result["report"]

    assert isinstance(report, InvestigationReport)
    assert report.model_dump() == mock_report.model_dump()


# -------------------------
# Error propagation
# -------------------------

def test_llm_error_propagation(sample_logs):

    with patch(
        "logsage_ai.investigation.workflow.generate_response",
        side_effect=RuntimeError("AI service unavailable")
    ):

        with pytest.raises(
            RuntimeError,
            match="AI service unavailable"
        ):

            workflow.invoke({
                "df": sample_logs,
                "selected_log": sample_logs.iloc[0]
            })


# -------------------------
# Investigator integration
# -------------------------

def test_investigator_integration(sample_logs, mock_report):

    with patch(
        "logsage_ai.investigation.workflow.generate_response",
        return_value=mock_report
    ) as mock_generate:

        report = investigate(
            sample_logs,
            sample_logs.iloc[0]
        )

        assert isinstance(report, InvestigationReport)
        assert report.model_dump() == mock_report.model_dump()

        mock_generate.assert_called_once()
