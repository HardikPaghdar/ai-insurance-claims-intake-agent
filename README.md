# AI Insurance Claims Intake & Triage Agent

![Python CI](https://github.com/HardikPaghdar/ai-insurance-claims-intake-agent/actions/workflows/ci.yml/badge.svg)

A case-study prototype for insurance claims intake & triage using explainable rules, evidence records, priority scoring and human-approved action drafts.

> Synthetic demonstration, not a deployed client solution. No live LLM or external integration is required.

## Dashboard preview

![Illustrative dashboard](docs/screenshots/dashboard-preview.svg)

Illustrative SVG, not a screenshot of a running UI. The runnable interface is FastAPI Swagger UI.

## Business scenario

Claims teams need to extract labeled claim details, identify missing documents and possible duplicate submissions, and route cases to adjusters.

See the [case study and proposed pilot metrics](docs/case-study.md).

## Architecture and workflow

![Architecture](docs/architecture.svg)

```mermaid
flowchart LR
 A[Synthetic records] --> B[Evidence checks]
 B --> C[Priority scoring]
 C --> D[Action draft]
 D --> E{Human review}
 E -->|Approve| F[Approved record]
 E -->|Reject| G[Rejected record]
```

## Quick start

Python 3.11 or later.

```bash
git clone https://github.com/HardikPaghdar/ai-insurance-claims-intake-agent.git
cd ai-insurance-claims-intake-agent
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## API walkthrough

```bash
curl http://127.0.0.1:8000/api/queue
curl http://127.0.0.1:8000/api/records/CL-101
curl -X POST http://127.0.0.1:8000/api/records/CL-101/actions
curl -X POST http://127.0.0.1:8000/api/actions/ACTION_ID/decision -H 'Content-Type: application/json' -d '{"decision":"approved","reviewer":"Demo lead"}'
curl http://127.0.0.1:8000/api/actions
```

Replace ACTION_ID with the returned action ID. Approval records a decision only.

## Decision logic

Priority adds 20 points per missing document, 15 per missing labeled field, 20 for exact duplicate text and 30 for urgent cases, capped at 100. These are triage rules, not fraud or coverage scores.

## Project structure

- app/main.py — API and decision rules
- app/data.json — synthetic records
- tests/test_api.py — API tests
- docs/ — case study, architecture and preview
- .github/workflows/ci.yml — Python 3.11/3.12 tests
- Dockerfile and pyproject.toml

## Tests and Docker

```bash
pytest -q
docker build -t ai-insurance-claims-intake-agent .
docker run --rm -p 8000:8000 ai-insurance-claims-intake-agent
```

## Limitations and extensions

Rules are deterministic; no LLM, live integrations, authentication or persistent storage. Approval state resets on restart. No actual PDF/OCR processing, coverage decisions, fraud determinations or payouts. Future extensions include structured LLM extraction, persistent audit records, access controls and integration adapters.

## Related projects

- [Related portfolio project](https://github.com/HardikPaghdar/ai-document-intelligence-extraction)
- [AI Agent Sandbox & Governance](https://github.com/HardikPaghdar/ai-agent-sandbox-governance)
- [Portfolio](https://hardikpaghdar.netlify.app/)
