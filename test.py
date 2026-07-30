import pymysql

conn = pymysql.connect(
    host="database-1.cchiwyswqqv7.us-east-1.rds.amazonaws.com",
    user="admin",
    password="Adaptix123",
    database="adaptix_db",
    port=3306,
    connect_timeout=10
)

print("Connected!")
