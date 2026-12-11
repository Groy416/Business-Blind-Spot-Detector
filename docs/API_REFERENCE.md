# REST API Reference

The REST API is built with **FastAPI** and **Pydantic v2** (`backend/main.py`, `backend/api/routes.py`).

Run locally:
```bash
uvicorn backend.main:app --reload --port 8000
# Interactive Swagger UI: http://localhost:8000/docs
# OpenAPI JSON schema:    http://localhost:8000/openapi.json
```

## Endpoints (22 Routes)

### System & Configuration
| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Service health, active `embedding_backend`, and `database` dialect |
| `GET` | `/config/scoring` | Retrieve active Blind Spot Score weights and thresholds |
| `PUT` | `/config/scoring` | Update default scoring weights and thresholds |

### Companies (Tenant Isolation)
| Method | Path | Description |
|---|---|---|
| `POST` | `/companies` | Create a new company (`201 Created`) |
| `GET` | `/companies` | List all companies with dataset and analysis counts |
| `GET` | `/companies/{company_id}` | Get a single company by ID |
| `DELETE` | `/companies/{company_id}` | Delete a company and cascade-delete all its data (`204`) |

### Datasets
| Method | Path | Description |
|---|---|---|
| `POST` | `/datasets/preview` | Preview CSV/Excel/TXT upload and auto-detect column mapping |
| `GET` | `/companies/{company_id}/datasets` | List datasets belonging to a company |
| `POST` | `/companies/{company_id}/datasets/upload` | Upload customer or company dataset (`201 Created`) |
| `POST` | `/companies/{company_id}/datasets/text` | Add manual text entries (`201 Created`) |
| `POST` | `/companies/{company_id}/datasets/url` | Extract text from a web URL (`201 Created`) |
| `POST` | `/companies/{company_id}/datasets/sample` | Load the bundled NovaCart synthetic demo dataset |
| `GET` | `/datasets/{dataset_id}/records` | Inspect stored records for a dataset |
| `DELETE` | `/datasets/{dataset_id}` | Delete a dataset (`204`) |

### Analysis Jobs & Results
| Method | Path | Description |
|---|---|---|
| `POST` | `/companies/{company_id}/analyses` | Start 12-step NLP analysis job in background (`202 Accepted`) |
| `GET` | `/companies/{company_id}/analyses` | List analysis sessions for a company |
| `GET` | `/analyses/{session_id}/status` | Poll background job progress (`0-100%`) and status |
| `GET` | `/analyses/{session_id}` | Fetch complete analysis bundle (overview, topics, blind spots, trends, recommendations) |
| `DELETE` | `/analyses/{session_id}` | Delete an analysis session (`204`) |
| `GET` | `/analyses/{session_id}/topics/{topic_id}/conversations` | Fetch drill-down customer conversations for a topic |
| `POST` | `/analyses/{session_id}/rescore` | Deterministically re-score blind spots with custom weights |

## Quick `curl` Smoke Check

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/companies -H "Content-Type: application/json" -d "{\"name\":\"Demo Corp\",\"industry\":\"E-Commerce\"}"
```
