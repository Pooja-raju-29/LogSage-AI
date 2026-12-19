from logsage_ai.investigation.evidence_collector import (
    load_predictions
)
from logsage_ai.investigation.investigator import investigate


df = load_predictions()

# Select a single warning log
selected_log = df.loc[1578]

# Provide only the selected log as evidence
limited_evidence = df.loc[[1578]].copy()

print("\n--- Available Evidence ---\n")

print(
    limited_evidence[
        ["Timestamp", "LogLevel", "Component", "Content"]
    ].to_string()
)

print("\nTotal Evidence Logs:", len(limited_evidence))

# Generate investigation report
report = investigate(limited_evidence, selected_log)

print("\n--- AI Investigation Report ---\n")
print(report.model_dump_json(indent=4))