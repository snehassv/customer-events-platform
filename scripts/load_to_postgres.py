import pandas as pd
from sqlalchemy import create_engine

df = pd.read_csv("data/customer_events.csv")

engine = create_engine(
    "postgresql+psycopg2://postgres:postgres@localhost:5432/customer_events"
)

df.to_sql(
    "customer_events",
    engine,
    schema="raw",
    if_exists="append",
    index=False
)

print(f"Loaded {len(df)} rows into raw.customer_events")