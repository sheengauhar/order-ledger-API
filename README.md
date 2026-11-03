# Order Ledger API

A Python-based order analytics API built with **FastAPI** that answers natural-language-style questions about sales, revenue, refunds and order statistics.

The application processes order records, resolves duplicate order entries, converts multiple currencies into USD, and supports filtering and aggregation across customers, products, regions and dates.

## Overview

The Order Ledger API provides a simple interface for querying an order ledger using plain-English questions.

Instead of writing SQL queries or manually filtering datasets, users can submit questions such as:

- What is the total revenue?
- How much revenue was generated in the South region?
- What were the refunds for Rice Cookers?
- How many orders were placed by customer C1184?
- Which product generated the highest revenue?
- What was the revenue in March 2026?

The application interprets supported keywords and entities, applies the corresponding filters and calculations, and returns a structured answer through an HTTP API.

## Key Features

### Order Data Processing
- Loads order records from JSONL files.
- Handles duplicate order IDs by retaining the record with the latest `updated_at` timestamp.
- Interprets business dates using the Asia/Kolkata timezone.
- Separates paid, refunded and voided orders.

### Multi-Currency Revenue Calculation
- Supports USD, EUR and INR.
- Converts order amounts into USD using exchange rates stored in a separate JSON file.
- Calculates revenue using paid orders only.
- Calculates refund values separately.

### Natural-Language-Style Query Processing
- Extracts metrics such as revenue, refunds and order counts.
- Identifies regions, products and customer IDs from questions.
- Recognises month and year references for date-based filtering.
- Supports highest and lowest comparisons across products, regions and customers.

### Data Aggregation
- Groups revenue by product, region or customer.
- Groups refunds by product, region or customer.
- Counts orders based on selected filters and statuses.
- Returns calculated results through the API.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| API Server | Uvicorn |
| Data Storage | JSON, JSONL |
| Data Validation | Pydantic |
| Date and Time Handling | Python datetime, zoneinfo |
| Query Processing | Python regular expressions and rule-based parsing |

## Architecture

The application is organised into three main components:

### 1. `main.py` – API Layer
- Creates the FastAPI application.
- Defines the question request model using Pydantic.
- Exposes the POST endpoint for submitting questions.
- Connects the API layer to the query engine.

### 2. `query_engine.py` – Query Interpretation
- Extracts metrics and filters from user questions.
- Identifies regions, products, customers and date ranges.
- Determines grouping and comparison requirements.
- Routes interpreted questions to the appropriate calculation functions.

### 3. `ledger.py` – Data Processing and Calculations
- Loads order records and exchange rates.
- Resolves duplicate order entries.
- Normalises timestamps to the Asia/Kolkata timezone.
- Filters orders by multiple dimensions.
- Calculates revenue, refunds and order counts.
- Performs grouped aggregations.

## Project Structure

```text
order-ledger-API/
│
├── data/
│   ├── orders.jsonl
│   ├── rates.json
│   └── question.json
│
├── ledger.py
├── query_engine.py
├── main.py
│
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.12 or later
- pip

### 1. Clone the repository

```bash
git clone https://github.com/sheengauhar/order-ledger-API.git
cd order-ledger-API
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the API server

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

## API Usage

### Endpoint

`POST /`

### Request

```json
{
  "question": "What is the total revenue?"
}
```

### Response

```json
{
  "answer": 125000.50
}
```

*The response above is illustrative; actual results depend on the supplied order dataset.*

## Example Queries

| Query | Functionality |
|---|---|
| What is the total revenue? | Calculates paid-order revenue |
| How much were the refunds? | Calculates refunded-order value |
| How many orders were placed? | Counts current orders |
| Revenue in the South region | Filters by region |
| Revenue from Rice Cookers | Filters by product |
| Highest revenue by product | Compares grouped product revenue |
| Refunds in March 2026 | Filters by month and calculates refunds |

## Design Considerations

- **Duplicate Resolution:** Uses the latest update timestamp to determine the current state of an order.
- **Timezone Consistency:** Converts timestamps to Asia/Kolkata before applying date filters.
- **Currency Normalisation:** Converts different currencies into a common USD representation before aggregation.
- **Separation of Concerns:** Keeps API handling, query interpretation and business calculations in separate modules.
- **Deterministic Processing:** Uses explicit rules and calculations to produce reproducible answers for supported queries.

## Limitations

- Query interpretation is rule-based rather than powered by an LLM.
- Only predefined metrics, products, regions and query patterns are supported.
- Exchange rates are loaded from a static data file.
- Order data and exchange rates are loaded when the application starts.

## Disclaimer

This project is an experimental order analytics application built for educational purposes. Its results depend on the accuracy of the supplied order records and exchange rates.
