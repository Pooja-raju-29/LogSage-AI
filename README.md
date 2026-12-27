# LogSage AI – Intelligent Incident Investigation Assistant

An end-to-end AI-powered incident investigation system that combines Machine Learning and Generative AI to identify suspicious system logs, correlate evidence and generate structured incident investigation reports.

## Key Features

- ML-based anomaly screening using Random Forest.
- Analysis of 18,434 OpenStack log records.
- Evidence correlation using timestamps, request IDs and VM IDs.
- LLM-powered incident investigation using Gemini.
- Structured event timelines, potential root causes and recommended actions.
- Interactive Streamlit dashboard and FastAPI backend.
- Automated testing and CI/CD deployment on AWS.

## System Architecture

```text
Raw System Logs
       ↓
Data Preprocessing & Feature Engineering
       ↓
Random Forest Anomaly Screening
       ↓
Evidence Collection & Correlation
       ↓
LangGraph Investigation Workflow
       ↓
Gemini LLM
       ↓
Structured Investigation Report
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Machine Learning | Scikit-learn, Random Forest, Joblib |
| Data Processing | Pandas, NumPy, Matplotlib |
| Generative AI | Google Gemini, Prompt Engineering, Structured Outputs |
| AI Orchestration | LangChain, LangGraph |
| Backend | FastAPI, REST APIs, Pydantic |
| Frontend | Streamlit |
| Testing | Pytest, Unit Testing, Integration Testing |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Cloud | AWS EC2, IAM, SSM, STS, EBS, VPC |
| Security | OIDC, IAM Roles, Security Groups, SSH |
| Dependency Management | uv |
| Version Control | Git, GitHub |

## Model Performance

| Metric | Random Forest |
|---|---:|
| ROC-AUC | 0.8589 |
| Recall | 100% |
| Precision | 5.18% |
| F1-Score | 0.0985 |
| Average Precision | 0.0520 |

The model prioritizes recall for anomaly screening. Labels are proxy-based, and flagged logs require further investigation.

## Cloud Deployment & CI/CD

The application was successfully deployed on AWS EC2 using Docker Compose.

- Automated testing through GitHub Actions.
- Secure AWS authentication using OIDC, IAM and STS.
- Automated remote deployment through AWS Systems Manager.
- Backend and frontend health checks.

## Run Locally

Clone the repository:

```bash
git clone https://github.com/Pooja-raju-29/LogSage-AI.git
cd LogSage-AI
```

Create a `.env` file and configure the Gemini API key.

```env
GEMINI_API_KEY=your_api_key
```

Start the application:

```bash
docker compose up --build -d
```

- Streamlit: http://localhost:8501
- FastAPI Swagger: http://localhost:8000/docs

## Project Status

Completed and successfully tested on AWS EC2. The cloud instance is currently stopped to manage costs.

## Author

**Pooja Medigeshi Basavaraju**

M.Sc. Data Science | AI & Machine Learning Engineering

[LinkedIn](https://www.linkedin.com/in/poojamb29/) | [GitHub](https://github.com/Pooja-raju-29)
