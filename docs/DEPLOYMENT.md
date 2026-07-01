# Deployment Guide

## Architecture

| Service | Platform |
|---------|----------|
| Frontend | Vercel |
| Backend API | Render or Railway |
| Database | Render PostgreSQL |

## Backend on Render

1. Push the repo to GitHub.
2. Create a **Blueprint** from `render.yaml` in the repo root.
3. Configure environment variables:

| Variable | Notes |
|----------|-------|
| `DATABASE_URL` | Use `postgresql+psycopg://` prefix (replace `postgresql://` from Render) |
| `DATABASE_URL_SYNC` | Same value as `DATABASE_URL` |
| `CORS_ORIGINS` | Your Vercel frontend URL |
| `FRONTEND_URL` | Your Vercel frontend URL |
| `GEMINI_API_KEY` | Google AI Studio key |
| `GOOGLE_CLIENT_ID` | Google OAuth web client ID |
| `JWT_SECRET_KEY` | Strong random secret |
| `SMTP_*` | Optional, for verification emails |

4. Deploy. Migrations run via `alembic upgrade head` in the start command.
5. Verify: `GET /api/v1/health`

## Frontend on Vercel

1. Import repo, set root directory to `frontend`.
2. Set environment variables:

```
NEXT_PUBLIC_API_URL=https://your-api.onrender.com/api/v1
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-client-id
```

3. Deploy (uses included `vercel.json`).

### Vercel CLI

```bash
cd frontend
npx vercel --prod
```

## Google OAuth

1. Create OAuth 2.0 credentials in Google Cloud Console.
2. Add authorized origins: `http://localhost:3000` and your Vercel URL.
3. Use the same Client ID in backend (`GOOGLE_CLIENT_ID`) and frontend (`NEXT_PUBLIC_GOOGLE_CLIENT_ID`).

## Email Verification

Configure SMTP in production. Without SMTP, verification links are logged when `DEBUG=true`.

## Post-Deploy Checklist

- Database migrations applied
- API health check passes
- Register, login, and Google OAuth work
- CORS includes frontend URL
- Gemini API key configured
