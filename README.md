# Ops Data Gateway

A modular FastAPI-based backend system that simulates an operational data gateway for lead intake, validation, scoring, reporting, and batch CSV ingestion.

This project demonstrates production-style backend architecture including:

- REST API design with FastAPI
- Service-layer orchestration
- Schema validation
- Batch CSV ingestion (ETL-style workflow)
- Logging & observability
- Config-driven environment paths
- Metrics tracking
- Automated testing with pytest

---

## Features

### Real-Time Lead Intake
- `POST /v1/leads/intake`
- Validation
- Deduplication
- Decision scoring
- CRM simulation
- Metrics recording

### Batch CSV Ingestion
- `POST /v1/batch/ingest`
- Reads CSV files from `data/raw/`
- Validates schema
- Cleans invalid rows
- Routes processed files to `data/processed/`
- Moves failed files to `data/failed/`
- Logs ingestion events

### Reporting
- Summary reporting endpoint
- Decision metrics tracking

---

## Architecture

```
app/
├── core/              # Config + logging
├── ingestion/         # CSV reader, schema, validator, cleaner
├── models/            # Pydantic models
├── routers/           # FastAPI route definitions
├── services/          # Business logic layer
├── utils/             # Helper utilities
└── main.py            # Application entrypoint
```

### Architectural Pattern

```
Routers → Services → Ingestion/Utils → Core
```

- Routers handle HTTP
- Services orchestrate logic
- Ingestion handles ETL behavior
- Core manages config and logging

---

## Data Flow (Batch Ingestion)

1. CSV placed in `data/raw/`
2. `/v1/batch/ingest` endpoint triggered
3. Schema validation enforced
4. Data cleaned (timestamps parsed, numeric coercion applied)
5. Valid rows written to `data/processed/`
6. Failed files moved to `data/failed/`
7. Events logged to `logs/app.log`

---

## Installation

### 1. Clone the repo

```bash
git clone <your-repo-url>
cd ops_data_gateway
```

### 2. Create virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running the App

```bash
uvicorn app.main:app --reload
```

Visit:

```
http://127.0.0.1:8000/docs
```

Swagger UI allows you to test endpoints interactively.

---

## Example: Batch Ingestion

Place a CSV file inside:

```
data/raw/leads_batch_sample.csv
```

Then send:

```json
POST /v1/batch/ingest
{
  "filename": "leads_batch_sample.csv"
}
```

Successful response:

```json
{
  "status": "success",
  "rows_processed": 8,
  "output_file": "data/processed/cleaned_leads_batch_sample.csv"
}
```

---

## Testing

Run all tests:

```bash
pytest
```

The test suite includes:

- Endpoint validation
- Service-layer logic
- Decision thresholds
- Deduplication logic
- CRM scoring simulation
- Batch ingestion behavior

---

## Logging

Application logs are written to:

```
logs/app.log
```

Includes:

- Ingestion start/completion
- Errors
- Processing summaries

---

## Technologies Used

- Python 3.13
- FastAPI
- Pydantic
- Pandas
- Pytest
- Uvicorn

---

## Learning Goals Demonstrated

- Backend system design
- Modular architecture
- Clean separation of concerns
- File-based ETL workflows
- Environment-driven configuration
- Error handling & observability
- Service-oriented design patterns

---

## Future Improvements

- Row-level error reporting
- Duplicate detection during batch ingestion
- Database persistence
- Async background task processing
- Docker containerization
- CI/CD workflow
- Structured metrics dashboard