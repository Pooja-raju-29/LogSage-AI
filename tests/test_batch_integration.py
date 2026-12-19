import pytest
import pandas as pd

from logsage_ai.inference.batch_predictor import batch_predict
from logsage_ai.inference.predictor import predict_raw_log


# Sample OpenStack logs
VALID_LOGS = [
    "nova-api.log.1 2017-05-14 21:08:42.508 "
    "25746 ERROR nova.compute.manager Instance failed to start",

    "nova-api.log.1 2017-05-14 21:08:43.508 "
    "25746 INFO nova.compute.manager Instance started",

    "nova-api.log.1 2017-05-14 21:08:44.508 "
    "25746 WARNING nova.virt.libvirt.driver Resource unavailable"
]


# Create temporary log file
@pytest.fixture
def log_file(tmp_path):

    file_path = tmp_path / "sample.log"

    file_path.write_text(
        "\n".join(VALID_LOGS),
        encoding="utf-8"
    )

    return file_path


# Test 1: Multiple valid logs
def test_batch_prediction(log_file):

    results = batch_predict(log_file)

    assert isinstance(results, pd.DataFrame)
    assert len(results) == 3


# Test 2: Required output columns
def test_output_columns(log_file):

    results = batch_predict(log_file)

    required_columns = {
        "Date",
        "Time",
        "LogLevel",
        "Component",
        "Content",
        "LogMessage",
        "LogLevel_Encoded",
        "MessageLength",
        "Prediction",
        "Anomaly_Score"
    }

    assert required_columns.issubset(results.columns)


# Test 3: Valid prediction values
def test_prediction_values(log_file):

    results = batch_predict(log_file)

    assert results["Prediction"].isin([0, 1]).all()
    assert results["Anomaly_Score"].between(0, 1).all()


# Test 4: Valid and invalid logs together
def test_mixed_logs(tmp_path):

    file_path = tmp_path / "mixed.log"

    logs = [
        VALID_LOGS[0],
        "Invalid log",
        VALID_LOGS[1],
        "nova-api.log.1 2017-05-14 21:08:45.508 "
        "25746 UNKNOWN nova.compute.manager Unsupported level"
    ]

    file_path.write_text(
        "\n".join(logs),
        encoding="utf-8"
    )

    results = batch_predict(file_path)

    assert len(results) == 2

    assert results["Content"].tolist() == [
        "Instance failed to start",
        "Instance started"
    ]


# Test 5: Empty log file
def test_empty_file(tmp_path):

    file_path = tmp_path / "empty.log"

    file_path.write_text("", encoding="utf-8")

    with pytest.raises(
        ValueError,
        match="No valid logs found"
    ):

        batch_predict(file_path)


# Test 6: File containing only invalid logs
def test_all_invalid_logs(tmp_path):

    file_path = tmp_path / "invalid.log"

    file_path.write_text(
        "Invalid log\nAnother invalid log",
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="No valid logs found"
    ):

        batch_predict(file_path)


# Test 7: Single and batch prediction consistency
def test_batch_single_consistency(log_file):

    results = batch_predict(log_file)

    for index, raw_log in enumerate(VALID_LOGS):

        prediction, score = predict_raw_log(raw_log)

        assert results.iloc[index]["Prediction"] == prediction

        assert results.iloc[index]["Anomaly_Score"] == (
            pytest.approx(score)
        )