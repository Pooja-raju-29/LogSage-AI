# LogSage AI - Intelligent Incident Investigation Assistant

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Language](https://img.shields.io/badge/Language-Python-blue)
![Domain](https://img.shields.io/badge/Domain-AI%20%26%20ML-green)

## Project Overview

LogSage AI is an end-to-end AI-powered incident investigation
assistant designed to identify potential anomalies in system
logs and support automated incident investigation.

The project aims to combine Machine Learning, Generative AI,
and Agentic AI to assist engineers in understanding system
failures, investigating potential root causes, and generating
actionable troubleshooting recommendations.

> Project Status: Actively under development.
> Source code will be published incrementally.

## Problem Statement

Modern cloud and distributed systems generate large volumes
of logs. Manually analysing these logs to identify failures
and investigate incidents can be time-consuming.

LogSage AI aims to reduce manual investigation efforts
by combining automated anomaly detection with intelligent
incident investigation.

## Project Objectives

- Detect potential anomalies in system logs.
- Handle highly imbalanced log datasets.
- Identify relevant evidence for incident investigation.
- Generate context-aware explanations using LLMs.
- Build an agentic investigation workflow.
- Develop a modular and reproducible AI system.

## Proposed System Architecture

    OpenStack System Logs
            |
            v
    Log Parsing and Data Preparation
            |
            v
    Feature Engineering
            |
            v
    ML-based Anomaly Detection
            |
            v
    Evidence Collection
            |
            v
    LangChain + LLM Integration
            |
            v
    LangGraph Investigation Workflow
            |
            v
    Potential Root Cause and Recommendations
            |
            v
    API and User Interface

## Technology Stack

### Currently Used

- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- UV
- Git and GitHub

### Planned Integration

- Google Gemini
- LangChain
- LangGraph
- FastAPI
- Docker
- GitHub Actions

## Dataset

The project uses the OpenStack dataset from Loghub.

Dataset source:
https://github.com/logpai/loghub/tree/master/OpenStack

The current labelled dataset contains:

| Category | Records |
|---|---:|
| Total records | 18,434 |
| Majority class | 18,322 |
| Minority class | 112 |

Positive labels are derived by matching log records with
known affected virtual machine IDs.

These labels represent affected-VM associations rather
than confirmed individual log anomalies.

## Data Preparation

The following steps have been implemented:

- Parsing unstructured system logs.
- Extracting timestamps, log levels and components.
- Checking missing values and duplicate records.
- Performing exploratory data analysis.
- Labelling records using affected VM identifiers.
- Converting logs into structured CSV datasets.

## Feature Engineering

| Feature | Description |
|---|---|
| LogLevel_Encoded | Numerical representation of log severity |
| MessageLength | Length of the log message |
| Hour | Hour extracted from the timestamp |
| DayOfWeek | Day extracted from the timestamp |

LogLevel_Encoded and MessageLength are currently used
for baseline model training.

Hour was excluded to reduce the risk of shortcut learning.

DayOfWeek was excluded because it contained no variation
in the current dataset.

## Machine Learning Approach

### Data Splitting

A chronological 80:20 train-test split was implemented
to reduce temporal data leakage.

Affected VM overlap was also checked between training
and testing datasets.

| Dataset | Total | Class 0 | Class 1 |
|---|---:|---:|---:|
| Training | 14,747 | 14,691 | 56 |
| Testing | 3,687 | 3,631 | 56 |

StandardScaler was fitted only on the training dataset
and subsequently applied to the testing dataset.

### Baseline Model

Logistic Regression was selected as a simple,
interpretable baseline classification model.

### Baseline Evaluation Results

| Metric | Result |
|---|---:|
| Accuracy | 98.48% |
| Precision | 0.0000 |
| Recall | 0.0000 |
| F1-score | 0.0000 |
| ROC-AUC | 0.5859 |
| Average Precision | 0.0236 |

Despite achieving high accuracy, the baseline model
failed to identify any positive test records.

This highlights the limitations of accuracy when
evaluating highly imbalanced classification problems.

### Class Imbalance Strategy — In Progress

Class Weighting has been selected as the next improvement.

The selection is based on:

- Severe class imbalance.
- Zero minority-class recall in the baseline model.
- Preservation of original training records.
- Avoidance of unnecessary data duplication.
- Potential computational efficiency compared to oversampling.

Its effectiveness will be assessed through model evaluation
before adopting it in the final system.

## Development Roadmap

### Phase 1 — Data Preparation

- [x] Project environment setup
- [x] Dataset collection
- [x] Log parsing and data cleaning
- [x] Exploratory Data Analysis
- [x] Anomaly labelling
- [x] Feature engineering

### Phase 2 — Machine Learning

- [x] Chronological data splitting
- [x] Affected VM overlap validation
- [x] Feature selection
- [x] Feature scaling
- [x] Logistic Regression baseline
- [x] Model evaluation
- [x] Class imbalance analysis
- [ ] Class-weighted model implementation
- [ ] Model improvement and validation
- [ ] Final model selection

### Phase 3 — Generative and Agentic AI

- [ ] LLM integration
- [ ] Evidence collection
- [ ] LangChain integration
- [ ] LangGraph investigation workflow
- [ ] Potential root cause identification
- [ ] Troubleshooting recommendations

### Phase 4 — Production Engineering

- [ ] FastAPI integration
- [ ] User interface
- [ ] System testing and evaluation
- [ ] Docker containerization
- [ ] CI/CD pipeline

## Current Limitations

- Highly imbalanced dataset.
- Limited number of affected virtual machines.
- Indirect anomaly labels.
- Limited baseline input features.
- Generalization to unseen incidents remains unverified.

These limitations will guide subsequent development
and evaluation.

## Engineering Principles

The project follows a problem-driven engineering approach:

- Modular and maintainable code.
- Data leakage prevention.
- Evidence-driven model selection.
- Computational efficiency.
- Reproducible experiments.
- Meaningful evaluation.
- Avoidance of unnecessary technical complexity.

Each technique is introduced to address an identified
problem rather than simply increase the technology stack.

---

**This project is actively under development.
Documentation and implementation will be updated
as development progresses.**
