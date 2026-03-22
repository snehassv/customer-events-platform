import random
import uuid
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import pycountry as pc
from faker import Faker

fake = Faker()

COUNTRIES = [country.name for country in pc.countries]
EVENT_TYPES = ["login", "view_item", "add_to_cart", "purchase", "cancel_subscription"]
DEVICES = ["mobile", "web", "tablet", "tv"]
SUBSCRIPTION_TYPES =  ["Free", "Basic", "Premium", "ProMax"]

def generate_event_row(user_ids: list[str], start_date: datetime) -> dict:
    event_type = random.choices(
        EVENT_TYPES,
        weights=[20, 45, 15, 15, 5],
        k=1
    )[0]

    event_time = start_date + timedelta(
        days=random.randint(0,29),
        hours=random.randint(0,23),
        minutes=random.randint(0,59),
        seconds=random.randint(0,59)
    )

    revenue = round(random.uniform(10,200),2) if event_type == "purchase" else 0.0

    return {
        "event_id" : str(uuid.uuid4()),
        "user_id" : random.choice(user_ids),
        "event_type" : event_type,
        "event_timestamp" : event_time,
        "session_id" : str(uuid.uuid4()),
        "device" : random.choice(DEVICES),
        "country" : random.choice(COUNTRIES),
        "product_id" : f"prod_{random.randint(100,999)}" if event_type in ["view_item", "add_to_cart", "purchase"] else None,
        "revenue" : revenue,
        "subscription_type" : random.choice(SUBSCRIPTION_TYPES)
    }

def generate_events(num_users: int = 500, num_events: int = 10000)-> pd.DataFrame:
    user_ids = [f"user_{i:04d}" for i in range(1, num_users + 1)]
    start_date = datetime.now() - timedelta(days = 30)

    rows = [generate_event_row(user_ids, start_date) for _ in range(num_events)]
    df = pd.DataFrame(rows)
    return df.sort_values("event_timestamp").reset_index(drop=True)

if __name__ == "__main__":
    df = generate_events()
    output_path = "data/customer_events.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} events and saved to {output_path}")
    print(df.head())