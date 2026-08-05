# ResumAI — AI Resume Analyzer

ResumAI analyzes a PDF resume against a job description, calculates a deterministic ATS score, and provides evidence-based career coaching.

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

## Run locally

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

## Deploy for free

Deploy the backend as a Render Free Web Service and the frontend as a Render Static Site. See the deployment instructions in the project handoff or configure:

- API root directory: `backend`
- API build command: `pip install -r requirements.txt`
- API start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Frontend root directory: `frontend`
- Frontend build command: `npm install && npm run build`
- Frontend publish directory: `dist`
- Frontend environment variable: `VITE_API_URL=https://YOUR_API.onrender.com`

Never commit `backend/.env` or your Gemini API key.
