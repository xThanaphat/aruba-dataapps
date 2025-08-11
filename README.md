
# Aruba Data Application Engineer — Hands-on Playbook (Portfolio-Ready)

**Purpose:** A compact, production-style project that demonstrates the core responsibilities of a **Data Application Engineer (KBank/KBTG Aruba)** —
data ingestion (batch & API), storage, transformation, serving data, observability, and CI — all runnable locally with Docker.

---

## What you will demonstrate

- ✅ Design **data & AI application** foundations (FastAPI + Postgres + S3-like object store)
- ✅ Build **batch ingestion** (CSV → Postgres) and **online API ingestion**
- ✅ Provide **query/aggregation APIs** for business users
- ✅ Add **observability** (Prometheus metrics & health checks)
- ✅ Ship with **Docker Compose** and **CI (pytest + flake8)**

> Optional extensions are included (Kafka-ready connector stubs, ML scoring endpoint) so you can discuss **scalability** and **future AI** integration during interviews.

---

## Architecture

```
docker-compose
├─ db (Postgres) ── stores normalized transactional data
├─ storage (MinIO=S3) ── raw zone for CSV drops, model files
└─ api (FastAPI)
      ├─ /ingest/batch (CSV→DB)
      ├─ /ingest/s3 (pulls CSV from S3 path)
      ├─ /transactions (paginate/query)
      ├─ /features/aggregate (KPIs)
      └─ /models/score (demo ML scoring with baseline rules)
```

---

## Quickstart

```bash
# 1) Configure .env
cp .env.example .env

# 2) Launch stack
docker compose up --build -d

# 3) Create MinIO bucket & upload sample (auto by compose init). Re-load if needed:
docker compose exec api bash -lc "python etl/load_from_s3.py raw/transactions_sample.csv"

# 4) Or load local CSV directly:
docker compose exec api bash -lc "python etl/load_from_csv.py data/transactions_sample.csv"

# 5) Explore API
open http://localhost:8000/docs
```

**Credentials (local dev):**  
- Postgres: `bankuser/bankpass` DB `bankdb`  
- MinIO Console: http://localhost:9001 (user: `minioadmin`, pass: `minioadmin`)

---

## Endpoints (selected)

- `GET /health` — liveness + env  
- `GET /metrics` — Prometheus metrics  
- `GET /transactions?account_no=&start=&end=&limit=&offset=`  
- `GET /features/aggregate?group_by=category&start=&end=` → totals, counts, avg amount  
- `POST /ingest/batch` (multipart CSV)  
- `POST /ingest/s3` `{"key":"raw/transactions_sample.csv"}`  
- `POST /models/score` `[{
    "txn_id":"T0006","amount":1200,"channel":"app","category":"food"
}]` → simple rule-based risk score (demo)

---

## Repo layout

```
aruba-data-app/
├── .github/workflows/ci.yml
├── .env.example
├── docker-compose.yml
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── s3.py
│   │   └── metrics.py
│   ├── etl/
│   │   ├── load_from_csv.py
│   │   └── load_from_s3.py
│   ├── tests/
│   │   └── test_health.py
│   ├── requirements.txt
│   └── Dockerfile
├── db/init.sql
└── data/transactions_sample.csv
```

---

## How this maps to the role

- **Design & deliver data/AI platforms:** FastAPI service + DB + Object storage, modular architecture
- **Build & maintain apps/pipelines:** ETL scripts, S3 ingestion, parameterized queries, indexes
- **Ops & quality:** Health/metrics, CI with tests & linting, .env driven configs, containerization
- **Business alignment:** Aggregation features & clean API to support analytics and downstream systems

---

## Extend (talking points)

- Swap MinIO→AWS S3/Azure Blob by changing endpoint/creds
- Add Kafka consumer for near real-time ingestion
- Add dbt/Airflow for transformations & scheduling
- Replace rule-based scoring with trained model (joblib/pkl in S3)
