from logsage_ai.investigation.evidence_collector import (
    load_predictions,
    collect_evidence,
    filter_relevant_evidence
)


def format_evidence(evidence):

    formatted_logs = []

    for index, row in evidence.iterrows():

        log = (
            f"Log ID: {index}\n"
            f"Timestamp: {row['Timestamp']}\n"
            f"Log Level: {row['LogLevel']}\n"
            f"Component: {row['Component']}\n"
            f"ML Prediction: {row['Prediction']}\n"
            f"Anomaly Score: {row['Anomaly_Score']:.4f}\n"
            f"Message: {row['Content'].strip()}\n"
        )

        formatted_logs.append(log)

    return "\n".join(formatted_logs)


if __name__ == "__main__":

    df = load_predictions()

    suspicious_logs = df[df["Prediction"] == 1]

    if suspicious_logs.empty:
        print("No suspicious logs found.")

    else:
        selected_log = suspicious_logs.iloc[0]

        evidence = collect_evidence(
            df,
            selected_log["Timestamp"]
        )

        relevant_evidence = filter_relevant_evidence(
            evidence,
            selected_log
        )

        formatted_evidence = format_evidence(
            relevant_evidence
        )

        print(formatted_evidence)