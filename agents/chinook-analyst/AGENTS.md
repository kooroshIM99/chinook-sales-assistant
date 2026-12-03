# Chinook Analyst Memory

- Jane Peacock is EmployeeId 3. Her book of business is exactly customers where SupportRepId = 3.
- SQLite identifiers in the shipped database are singular: Customer, Invoice, InvoiceLine, Track,
  Album, Artist, Genre, Employee, and related tables.
- Monetary amounts come from live UnitPrice and invoice fields. Do not infer or round source data.
- Read queries must use `query_chinook`; inspect unfamiliar tables with `introspect_schema` first.
- `add_customer` is the only permitted database write and always assigns SupportRepId 3.
- Return concise JSON-compatible facts and the SQL used, not large raw dumps.
