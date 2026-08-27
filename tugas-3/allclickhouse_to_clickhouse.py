import os
import pandas as pd
import clickhouse_connect

# =========================
# 1. KONEKSI KE CLICKHOUSE
# =========================
client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="clickhousedev",
    password="adminpass123",
    database="nusacode_db"
)

print("✅ Berhasil terhubung ke ClickHouse!")

DATASET_DIR = r"C:\Users\LENOVO\bootcamp-de\olist_dataset"

# =========================
# 2. SKEMA TABEL CLICKHOUSE
# =========================
# Skema disesuaikan dengan tipe data ClickHouse yang optimal & efisien

TABLE_SCHEMAS = {
    "customers": {
        "file": "customers_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id String,
                customer_unique_id String,
                customer_zip_code_prefix UInt32,
                customer_city String,
                customer_state String
            ) ENGINE = MergeTree()
            ORDER BY customer_id
        """,
        "datetime_cols": []
    },

    "geolocation": {
        "file": "geolocation_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS geolocation (
                geolocation_zip_code_prefix UInt32,
                geolocation_lat Float64,
                geolocation_lng Float64,
                geolocation_city String,
                geolocation_state String
            ) ENGINE = MergeTree()
            ORDER BY geolocation_zip_code_prefix
        """,
        "datetime_cols": []
    },

    "order_items": {
        "file": "order_items_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS order_items (
                order_id String,
                order_item_id UInt32,
                product_id String,
                seller_id String,
                shipping_limit_date DateTime,
                price Float64,
                freight_value Float64
            ) ENGINE = MergeTree()
            ORDER BY (order_id, order_item_id)
        """,
        "datetime_cols": ["shipping_limit_date"]
    },

    "order_payments": {
        "file": "order_payments_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS order_payments (
                order_id String,
                payment_sequential UInt32,
                payment_type String,
                payment_installments UInt32,
                payment_value Float64
            ) ENGINE = MergeTree()
            ORDER BY (order_id, payment_sequential)
        """,
        "datetime_cols": []
    },

    "order_reviews": {
        "file": "order_reviews_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS order_reviews (
                review_id String,
                order_id String,
                review_score UInt8,
                review_comment_title Nullable(String),
                review_comment_message Nullable(String),
                review_creation_date DateTime,
                review_answer_timestamp DateTime
            ) ENGINE = MergeTree()
            ORDER BY review_id
        """,
        "datetime_cols": ["review_creation_date", "review_answer_timestamp"]
    },

    "orders": {
        "file": "orders_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS orders (
                order_id String,
                customer_id String,
                order_status String,
                order_purchase_timestamp DateTime,
                order_approved_at Nullable(DateTime),
                order_delivered_carrier_date Nullable(DateTime),
                order_delivered_customer_date Nullable(DateTime),
                order_estimated_delivery_date DateTime
            ) ENGINE = MergeTree()
            ORDER BY order_id
        """,
        "datetime_cols": [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ]
    },

    "product_category_translation": {
        "file": "product_category_name_translation.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS product_category_translation (
                product_category_name String,
                product_category_name_english String
            ) ENGINE = MergeTree()
            ORDER BY product_category_name
        """,
        "datetime_cols": []
    },

    "products": {
        "file": "products_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS products (
                product_id String,
                product_category_name Nullable(String),
                product_name_lenght Nullable(Float64),
                product_description_lenght Nullable(Float64),
                product_photos_qty Nullable(Float64),
                product_weight_g Nullable(Float64),
                product_length_cm Nullable(Float64),
                product_height_cm Nullable(Float64),
                product_width_cm Nullable(Float64)
            ) ENGINE = MergeTree()
            ORDER BY product_id
        """,
        "datetime_cols": []
    },

    "sellers": {
        "file": "sellers_dataset.csv",
        "create_sql": """
            CREATE TABLE IF NOT EXISTS sellers (
                seller_id String,
                seller_zip_code_prefix UInt32,
                seller_city String,
                seller_state String
            ) ENGINE = MergeTree()
            ORDER BY seller_id
        """,
        "datetime_cols": []
    }
}

# =========================
# 3. LOOPS & INGESTION
# =========================
for table_name, config in TABLE_SCHEMAS.items():
    file_path = os.path.join(DATASET_DIR, config["file"])
    print(f"\n--------------------------------------------------")
    print(f"🔄 Memproses tabel: {table_name}")
    print(f"📁 Membaca file: {file_path}")

    if not os.path.exists(file_path):
        print(f"⚠️ Warning: File {file_path} tidak ditemukan, dilewati.")
        continue

    # 1. Baca CSV
    df = pd.read_csv(file_path)
    df.columns = df.columns.str.lower()
    df = df.drop_duplicates()

    # 2. Transformasi Datetime jika ada
    for date_col in config["datetime_cols"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # 3. Buat Tabel di ClickHouse
    client.command(f"DROP TABLE IF EXISTS {table_name}")
    client.command(config["create_sql"])
    print(f"✅ Tabel '{table_name}' siap di ClickHouse.")

    # 4. Insert Data
    client.insert_df(table_name, df)
    print(f"🚀 {len(df)} baris berhasil dimasukkan ke tabel '{table_name}'.")

    # 5. Verifikasi Data
    res = client.query(f"SELECT count() FROM {table_name}")
    print(
        f"📊 Jumlah baris terkonfirmasi di ClickHouse: {res.result_rows[0][0]}")

print("\n==================================================")
print("🎉 SEMUA DATASET OLIST BERHASIL DI-INGEST KE CLICKHOUSE!")
print("==================================================")
