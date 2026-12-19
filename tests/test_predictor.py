import pytest
import pandas as pd
import numpy as np
import importlib

from unittest.mock import patch, MagicMock
from sklearn.preprocessing import OneHotEncoder


# Create mock model and test encoder
@pytest.fixture
def predictor_module():

    mock_model = MagicMock()

    mock_model.predict.return_value = np.array([1])

    mock_model.predict_proba.return_value = np.array([
        [0.2, 0.8]
    ])

    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    )

    encoder.fit(pd.DataFrame({
        "Component": [
            "nova.compute.manager",
            "nova.virt.libvirt.driver"
        ]
    }))

    with patch(
        "joblib.load",
        side_effect=[mock_model, encoder]
    ):

        module = importlib.import_module(
            "logsage_ai.inference.predictor"
        )

    with patch.object(module, "model", mock_model):
        with patch.object(module, "encoder", encoder):
            yield module


# Test 1: Valid prediction
def test_valid_prediction(predictor_module):

    prediction, score = predictor_module.predict_log(
        "ERROR",
        "nova.compute.manager",
        "Instance failed to start"
    )

    assert prediction == 1
    assert score == pytest.approx(0.8)


# Test 2: Not flagged prediction
def test_not_flagged_prediction(predictor_module):

    predictor_module.model.predict.return_value = np.array([0])

    predictor_module.model.predict_proba.return_value = np.array([
        [0.9, 0.1]
    ])

    prediction, score = predictor_module.predict_log(
        "INFO",
        "nova.compute.manager",
        "Server started"
    )

    assert prediction == 0
    assert score == pytest.approx(0.1)


# Test 3: Raw log prediction
def test_raw_log_prediction(predictor_module):

    raw_log = (
        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 ERROR nova.compute.manager "
        "Instance failed to start"
    )

    prediction, score = predictor_module.predict_raw_log(raw_log)

    assert prediction == 1
    assert score == pytest.approx(0.8)


# Test 4: Invalid raw log
def test_invalid_raw_log(predictor_module):

    with pytest.raises(ValueError, match="Invalid log format"):

        predictor_module.predict_raw_log("Invalid log")


# Test 5: Unsupported log level
def test_unsupported_log_level(predictor_module):

    with pytest.raises(ValueError, match="Unsupported log level"):

        predictor_module.predict_log(
            "INVALID",
            "nova.compute.manager",
            "Server started"
        )


# Test 6: Model input features
def test_model_input_features(predictor_module):

    predictor_module.predict_log(
        "ERROR",
        "nova.compute.manager",
        "Instance failed to start"
    )

    X = predictor_module.model.predict.call_args.args[0]

    assert X.shape == (1, 4)
    assert X["LogLevel_Encoded"].iloc[0] == 2
    assert X["MessageLength"].iloc[0] == len(
        "Instance failed to start"
    )

    assert X["Component_nova.compute.manager"].iloc[0] == 1
    assert X["Component_nova.virt.libvirt.driver"].iloc[0] == 0