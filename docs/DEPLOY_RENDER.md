# Deploy ResumAI for Free on Render

This guide deploys the React frontend as a Render Static Site and the FastAPI backend as a Render Free Web Service.

> Render’s Free Web Services spin down after 15 minutes without traffic. The first request after idle can take around a minute. This is appropriate for a demo or portfolio project.

## 1. Push the project to GitHub

The repository is already available at:

`https://github.com/prajwalbg23/AI-Resume-Analyzer`

Never commit `backend/.env`. Render stores the Gemini key as a secret environment variable.

## 2. Create the backend service

1. Sign in to [Render](https://render.com/) with GitHub.
2. Choose **New → Web Service** and select this repository.
3. Set the following values:

| Setting | Value |
| --- | --- |
| Name | `ai-resume-analyzer-api` |
| Root Directory | `backend` |
| Runtime | `Python 3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | `Free` |

The repository pins this service to Python 3.11 through `backend/.python-version`.
If you created the Render service before this commit, also add `PYTHON_VERSION`
with the fully qualified value `3.11.11` in Render's Environment page, then
redeploy.

4. Add environment variables:

| Key | Value |
| --- | --- |
| `GEMINI_API_KEY` | Your Gemini API key |
| `PYTHON_VERSION` | `3.11.11` (optional when `.python-version` is deployed) |

5. Click **Create Web Service** and wait for the deploy to complete.
6. Copy the public service URL, for example: `https://ai-resume-analyzer-api.onrender.com`.
7. Verify: open `https://YOUR_API_URL/api/health`.

## 3. Create the frontend static site

1. In Render choose **New → Static Site** and select the same GitHub repository.
2. Use these settings:

| Setting | Value |
| --- | --- |
| Name | `ai-resume-analyzer` |
| Root Directory | `frontend` |
| Build Command | `npm install && npm run build` |
| Publish Directory | `dist` |

3. Add this environment variable before deploying:

| Key | Value |
| --- | --- |
| `VITE_API_URL` | The backend URL from step 2, without a trailing `/` |

4. Click **Create Static Site**.
5. Open the new static-site URL and test an upload.

## 4. Future updates

Push new commits to the `main` branch. Render automatically rebuilds and deploys both services.

## Security checklist

- Keep `GEMINI_API_KEY` only in Render’s Environment settings and local `backend/.env`.
- Do not put API keys in frontend variables; any `VITE_*` variable is visible in the browser.
- Test `/api/health` after each backend deploy.
