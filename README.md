## reeeliance · Junior Data Engineer · Case Study

A lightweight Python ETL pipeline that ingests raw customer and order CSV files, transforms them into **Microsoft Common Data Model (CDM)** entities (`Contact` and `SalesOrder`), and generates a `model.json` manifest for a Data Lakehouse.

---

### Project Overview

Pipeline flow:
`extract` (`data/raw/`) $\rightarrow$ `transform` (`clean_data.py`) $\rightarrow$ `load` (`cdm_lakehouse/`) $\rightarrow$ `manifest` (`manifest.py`)

This pipeline standardizes raw source CSVs into CDM-compliant entities so downstream systems can read consistent schemas and relationships.

The workflow follows four modular steps orchestrated from `src/main.py`:

1. extract raw CSV inputs
2. clean and validate customer and order records in `src/clean_data.py`
3. write partitioned CSV outputs to `cdm_lakehouse/`
4. generate `cdm_lakehouse/model.json` via `src/manifest.py`

<br>

---

### Methodology

**Input Sources**
- `data/raw/raw_customers.csv` mapped to the CDM `Contact` entity
- `data/raw/raw_orders.csv` mapped to the CDM `SalesOrder` entity

<br>

**Cleaning + Transformation** (`clean_customers` + `clean_orders`)
- Strings trimmed and identifiers cast to strings (`contactid`, `salesorderid`, `customerid`)
- Full names split on the first space into `firstname` and `lastname` (defaulting missing last names to empty)
- Emails lowercased and checked for `@` and a domain dot; invalid formats are logged as warnings and cleared to empty strings
- Timestamps parsed (`format="mixed"`, `utc=True`) and normalized to ISO 8601 (`YYYY-MM-DDTHH:MM:SSZ`)
- Account statuses mapped case-insensitively (`active` $\rightarrow$ `0`, `inactive` $\rightarrow$ `1` for `statecode`)
- Order amounts cast to `float` (`totalamount`) and validated against valid `contactid` values, logging orphan references as warnings

<br>

**Manifest Generation** (`gen_manifest`)
- Write `cdm_lakehouse/model.json` with entity definitions, attribute names and data types, CSV partition locations (`Contact/Contact.csv`, `SalesOrder/SalesOrder.csv`), and the `Contact_SalesOrder_Relationship` link

<br>

---

### Data Quality Findings

- Invalid email (`CST-003`): `invalid-email-format` is logged as a warning and stored as empty in `emailaddress1`
- Mixed email casing (`CST-002`): Normalized to lowercase (`john.smith@domain.com`)
- Mixed date/timestamp formats (`CST-002`, `CST-003`): Normalized to UTC ISO 8601 format (`YYYY-MM-DDTHH:MM:SSZ`)
- Uppercase status (`CST-004`): `ACTIVE` maps cleanly to `statecode` `0`
- Orphan foreign key (`ORD-1005` / `CST-999`): Logged as a warning when `customerid` is not present in `Contact.contactid`

<br>

---

### Architecture + Data Modeling

#### Pipeline + Storage Layout

```mermaid
flowchart LR
    subgraph Raw["data/raw/"]
        RC["raw_customers.csv"]
        RO["raw_orders.csv"]
    end

    subgraph ETL["src/"]
        CD["clean_data.py<br/>clean_customers + clean_orders"]
        MF["manifest.py<br/>gen_manifest"]
    end

    subgraph Out["cdm_lakehouse/"]
        CC["Contact/Contact.csv"]
        SO["SalesOrder/SalesOrder.csv"]
        MJ["model.json"]
    end

    RC --> CD --> CC
    RO --> CD --> SO
    MF --> MJ
```

<br>

#### Source-to-Target Mapping

```mermaid
flowchart TD
    subgraph Customers
        c_in["cust_id, full_name, email_addr,<br/>signup_date, user_status"]
        c_out["Contact: contactid, firstname,<br/>lastname, emailaddress1,<br/>createdon, statecode"]
    end

    subgraph Orders
        o_in["tx_id, customer_id,<br/>amount_usd, tx_timestamp"]
        o_out["SalesOrder: salesorderid,<br/>customerid, totalamount, createdon"]
    end

    c_in --> c_out
    o_in --> o_out
```

<br>

#### CDM Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    CONTACT ||--o{ SALESORDER : "1:N"

    CONTACT {
        string contactid PK "from cust_id"
        string firstname "from full_name"
        string lastname "from full_name"
        string emailaddress1 "from email_addr"
        dateTime createdon "from signup_date"
        int64 statecode "from user_status (0/1)"
    }

    SALESORDER {
        string salesorderid PK "from tx_id"
        string customerid FK "from customer_id"
        decimal totalamount "from amount_usd"
        dateTime createdon "from tx_timestamp"
    }
```

<br>

---

### Setup Instructions


#### Repository Structure

```text
├── cdm_lakehouse/
│   ├── Contact/Contact.csv
│   ├── SalesOrder/SalesOrder.csv
│   └── model.json
├── data/raw/
│   ├── raw_customers.csv
│   └── raw_orders.csv
├── src/
│   ├── clean_data.py
│   ├── manifest.py
│   └── main.py
├── requirements.txt
└── README.md
```

<br>

To reproduce this analysis:

```bash
# create a virtual environment
python -m venv env
source env/bin/activate

# install dependencies
pip install -r requirements.txt

# run the pipeline
python src/main.py
```
