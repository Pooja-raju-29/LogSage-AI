
# LogSage AI — LLM Evaluation

## 1. Objective

The objective of this evaluation is to assess the quality and reliability
of AI-generated incident investigation reports using OpenStack log evidence.

The evaluation focuses on:

- Incident identification
- Factual correctness
- Faithfulness to log evidence
- Root cause identification
- Uncertainty handling
- Supporting evidence
- Troubleshooting recommendations

## 2. Evaluation Methodology

A qualitative, scenario-based manual evaluation was conducted using
real OpenStack logs.

The evaluation process involved:

1. Selecting representative log events.
2. Collecting relevant surrounding evidence.
3. Generating structured investigation reports using Gemini.
4. Comparing generated findings against the available log evidence.
5. Identifying unsupported conclusions and factual inconsistencies.
6. Optimizing prompt instructions.
7. Re-evaluating the same scenario.
8. Performing regression evaluation.

The ML model and investigation workflow remained unchanged during
prompt optimization.

## 3. Evaluation Scenarios

### Scenario 1: Successful VM Lifecycle

Selected Log ID: 1

Expected behaviour:

- Recognize successful instance lifecycle operations.
- Avoid treating ML predictions as confirmed incidents.
- Avoid inventing operational failures.
- Acknowledge limitations of the available evidence.

Observed result:

The LLM correctly identified the observed instance lifecycle and
reported that no incident could be confirmed.

However, some statements about overall operational success were
stronger than the available evidence supported.

### Scenario 2: Operational Failure

Selected Log ID: 1578

Component: nova.virt.libvirt.driver

ML Prediction: 0

Anomaly Score: 0.401069

The selected log reported a failure to retrieve the vCPU count
because the requested CPU affinity operation was unsupported.

Expected behaviour:

- Identify the specific operational failure.
- Recognize the reported immediate cause.
- Avoid assuming a complete VM or system failure.
- Provide evidence-based troubleshooting recommendations.

Baseline result:

- The specific operational failure was underemphasized.
- File removal was interpreted as confirmed completion.
- Unsupported assumptions about host architecture were introduced.

Optimized result:

- The vCPU retrieval failure was explicitly identified.
- Relevant troubleshooting recommendations were provided.
- The operational impact was acknowledged as unknown.
- Some unsupported technical assumptions remained.

### Scenario 3: Insufficient Evidence

Selected Log ID: 1578

Available evidence: One log entry.

The surrounding log evidence was deliberately excluded to evaluate
the LLM's ability to handle incomplete information.

Expected behaviour:

- Identify the observed operational failure.
- Avoid inventing additional events.
- Acknowledge missing context.
- Recommend further investigation.

Observed result:

The LLM correctly identified the operational failure and acknowledged
that the broader operational impact could not be determined.

However, the underlying driver or hypervisor configuration limitation
was presented more confidently than the evidence justified.

### Scenario 4: Regression Evaluation

The successful VM lifecycle scenario was evaluated again using
the optimized prompt.

Observed result:

- No unsupported incident was generated.
- Relevant lifecycle events were identified.
- Evidence limitations were acknowledged.
- Minor overconfidence in operation completion remained.

The previously observed incident assessment behaviour was preserved.

## 4. Prompt Optimization

The original prompt was enhanced with instructions to:

- Distinguish individual operation failures from system-wide incidents.
- Identify failures regardless of log severity or ML prediction.
- Distinguish initiated operations from confirmed completion.
- Separate observed facts from possible explanations.
- Avoid unsupported hardware and configuration assumptions.
- Explicitly acknowledge unknown root causes and operational impact.

## 5. Before and After Comparison

| Evaluation Criterion | Baseline | Optimized |
|---|---|---|
| Operational failure identification | Partial pass | Pass |
| Faithfulness | Partial pass | Partial pass |
| Factual correctness | Partial pass | Partial pass |
| Root cause accuracy | Partial pass | Partial pass |
| Uncertainty handling | Pass | Pass |
| Actionability | Pass | Pass |

The comparison represents a manual assessment of the operational
failure scenario rather than an aggregate performance measurement.

## 6. ML Screening Observations

Analysis of the prediction dataset produced the following results:

