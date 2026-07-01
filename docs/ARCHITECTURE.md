# Architecture

## Overview

AI Startup Validator follows clean architecture with clear separation of concerns.

## Backend Layers

| Layer | Responsibility |
|-------|---------------|
| Routes | HTTP handling, auth dependencies, request validation |
| Services | Business logic, orchestration |
| Repositories | Database queries (SQLAlchemy async) |
| Models | ORM entities with relationships |
| Schemas | Pydantic DTOs for I/O validation |

## Database Schema

```
users --> startups --> analyses
                   --> reports
users --> refresh_tokens
```

## Security

- JWT access tokens plus refresh tokens hashed in DB
- Bcrypt password hashing
- CORS, rate limiting, security headers
- Pydantic validation and SQLAlchemy parameterized queries

## AI Pipeline

1. User submits startup form
2. Service builds prompt from startup context and module template
3. Gemini returns structured JSON
4. Result persisted in analyses table
5. Investor readiness score updates startup record
