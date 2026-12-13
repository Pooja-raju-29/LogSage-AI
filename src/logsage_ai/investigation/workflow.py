from langgraph.graph import StateGraph, START, END

from logsage_ai.investigation.state import InvestigationState

from logsage_ai.investigation.evidence_collector import (
    load_predictions,
    collect_evidence,
    filter_relevant_evidence
)

from logsage_ai.investigation.evidence_formatter import format_evidence
from logsage_ai.investigation.redaction import redact_sensitive_data
from logsage_ai.investigation.prompts import build_investigation_prompt
from logsage_ai.investigation.llm import generate_response


# Node 1: Collect relevant evidence
def collect_evidence_node(state: InvestigationState):

    evidence = collect_evidence(
        state["df"],
        state["selected_log"]["Timestamp"]
    )

    relevant_evidence = filter_relevant_evidence(
        evidence,
        state["selected_log"]
    )

    return {"evidence": relevant_evidence}


# Node 2: Format and redact evidence
def prepare_evidence_node(state: InvestigationState):

    formatted_evidence = format_evidence(state["evidence"])

    safe_evidence = redact_sensitive_data(formatted_evidence)

    return {"safe_evidence": safe_evidence}


# Node 3: Generate investigation report
def investigate_node(state: InvestigationState):

    prompt = build_investigation_prompt(state["safe_evidence"])

    report = generate_response(prompt)

    return {"report": report}


# Create the workflow
builder = StateGraph(InvestigationState)

# Register nodes
builder.add_node("collect_evidence", collect_evidence_node)
builder.add_node("prepare_evidence", prepare_evidence_node)
builder.add_node("investigate", investigate_node)

# Connect nodes
builder.add_edge(START, "collect_evidence")
builder.add_edge("collect_evidence", "prepare_evidence")
builder.add_edge("prepare_evidence", "investigate")
builder.add_edge("investigate", END)

# Compile the workflow
workflow = builder.compile()


# Test the workflow
if __name__ == "__main__":

    df = load_predictions()

    suspicious_logs = df[df["Prediction"] == 1]

    if suspicious_logs.empty:
        print("No suspicious logs found.")

    else:
        selected_log = suspicious_logs.iloc[0]

        result = workflow.invoke({
            "df": df,
            "selected_log": selected_log
        })

        print("\n--- LangGraph Investigation Report ---\n")

        print(result["report"].model_dump_json(indent=4))