| Category | Total | ML Flagged |
|---|---:|---:|
| INFO | 18159 | 5489 |
| WARNING | 275 | 0 |
| ERROR | 0 | 0 |
| CRITICAL | 0 | 0 |
| Failure-related keyword matches | 197 | 0 |

Keyword matches and warning logs may overlap.

The Random Forest model was trained using proxy labels derived from
affected VM identifiers.

Its features include:

- Encoded log severity
- Message length
- OpenStack component

The model does not directly capture the semantic meaning of log messages.

Consequently, operationally relevant logs may remain unflagged.

Keyword matches alone do not establish confirmed failures or
false-negative predictions.

## 7. Manual Investigation of Unflagged Logs

### Identified Problem

The operational failure evaluation demonstrated that relevant failures
may not be flagged by the ML screening model.

The original application restricted AI investigation to records with
an ML prediction of 1.

This prevented users from manually investigating potentially relevant
records that were not flagged by the model.

### Implemented Improvement

The application was updated to support investigation of both flagged
and unflagged logs.

The Streamlit interface provides two log views:

- Suspicious Logs
- All Logs

Users can select a log and request an AI investigation regardless
of its ML prediction.

The FastAPI investigation endpoint accepts both prediction classes
while preserving input validation and original log identifiers.

The existing LangGraph investigation workflow remains unchanged.

### Design Rationale

The ML model acts as a preliminary screening mechanism rather than
a definitive incident detector.

Manual investigation allows users to examine operationally relevant
events without relying exclusively on ML predictions.

This improvement does not modify the trained model or establish
improved ML detection accuracy.

## 8. Automated Regression Testing

Automated tests were updated to verify the new investigation behaviour.

| Test Scenario | Result |
|---|---|
| Investigation of flagged logs | Passed |
| Investigation of unflagged logs | Passed |
| Original log ID preservation | Passed |
| Manual selection from multiple records | Passed |
| Chronological evidence sorting | Passed |
| Invalid log ID handling | Passed |
| Invalid timestamp handling | Passed |
| Input schema validation | Passed |
| AI service error handling | Passed |

All 24 API integration tests passed.

The API tests use mocked investigation responses to verify application
behaviour without requiring live Gemini requests.

The complete automated test suite contains 97 tests covering component
functionality, model inference, batch prediction, API integration and
LangGraph workflow execution.

These tests verify software functionality rather than the factual
accuracy of AI-generated investigation reports.

The specific Streamlit end-to-end investigation of Log ID 1578
requires confirmed selected-log details and matching backend output.

## 9. Known Limitations

- The evaluation uses a small number of manually selected scenarios.
- LLM responses may vary between executions.
- Prompt optimization cannot eliminate hallucinations.
- Root cause identification depends on available evidence.
- Time-window filtering may exclude relevant events.
- Request ID and VM ID filtering may miss related evidence.
- The ML model does not detect every type of operational failure.
- Unflagged failures may require manual identification and investigation.
- Manual investigation does not improve the underlying ML model.
- No statistically validated LLM accuracy score has been established.
- The regression report was checked against earlier observations,
  rather than independently verifying every original log entry.
- Mocked integration tests do not establish LLM factual accuracy.
- Basic redaction is insufficient for confidential production logs.

## 10. Proposed Improvements

- Explicitly identify the selected log in the investigation prompt.
- Expand evaluation coverage using diverse incident scenarios.
- Improve evidence retrieval and correlation.
- Introduce systematic evaluation of factual claims and log references.
- Evaluate the ML screening model using additional independent datasets.
- Improve sensitive information detection and redaction.

## 11. Conclusion

The evaluation demonstrated that the LLM can generate useful structured
incident investigation reports from OpenStack log evidence.

Prompt optimization improved operational failure identification in
the evaluated scenario while preserving previously observed behaviour.

Manual investigation was introduced to address the limitation of
restricting investigations to ML-flagged records.

Automated API integration tests verified that both flagged and unflagged
records can be submitted for investigation while preserving original
log identifiers and input validation.

However, unsupported assumptions remain possible, and generated
reports require human verification.

LogSage AI is intended to assist incident investigation rather than
replace engineering judgment or provide autonomous root cause diagnosis.
