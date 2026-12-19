from logsage_ai.investigation.evidence_collector import (
    load_predictions,
    collect_evidence,
    filter_relevant_evidence
)

from logsage_ai.investigation.investigator import investigate


df = load_predictions()

# Select failure-related log
selected_log = df.loc[1578]

print("\n--- Selected Log ---\n")
print(selected_log)

# Collect relevant evidence
evidence = collect_evidence(
    df,
    selected_log["Timestamp"]
)

relevant_evidence = filter_relevant_evidence(
    evidence,
    selected_log
)

print("\n--- Relevant Evidence ---\n")

print(
    relevant_evidence[
        ["Timestamp", "LogLevel", "Component", "Content"]
    ].to_string()
)

# Generate investigation report
report = investigate(df, selected_log)

print("\n--- AI Investigation Report ---\n")
print(report.model_dump_json(indent=4))