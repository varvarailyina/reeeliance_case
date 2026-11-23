import logging
import os
import pandas as pd

from clean_data import clean_customers, clean_orders
from manifest import gen_manifest

#--------------------------------------------------------------------------

# set up terminal logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# 1. extract
df_customers = pd.read_csv("data/raw/raw_customers.csv")
df_orders = pd.read_csv("data/raw/raw_orders.csv")

# 2. transform
df_contact = clean_customers(df_customers)
valid_ids = set(df_contact["contactid"])
df_sales_order = clean_orders(df_orders, valid_ids)

# 3. load csv files
os.makedirs("cdm_lakehouse/Contact", exist_ok=True)
os.makedirs("cdm_lakehouse/SalesOrder", exist_ok=True)

df_contact.to_csv("cdm_lakehouse/Contact/Contact.csv", index=False)
df_sales_order.to_csv("cdm_lakehouse/SalesOrder/SalesOrder.csv", index=False)

# 4. generate CDM manifest
gen_manifest("cdm_lakehouse/model.json")

logging.info("Pipeline finished successfully.")
