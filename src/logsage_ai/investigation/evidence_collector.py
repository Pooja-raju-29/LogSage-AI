import pandas as pd
import re

PREDICTION_PATH = "data/predictions/prediction_results.csv"


# 1. Load prediction results
def load_predictions():

    df = pd.read_csv(PREDICTION_PATH)

    df["Timestamp"] = pd.to_datetime(
        df["Date"] + " " + df["Time"],
        errors="coerce"
    )

    df = df.sort_values("Timestamp").reset_index(drop=True)

    return df


# 2. Collect surrounding logs
def collect_evidence(df, event_time, window_seconds=30):

    start_time = event_time - pd.Timedelta(seconds=window_seconds)
    end_time = event_time + pd.Timedelta(seconds=window_seconds)

    evidence = df[
        (df["Timestamp"] >= start_time) &
        (df["Timestamp"] <= end_time)
    ].copy()

    return evidence


# 3. Extract Request ID
def extract_request_id(content):

    match = re.search(
        r"req-[0-9a-fA-F-]{36}\b",
        str(content)
    )

    return match.group(0) if match else None


# 4. Extract VM ID
def extract_vm_id(content):

    pattern = (
        r"(?:/servers/|\[instance:\s*)"
        r"([0-9a-fA-F]{8}-"
        r"[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{12})\b"
    )

    match = re.search(pattern, str(content))

    return match.group(1).lower() if match else None


# 5. Filter relevant evidence
def filter_relevant_evidence(evidence, selected_log):

    evidence = evidence.copy()

    request_id = extract_request_id(selected_log["Content"])
    vm_id = extract_vm_id(selected_log["Content"])

    evidence["Request_ID"] = evidence["Content"].apply(
        extract_request_id
    )

    evidence["VM_ID"] = evidence["Content"].apply(
        extract_vm_id
    )

    # Always retain the selected log
    mask = evidence.index == selected_log.name

    # Match Request ID
    if request_id is not None:
        mask = mask | (evidence["Request_ID"] == request_id)

    # Match VM ID
    if vm_id is not None:
        mask = mask | (evidence["VM_ID"] == vm_id)

    return evidence[mask].copy()


# 6. Test evidence collection
if __name__ == "__main__":

    df = load_predictions()

    suspicious_logs = df[df["Prediction"] == 1]

    if suspicious_logs.empty:
        print("No suspicious logs found.")

    else:

        selected_log = suspicious_logs.iloc[0]

        event_time = selected_log["Timestamp"]

        evidence = collect_evidence(df, event_time)

        relevant_evidence = filter_relevant_evidence(
            evidence,
            selected_log
        )

        print("Selected event:", event_time)
        print("Component:", selected_log["Component"])
        print("Anomaly score:", selected_log["Anomaly_Score"])

        print("\nRequest ID:",
              extract_request_id(selected_log["Content"]))

        print("VM ID:",
              extract_vm_id(selected_log["Content"]))

        print("\nTotal evidence logs:", len(evidence))
        print("Relevant evidence logs:", len(relevant_evidence))

        print("\nRelevant evidence distribution:")
        print(relevant_evidence["Prediction"].value_counts())

        print("\nRelevant evidence:")
        print(relevant_evidence[
            ["Timestamp", "LogLevel", "Component",
             "Prediction", "Content"]
        ].to_string(index=False))