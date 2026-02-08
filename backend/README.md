# Todo Backend API

This is the backend for the Todo application with JWT-based authentication.

## Features

- JWT-based authentication and authorization
- User management
- Task management with user-specific access
- SQLAlchemy ORM for database operations
- Alembic for database migrations
- Comprehensive test suite

## Project Structure

```
backend/
├── alembic/
│   ├── __init__.py
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── models.py
│   ├── services.py
│   ├── main.py
│   └── routers.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_main.py
├── alembic.ini
├── main.py
├── requirements.txt
└── auth.py
```

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. Run database migrations:
   ```bash
   alembic upgrade head
   ```

4. Start the server:
   ```bash
   uvicorn main:app --reload
   ```

## Running Tests

```bash
pytest
```

## API Documentation

Once the server is running, visit `http://localhost:8000/docs` for interactive API documentation.