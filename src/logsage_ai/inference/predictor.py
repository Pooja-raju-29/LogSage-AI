import joblib

from logsage_ai.inference.preprocessing import prepare_features
from logsage_ai.inference.log_parser import parse_log

# 1. Load saved model and encoder
model = joblib.load("artifacts/random_forest.joblib")
encoder = joblib.load("artifacts/encoder.joblib")


# 2. Predict using extracted log fields
def predict_log(log_level, component, content):

    X = prepare_features(
        log_level, component, content, encoder
    )

    print("Input feature shape:", X.shape)

    prediction = model.predict(X)[0]
    score = model.predict_proba(X)[0][1]

    return prediction, score


# 3. Predict directly from a raw log
def predict_raw_log(raw_log):

    parsed_log = parse_log(raw_log)

    prediction, score = predict_log(
        parsed_log["LogLevel"],
        parsed_log["Component"],
        parsed_log["Content"]
    )

    return prediction, score


# 4. Test complete inference pipeline
if __name__ == "__main__":

    raw_log = (
        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 ERROR nova.compute.manager "
        "Instance failed to start"
    )

    prediction, score = predict_raw_log(raw_log)

    print("Prediction:", prediction)
    print("Anomaly score:", score)

    if prediction == 1:
        print("Suspicious log detected")
    else:
        print("Log not flagged")