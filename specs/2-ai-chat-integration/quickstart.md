# Quickstart Guide: AI Chat Agent & Integration

## Overview
This guide provides instructions for setting up and running the AI Chat Agent & Integration feature.

## Prerequisites
- Python 3.12+
- Node.js 18+ (for frontend development)
- PostgreSQL-compatible database (Neon recommended)
- OpenAI API key
- Git

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your:
   - `OPENAI_API_KEY` - Your OpenAI API key
   - `DATABASE_URL` - Connection string for your Neon PostgreSQL database
   - `JWT_SECRET` - Secret key for JWT token signing

5. Run database migrations:
   ```bash
   alembic upgrade head
   ```

### 3. Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and configure:
   - `REACT_APP_API_BASE_URL` - Base URL for the backend API

### 4. Running the Application

#### Backend
From the `backend` directory:
```bash
uvicorn main:app --reload --port 8000
```

#### Frontend
From the `frontend` directory:
```bash
npm start
```

The application will be available at `http://localhost:3000`.

## API Usage

### Chat Endpoint
Send a POST request to `/chat/conversation` with the following JSON body:

```json
{
  "message": "Add a task to buy groceries",
  "conversation_id": "optional-conversation-id-if-resuming"
}
```

Example using curl:
```bash
curl -X POST http://localhost:8000/chat/conversation \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "message": "Add a task to buy groceries"
  }'
```

## Testing the Feature

1. Start both backend and frontend services
2. Log in to the application
3. Navigate to the chat interface
4. Try natural language commands like:
   - "Add a task to buy groceries"
   - "Show me my tasks"
   - "Mark task #1 as complete"
   - "Delete task #2"

## Troubleshooting

### Common Issues

1. **OpenAI API Error**: Verify your `OPENAI_API_KEY` is correctly set in the environment
2. **Database Connection Error**: Check your `DATABASE_URL` and ensure the database is accessible
3. **JWT Authentication Error**: Ensure you're sending a valid JWT token with your requests
4. **MCP Tools Not Working**: Verify that all MCP tools are properly implemented and accessible

### Logs
- Backend logs are available in the terminal where you ran `uvicorn`
- Frontend logs are available in the browser console
- For more detailed logs, check the application's logging configuration

## Next Steps
- Explore the API documentation at `/docs` when the backend is running
- Review the data models in `specs/2-ai-chat-integration/data-model.md`
- Check the API contracts in `specs/2-ai-chat-integration/contracts/`