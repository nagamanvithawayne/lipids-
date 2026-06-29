# Railway Deployment — Lipidomics Backend

## Step 1: Railway MySQL Setup
1. Go to railway.app → New Project → Add a Service → Database → MySQL
2. Once provisioned: click MySQL service → **Connect** tab
3. Map Railway variables to your .env:

| Railway Connect tab | Your .env variable |
|---|---|
| MYSQLHOST | DB_HOST |
| MYSQLUSER | DB_USER |
| MYSQLPASSWORD | DB_PASS |
| MYSQLPORT | DB_PORT |
| MYSQLDATABASE | DB_NAME |

## Step 2: Deploy Backend
1. New Service → Deploy from GitHub repo → select this repo
2. Settings → Build → Dockerfile path: `Dockerfile.backend`
3. Add all variables from .env.example into Railway Variables tab

## Step 3: Get your backend URL
After deploy: Settings → Domains → copy your URL
Format: `https://lipidomics-backend-production.up.railway.app`

## Step 4: Paste URL into frontend
Paste the URL into `lipidomics_frontend/.env.production` as REACT_APP_BACKEND_URL
