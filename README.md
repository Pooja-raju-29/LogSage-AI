# LogSage AI – Incident Investigation Assistant

![CI](https://github.com/Pooja-raju-29/LogSage-AI/actions/workflows/ci.yaml/badge.svg)
![CD](https://github.com/Pooja-raju-29/LogSage-AI/actions/workflows/cd.yaml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![AWS](https://img.shields.io/badge/Deployed-AWS%20EC2%20(on%20demand)-orange)

**Upload OpenStack logs → an ML model flags suspicious records → a LangGraph + Gemini workflow collects the related evidence and writes a structured incident report.**

![LogSage demo](docs/demo.gif)

## Results at a glance

| What | Result |
|---|---|
| Logs screened | 18,434 OpenStack log records (Loghub) |
| ML screening | Random Forest, **ROC-AUC 0.8589**, **all 56 affected-VM test records found** (recall 1.0) |
| Honest limit | Precision is low (0.05): it is a **high-recall screening step**, not an incident detector |
| Data leakage checks | Chronological 80/20 split; no affected VM shared between train and test; encoder fitted on training data only |
| LLM output | 7-field incident report, validated with Pydantic before it is shown |
| Tests | **97 automated tests** (parsing, preprocessing, model, batch, API, LangGraph); AI calls mocked |
| Delivery | Docker Compose; GitHub Actions CI/CD; deploys to AWS EC2 through OIDC + SSM (no stored AWS keys) |

## How it works

```mermaid
flowchart LR
    A[Raw OpenStack logs] --> B[Parser + feature engineering]
    B --> C[Random Forest screening]
    C --> D[Streamlit: review flagged or any log]
    D --> E[FastAPI /investigate]
    E --> F[LangGraph: collect evidence]
    F --> G[Format + mask IPs and IDs]
    G --> H[Gemini, structured output]
    H --> I[Pydantic-validated incident report]
```

## Key engineering decisions

- **High recall over precision:** missing an incident costs more than reviewing extra logs, so the model is used as a screening step and every flagged or unflagged log can still be investigated.
- **No leakage:** chronological split and affected-VM separation, because random splits would let the model see future logs.
- **Validated LLM output:** the report must match a 7-field Pydantic schema; the prompt tells the model to cite log IDs and say when evidence is insufficient.
- **Fixed workflow, not an autonomous agent:** three deterministic LangGraph nodes, so every run is predictable and testable.
- **Keyless deployment:** GitHub Actions gets short-lived AWS credentials through OIDC and deploys the exact tested commit through SSM.

## Quick start (Docker)

```bash
git clone https://github.com/Pooja-raju-29/LogSage-AI.git
cd LogSage-AI
cp .env.example .env        # will add your Gemini API key and a demo password
docker compose up -d --build
```

Open http://localhost:8501 and upload a public OpenStack `.log` file. API docs: http://localhost:8000/docs

## Limitations (short)

Low precision; labels come from 4 affected VMs; only 3 simple features; small qualitative LLM evaluation; basic redaction only; demo password, not full authentication. The AWS instance is stopped between demos to save cost. Full details: [docs/PROJECT_DETAILS.md](docs/PROJECT_DETAILS.md).

---
