# Run ResumAI on a Personal Laptop

## Prerequisites

- Git
- Python 3.10 or later
- Node.js 20 or later (includes npm)
- A Gemini API key is optional. Without one, the app uses its deterministic ATS analysis and demo coaching content.

## 1. Clone the project

```bash
git clone https://github.com/prajwalbg23/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

## 2. Start the backend

### Windows PowerShell

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and set your key if you have one:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Start the API:

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Confirm it works at `http://127.0.0.1:8000/api/health`.

## 3. Start the frontend

Open a second terminal in the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL Vite prints, normally `http://127.0.0.1:5173`.

## 4. Test it

1. Upload a text-based resume PDF.
2. Paste a job description.
3. Select **Analyze resume**.
4. A certificate, brochure, or unrelated PDF should show a validation alert instead of being analyzed.

## Common issues

- **Page looks tiny:** reset browser zoom with `Ctrl + 0`.
- **Backend request failed:** ensure the backend is still running on port 8000.
- **Scanned PDF rejected:** the application needs selectable/extractable text; use a text-based PDF or OCR it first.
- **Gemini not configured:** this is safe for local testing; deterministic ATS scoring still runs.
