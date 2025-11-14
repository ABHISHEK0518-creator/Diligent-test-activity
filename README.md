# Ecommerce Synthetic-Prompt Generator

This workspace contains a reproducible pipeline that creates **synthetic ecommerce datasets** (customer behaviour, transactions, product performance, inventory, marketing campaigns, and support logs) and **loads every generated table directly into a local SQLite database**.

## What you get

- Each table is saved in `synthetic_data/` as a CSV and also inserted into `data/ecommerce.db` via `pandas.DataFrame.to_sql`.
- The generator script produces realistic fields such as segments, ratings, channels, inventory locations, and marketing budgets.
- Automatically created indexes speed up queries for joins and explorations.

## Quick setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
pip install -r requirements.txt
python generate_ecom_data.py
```

Running the script creates `synthetic_data/*.csv` plus the SQLite file with the six tables listed below.

## Database schema highlights

| Table | Primary column | Notes |
| --- | --- | --- |
| `customer_behaviour` | `customer_id` | Segment, session metrics, churn risks. |
| `transactions` | `transaction_id` | Links customers + products, includes discounts and channels. |
| `product_performance` | `product_id` | Visibility, rating, categories. |
| `inventory_levels` | composite (`product_id`, `location`) | Stock + thresholds across regions. |
| `marketing_campaigns` | `campaign_id` | Channel, segment targeting, budgets. |
| `support_logs` | `ticket_id` | Customer issues and sentiment scores. |

## Custom prompts

These prompts are tailored for this workspace; feel free to adapt the vocabulary for different brands.

### Prompt to create the synthetic datasets

```
Act as a data architect. I need a synthetic ecommerce corpus that will output at least five distinct CSV files: (1) customer behaviour metrics, (2) transaction history, (3) product performance, (4) inventory snapshots, (5) marketing campaign spend, plus a bonus support log file. Make sure every row uses consistent IDs (e.g., product_id, customer_id) so the files can be joined later. Include realistic totals, time windows (last 12 months for transactions, current stock for inventories), and variety in segments (value, influencer, high-touch). Once the files are ready, write a Python script that ingests each CSV into a SQLite database named `ecommerce.db` inside a `data/` folder. The ingestion must happen automatically when the script runs.
```

### Prompt to join the tables in SQL

```
I have tables `customer_behaviour`, `transactions`, `product_performance`, `inventory_levels`, `marketing_campaigns`, and `support_logs` in SQLite. Write a single SQL statement that returns, for every top-decile performing product (visibility_index >= 90), the customer segment buying that product, the total revenue per channel, and whether the regional inventory is below the reorder threshold. Include insights about which marketing campaigns overlapped with those customers and summarize active support ticket counts per channel. Use explicit joins, aggregation, and aliasing so the output is ready for a dashboard.
```

## What changed

The generator creates a rich scenario across behaviour, commerce, marketing, supply, and support data and loads it all into SQL for downstream BI work or prompt testing.

## Next steps (optional extras)

- Hook the SQLite file into a BI tool (Metabase, Superset) to visualize channel mix and churn risk.
- Extend the script to write data to PostgreSQL or Snowflake by swapping the `to_sql` target.