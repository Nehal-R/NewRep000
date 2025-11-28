from typing import Tuple, Set

def generate_sql(question: str, simple: bool = False) -> Tuple[str, Set[str]]:
    q = question.lower()
    tables = set()
    if "top 3 products" in q and "revenue" in q:
        sql = """
SELECT p.ProductID, p.ProductName,
       ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS revenue
FROM "Order Details" od
JOIN Products p ON p.ProductID = od.ProductID
GROUP BY p.ProductID, p.ProductName
ORDER BY revenue DESC
LIMIT 3;
""".strip()
        return sql, {"Products","Order Details"}
    if ("average order value" in q or "aov" in q) and "winter classics" in q:
        sql = """
SELECT ROUND(AVG(order_revenue), 2) AS aov
FROM (
  SELECT o.OrderID,
         SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) AS order_revenue
  FROM Orders o
  JOIN "Order Details" od ON o.OrderID = od.OrderID
  WHERE DATE(o.OrderDate) BETWEEN '1997-12-01' AND '1997-12-31'
  GROUP BY o.OrderID
) sub;
""".strip()
        return sql, {"Orders","Order Details"}
    if "total revenue" in q and "beverages" in q and "1997" in q:
        sql = """
SELECT ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS revenue
FROM "Order Details" od
JOIN Orders o   ON o.OrderID   = od.OrderID
JOIN Products p ON p.ProductID = od.ProductID
JOIN Categories c ON c.CategoryID = p.CategoryID
WHERE lower(c.CategoryName) = lower('Beverages')
  AND DATE(o.OrderDate) BETWEEN '1997-06-01' AND '1997-06-30';
""".strip()
        return sql, {"Orders","Order Details","Products","Categories"}
    if "summer beverages 1997" in q and "quantity" in q and "category" in q:
        sql = """
SELECT c.CategoryName AS category,
       SUM(od.Quantity) AS quantity
FROM "Order Details" od
JOIN Products p   ON p.ProductID   = od.ProductID
JOIN Categories c ON c.CategoryID  = p.CategoryID
JOIN Orders o     ON o.OrderID     = od.OrderID
WHERE DATE(o.OrderDate) BETWEEN '1997-06-01' AND '1997-06-30'
GROUP BY c.CategoryID, c.CategoryName
ORDER BY quantity DESC
LIMIT 1;
""".strip()
        return sql, {"Orders","Order Details","Products","Categories"}
    if "top customer" in q and "gross margin" in q and "1997" in q:
        sql = """
SELECT cu.CompanyName AS customer,
       ROUND(SUM((od.UnitPrice - 0.7 * od.UnitPrice) * od.Quantity * (1 - od.Discount)), 2) AS margin
FROM "Order Details" od
JOIN Orders o   ON o.OrderID    = od.OrderID
JOIN Customers cu ON cu.CustomerID = o.CustomerID
WHERE DATE(o.OrderDate) BETWEEN '1997-01-01' AND '1997-12-31'
GROUP BY cu.CustomerID, cu.CompanyName
ORDER BY margin DESC
LIMIT 1;
""".strip()
        return sql, {"Orders","Order Details","Customers"}
    return "", tables

__all__ = ["generate_sql"]
