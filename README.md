# AI Customer Support System

A full-stack customer support application with AI-assisted
chat, order tracking, ticket management, refund processing,
and human approval workflows.

## Technology Stack

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- Authentication: JWT and Argon2
- AI: Mock AI Agent, keyword-based RAG and tools
- DevOps: Docker, Docker Compose, Nginx
- Testing: Pytest and HTTPX

## Customer Features

- Registration and login
- Customer dashboard
- Order management
- Support ticket creation
- AI-assisted support chat
- Refund requests and history

## Admin Features

- Admin dashboard
- Order status management
- Ticket management
- Customer support replies
- Refund approval and rejection
- Human escalation management

## AI Agent

The agent retrieves relevant information from a local
policy knowledge base and uses backend tools for order
tracking and human escalation.

Refund requests require explicit customer confirmation.

## Refund Policy

- Eligible refunds up to INR 5000 are automatically approved.
- Refunds above INR 5000 require human approval.
- Duplicate and excessive refunds are rejected.
- Refund processing is simulated.

## Architecture

Browser -> React/Nginx -> FastAPI -> PostgreSQL

FastAPI -> AI Agent -> Knowledge Base and Tools

## Security

- Password hashing using Argon2
- JWT authentication
- Role-based access control
- Customer data isolation
- Input validation
- Environment-based secret management

## Project Structure

    ai-customer-support/
    |-- backend/
    |   |-- ai/
    |   |-- knowledge_base/
    |   |-- tests/
    |   |-- main.py
    |   |-- models.py
    |   |-- schemas.py
    |   |-- database.py
    |   |-- auth.py
    |   |-- Dockerfile
    |   |-- requirements.txt
    |-- frontend/
    |   |-- src/
    |   |-- Dockerfile
    |   |-- nginx.conf
    |-- database/
    |-- docs/
    |-- docker-compose.yml
    |-- README.md

## Running the Application

For the configured local environment, run:

    docker compose --env-file .env --env-file .env.compose up -d --build

Frontend: http://localhost:8080

Backend: http://localhost:8000

API Documentation: http://localhost:8000/docs

## Health Check

    curl http://127.0.0.1:8000/db-health
    curl http://127.0.0.1:8080/api/health

## Automated Testing

Tests were executed against a separate test database
and backend running on port 8001.

    TEST_API_URL=http://127.0.0.1:8001 python -m pytest backend/tests/test_api.py -v

Actual test result:

    33 passed in 0.39s

| Test Category | Passed |
|---|---:|
| Health and Database | 2 |
| Authentication | 6 |
| Role-based Access | 8 |
| Orders and Tickets | 4 |
| AI and Messaging | 4 |
| Refund Management | 9 |
| Total | 33 |

## Limitations

- The AI agent uses rule-based responses and keyword retrieval.
- No external LLM API is required.
- Payments and refunds are simulated.
- This application is an educational prototype.


## Fresh Installation

Prerequisites: Git and Docker Desktop with Docker Compose.

1. Clone the repository and enter the project directory.
2. Copy .env.example to .env.
3. Replace CHANGE_ME with secure values.
   Use the same database password in DATABASE_URL
   and POSTGRES_PASSWORD.
   Generate a separate JWT secret.
4. Create the persistent database volume:

       docker volume create ai-support-data

5. Build and start the application:

       docker compose up -d --build

6. Open http://localhost:8080.
7. Register a customer account using the registration page.

For local admin setup, register a separate account and
promote it using the PostgreSQL administrator console.

Never commit real passwords, JWT secrets or .env files.

To stop the application without deleting data:

    docker compose down

## Project Documentation

- [System Architecture](docs/architecture.md)
- [Database ER Diagram](docs/er-diagram.md)
- [Swagger API Documentation](http://localhost:8000/docs)
