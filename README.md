# LogSage AI - Intelligent Incident Investigation Assistant

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Language](https://img.shields.io/badge/Language-Python-blue)
![Domain](https://img.shields.io/badge/Domain-AI%20%26%20ML-green)
![Phase 1](https://img.shields.io/badge/Phase%201-Completed-brightgreen)
![Phase 2](https://img.shields.io/badge/Phase%202-Completed-brightgreen)

![Phase 3](https://img.shields.io/badge/Phase%203-Completed-brightgreen)

![Phase 4](https://img.shields.io/badge/Phase%204-Implemented-brightgreen)
![Phase 5](https://img.shields.io/badge/Phase%205-Testing-blue)

## Project Overview

LogSage AI is an AI-powered incident investigation assistant being developed to identify potential anomalies in system logs and support automated incident investigation.

The project combines Machine Learning with Generative AI and a LangGraph investigation workflow to screen suspicious OpenStack logs, correlate evidence, assess potential incidents, and generate structured troubleshooting recommendations.

> Project Status: Actively under development.
>
> Phases 1–4 are implemented. Phase 5 testing and qualitative LLM evaluation have been conducted; final regression and manual UI verification are noted below.
>
> Next milestone: Docker containerization.

## Problem Statement

Modern cloud and distributed systems generate large volumes of logs. Manually analysing these logs to identify failures and investigate incidents can be time-consuming.

LogSage AI aims to reduce manual investigation efforts by combining ML-based anomaly screening with intelligent incident investigation.

## Project Objectives

- Identify potentially suspicious system logs.
- Handle highly imbalanced log datasets.
- Build a reusable machine learning inference pipeline.
- Support single-log and batch predictions.
- Identify relevant evidence for incident investigation.
- Generate context-aware explanations using LLMs.
- Build a state-based investigation workflow using LangGraph.
- Develop a modular and reproducible AI system.

## System Architecture

### Implemented Pipeline

    OpenStack Raw Logs
            |
            v
    Log Parsing and Data Preparation
            |
            v
    Feature Engineering
            |
            v
    Model Training and Evaluation
            |
            v
    Random Forest Model + One-Hot Encoder
            |
            v
    Model Serialization (Joblib)
            |
            v
    Inference Preprocessing
            |
            v
    Single / Batch Prediction
            |
            v
    Suspicious Log Identification
            |
            v
    Prediction Results and CSV Export

### Implemented Investigation Pipeline

    Prediction Results + Selected Log (Flagged or Unflagged)
            |
            v
    LangGraph Workflow
            |
            v
    Evidence Collection (Time Window + Request / VM IDs)
            |
            v
    Evidence Formatting and Basic Redaction
            |
            v
    LangChain Prompt Template + Google Gemini
            |
            v
    Pydantic Structured Investigation Report

### Application Pipeline

    Streamlit UI → FastAPI /predict → ML batch inference
         |
         v
    Review suspicious logs or all logs
         |
         v
    Select log → Prepare surrounding evidence → FastAPI /investigate
         |
         v
    LangGraph → Gemini → Structured report → Streamlit


## Technology Stack

### Currently Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| Pandas | Data processing and transformation |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning and preprocessing |
| Matplotlib | Exploratory data analysis |
| Joblib | Model and encoder serialization |
| uv | Dependency and environment management |
| Git and GitHub | Version control |
| Google Gemini | LLM-based evidence analysis |
| LangChain | Model integration and reusable prompt templates |
| LangGraph | State-based investigation workflow orchestration |
| Pydantic | Structured report schema and validation |
| python-dotenv | Environment variable loading |

| FastAPI / Uvicorn | REST API and local server |
| Streamlit | Interactive log review and investigation |
| Requests | UI-to-API communication |
| pytest / HTTPX | Automated testing and API test client |

### Planned Integration

- Docker
- GitHub Actions
- AWS deployment

## Dataset

The project uses the OpenStack dataset from Loghub.

Dataset source:
https://github.com/logpai/loghub/tree/master/OpenStack

| Category | Records |
|---|---:|
| Total records | 18,434 |
| Majority class | 18,322 |
| Minority class | 112 |
| Affected virtual machines | 4 |
| Minority class percentage | 0.61% |

Positive labels are derived by matching log records with known affected virtual machine IDs.

These labels represent affected-VM associations rather than confirmed individual log anomalies. Unmatched records are not necessarily verified normal logs.

## Phase 1 - Data Preparation and Machine Learning

### Data Preparation

- Parsed unstructured OpenStack system logs.
- Extracted timestamps, log levels, components and message content.
- Performed missing-value and duplicate-record checks.
- Conducted exploratory data analysis.
- Generated labels using affected VM identifiers.
- Converted raw logs into structured CSV datasets.

### Feature Engineering

| Feature | Description | Final Model |
|---|---|---|
| LogLevel_Encoded | Numerical representation of log severity | Included |
| MessageLength | Length of extracted log content | Included |
| Component | OpenStack service component | Included |
| Hour | Hour extracted from timestamp | Excluded |
| DayOfWeek | Day extracted from timestamp | Excluded |

Hour was excluded to reduce the risk of shortcut learning.

DayOfWeek was excluded because it contained no variation in the current dataset.

Component was encoded using OneHotEncoder with unknown-category handling.

The final Random Forest model uses 12 input features:

- 2 numerical features.
- 10 one-hot encoded component features.

### Data Splitting

A chronological 80:20 train-test split was implemented to reduce temporal data leakage.

Affected VM overlap was checked, with no affected VM identifiers shared between training and testing datasets.

| Dataset | Total | Class 0 | Class 1 |
|---|---:|---:|---:|
| Training | 14,747 | 14,691 | 56 |
| Testing | 3,687 | 3,631 | 56 |

StandardScaler was fitted only on the training dataset for Logistic Regression.

OneHotEncoder was fitted only on the training dataset for Random Forest.

### Class Imbalance Handling

Class weighting was selected to address severe class imbalance while preserving original training records.

The following configurations were evaluated:

- Baseline Logistic Regression.
- Class-weighted Logistic Regression.
- Class-weighted Random Forest with component features.

### Model Evaluation

| Metric | Logistic Regression | Weighted Logistic Regression | Weighted Random Forest |
|---|---:|---:|---:|
| Accuracy | 98.48% | 61.84% | 72.20% |
| Precision | 0.0000 | 0.0172 | 0.0518 |
| Recall | 0.0000 | 0.4286 | 1.0000 |
| F1-score | 0.0000 | 0.0330 | 0.0985 |
| ROC-AUC | 0.5859 | 0.5859 | 0.8589 |
| Average Precision | 0.0236 | 0.0236 | 0.0520 |

The baseline Logistic Regression model achieved high accuracy but failed to identify any positive test records.

Class weighting improved minority-class recall, although precision remained low.

Random Forest with additional component features achieved the strongest observed recall and ranking metrics among the evaluated configurations.

### Selected Model

Random Forest Classifier

Configuration:

- n_estimators = 100
- class_weight = balanced
- random_state = 42

Confusion Matrix:

| | Predicted Class 0 | Predicted Class 1 |
|---|---:|---:|
| Actual Class 0 | 2,606 | 1,025 |
| Actual Class 1 | 0 | 56 |

The model identified all 56 positive test records but also flagged 1,025 unmatched records.

Random Forest was selected as an experimental screening model for the subsequent investigation pipeline, rather than a standalone incident detector.

### Decision Threshold Evaluation

Threshold experiments were conducted using a separate validation subset derived from the training data.

| Threshold | Precision | Recall | F1-score | Flagged Records |
|---|---:|---:|---:|---:|
| 0.5 | 0.0220 | 0.9444 | 0.0431 | 771 |
| 0.6 | 0.0220 | 0.9444 | 0.0431 | 771 |
| 0.7 | 0.0220 | 0.9444 | 0.0431 | 771 |
| 0.8 | 0.0000 | 0.0000 | 0.0000 | 0 |
| 0.9 | 0.0000 | 0.0000 | 0.0000 | 0 |

Increasing the threshold did not improve the observed precision-recall trade-off.

The default decision threshold of 0.5 was retained.

The validation experiment was limited by the small number of affected virtual machines.

## Phase 2 - Model Integration and Inference

### Model Serialization

The trained Random Forest model and fitted OneHotEncoder were saved using Joblib.

This allows inference without retraining the model for every prediction.

### Raw Log Parsing

Implemented a reusable log parser to extract:

- Date
- Time
- Log level
- Component
- Message content

The parser converts raw OpenStack log messages into structured inputs for inference.

### Inference Preprocessing

Implemented preprocessing consistent with the training pipeline:

- Log-level encoding.
- Message-length calculation.
- Component one-hot encoding.
- Model-compatible feature representation.

The inference pipeline produces the same 12 input features used during model training.

### Single-Log Prediction

Implemented prediction for individual raw log messages.

Prediction outputs include:

- Predicted class.
- Anomaly screening score.
- Suspicious log status.

### Batch Prediction

Implemented batch inference to process multiple raw log records.

| Metric | Result |
|---|---:|
| Total logs processed | 18,434 |
| Valid logs | 18,434 |
| Invalid logs | 0 |
| Logs not flagged | 12,945 |
| Suspicious logs flagged | 5,489 |
| Input features per record | 12 |
| Prediction records saved | 18,434 |

All prediction results and suspicious log records are exported separately for downstream investigation.

These results demonstrate batch processing functionality. They do not represent independent model evaluation because the processed dataset includes training records.

### Training-Inference Feature Consistency

Validated inference-generated features against the original feature-engineered dataset.

| Feature | Matching Records | Mismatches |
|---|---:|---:|
| LogLevel_Encoded | 18,434 | 0 |
| MessageLength | 18,434 | 0 |
| Component | 18,434 | 0 |

All tested records matched across the three feature checks.

This verifies consistency between the tested training and inference preprocessing implementations. During Phase 5, inconsistent trailing newline handling was identified and corrected in both paths. The Random Forest was retrained and batch predictions regenerated; the reported Random Forest metrics and aggregate batch counts were reproduced. Earlier Logistic Regression and threshold results are historical exploratory results from before this correction.

### Invalid Log Handling

The inference pipeline was tested using a mixture of valid and invalid log messages.

| Test | Result |
|---|---:|
| Valid test logs | 1 |
| Invalid test logs | 3 |
| Successfully processed valid logs | 1 |
| Invalid log handling | Passed |

Invalid log records are handled without preventing valid records from being processed.

## Phase 3 - Generative AI and Investigation Workflow

### Evidence Collection and Correlation

- Selects an event from the batch prediction results (flagged by default in the CLI; flagged or unflagged in the application).
- Collects surrounding logs within a 30-second window on either side of the event.
- Correlates records using extracted request IDs and VM IDs, retaining the selected event.
- Includes both flagged and unflagged records when they match the correlation criteria.

In the initial example, correlation reduced 71 surrounding records to 19 related records. This is a heuristic for selecting context, not proof that all relevant evidence has been captured.

### Evidence Preparation and Redaction

- Formats timestamps, log IDs, components, messages, ML predictions and screening scores.
- Masks IPv4-like addresses and replaces 32-character hexadecimal identifiers with consistent placeholders within the evidence text.
- Retains request and VM UUIDs for correlation in the public example dataset.

Redaction is basic and is not sufficient for confidential production logs.

### Gemini and LangChain Integration

- Integrates Gemini using ChatGoogleGenerativeAI (`gemini-3.5-flash-lite`).
- Loads the API key from a local `.env` file.
- Uses ChatPromptTemplate to separate investigation instructions from log evidence.
- Instructs the model to cite log IDs, avoid unsupported conclusions, distinguish accepted requests from completed operations and acknowledge insufficient evidence.

### Structured Investigation Reports

Pydantic defines the seven required report fields:

| Field | Type |
|---|---|
| incident_assessment | String |
| event_timeline | List of strings |
| affected_components | List of strings |
| possible_root_cause | String |
| supporting_evidence | List of strings |
| recommended_actions | List of strings |
| limitations | List of strings |

LangChain's structured output integration returns a Pydantic report that can be serialized as JSON. Schema validation checks structure and types, not factual accuracy.

### LangGraph Workflow

The investigation uses a shared TypedDict state and three sequential nodes:

1. `collect_evidence`: Collects and correlates relevant logs.
2. `prepare_evidence`: Formats and redacts evidence.
3. `investigate`: Generates the structured report using Gemini.

The `investigate(df, selected_log)` function in `investigator.py` provides a reusable entry point for the compiled workflow. The implementation uses deterministic workflow orchestration, not autonomous multi-agent decision-making.

### Initial Investigation Tests

| Scenario | Observed result |
|---|---|
| Flagged event showing VM creation and deletion | Report described successful lifecycle operations without confirming a failure. |
| Flagged event associated with a held-out affected VM | Report identified accepted creation request, successful resource claim and image creation; no failure was confirmed in the supplied evidence. |
| Revised prompt on the affected VM example | Report distinguished HTTP 202 acceptance from completion and acknowledged missing provisioning steps. |
| Structured output and LangGraph execution | Successfully returned all seven report fields in the tested runs. |

The affected VM example had an ML screening score of approximately 0.7704. This is not a calibrated probability of an incident. The test demonstrates pipeline functionality and illustrates the need for evidence-based conclusions; it does not establish root cause identification accuracy.

## Phase 4 - Application Development

### FastAPI Backend

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Basic service health response |
| POST | `/predict` | Upload a `.log` file and return batch predictions |
| POST | `/investigate` | Investigate a selected log and return a structured report |

The API validates inputs using Pydantic, handles invalid files and log IDs, preserves original log identifiers and returns appropriate HTTP errors for AI service failures. Uploaded files are processed using temporary storage.

### Streamlit Frontend

- Upload and analyze OpenStack log files.
- Display total valid logs, suspicious logs and unflagged logs.
- Switch between suspicious logs and all logs.
- Select a log and inspect its message, component, severity and screening score.
- Send a surrounding time window to the investigation API rather than the entire prediction dataset.
- Display structured AI investigation reports and API error messages.

Local application testing processed 18,434 valid records, of which 5,489 were flagged and 12,945 were not flagged. AI reports were generated through the application. These are functional demonstrations, not independent detection accuracy measurements.

## Phase 5 - Testing and Evaluation

### Automated Testing

| Test group | Test cases |
|---|---:|
| Component tests (parsing, preprocessing, prediction, evidence collection, UI evidence preparation, redaction) | 52 |
| Model integration | 5 |
| Batch integration | 7 |
| FastAPI integration | 24 |
| LangGraph integration | 9 |
| Total expected suite | 97 |

The earlier 96-test suite passed. After manual investigation support was added, all 24 API integration tests passed in 7.66 seconds. The full regression run was reported complete; its final terminal summary has not been independently reviewed here. AI calls are mocked in API and workflow tests, so these tests verify software behavior rather than LLM factual accuracy.

### Qualitative LLM Evaluation

| Scenario | Observation |
|---|---|
| Successful VM lifecycle | No incident confirmed from the available evidence |
| Explicit vCPU retrieval failure (Log ID 1578) | Revised prompt identified the individual operation failure without confirming a system-wide incident |
| Insufficient evidence | Report acknowledged limited evidence and uncertain impact |
| Regression example | Revised prompt continued to describe normal lifecycle evidence |

Prompt optimization emphasizes explicit operational failures, evidence-backed claims, uncertainty, and the distinction between initiated and completed operations. Some unsupported or overconfident claims remained. This small qualitative evaluation does not establish statistical accuracy.

See [LLM evaluation notes](src/logsage_ai/docs/llm_evaluation.md) for the detailed evaluation.

### Manual Investigation of Unflagged Logs

The screening model did not flag any of the 275 WARNING records or 197 keyword-matched records in the evaluated batch. These categories overlap and do not establish confirmed false negatives. The model uses severity, message length and component features rather than message semantics.

The application therefore supports investigation of both flagged and unflagged logs. API tests verify acceptance of unflagged records and correct original log selection even when records are reordered by timestamp. The specific Streamlit end-to-end selection of Log ID 1578 still requires documented confirmation of the selected ID and backend evidence.

## Project Structure

    LogSage-AI/
    |
    |-- artifacts/
    |-- data/
    |
    |-- src/
    |   |-- logsage_ai/
    |       |-- __init__.py
    |       |-- inspect_logs.py
    |       |-- anomaly_labeling.py
    |       |-- eda.py
    |       |-- feature_engineering.py
    |       |
    |       |-- data_preparation/
    |       |   |-- data_split.py
    |       |   |-- preprocessing_rf.py
    |       |
    |       |-- experiments/
    |       |   |-- feature_analysis.py
    |       |   |-- logistic_regression.py
    |       |   |-- logistic_regression_balanced.py
    |       |   |-- preprocessing.py
    |       |
    |       |-- models/
    |       |   |-- random_forest.py
    |       |   |-- model_evaluation.py
    |       |   |-- threshold_adjustment.py
    |       |
    |       |-- inference/
    |       |   |-- log_parser.py
    |       |   |-- preprocessing.py
    |       |   |-- predictor.py
    |       |   |-- batch_predictor.py
    |       |   |-- test_inference.py
    |       |
    |       |-- investigation/
    |       |   |-- __init__.py
    |       |   |-- evidence_collector.py
    |       |   |-- evidence_formatter.py
    |       |   |-- redaction.py
    |       |   |-- llm.py
    |       |   |-- prompts.py
    |       |   |-- schemas.py
    |       |   |-- state.py
    |       |   |-- workflow.py
    |       |   |-- investigator.py
    |       |
    |       |-- api/
    |       |   |-- main.py
    |       |   |-- schemas.py
    |       |-- ui/
    |       |   |-- app.py
    |       |   |-- evidence_preparation.py
    |       |-- evaluation/
    |       |   |-- identify_failure_logs.py
    |       |   |-- evaluate_failure.py
    |       |   |-- evaluate_insufficient_evidence.py
    |       |-- docs/
    |           |-- llm_evaluation.md
    |
    |-- tests/
    |
    |-- .gitignore
    |-- .python-version
    |-- pyproject.toml
    |-- uv.lock
    |-- README.md

Generated datasets, serialized model artifacts and local `.env` credentials are excluded from version control.

## Getting Started

### Clone the Repository

    git clone https://github.com/Pooja-raju-29/LogSage-AI.git
    cd LogSage-AI

### Install Dependencies

Install uv and synchronize the project environment:

    uv sync

### Prepare the Dataset

Download the OpenStack dataset from Loghub and place the required raw log files and anomaly labels in:

    data/raw/OpenStack/

Run the data preparation, anomaly labelling and feature engineering scripts to generate the processed datasets.

The required dataset and output directories must be available before running the relevant scripts.

### Train the Random Forest Model

After preparing the feature-engineered dataset:

    uv run python -m logsage_ai.models.random_forest

### Run Single-Log Inference

    uv run python -m logsage_ai.inference.predictor

### Run Batch Inference

    uv run python -m logsage_ai.inference.batch_predictor

### Run Inference Validation

    uv run python -m logsage_ai.inference.test_inference

The training and inference commands require the corresponding locally generated datasets and model artifacts.

### Configure Gemini

Create a `.env` file in the project root and set your own Gemini API key:

    GEMINI_API_KEY=your_api_key_here

Never commit the actual API key. Gemini access is subject to provider quotas, availability and applicable billing. Use public or appropriately sanitized logs only.

### Run AI Investigation

After generating batch prediction results:

    uv run python -m logsage_ai.investigation.investigator

The command selects the first flagged event and prints a structured JSON report. It requires `data/predictions/prediction_results.csv` and valid Gemini credentials.

### Run the Local Application

With dependencies installed, model artifacts generated and Gemini configured, open two terminals in the project root.

Backend:

```powershell
uv run uvicorn logsage_ai.api.main:app --reload
```

Frontend:

```powershell
uv run streamlit run src/logsage_ai/ui/app.py
```

- API documentation: http://127.0.0.1:8000/docs
- Streamlit: http://localhost:8501

### Run Automated Tests

```powershell
uv run pytest tests/ -v
```

The current local test setup requires the generated model artifacts and environment configuration. A clean-environment CI setup is planned.

## Development Roadmap

### Phase 1 - Data Preparation and Machine Learning

- [x] Project environment setup
- [x] Dataset collection
- [x] Log parsing and data cleaning
- [x] Exploratory data analysis
- [x] Anomaly labelling
- [x] Feature engineering
- [x] Chronological data splitting
- [x] Affected VM overlap validation
- [x] Logistic Regression baseline
- [x] Class imbalance handling
- [x] Random Forest implementation
- [x] Model evaluation and comparison
- [x] Decision threshold evaluation
- [x] Prototype model selection

### Phase 2 - Model Integration and Inference

- [x] Model serialization
- [x] Encoder serialization
- [x] Model and encoder loading
- [x] Raw log parser
- [x] Inference preprocessing
- [x] Single-log prediction
- [x] Batch prediction
- [x] Training-inference feature consistency validation
- [x] Invalid log handling
- [x] Prediction results export
- [x] Suspicious log export

### Phase 3 - Generative AI and Investigation Workflow

- [x] Suspicious log evidence collection and correlation
- [x] Evidence formatting and basic redaction
- [x] Google Gemini integration
- [x] Prompt engineering and LangChain integration
- [x] Pydantic structured investigation outputs
- [x] LangGraph state and workflow orchestration
- [x] Potential root cause assessment and troubleshooting report generation
- [x] Initial end-to-end investigation tests

### Phase 4 - Application Development

- [x] FastAPI integration
- [x] Prediction and investigation endpoints
- [x] Streamlit user interface
- [x] Local application integration

### Phase 5 - Testing and Evaluation

- [x] Component and integration tests
- [x] Qualitative LLM evaluation and prompt optimization
- [x] Training-inference consistency correction
- [x] Manual investigation support and API tests
- [x] Basic redaction and API error handling
- [ ] Document final full-suite output and specific unflagged UI verification

### Phase 6 - Docker Containerization

- [ ] Containerize and test the application

### Phase 7 - GitHub Actions

- [ ] Automated CI/CD workflow

### Phase 8 - AWS Deployment

- [ ] Cloud deployment and deployment verification

## Current Limitations

- Highly imbalanced dataset.
- Limited number of affected virtual machines.
- Indirect anomaly labels based on affected VM associations.
- Limited model input features.
- Low precision and a high volume of flagged records.
- Limited threshold validation data.
- Repeated exploratory evaluation on the same test split.
- Generalization to unseen incidents remains unverified.
- Time-window and identifier-based correlation may omit relevant logs.
- Basic redaction does not cover all sensitive information.
- LLM conclusions and recommendations may be inaccurate or overconfident.
- Structured output validation does not establish factual correctness.
- Qualitative investigation evaluation covers a small number of examples; broader evaluation is pending.
- ML screening can miss explicit operational failures; manual review remains necessary.
- Authentication, upload limits and production-grade privacy controls are not implemented.
- Docker, CI/CD and cloud deployment remain pending.
- The current workflow is on-demand, not live monitoring or autonomous remediation.

The current model is intended for preliminary log screening and should not be treated as a production-ready incident detection system.

## Engineering Principles

The project follows a problem-driven engineering approach:

- Modular and maintainable code.
- Data leakage prevention.
- Evidence-driven model selection.
- Training-inference consistency.
- Computational efficiency.
- Reproducible experiments.
- Meaningful evaluation.
- Robust input handling.
- Avoidance of unnecessary technical complexity.

Each technique is introduced to address an identified problem rather than simply increase the technology stack.

## Acknowledgements

OpenStack log dataset provided by the Loghub project.

https://github.com/logpai/loghub

---

**This project is actively under development. The local ML and AI application is implemented, with automated testing and qualitative evaluation conducted. Docker containerization is the next milestone.**
