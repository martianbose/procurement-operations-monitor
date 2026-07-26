# Architecture

The responsive dashboard calls a FastAPI service. The API validates purchase
orders, calculates delivery exceptions and supplier scores, and stores suppliers
and purchase orders in relational SQLite tables.

```text
Procurement dashboard → FastAPI → Delivery/performance rules → SQLite
```
