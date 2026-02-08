# Todo App with Secure Authentication

This project implements a secure authentication system using Better Auth for the frontend and JWT tokens for stateless authorization between Next.js frontend and FastAPI backend.

## Features

- Secure user authentication using Better Auth
- Stateless authorization using JWT tokens
- Cross-service identity verification between Next.js and FastAPI
- Task access restricted to authenticated users only
- Automatic JWT token attachment to API requests
- Proper 401 responses for unauthenticated requests

## Architecture

### Frontend (Next.js)
- Uses Better Auth for user registration and login
- Automatically attaches JWT tokens to API requests
- Stores JWT tokens in local storage
- Implements token refresh and error handling

### Backend (FastAPI)
- JWT verification middleware to validate tokens
- User identity extraction from JWT payloads
- Task endpoints that restrict access to authenticated users
- Proper error responses for unauthorized access

## Security Implementation

- JWT tokens signed with shared secret
- Stateful verification (no database lookups for token validation)
- Proper token expiration handling
- Secure transmission over HTTPS

## Files Created

### Frontend
- `frontend/_app.js` - Next.js app wrapper with Better Auth provider
- `frontend/auth-client.js` - Better Auth client configuration
- `frontend/auth-server.js` - Better Auth server configuration with JWT
- `frontend/utils/api.js` - API utility with JWT token attachment
- `frontend/index.js` - Example page demonstrating authentication
- `frontend/api/auth/[...auth].js` - Auth API routes
- `frontend/package.json` - Frontend dependencies

### Backend
- `backend/main.py` - Main FastAPI application
- `backend/auth.py` - JWT authentication and verification middleware
- `backend/tasks.py` - Task management with user-specific access
- `backend/requirements.txt` - Backend dependencies

### Other
- `specs/1-auth-security/spec.md` - Feature specification
- `specs/1-auth-security/plan.md` - Technical plan
- `specs/1-auth-security/tasks.md` - Implementation tasks
- `.env.example` - Environment variables example
- `test_auth_integration.py` - Integration tests

## Setup Instructions

1. Install frontend dependencies:
   ```
   cd frontend
   npm install
   ```

2. Install backend dependencies:
   ```
   cd backend
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   - Copy `.env.example` to `.env` and update values
   - Ensure JWT_SECRET is the same in both frontend and backend

4. Run the backend:
   ```
   cd backend
   uvicorn main:app --reload
   ```

5. Run the frontend:
   ```
   cd frontend
   npm run dev
   ```

## Testing

Run the integration tests:
```
python test_auth_integration.py
```

The tests verify:
- JWT token creation and decoding
- Expired token handling
- Task isolation between users