# System Architecture

## AI Customer Support System

```mermaid
flowchart TD
    C[Customer] --> F
    A[Support Admin] --> F

    F[React + TypeScript + Nginx]
    F --> B[FastAPI Backend]

    B --> AUTH[JWT Authentication and RBAC]
    B --> DB[(PostgreSQL Database)]
    B --> AI[Mock AI Support Agent]

    AI --> RAG[Keyword-based RAG]
    RAG --> KB[Policy Knowledge Base]

    AI --> T[Backend Tools]
    T --> O[Order Tracking]
    T --> R[Refund Validation]

    O --> DB
    R --> D{Refund above INR 5000?}

    D -->|No - Eligible| P[Simulated Refund]
    D -->|Yes| H[Human Review]
    H --> A

    P --> DB
    H --> DB
```

## Components

- Frontend: React, TypeScript, Vite and Nginx.
- Backend: Python and FastAPI.
- Database: PostgreSQL 16 with SQLAlchemy.
- Authentication: JWT, Argon2 and role-based access control.
- AI Agent: Rule-based mock agent with keyword-based RAG.
- Deployment: Docker and Docker Compose.
- Human Review: Refunds above INR 5000 require admin approval.
- Refund execution is simulated.
