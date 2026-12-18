# ApplyOS — Intelligent Job & Internship Management Platform

Full-stack + AI/ML platform for managing internship/job applications, semantic resume-to-job matching with explainable skill-gap evidence, AI interview preparation, and application analytics.

## Architecture

- **Backend (`backend/`)**: Python 3.11, FastAPI, SQLAlchemy, JWT Auth, `pypdf`, `scikit-learn` / `sentence-transformers`
- **Frontend (`frontend/`)**: Next.js 15, React 19, TypeScript, Tailwind CSS

## Running Locally

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Tests
```bash
cd backend
pytest -v
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
