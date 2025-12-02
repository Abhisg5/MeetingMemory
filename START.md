# Starting MeetingMemory

## Quick Start

### 1. Start Docker Desktop
Make sure Docker Desktop is running on your machine.

### 2. Create Environment File
Create a `.env` file in the root directory with these contents:

```env
# Database
POSTGRES_USER=meetingmemory
POSTGRES_PASSWORD=meetingmemory_password
POSTGRES_DB=meetingmemory_db

# Backend
DATABASE_URL=postgresql://meetingmemory:meetingmemory_password@postgres:5432/meetingmemory_db
SECRET_KEY=your-secret-key-here-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI (optional - add your OpenAI API key here)
AI_API_KEY=
AI_MODEL_NAME=gpt-4-turbo-preview

# Frontend
VITE_API_BASE_URL=http://localhost:8000
```

Generate a secure SECRET_KEY by running:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. Start All Services
```bash
docker-compose up --build
```

This will:
- Start PostgreSQL database
- Build and start the FastAPI backend
- Build and start the React frontend
- Run database migrations automatically

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## First Run Notes

On the first run, the database migration will be created automatically. If you see any migration errors, you may need to create the initial migration manually:

```bash
# Enter the backend container
docker-compose exec backend bash

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Run migrations
alembic upgrade head

# Exit container
exit
```

## Troubleshooting

### Docker is not running
- **macOS**: Open Docker Desktop application
- **Linux**: Start Docker service: `sudo systemctl start docker`

### Port conflicts
If ports 3000, 8000, or 5432 are already in use, you can change them in `docker-compose.yml`

### Database connection errors
- Wait a few seconds for PostgreSQL to fully start
- Check that the database credentials in `.env` match `docker-compose.yml`

### Migration errors
If you see "No revisions found" errors, the initial migration will be created automatically on first startup.

## Stopping the Application

```bash
docker-compose down
```

To also remove volumes (clears database):
```bash
docker-compose down -v
```

