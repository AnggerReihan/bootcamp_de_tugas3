import pandas as pd
import clickhouse_connect

# =========================
# 1. CONNECT TO CLICKHOUSE
# =========================

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="clickhousedev",
    password="adminpass123",
    database="nusacode_db"
)

print("Berhasil terhubung ke ClickHouse!")

# =========================
# 2. READ CSV
# =========================

df = pd.read_csv(
    r"C:\Users\LENOVO\bootcamp-de\customers_dataset\customers_dataset.csv"
)

print("Data berhasil dibaca!")
print("Jumlah baris:", len(df))
print("Daftar kolom:", df.columns.tolist())

print("\n5 data pertama:")
print(df.head())

# =========================
# 3. TRANSFORM DATA
# =========================

df.columns = df.columns.str.lower()

df = df.drop_duplicates()

print("\nTransformasi selesai!")
print("Jumlah data setelah transformasi:", len(df))

# =========================
# 4. CREATE TABLE
# =========================

client.command("""
    CREATE TABLE IF NOT EXISTS customers
    (
        customer_id String,
        customer_unique_id String,
        customer_zip_code_prefix UInt32,
        customer_city String,
        customer_state String
    )
    ENGINE = MergeTree()
    ORDER BY customer_id
""")

print("Tabel customers berhasil dibuat!")

# =========================
# 5. WRITE TO CLICKHOUSE
# =========================

client.insert_df(
    "customers",
    df
)

print("Data berhasil dimasukkan ke ClickHouse!")

# =========================
# 6. VERIFY DATA
# =========================

result = client.query("""
    SELECT count()
    FROM customers
""")

jumlah_data = result.result_rows[0][0]

print("Jumlah data di ClickHouse:", jumlah_data)
