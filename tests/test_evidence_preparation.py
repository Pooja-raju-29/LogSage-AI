import pytest
import pandas as pd
import json

from logsage_ai.ui.evidence_preparation import (
    prepare_investigation_data
)


# Create sample log records
@pytest.fixture
def sample_logs():

    return pd.DataFrame({

        "Date": ["2017-05-14"] * 7,

        "Time": [
            "19:38:20",
            "19:38:30",
            "19:39:00",
            "19:39:10",
            "19:39:20",
            "19:39:30",
            "19:39:40"
        ],

        "Content": [
            "Earlier operation",
            "Request received",
            "Instance failed to start",
            "Checking instance",
            "Retrying operation",
            "Operation completed",
            "Later operation"
        ],

        "Prediction": [0, 0, 1, 0, 0, 0, 0],

        "Anomaly_Score": [
            0.1, 0.2, 0.8, 0.3, 0.2, 0.1, 0.1
        ]

    }, index=[100, 101, 102, 103, 104, 105, 106])


# Test 1: Default time window
def test_default_time_window(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    assert len(result["predictions"]) == 5


# Test 2: Custom time window
def test_custom_time_window(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102,
        window_seconds=10
    )

    assert len(result["predictions"]) == 2


# Test 3: Preserve original log IDs
def test_original_log_ids(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    original_ids = [
        log["Original_Log_ID"]
        for log in result["predictions"]
    ]

    assert original_ids == [101, 102, 103, 104, 105]


# Test 4: Correct new log position
def test_new_log_id(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    assert result["log_id"] == 1


# Test 5: Preserve selected suspicious log
def test_selected_log_preserved(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    selected_log = result["predictions"][result["log_id"]]

    assert selected_log["Original_Log_ID"] == 102
    assert selected_log["Prediction"] == 1
    assert selected_log["Anomaly_Score"] == pytest.approx(0.8)


# Test 6: Remove Timestamp from payload
def test_timestamp_removed(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    for log in result["predictions"]:

        assert "Timestamp" not in log


# Test 7: Invalid selected timestamp
def test_invalid_timestamp(sample_logs):

    sample_logs.loc[102, "Time"] = "Invalid time"

    with pytest.raises(
        ValueError,
        match="Invalid selected log timestamp"
    ):

        prepare_investigation_data(
            sample_logs,
            selected_id=102
        )


# Test 8: Invalid selected log ID
def test_invalid_log_id(sample_logs):

    with pytest.raises(KeyError):

        prepare_investigation_data(
            sample_logs,
            selected_id=999
        )


# Test 9: Original data remains unchanged
def test_original_data_unchanged(sample_logs):

    original = sample_logs.copy(deep=True)

    prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    pd.testing.assert_frame_equal(
        sample_logs,
        original
    )


# Test 10: JSON-compatible payload
def test_json_payload(sample_logs):

    result = prepare_investigation_data(
        sample_logs,
        selected_id=102
    )

    json_payload = json.dumps(result)

    restored_payload = json.loads(json_payload)

    assert restored_payload == result