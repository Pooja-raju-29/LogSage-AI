import pandas as pd

PREDICTION_PATH = "data/predictions/prediction_results.csv"

df = pd.read_csv(PREDICTION_PATH)

# Log level distribution
print("\nLog Level Distribution:")
print(df["LogLevel"].value_counts())

# Examine warning logs
warning_logs = df[df["LogLevel"] == "WARNING"]

print("\nTotal Warning Logs:", len(warning_logs))

print("\nWarning Prediction Distribution:")
print(warning_logs["Prediction"].value_counts())

# Search for failure-related messages
keywords = (
    r"\b(?:failed|failure|error|exception|"
    r"timeout|timed out|unreachable|aborted|"
    r"unable|denied)\b"
)

failure_logs = df[
    df["Content"].str.contains(
        keywords,
        case=False,
        na=False,
        regex=True
    )
]

print("\nPotential Failure Logs:", len(failure_logs))

print("\nFailure Log Prediction Distribution:")
print(failure_logs["Prediction"].value_counts())

columns = [
    "LogLevel",
    "Component",
    "Content",
    "Prediction",
    "Anomaly_Score"
]

print("\nSample Warning Logs:")
print(warning_logs[columns].head(10).to_string())

print("\nSample Potential Failure Logs:")
print(failure_logs[columns].head(20).to_string())