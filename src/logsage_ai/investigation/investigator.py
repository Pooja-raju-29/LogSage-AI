from logsage_ai.investigation.evidence_collector import load_predictions
from logsage_ai.investigation.workflow import workflow


def investigate(df, selected_log):

    result = workflow.invoke({
        "df": df,
        "selected_log": selected_log
    })

    return result["report"]


if __name__ == "__main__":

    df = load_predictions()

    suspicious_logs = df[df["Prediction"] == 1]

    if suspicious_logs.empty:
        print("No suspicious logs found.")

    else:
        selected_log = suspicious_logs.iloc[0]

        print("Investigating selected event...")
        print("Timestamp:", selected_log["Timestamp"])
        print("Anomaly Score:", selected_log["Anomaly_Score"])

        report = investigate(df, selected_log)

        print("\n--- AI Investigation Report ---\n")
        print(report.model_dump_json(indent=4))