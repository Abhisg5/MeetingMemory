# Quick Start Guide

## Prerequisites

- Docker and Docker Compose installed
- (Optional) Node.js 18+ and Python 3.11+ for local development

## Initial Setup

1. **Create environment file:**

   Copy the example environment file and customize it:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   - `SECRET_KEY` - A random secret key (at least 32 characters)
   - `AI_API_KEY` - Your OpenAI API key (optional for testing)
   - Other settings as needed

2. **Start the application:**

   ```bash
   docker-compose up --build
   ```

   This will:
   - Start PostgreSQL database
   - Run database migrations
   - Start the FastAPI backend on http://localhost:8000
   - Start the React frontend on http://localhost:3000

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## First Steps

1. **Register a new account:**
   - Go to http://localhost:3000/register
   - Create an account with your email and password

2. **Create your first meeting:**
   - Click "New Meeting" on the dashboard
   - Fill in meeting details (title, platform, meeting link)
   - Click "Create Meeting"

3. **Add a transcript:**
   - Open the meeting detail page
   - Go to the "Transcript" tab
   - Click "Paste Transcript" and paste your meeting transcript
   - Or upload an audio file (transcription stub - implement later)

4. **Generate AI Summary:**
   - Go to the "Summary" tab
   - Click "Generate AI Summary"
   - View the structured summary with decisions, action items, risks, etc.

## Development Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create initial migration (first time only)
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head

# Run server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Running Tests

### Backend Tests

```bash
cd backend
pytest tests/ -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Database Migrations

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```

## Troubleshooting

1. **Database connection errors:**
   - Make sure PostgreSQL is running in Docker
   - Check DATABASE_URL in .env file

2. **Port already in use:**
   - Change ports in docker-compose.yml
   - Or stop other services using ports 3000, 8000, 5432

3. **AI summarization not working:**
   - Check AI_API_KEY is set in .env
   - Without API key, you'll see placeholder messages

4. **Migrations fail:**
   - Make sure database is running
   - Check database credentials in .env
   - Try: `docker-compose down -v` then `docker-compose up` to reset

## Next Steps

- Configure a real transcription service (OpenAI Whisper, Google Speech-to-Text, etc.)
- Set up production deployment
- Configure email notifications
- Add workspace collaboration features
- Customize AI prompts for your team's needs

