import logging
import pandas as pd

logger = logging.getLogger(__name__)

#--------------------------------------------------------------------------

# function to clean customer data
def clean_customers(df_customers):
    df = df_customers.copy()

    # 1. contactid: string
    df["contactid"] = df["cust_id"].astype(str).str.strip()

    # 2. firstname + lastname: split full_name on the first space
    names = df["full_name"].str.strip().str.split(" ", n=1, expand=True)
    df["firstname"] = names[0]
    df["lastname"] = names[1].fillna("")

    # 3. emailaddress1: lowercase and check for @ and .
    df["emailaddress1"] = df["email_addr"].str.strip().str.lower()
    for i, row in df.iterrows():
        email = row["emailaddress1"]
        if "@" not in email or "." not in email.split("@")[-1]:
            logger.warning(f"Invalid email for {row['contactid']}: {email}")
            df.at[i, "emailaddress1"] = ""

    # 4. createdon: convert to ISO 8601 format
    dates = pd.to_datetime(df["signup_date"], format="mixed", utc=True)
    df["createdon"] = dates.dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    # 5. statecode: active -> 0, inactive -> 1
    status = df["user_status"].str.strip().str.lower()
    df["statecode"] = status.map({"active": 0, "inactive": 1})

    # keep only target CDM columns
    return df[["contactid", "firstname", "lastname", "emailaddress1", "createdon", "statecode"]]


# function to clean order data
def clean_orders(df_orders, valid_customer_ids):
    df = df_orders.copy()

    # 1. salesorderid + customerid
    df["salesorderid"] = df["tx_id"].astype(str).str.strip()
    df["customerid"] = df["customer_id"].astype(str).str.strip()

    # 2. check for orphan customer id's and log warnings
    for i, row in df.iterrows():
        if row["customerid"] not in valid_customer_ids:
            logger.warning(f"Orphan order {row['salesorderid']}: unknown customer {row['customerid']}")

    # 3. totalamount: float
    df["totalamount"] = df["amount_usd"].astype(float)

    # 4. createdon: convert to ISO 8601 format
    dates = pd.to_datetime(df["tx_timestamp"], format="mixed", utc=True)
    df["createdon"] = dates.dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    # keep only target CDM columns
    return df[["salesorderid", "customerid", "totalamount", "createdon"]]
