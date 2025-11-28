import sqlite3, os

db_path = os.path.join('data', 'northwind.sqlite')
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# 1. Count how many orders exist
cur.execute('SELECT COUNT(*) FROM Orders;')
count = cur.fetchone()[0]
print('Number of orders:', count)

# 2. Show 3 products
cur.execute('SELECT ProductID, ProductName FROM Products LIMIT 3;')
rows = cur.fetchall()

print('Three example products:')
for r in rows:
    print(r)

conn.close()
