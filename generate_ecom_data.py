"""Generate synthetic ecommerce datasets and load them into SQLite."""

from __future__ import annotations

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "synthetic_data"
DB_PATH = ROOT / "data" / "ecommerce.db"

OUTPUT_DIR.mkdir(exist_ok=True)
DB_PATH.parent.mkdir(exist_ok=True)


def _sample_dates(count: int, days_back: int = 365) -> list[str]:
    today = datetime.now()
    return [
        (today - timedelta(days=random.randint(0, days_back))).strftime("%Y-%m-%d")
        for _ in range(count)
    ]


def build_customer_behaviour(count: int = 200) -> pd.DataFrame:
    segments = ["value", "growth", "high-touch", "influencer", "deal-seeker"]
    return pd.DataFrame(
        {
            "customer_id": [f"CUST{1000 + i:04d}" for i in range(count)],
            "segment": [random.choice(segments) for _ in range(count)],
            "avg_session_minutes": np.round(np.random.uniform(2.0, 35.0, count), 1),
            "days_since_last_purchase": np.random.poisson(18, count),
            "churn_risk_score": np.round(np.random.uniform(0.04, 0.95, count), 3),
            "preferred_device": [random.choice(["mobile", "desktop", "tablet"]) for _ in range(count)],
        }
    )


def build_product_catalog(count: int = 60) -> pd.DataFrame:
    categories = ["apparel", "electronics", "home", "outdoor", "beauty"]
    return pd.DataFrame(
        {
            "product_id": [f"PROD{100 + i:03d}" for i in range(count)],
            "category": [random.choice(categories) for _ in range(count)],
            "base_price": np.round(np.random.uniform(12, 420, count), 2),
        }
    )


def build_transactions(customers: pd.DataFrame, catalog: pd.DataFrame, count: int = 600) -> pd.DataFrame:
    catalog = catalog.set_index("product_id")
    transactions = []
    for i in range(count):
        pid = random.choice(catalog.index.tolist())
        customer = random.choice(customers["customer_id"].tolist())
        qty = random.randint(1, 5)
        base_price = catalog.loc[pid, "base_price"]
        discount_pct = random.uniform(0.0, 0.25)
        total = round(base_price * qty * (1 - discount_pct), 2)
        transactions.append(
            {
                "transaction_id": f"TXN{i + 1:05d}",
                "customer_id": customer,
                "product_id": pid,
                "transaction_date": random.choice(_sample_dates(count)),
                "quantity": qty,
                "discount": round(discount_pct, 3),
                "total_amount": total,
                "channel": random.choice(["web", "mobile-app", "marketplace", "in-store"]),
            }
        )
    return pd.DataFrame(transactions)


def build_product_performance(catalog: pd.DataFrame) -> pd.DataFrame:
    performance = catalog.copy()
    performance["avg_rating"] = np.round(np.random.uniform(3.2, 5.0, len(performance)), 2)
    performance["visibility_index"] = np.round(np.random.uniform(42, 95, len(performance)), 1)
    performance["return_rate"] = np.round(np.random.uniform(0.01, 0.28, len(performance)), 3)
    performance["peak_week"] = [random.randint(1, 52) for _ in range(len(performance))]
    return performance


def build_inventory_levels(catalog: pd.DataFrame) -> pd.DataFrame:
    locations = ["Chicago", "Dallas", "Seattle", "Atlanta"]
    rows = []
    for _, row in catalog.iterrows():
        for location in locations:
            stock = random.randint(0, 420)
            rows.append(
                {
                    "product_id": row["product_id"],
                    "location": location,
                    "stock_on_hand": stock,
                    "reorder_threshold": random.randint(30, 90),
                    "last_restock_date": random.choice(_sample_dates(1)),
                }
            )
    return pd.DataFrame(rows)


def build_marketing_campaigns(customers: pd.DataFrame, count: int = 12) -> pd.DataFrame:
    channels = ["email", "paid_search", "social", "influencer", "affiliate"]
    rows = []
    for i in range(count):
        rows.append(
            {
                "campaign_id": f"CMP{200 + i}",
                "channel": random.choice(channels),
                "target_segment": random.choice(customers["segment"].unique().tolist()),
                "budget": random.randint(8_000, 75_000),
                "conversions": random.randint(80, 1600),
                "start_date": (datetime.now() - timedelta(days=random.randint(5, 180))).strftime("%Y-%m-%d"),
                "end_date": (datetime.now() + timedelta(days=random.randint(10, 45))).strftime("%Y-%m-%d"),
            }
        )
    return pd.DataFrame(rows)


def build_support_logs(customers: pd.DataFrame, count: int = 90) -> pd.DataFrame:
    issues = ["delivery_delay", "product_question", "return", "exchange", "payment_issue"]
    return pd.DataFrame(
        {
            "ticket_id": [f"TKT{3000 + i}" for i in range(count)],
            "customer_id": [random.choice(customers["customer_id"].tolist()) for _ in range(count)],
            "issue_type": [random.choice(issues) for _ in range(count)],
            "opened_at": _sample_dates(count),
            "resolved": [random.choice([True, False]) for _ in range(count)],
            "satisfaction_score": np.random.randint(1, 10, count),
        }
    )


def save_assets(tables: dict[str, pd.DataFrame]) -> None:
    for name, df in tables.items():
        path = OUTPUT_DIR / f"{name}.csv"
        df.to_csv(path, index=False)
        print(f"  • exported {name} to {path.name} ({len(df)} rows)")


def persist_to_sql(tables: dict[str, pd.DataFrame]) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        for name, df in tables.items():
            df.to_sql(name, conn, if_exists="replace", index=False)
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{name}_id ON {name}({df.columns[0]});")
        conn.commit()


def summarize_database() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = sorted(row[0] for row in cursor.fetchall())
        print("Tables loaded into SQLite:")
        for table in tables:
            count = conn.execute(f"SELECT COUNT(*) FROM {table};").fetchone()[0]
            print(f"    {table}: {count} rows")


def main() -> None:
    print("Generating synthetic ecommerce datasets...")
    customer_behaviour = build_customer_behaviour()
    product_catalog = build_product_catalog()
    transactions = build_transactions(customer_behaviour, product_catalog)
    product_performance = build_product_performance(product_catalog)
    inventory = build_inventory_levels(product_catalog)
    marketing = build_marketing_campaigns(customer_behaviour)
    support_logs = build_support_logs(customer_behaviour)

    tables = {
        "customer_behaviour": customer_behaviour,
        "transactions": transactions,
        "product_performance": product_performance,
        "inventory_levels": inventory,
        "marketing_campaigns": marketing,
        "support_logs": support_logs,
    }

    print("Exporting CSV snapshots:")
    save_assets(tables)

    print(f"Ingesting datasets into SQLite at {DB_PATH}")
    persist_to_sql(tables)
    summarize_database()


if __name__ == "__main__":
    main()