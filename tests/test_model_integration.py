import pytest
import joblib

from logsage_ai.inference.preprocessing import prepare_features
from logsage_ai.inference.predictor import predict_log, predict_raw_log


# Load actual trained artifacts
@pytest.fixture(scope="module")
def artifacts():

    model = joblib.load("artifacts/random_forest.joblib")
    encoder = joblib.load("artifacts/encoder.joblib")

    return model, encoder


# Test 1: Model and encoder loading
def test_artifact_loading(artifacts):

    model, encoder = artifacts

    assert hasattr(model, "predict")
    assert hasattr(model, "predict_proba")
    assert hasattr(encoder, "transform")


# Test 2: Feature compatibility
def test_feature_compatibility(artifacts):

    model, encoder = artifacts

    X = prepare_features(
        "ERROR",
        "nova.compute.manager",
        "Instance failed to start",
        encoder
    )

    assert X.shape == (1, model.n_features_in_)
    assert list(X.columns) == list(model.feature_names_in_)


# Test 3: Actual model prediction
def test_actual_model_prediction(artifacts):

    model, encoder = artifacts

    X = prepare_features(
        "ERROR",
        "nova.compute.manager",
        "Instance failed to start",
        encoder
    )

    prediction = model.predict(X)[0]
    score = model.predict_proba(X)[0][1]

    assert prediction in [0, 1]
    assert 0 <= score <= 1


# Test 4: Complete raw log inference
def test_raw_log_integration():

    raw_log = (
        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 ERROR nova.compute.manager "
        "Instance failed to start"
    )

    prediction, score = predict_raw_log(raw_log)

    assert prediction in [0, 1]
    assert 0 <= score <= 1


# Test 5: Prediction consistency
def test_prediction_consistency():

    raw_log = (
        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 ERROR nova.compute.manager "
        "Instance failed to start"
    )

    raw_prediction, raw_score = predict_raw_log(raw_log)

    field_prediction, field_score = predict_log(
        "ERROR",
        "nova.compute.manager",
        "Instance failed to start"
    )

    assert raw_prediction == field_prediction
    assert raw_score == pytest.approx(field_score)