# MeetingMemory

An AI meeting + project historian for remote teams. MeetingMemory helps teams capture, summarize, and organize their meetings with AI-powered insights including decisions, action items, risks, and open questions.

## Features

- 📝 Meeting management with support for Zoom, Google Meet, and Teams
- 🤖 AI-powered meeting summaries with structured extraction
- 📋 Action items tracking with owners and due dates
- 📄 Transcript upload and audio file transcription
- 🔍 Searchable meeting history
- 👥 Workspace support for team collaboration
- 📱 Clean, modern dashboard UI

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy + Alembic
- PostgreSQL
- JWT Authentication
- OpenAI API (or compatible LLM)

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- React Router
- TanStack Query (React Query)

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Environment Setup

1. Create a `.env` file in the root directory:
```env
# Database
POSTGRES_USER=meetingmemory
POSTGRES_PASSWORD=meetingmemory_password
POSTGRES_DB=meetingmemory_db

# Backend
DATABASE_URL=postgresql://meetingmemory:meetingmemory_password@postgres:5432/meetingmemory_db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI
AI_API_KEY=your-openai-api-key
AI_MODEL_NAME=gpt-4-turbo-preview

# Frontend
VITE_API_BASE_URL=http://localhost:8000
```

2. Run with Docker Compose:
```bash
docker-compose up --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Development Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Run server
uvicorn app.main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
meetingMemory/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   └── utils/
│   ├── alembic/
│   ├── uploads/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user

### Meetings
- `POST /meetings` - Create meeting
- `GET /meetings` - List meetings (with search/filters)
- `GET /meetings/{id}` - Get meeting details
- `PATCH /meetings/{id}` - Update meeting

### Notes
- `POST /meetings/{id}/notes` - Create/update notes
- `GET /meetings/{id}/notes` - Get notes

### Transcripts
- `POST /meetings/{id}/transcripts/text` - Paste transcript
- `POST /meetings/{id}/transcripts/file` - Upload audio/file

### Summaries
- `POST /meetings/{id}/summarize` - Generate AI summary

### Search
- `GET /search/meetings` - Search meetings

## Testing

Run backend tests:
```bash
cd backend
pytest
```

Run frontend tests:
```bash
cd frontend
npm test
```

## License

MIT

