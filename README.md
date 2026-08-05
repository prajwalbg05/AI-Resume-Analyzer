# ResumAI — AI Resume Analyzer

ResumAI analyzes a PDF resume against a job description, calculates a deterministic ATS score, and provides evidence-based career coaching.

## Live deployment

Update these links after deploying the two Render services:

| Service | Live URL |
| --- | --- |
| Web application | `https://YOUR_FRONTEND.onrender.com` |
| API health check | `https://YOUR_BACKEND.onrender.com/api/health` |

The frontend uses the API URL configured through `VITE_API_URL` during its Render build.

## Features

- Deterministic ATS scoring: skills 40%, keywords 30%, experience 20%, education 10%
- Case-insensitive skill and keyword matching with stop-word removal
- Matched and missing skills
- ATS strengths, weaknesses, and missing-keyword insights
- Resume Improvement Plan with priority, reason, and safe suggested text
- Separate Resume Rewrite Suggestions showing **Current → Suggested** wording
- Recruiter-friendly cover letter and personalized interview preparation
- Figma sample-data mode for a quick product walkthrough

## Tech stack

- Frontend: React, Vite, CSS
- Backend: FastAPI, Python
- AI: Google Gemini (for coaching content only)
- PDF parsing: pypdf

## Documentation

- [Run on a personal laptop](docs/RUN_LOCAL.md)
- [Deploy for free on Render](docs/DEPLOY_RENDER.md)

## Quick local start

### Backend

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Create `backend/.env` first:

```env
GEMINI_API_KEY=your_key_here
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, normally `http://127.0.0.1:5173`.

## Response format

The analysis endpoint returns a structured report with `ats_score`, `match_percentage`, strengths, weaknesses, skills, a prioritized `resume_suggestions` plan, `resume_rewrite_suggestions`, a cover letter, and grouped interview questions.

For full setup and deployment guidance, see the documentation links above. Never commit `backend/.env` or your Gemini API key.
