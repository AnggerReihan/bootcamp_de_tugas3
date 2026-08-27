import clickhouse_connect

# 1. Connect ke ClickHouse
client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="clickhousedev",
    password="adminpass123",
    database="nusacode_db"
)

print("=== CHECK TABEL & JUMLAH BARIS ===")
# Ambil semua tabel yang ada di database
tables_query = client.query("SHOW TABLES")
tables = [row[0] for row in tables_query.result_rows]

for table in tables:
    # Hitung jumlah baris di tiap tabel
    count_result = client.query(f"SELECT count() FROM {table}")
    total_rows = count_result.result_rows[0][0]
    print(f"📌 Tabel: {table:<30} | Jumlah Baris: {total_rows:,}")

print("\n=== UJI QUERY JOIN (CEK INTERAKSI ANTAR TABEL) ===")
# Contoh query analitik sederhana: Hitung 5 kota customer terbanyak
query_test = """
    SELECT 
        customer_city,
        count(customer_id) as total_customers
    FROM customers
    GROUP BY customer_city
    ORDER BY total_customers DESC
    LIMIT 5
"""
df_result = client.query_df(query_test)
print(df_result)
