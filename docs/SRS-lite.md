# SRS-lite: Personal Finance Assistant RAG

## 1. Purpose

Deliver a web-based personal finance assistant that answers natural-language questions using the user's own financial documents and structured data, with **source citations** and cautious, evidence-backed recommendations.

## 2. Scope

### In Scope
- User registration, JWT auth, RBAC (admin, staff, manager, customer)
- CRUD for accounts, transactions, budgets, goals, reminders
- Document upload (PDF, CSV, text) and RAG indexing pipeline
- Conversational AI assistant with retrieval + structured financial calculations
- Dashboard UI for data management and chat history
- Audit logging, consent controls, data deletion

### Out of Scope (v1)
- Bank API integrations (Plaid, etc.)
- Mobile native apps
- Multi-tenant B2B billing
- Real-time market data feeds

## 3. Assumptions
- Users upload their own documents; no automated bank sync in v1
- Anthropic Claude is the default LLM; provider is swappable via config
- ChromaDB runs locally; Pinecone swap is a future config change
- Single-region deployment; English language only in v1

## 4. Constraints
- All secrets via environment variables
- Every AI answer must cite source document chunks
- Pydantic validation on all API boundaries
- PostgreSQL for transactional data; vector store separate

## 5. Primary Use Cases

| ID | Actor | Use Case |
|----|-------|----------|
| UC-01 | Customer | Register, log in, manage profile and consent |
| UC-02 | Customer | Upload bank statements and bills for indexing |
| UC-03 | Customer | Ask "Can I afford a vacation next month?" and receive cited answer |
| UC-04 | Customer | Create savings goals and track progress |
| UC-05 | Customer | Set budgets and receive adjustment suggestions |
| UC-06 | Admin | View audit logs and manage user roles |
| UC-07 | Customer | Request deletion of all personal data |

## 6. Non-Functional Requirements
- API response validation via OpenAPI / Swagger
- Structured JSON logging
- Docker-compose for local dev
- pytest coverage for critical paths
- Meaningful HTTP error codes (no bare 500s to clients)
