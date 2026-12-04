# Production deployment notes (Render + GitHub Pages)

## Render backend service

Set the Render service **Root Directory** to `backend`.

- Build command: `pip install -r requirements.txt`
- Start command: `python -m alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/api/health`
- Keep `apt.txt` in the service root (`backend/`) so Render installs Tesseract.

Required environment variables:
- `ENVIRONMENT=production`
- `DATABASE_URL` = the Render PostgreSQL **Internal Database URL** when the database and service are in the same Render region
- `JWT_SECRET_KEY` = a newly generated random value of at least 32 characters
- `GROQ_API_KEY` = a valid Groq API key
- `CORS_ORIGINS` = the exact GitHub Pages origin, with no path and no trailing slash (for example `https://OWNER.github.io`)
- `PADDLEOCR_ONLY=false` when Tesseract fallback is intended
- `GOOGLE_CLIENT_ID` only if Google sign-in is enabled on the backend

Do not commit real secrets. Rotate any credentials that were exposed in screenshots or logs.

### Uploaded inspection evidence

The backend stores uploaded images under `backend/uploads/`. Render's ordinary service filesystem is ephemeral, so evidence files can disappear on deploy, restart, or instance replacement. Attach a persistent disk and point `UPLOAD_DIR` at its mount path, or change the storage service to durable object storage (for example, S3-compatible storage) before relying on long-term inspection records.

## GitHub Pages frontend

The GitHub Actions workflow builds the frontend and sets `VITE_API_URL` to the Render API URL. Keep this as the backend URL, not localhost. The Vite base path `/pccis-dashboard/` assumes the GitHub repository is named `pccis-dashboard`; change it if the repository name differs.

`VITE_GOOGLE_CLIENT_ID` is a frontend build-time variable. If Google sign-in is used by the UI, add it to the `npm run build` step's environment in `.github/workflows/deploy.yml` and configure the matching authorized JavaScript origin in Google Cloud. A backend `GOOGLE_CLIENT_ID` does not automatically populate the frontend build.

## Smoke tests after deployment

- `GET https://YOUR-RENDER-SERVICE/` should return service information.
- `GET https://YOUR-RENDER-SERVICE/api/health` should return HTTP 200 and `database: "ok"`.
- Open the GitHub Pages site, register/login, then upload a small test label image.
