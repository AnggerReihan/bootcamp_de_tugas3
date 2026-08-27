import clickhouse_connect

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="clickhousedev",
    password="adminpass123"
)

print("Berhasil terhubung ke ClickHouse!")
