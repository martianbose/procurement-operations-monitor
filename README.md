# Procurement Operations Monitor

A portfolio-ready procurement system for managing suppliers, purchase orders,
approvals, deliveries, spending, quality, and supplier reliability.

## Features

- Supplier profiles and product/service categories
- Purchase-order creation and approval tracking
- Expected and actual delivery monitoring
- Overdue and upcoming-delivery alerts
- Supplier on-time reliability and quality scores
- Outstanding-order and department-spending analysis
- Search, filtering, CSV export, and documented REST API

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
procurement-monitor serve
```

Open http://127.0.0.1:8000 and API documentation at
http://127.0.0.1:8000/docs. Demonstration suppliers and orders are created on
the first start.

The included `render.yaml` creates a public Render service. The portfolio
configuration uses temporary SQLite storage. Production use should add
PostgreSQL, authentication, approval permissions, audit logging, and backups.
