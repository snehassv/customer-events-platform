# Customer Events Platform

An end-to-end data engineering sample that generates synthetic customer events, loads them into PostgreSQL, and builds analytics-ready tables with [dbt](https://www.getdbt.com/). The flow mirrors a small **raw → staging → marts** warehouse pattern.

---

## What’s in the repo

| Piece | Role |
|--------|------|
| `data_generator/generate_events.py` | Creates a CSV of synthetic events (users, event types, devices, countries, revenue, etc.). |
| `docker-compose.yml` | Local PostgreSQL 15 for development. |
| `scripts/load_to_postgres.py` | Appends the CSV into `raw.customer_events`. |
| `dbt_project/` | dbt models: staging on top of `raw`, marts for engagement metrics. |

---

## Architecture

```text
Python (Faker / pandas)
        → data/customer_events.csv
                    ↓
         PostgreSQL (Docker)
              raw.customer_events
                    ↓
              dbt staging
                    ↓
              dbt marts
```

---

## Tech stack

- **Python:** pandas, NumPy, Faker, pycountry, SQLAlchemy, psycopg2  
- **Database:** PostgreSQL 15 (container)  
- **Transformations:** dbt with `dbt-postgres`

---

## Project layout

```text
customer-events-platform/
├── data/                      # Generated CSV (gitignored)
├── data_generator/
│   └── generate_events.py
├── scripts/
│   ├── load_to_postgres.py
│   └── test_pg.py             # Quick DB connectivity check
├── dbt_project/
│   ├── dbt_project.yml
│   └── models/
│       ├── staging/
│       │   ├── stg_customer_events.sql
│       │   └── stg_customer_events.yml   # not_null tests on key columns
│       └── marts/
│           ├── mart_daily_engagement.sql
│           └── mart_user_engagement.sql
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) (for Postgres)  
- Python 3.10+ recommended  
- `dbt` CLI with the Postgres adapter (`dbt-postgres` is listed in `requirements.txt`)

---

## Setup

### 1. Clone and virtual environment

```bash
cd customer-events-platform
python -m venv .venv
```

Activate (Windows PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate (macOS / Linux):

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

### 2. Start PostgreSQL

From the repo root:

```bash
docker compose up -d
```

Default connection (see `docker-compose.yml`):

- Host: `localhost`  
- Port: `5432`  
- Database: `customer_events`  
- User / password: `postgres` / `postgres`

### 3. Create the `raw` schema

The loader writes to `raw.customer_events`. Create the schema once (e.g. with `psql` or any SQL client):

```sql
CREATE SCHEMA IF NOT EXISTS raw;
```

### 4. Configure dbt

In `~/.dbt/profiles.yml` (or `%USERPROFILE%\.dbt\profiles.yml` on Windows), define a profile named **`dbt_project`** to match `dbt_project/dbt_project.yml`:

```yaml
dbt_project:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      user: postgres
      password: postgres
      port: 5432
      dbname: customer_events
      schema: analytics
      threads: 4
```

Adjust `schema` if you want dbt objects in a different schema (dbt will create it if needed).

---

## Running the pipeline

Run from the **repository root** so paths to `data/customer_events.csv` resolve correctly.

### 1. Generate data

```bash
python data_generator/generate_events.py
```

This writes `data/customer_events.csv` (creates `data/` if needed). Defaults: 500 users, 10,000 events over a 30-day window. Edit the script’s `if __name__` block to change counts.

### 2. Load into Postgres

```bash
python scripts/load_to_postgres.py
```

The script uses `if_exists="append"`, so **re-running adds duplicate rows** unless you truncate `raw.customer_events` or switch to `replace` in development.

### 3. Run dbt

```bash
cd dbt_project
dbt deps          # if you add packages later
dbt run
dbt test
```

---

## dbt models

| Model | Description |
|--------|-------------|
| `stg_customer_events` | Selects from `raw.customer_events` (typed columns aligned with the CSV). Materialized as a **table** in the model config. |
| `mart_daily_engagement` | Daily aggregates: events, distinct users, revenue by date, country, device, subscription type. |
| `mart_user_engagement` | Per-user totals: events, active days, purchase revenue and purchase counts. |

Staging defaults in `dbt_project.yml` use views; `stg_customer_events.sql` overrides with a table.

---

## Data quality

`stg_customer_events.yml` applies `not_null` tests on `event_id`, `user_id`, `event_type`, and `event_timestamp`. Run `dbt test` after `dbt run`.

---

## Synthetic data (generator)

Events include weighted random types: `login`, `view_item`, `add_to_cart`, `purchase`, `cancel_subscription`. Revenue is non-zero mainly for `purchase` rows. Countries come from `pycountry`; devices and subscription tiers are categorical.

---

## Optional checks

- `scripts/test_pg.py` — prints current database and user to verify connectivity.  
- After loading, you can inspect `raw.customer_events` and dbt output schemas in your SQL client.

---

## Roadmap ideas

Orchestration (Airflow), APIs (FastAPI), dashboards (Streamlit), streaming (Kafka), or documentation/QA helpers (RAG) can be layered on this foundation without changing the core raw → dbt pattern.

---

## License

See [LICENSE](LICENSE) in this repository.