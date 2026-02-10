# AI Todo Chatbot - Phase 3

A full-stack AI-powered todo management application with natural language processing capabilities using OpenAI Agents and Model Context Protocol (MCP) tools.

## Features

- **Natural Language Todo Management**: Interact with your todo list using natural language
- **AI-Powered Assistant**: Uses OpenAI's API to understand and process requests
- **MCP Integration**: Secure tool integration using Model Context Protocol
- **Multi-user Support**: Individualized todo lists with user isolation
- **Conversation Memory**: Maintains context across chat sessions
- **Admin Capabilities**: Administrative controls for managing all tasks
- **Secure Authentication**: JWT-based authentication with configurable expiry

## Tech Stack

### Backend
- Python 3.10+
- FastAPI
- OpenAI Agents SDK
- Official MCP SDK
- SQLModel ORM
- Neon PostgreSQL
- JWT Auth (Better Auth compatible)

### Frontend
- Next.js 14+
- React 18+
- Tailwind CSS
- OpenAI Chat Components

## Architecture

The system consists of three main components:

1. **MCP Server**: Implements backend functionality for todo operations (CRUD) accessible by AI agents
2. **AI Chatbot**: Uses OpenAI's API to process natural language and call MCP tools
3. **Frontend UI**: Interactive chat interface for user interaction

## Setup Instructions

### Prerequisites

- Node.js 18+ for the frontend
- Python 3.10+ for the backend
- PostgreSQL database (Neon recommended)
- OpenAI API key

### Backend Setup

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

4. Copy the environment example and configure your settings:
```bash
cp .env.example .env
```

5. Edit the `.env` file with your specific configurations:
   - `DATABASE_URL`: Your PostgreSQL connection string
   - `JWT_SECRET`: A strong secret key for JWT tokens
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiry (15 min to 1440 min for 24 hours)

6. Run database migrations:
```bash
alembic upgrade head
```

7. Start the backend server:
```bash
python -m uvicorn src.main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Copy the environment example:
```bash
cp .env.example .env.local
```

4. Update the `NEXT_PUBLIC_API_BASE_URL` in `.env.local` to match your backend URL

5. Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login

### Todo Operations
- `GET /todos/` - Get all user's todos
- `POST /todos/` - Create a new todo
- `PUT /todos/{id}` - Update a todo
- `DELETE /todos/{id}` - Delete a todo
- `PATCH /todos/{id}/toggle` - Toggle todo completion status

### AI Chat Operations
- `POST /api/{user_id}/chat` - Chat with the AI assistant
- `GET /api/{user_id}/conversations` - Get user's conversations
- `GET /api/{user_id}/conversations/{conversation_id}/messages` - Get messages in a conversation

## MCP Tools Available

The AI agent has access to these MCP tools:
- `add_task`: Add a new task for the user
- `list_tasks`: List all tasks for the user
- `update_task`: Update a task's title or description
- `complete_task`: Mark a task as completed
- `delete_task`: Delete a task permanently

## Security Features

- JWT token validation for all authenticated endpoints
- User data isolation - users can only access their own data
- Admin capabilities for managing all tasks
- Confirmation required for task deletion
- Configurable JWT expiry (15 minutes to 24 hours)

## Development

### Running Tests

Backend tests:
```bash
cd backend
python -m pytest tests/
```

### Database Migrations

To create a new migration after making model changes:
```bash
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```

## Deployment

For production deployment:

1. Set up a PostgreSQL database (Neon is recommended)
2. Configure environment variables appropriately
3. Build and deploy the frontend
4. Deploy the backend API
5. Set up reverse proxy if needed (nginx, etc.)

## Troubleshooting

- If you encounter database connection issues, verify your `DATABASE_URL` is correct
- For OpenAI API errors, ensure your `OPENAI_API_KEY` is valid and has sufficient credits
- If migrations fail, try running `alembic stamp head` followed by `alembic upgrade head`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.