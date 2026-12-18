# IntoCareer

IntoCareer is a full-stack workspace for organizing a job or internship search. It brings application tracking, resume management, profile and career-goal planning, job discovery, match analysis, interview preparation, reminders, and analytics into one place.

## What it includes

- Kanban-style application tracking with statuses, events, and preparation notes
- Resume upload and text extraction for PDF and DOCX files
- Job-to-resume matching and explainable skill-gap analysis
- Career profile, goals, opportunity scoring, and position-delta tracking
- Interview question generation, answer evaluation, and progress history
- Job discovery, notifications, reminders, dashboard analytics, and a career coach
- JWT authentication, a REST API, automated backend tests, and Docker support

## Stack

| Area | Technology |
| --- | --- |
| Web app | Next.js 15, React 19, TypeScript, Tailwind CSS |
| API | FastAPI, SQLAlchemy, Pydantic |
| Data | SQLite for local development; PostgreSQL + pgvector supported in Docker |
| Background work | Celery and Redis |
| Document / matching tools | pypdf, python-docx, scikit-learn |

## Project structure

```text
.
├── backend/                 # FastAPI application, database models, API tests
│   ├── app/
│   ├── alembic/             # Database migrations
│   └── requirements.txt
├── frontend/                # Next.js application
│   └── src/
└── docker-compose.yml       # Full local stack: app, PostgreSQL, Redis, workers
```

## Run locally

### Prerequisites

- Python 3.11+
- Node.js 20+ (includes npm)
- Optional: Docker Desktop for the containerized stack

### 1. Start the API

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

The API will be available at <http://127.0.0.1:8000>. Its interactive documentation is at <http://127.0.0.1:8000/docs>, and the health check is at <http://127.0.0.1:8000/health>.

> On devices that restrict executable launchers, use `python -m uvicorn` as shown above instead of `uvicorn`.

### 2. Start the web app

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000> in your browser.

## Configuration

The backend uses sensible local defaults: a SQLite database in `backend/intocareer.db` and a development JWT secret. For any shared or production environment, set these environment variables (or place them in `backend/.env`):

```env
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/DATABASE
SECRET_KEY=replace-with-a-long-random-secret
CORS_ORIGINS=["http://localhost:3000"]
```

Copy the included templates before customizing values:

```powershell
Copy-Item backend/.env.example backend/.env
Copy-Item frontend/.env.example frontend/.env.local
```

For the frontend, set `NEXT_PUBLIC_API_URL` when the API is not running at `http://localhost:8000`.

## Docker

Docker Compose starts PostgreSQL with pgvector, Redis, the API, the Next.js app, and Celery worker/beat services:

```powershell
docker compose up --build
```

Then visit <http://localhost:3000>. Stop the stack with `docker compose down`. Add `-v` only if you also want to remove the local PostgreSQL data volume.

## Tests

Run the backend test suite:

```powershell
cd backend
python -m pytest -v
```

## API overview

The API provides endpoints for authentication, applications, resumes, matching, interviews, analytics, reminders, profile management, goals, discovery, opportunity intelligence, and coaching. Browse the complete, live schema at `/docs` after starting the backend.

## Contributing

Keep generated and machine-specific files out of commits. The included `.gitignore` excludes Python virtual environments, Node dependencies, build outputs, local databases, uploads, and environment files.

## License

No license has been selected yet. Add one before distributing or accepting external contributions.
