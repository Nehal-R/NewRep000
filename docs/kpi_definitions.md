# KPI Definitions
## Average Order Value (AOV)
- Formula: SUM(UnitPrice * Quantity * (1 - Discount)) / COUNT(DISTINCT OrderID)

## Gross Margin (GM)
- Formula: SUM((UnitPrice - CostOfGoods) * Quantity * (1 - Discount))
- Note: If cost is missing, approximate CostOfGoods as 0.7 * UnitPrice.

