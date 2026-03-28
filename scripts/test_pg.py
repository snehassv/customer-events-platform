from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/customer_events"
)

with engine.connect() as conn:
    result = conn.execute(text("SELECT current_database(), current_user"))
    for row in result:
        print(row)