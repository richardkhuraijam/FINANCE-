# User Manual (stub)

Full manual will be completed alongside the dashboard UI (Phase 8).

## End User

1. **Register** — `POST /api/v1/auth/register` with email, password, and consent flags
2. **Log in** — `POST /api/v1/auth/login` returns access + refresh tokens
3. **Profile** — `GET /api/v1/auth/me` with Bearer token
4. **Upload documents** — statements, bills, tax notes *(Phase 5)*
5. **Ask the assistant** — chat UI with cited answers *(Phases 6–8)*

## Administrator

1. **Manage users & roles** — `GET /api/v1/users`, `PATCH /api/v1/users/{id}/role` *(admin only)*
2. **Review audit logs** — AI queries and data access *(Phase 9)*
3. **Handle data deletion requests** — privacy compliance *(Phase 9)*

### Roles

| Role | Access |
|------|--------|
| `customer` | Own data only (default on register) |
| `staff` | Elevated internal access *(Phase 4+)* |
| `manager` | Team oversight *(Phase 4+)* |
| `admin` | User management, audit logs |

See [README](../README.md) for setup instructions.
