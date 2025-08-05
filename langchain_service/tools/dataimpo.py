import psycopg2

conn = psycopg2.connect(
    host="localhost", port=5433, database="mydb",
    user="myuser", password="mypassword"
)
with conn.cursor() as cur:
    cur.execute("ALTER TABLE crypto_news ADD COLUMN IF NOT EXISTS sentiment VARCHAR(20);")
    conn.commit()