"""Чистит выгрузку продаж и складывает её в базу SQLite."""
import sqlite3
import pandas as pd

# Две огромные покупки, которые клиенты отменили через 12-16 минут.
# Без этого они искажают выручку января и декабря.
MISTAKEN_INVOICES = ["541431", "581483"]

# Это не товары: доставка, комиссии, скидки, ручные правки.
SERVICE_CODES = ["POST", "DOT", "M", "m", "C2", "D", "S", "B",
                 "BANK CHARGES", "AMAZONFEE", "CRUK", "PADS"]

df = pd.read_csv("data/online_retail.csv.xz", dtype={"InvoiceNo": str, "StockCode": str})
df.columns = ["invoice_no", "stock_code", "description", "quantity",
              "invoice_date", "unit_price", "customer_id", "country"]
print("Строк в исходном файле:", len(df))


def drop(data, bad, reason):
    """Убирает плохие строки и печатает, сколько их было."""
    print(f"  убрано {bad.sum():>7}  {reason}")
    return data[~bad]


df = drop(df, df["customer_id"].isna(), "нет номера клиента")
df = drop(df, df.duplicated(), "полные дубли")
df = drop(df, df["invoice_no"].str.startswith("C"), "отмены и возвраты")
df = drop(df, df["unit_price"] <= 0, "цена 0")
df = drop(df, df["stock_code"].isin(SERVICE_CODES), "не товары")
df = drop(df, df["invoice_no"].isin(MISTAKEN_INVOICES), "ошибочные заказы")

df["customer_id"] = df["customer_id"].astype(int)
df["invoice_date"] = pd.to_datetime(df["invoice_date"], format="%m/%d/%Y %H:%M")
df["invoice_date"] = df["invoice_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)

with sqlite3.connect("retail.db") as con:
    df.to_sql("sales", con, if_exists="replace", index=False)

print("Строк в таблице sales:", len(df))
