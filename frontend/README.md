# Todo Frontend

This is the frontend for the Todo application built with Next.js and Better Auth for authentication.

## Features

- User authentication with Better Auth
- JWT token management
- Task management interface
- Responsive design

## Project Structure

```
frontend/
├── pages/
│   ├── _app.js
│   ├── index.js
│   ├── dashboard.js
│   └── api/
│       └── auth/
│           └── [...auth].js
├── components/
│   ├── LoginForm.js
│   └── SignupForm.js
├── styles/
│   └── globals.css
├── utils/
│   └── api.js
├── public/
├── package.json
├── next.config.js
└── README.md
```

## Setup

1. Install dependencies:
   ```bash
   npm install
   ```

2. Set up environment variables:
   ```bash
   cp .env.example .env.local
   # Edit .env.local with your configuration
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

## Environment Variables

- `NEXT_PUBLIC_BASE_URL`: The base URL of your application
- `NEXT_PUBLIC_API_BASE_URL`: The URL of your backend API

## Available Scripts

- `npm run dev`: Starts the development server
- `npm run build`: Builds the application for production
- `npm run start`: Starts the production server