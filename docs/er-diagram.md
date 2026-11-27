# Database ER Diagram

The application uses PostgreSQL and SQLAlchemy ORM.

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    USERS ||--o{ TICKETS : creates
    ORDERS o|--o{ TICKETS : relates_to
    TICKETS ||--o{ MESSAGES : contains
    USERS o|--o{ MESSAGES : sends
    USERS ||--o{ REFUNDS : requests
    ORDERS ||--o{ REFUNDS : receives
    TICKETS o|--o{ REFUNDS : relates_to
    USERS o|--o{ REFUNDS : approves

    USERS {
        int id PK
        string name
        string email UK
        string password_hash
        string role
        datetime created_at
    }

    ORDERS {
        int id PK
        int user_id FK
        string product_name
        decimal amount
        string status
        datetime created_at
    }

    TICKETS {
        int id PK
        int user_id FK
        int order_id FK
        string subject
        text description
        string status
        string priority
        datetime created_at
        datetime updated_at
    }

    MESSAGES {
        int id PK
        int ticket_id FK
        int sender_id FK
        string sender_type
        text content
        datetime created_at
    }

    REFUNDS {
        int id PK
        int order_id FK
        int user_id FK
        int ticket_id FK
        decimal amount
        text reason
        string status
        boolean requires_approval
        int approved_by FK
        datetime created_at
        datetime updated_at
    }
```

## Database Constraints

- User email must be unique.
- Refund amount must be positive.
- Refunds above INR 5000 require human approval.
- Approved or processed refunds above INR 5000 must have an approver.
- Foreign keys maintain referential integrity.
