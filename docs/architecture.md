# Architecture Overview

## System Context

```mermaid
flowchart TB
    subgraph Client
        UI[Vanilla JS Dashboard]
    end

    subgraph API["FastAPI Backend"]
        R[Routers]
        S[Services]
        REPO[Repositories]
        R --> S --> REPO
    end

    subgraph Data
        PG[(PostgreSQL)]
        CHROMA[(ChromaDB)]
        FS[File Storage /uploads]
    end

    subgraph AI["AI Layer (later phases)"]
        LC[LangChain / LangGraph]
        LLM[Anthropic Claude]
        EMB[Embedding Model]
        LC --> LLM
        LC --> EMB
    end

    UI -->|HTTPS REST| R
    REPO --> PG
    S --> CHROMA
    S --> FS
    S --> LC
```

## Request Flow — RAG Query (planned)

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant RAG as RAG Service
    participant VS as ChromaDB
    participant DB as PostgreSQL
    participant LLM as Claude

    U->>API: POST /conversations/{id}/messages
    API->>DB: Load user budgets, goals, upcoming bills
    API->>RAG: retrieve(question, user_id)
    RAG->>VS: similarity_search(top_k)
    VS-->>RAG: document chunks
    RAG->>LLM: prompt(context + structured data)
    LLM-->>RAG: answer + reasoning
    RAG->>DB: save message + source citations
    API-->>U: response with citations
```

## Layered Backend Structure

```
routers/     → HTTP boundary, auth deps, status codes
schemas/     → Pydantic request/response validation
services/    → business logic, orchestration
repositories/→ SQLAlchemy queries
models/      → ORM entities
core/        → cross-cutting (logging, security, exceptions)
```

## Deployment (local)

```mermaid
flowchart LR
    DC[docker-compose]
    DC --> APP[app :8000]
    DC --> PG[postgres :5432]
    APP --> PG
    APP --> VOL1[chroma_data volume]
    APP --> VOL2[uploads volume]
```
