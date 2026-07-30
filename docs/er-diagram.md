# Entity-Relationship Diagram

Core entities for Personal Finance Assistant RAG.

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : owns
    USERS ||--o{ TRANSACTIONS : has
    USERS ||--o{ BUDGETS : defines
    USERS ||--o{ GOALS : tracks
    USERS ||--o{ REMINDERS : sets
    USERS ||--o{ DOCUMENTS : uploads
    USERS ||--o{ CONVERSATIONS : starts
    USERS ||--o{ AUDIT_LOGS : generates

    ACCOUNTS ||--o{ TRANSACTIONS : contains

    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : split_into

    CONVERSATIONS ||--o{ MESSAGES : contains
    MESSAGES ||--o{ SOURCE_CITATIONS : cites
    DOCUMENT_CHUNKS ||--o{ SOURCE_CITATIONS : referenced_by

    USERS {
        uuid id PK
        string email UK
        string hashed_password
        enum role
        bool consent_data_processing
        bool consent_ai_analysis
        datetime data_deletion_requested_at
    }

    ACCOUNTS {
        uuid id PK
        uuid user_id FK
        string name
        enum account_type
        decimal current_balance
    }

    TRANSACTIONS {
        uuid id PK
        uuid user_id FK
        uuid account_id FK
        enum transaction_type
        decimal amount
        date transaction_date
        string category
    }

    BUDGETS {
        uuid id PK
        uuid user_id FK
        string category
        decimal amount_limit
        enum period
    }

    GOALS {
        uuid id PK
        uuid user_id FK
        enum goal_type
        decimal target_amount
        decimal current_amount
    }

    REMINDERS {
        uuid id PK
        uuid user_id FK
        datetime due_date
        enum status
    }

    DOCUMENTS {
        uuid id PK
        uuid user_id FK
        enum document_type
        enum status
        string file_path
    }

    DOCUMENT_CHUNKS {
        uuid id PK
        uuid document_id FK
        int chunk_index
        text content
        string embedding_id
    }

    CONVERSATIONS {
        uuid id PK
        uuid user_id FK
        string title
    }

    MESSAGES {
        uuid id PK
        uuid conversation_id FK
        enum role
        text content
    }

    SOURCE_CITATIONS {
        uuid id PK
        uuid message_id FK
        uuid chunk_id FK
        float relevance_score
    }

    AUDIT_LOGS {
        uuid id PK
        uuid user_id FK
        string action
        text details_json
    }
```
