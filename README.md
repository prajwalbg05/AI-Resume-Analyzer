# ResumAI — AI Resume Analyzer

ResumAI analyzes a PDF resume against a job description, calculates a deterministic ATS score, and provides evidence-based career coaching.
---

# 🚀 Live Demo

### 🌐 Frontend
**https://ai-resume-analyzer-poju.onrender.com**

### ⚙️ Backend API
**https://ai-resume-analyzer-api-g6ok.onrender.com**

---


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
---

## 📬 Contact

<div align="center">

### **Prajwal B G**

[![Email](https://img.shields.io/badge/Email-prajwalbg05%40gmail.com-red?style=for-the-badge&logo=gmail)](mailto:prajwalbg05@gmail.com)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Prajwal%20B%20G-blue?style=for-the-badge&logo=linkedin)](http://www.linkedin.com/in/prajwal-b-g-08a42b259)
[![GitHub](https://img.shields.io/badge/GitHub-prajwalbg23-black?style=for-the-badge&logo=github)](https://github.com/prajwalbg23)

</div>

---

