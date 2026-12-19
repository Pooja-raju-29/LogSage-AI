import pytest
import pandas as pd

from logsage_ai.investigation.evidence_collector import (
    collect_evidence,
    extract_request_id,
    extract_vm_id,
    filter_relevant_evidence
)


REQUEST_ID = "req-c26a7d54-55ab-412e-947f-421a2cb934fc"

VM_ID = "3edec1e4-9678-4a3a-a21b-a145a4ee5e61"


# Create sample log records
@pytest.fixture
def sample_logs():

    df = pd.DataFrame({

        "Timestamp": pd.to_datetime([
            "2017-05-14 19:38:20",
            "2017-05-14 19:38:30",
            "2017-05-14 19:39:00",
            "2017-05-14 19:39:10",
            "2017-05-14 19:39:20",
            "2017-05-14 19:39:30",
            "2017-05-14 19:39:40"
        ]),

        "Content": [
            f"{REQUEST_ID} Earlier request",
            "Unrelated log",
            f"{REQUEST_ID} GET /servers/{VM_ID}",
            f"{REQUEST_ID} Processing request",
            f"[instance: {VM_ID}] Instance started",
            "Unrelated operation",
            f"[instance: {VM_ID}] Later operation"
        ],

        "Prediction": [0, 0, 1, 0, 0, 0, 0]
    })

    return df


# Test 1: Collect logs within 30 seconds
def test_collect_evidence(sample_logs):

    event_time = sample_logs.loc[2, "Timestamp"]

    evidence = collect_evidence(
        sample_logs,
        event_time
    )

    assert len(evidence) == 5

    assert evidence.index.tolist() == [1, 2, 3, 4, 5]


# Test 2: Custom time window
def test_custom_time_window(sample_logs):

    event_time = sample_logs.loc[2, "Timestamp"]

    evidence = collect_evidence(
        sample_logs,
        event_time,
        window_seconds=10
    )

    assert evidence.index.tolist() == [2, 3]


# Test 3: Extract request ID
def test_extract_request_id():

    content = f"[{REQUEST_ID}] Server request"

    assert extract_request_id(content) == REQUEST_ID


# Test 4: Missing request ID
def test_missing_request_id():

    assert extract_request_id("Server started") is None


# Test 5: Extract VM ID from API path
def test_extract_vm_id_api():

    content = f"GET /servers/{VM_ID}"

    assert extract_vm_id(content) == VM_ID


# Test 6: Extract VM ID from instance message
def test_extract_vm_id_instance():

    content = f"[instance: {VM_ID}] Server started"

    assert extract_vm_id(content) == VM_ID


# Test 7: Missing VM ID
def test_missing_vm_id():

    assert extract_vm_id("Server started") is None


# Test 8: Filter relevant evidence
def test_filter_relevant_evidence(sample_logs):

    selected_log = sample_logs.loc[2]

    evidence = collect_evidence(
        sample_logs,
        selected_log["Timestamp"]
    )

    relevant = filter_relevant_evidence(
        evidence,
        selected_log
    )

    assert len(relevant) == 3

    assert relevant.index.tolist() == [2, 3, 4]


# Test 9: Selected log without identifiers
def test_selected_log_without_ids(sample_logs):

    selected_log = sample_logs.loc[5]

    evidence = collect_evidence(
        sample_logs,
        selected_log["Timestamp"]
    )

    relevant = filter_relevant_evidence(
        evidence,
        selected_log
    )

    assert len(relevant) == 1

    assert relevant.index.tolist() == [5]


# Test 10: Original data remains unchanged
def test_original_data_unchanged(sample_logs):

    original = sample_logs.copy(deep=True)

    selected_log = sample_logs.loc[2]

    evidence = collect_evidence(
        sample_logs,
        selected_log["Timestamp"]
    )

    filter_relevant_evidence(
        evidence,
        selected_log
    )

    pd.testing.assert_frame_equal(
        sample_logs,
        original
    )