# Olist Brazilian E-Commerce | SQL Analytics Portfolio

An end-to-end analysis of Olist's historical Brazilian marketplace data using MySQL 8+, supported by reproducible Python profiling.

## Business questions
- How do order volume and item sales value change over time?
- Which categories and seller states contribute most to item sales?
- What proportion of customers placed multiple orders?
- Which payment methods account for the largest payment value?
- How often did eligible delivered orders arrive late?
- How do review scores differ between late and on-time deliveries?

## Verified dataset profile
The supplied archive contained all nine expected CSV files:

| Table | Rows | Columns |
|---|---:|---:|
| Customers | 99,441 | 5 |
| Geolocation | 1,000,163 | 5 |
| Order items | 112,650 | 7 |
| Order payments | 103,886 | 5 |
| Order reviews | 99,224 | 7 |
| Orders | 99,441 | 8 |
| Products | 32,951 | 9 |
| Sellers | 3,095 | 4 |
| Category translation | 71 | 2 |

## Headline findings
| Metric | Result |
|---|---:|
| Orders | 99,441 |
| Delivered orders | 96,478 |
| Item sales value | 13,591,643.70 |
| Freight value | 2,251,909.54 |
| Average review score | 4.086 / 5 |
| Eligible delivered orders for timing analysis | 96,470 |
| Late delivered orders | 7,826 |
| Late delivery rate | 8.11% |
| Unique customers | 96,096 |
| Customers with 2+ orders | 2,997 |
| Repeat-customer rate | 3.12% |

**Metric guardrails:** Item sales value is SUM(order_items.price), excludes freight, and is not profit or full accounting revenue. Payment value is a separate measure. The dataset has no direct product cost, seller commission, or operating expense fields, so profit/margin is not calculated.

## Data quality
- No duplicate keys for customers, orders, products, sellers, order-item composite keys, payment composite keys, or category translation keys.
- Six tested foreign-key relationships had zero orphan rows.
- review_id repeats for 814 rows. The schema therefore uses generated review_row_id and retains every source review row.
- Geolocation has repeated postal prefixes; aggregate it before joining to customer/seller data.
- Missing delivery timestamps are not imputed.

Detailed profiles are in outputs/. See docs/data_dictionary.md for grain, relationships, and metric definitions.

## Repository structure
- sql/01_create_schema.sql — relational schema for MySQL 8+
- sql/02_load_csv_local.sql — local CSV import template (edit absolute paths)
- sql/03_data_quality_checks.sql — row counts, key, null, and orphan checks
- sql/04_analytical_queries.sql — business analysis queries
- analysis/profile_dataset.py — reproducible Python profiling and metrics
- docs/data_dictionary.md — table grains, relationships, and KPI rules
- outputs/ — calculated metrics and QA profiles
- data/raw/README.md — source-data download and placement instructions

## Reproduce
1. Download the Olist Brazilian E-Commerce dataset from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce .
2. Extract the nine CSV files into data/raw/ (keep original filenames).
3. Install Python dependencies: python -m pip install -r requirements.txt
4. Run python analysis/profile_dataset.py to regenerate the CSV/JSON outputs.
5. In MySQL 8+, run sql/01_create_schema.sql, edit paths in sql/02_load_csv_local.sql, then run scripts 02, 03, and 04 in order.

The raw third-party dataset is intentionally not committed to this repository to keep it lightweight and respect source distribution terms. The Python script accepts either the original archive.zip in data/raw/ or the nine extracted CSV files.

## Analytical design
- Aggregate item and payment tables independently at order grain before combining them to prevent one-to-many fan-out.
- Use customer_unique_id for repeat-customer analysis.
- Keep item sales and freight separate.
- Preserve repeated review rows using a surrogate key.
- Treat this as descriptive historical analysis; observed relationships do not establish causation.

## Limitations
Historical data, not live Olist performance. Some category values are null/untranslated. Geolocation requires postal-prefix aggregation. SQL scripts target MySQL 8.0+. Local import settings and file paths depend on the user's environment.

## Data source
Olist Brazilian E-Commerce Public Dataset: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce . Review the dataset page's current license/terms before redistributing raw data.

---
Portfolio project: data profiling, relational modeling, data-quality validation, metric governance, analytical SQL, and reproducible reporting.
