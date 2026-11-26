# Code Links

## 1. Most complex Python code I have written

**Link:** [https://github.com/Sujalsm523/Multi-tenantSaas-Backend.git](https://github.com/Sujalsm523/Multi-tenantSaas-Backend.git)

The most complex Python is the AI agent guardrail layer in `app/agent/`. It includes:

- **Injection detector:** normalises text before scoring it, so zero-width characters, look-alike letters, leetspeak and base64/hex/percent encoding can't hide an attack.
- **Tool policy engine:** rejects unknown tools and extra arguments, enforces a per-request call budget, and blocks writes once an injection has been found.
- **Confirmation tokens:** signed, single-use tokens bound to the user, tenant, tool and exact arguments, with permissions re-checked when the token is redeemed.
- **Output DLP:** redacts secrets and uses a per-request canary to catch system prompt leaks.

**Why it was hard:** every layer had to be safe even if the model and the detector were fooled, and I tested it with an attack matrix.

---

## 2. Most complex database code I have written

**Link:** [https://github.com/Sujalsm523/Multi-tenantSaas-Backend.git](https://github.com/Sujalsm523/Multi-tenantSaas-Backend.git)

The most complex database code is the Alembic migration `alembic/versions/0001_initial_schema.py`. It includes:

- **Row-Level Security policies:** compare each row's `tenant_id` with a transaction-local setting, so a query with no tenant set returns zero rows.
- **Composite foreign keys:** such as `(created_by, tenant_id) -> users(id, tenant_id)`, so the database itself rejects cross-tenant references.
- **Least-privilege role:** the `saas_app` role cannot delete users or tenants, and `audit_logs` is append-only.
- **Drift test:** fails if `app/models.py` and the migrations disagree.

**Why it was hard:** RLS is silently skipped for superusers and table owners, so I split migrations (run as the owner) from the API (runs as `saas_app`) and wrote tests that prove isolation holds at the database level.