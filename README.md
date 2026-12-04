
# BasketIQ — Retail Analytics System

## Project Overview

BasketIQ is a Python-based supermarket basket data management
and AI-ready analytics system developed for the WM9QF Programming
for Artificial Intelligence individual assessment.

The system supports data preparation, relational database
management, basket analytics, product relationship analysis,
visualisation and report generation.

## Main Features

- CSV data loading, validation and cleaning.
- SQLite relational database with primary and foreign keys.
- SQL queries and multi-criteria filtering.
- Create, read, update and delete operations.
- Product frequency and member activity analysis.
- Daily and monthly activity analysis.
- Basket size statistics.
- Weighted item co-occurrence graph.
- Custom Quicksort and Breadth-First Search algorithms.
- Five Matplotlib visualisations.
- Streamlit dashboard.
- CSV and ZIP report export.
- Dataset replacement with transaction rollback protection.
- Activity logging and automated testing.

## Technologies

- Python
- pandas
- SQLite
- Matplotlib
- Streamlit

## Installation

Create a Python virtual environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Dataset

The original dataset must be named:

Supermarket_dataset_PAI.csv

Required columns:

- Member_number
- Date
- itemDescription

## Initialise the Database

```bash
python main.py
```

This creates and initialises supermarket.db when necessary.

## Run the Application

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open:

http://127.0.0.1:8501

## Application Pages

1. Overview
2. Purchase Records
3. Manage Records
4. Basket Analytics
5. Item Relationships
6. Visualisations
7. Data & Reports

## Testing

```bash
python test_database.py
python test_repository.py
python test_crud.py
python test_analytics.py
python test_item_graph.py
python test_graph_integration.py
python test_visualisation.py
python test_streamlit.py
```

Tests involving database writes use temporary or in-memory
databases to protect the production dataset.

## Dataset Replacement

Replacing the dataset removes current purchase records and
previous CRUD changes.

A copy of the previous database is created in database_backups
before replacement. Database changes are rolled back if the
replacement fails during the database transaction.

## Limitations

- Baskets are identified by member number and transaction date.
- Repeated purchase rows are retained because the original
  dataset does not distinguish duplicate entries from repeated
  purchases.
- Product recommendations are based on shared basket counts.
- The dataset does not contain price, revenue or profit data.
- The dashboard is designed for local, single-user operation.
