# ATLAS AI Operating System — Free Deployment & GitHub Push Guide

This guide gives you exact, step-by-step instructions to test all features of **ATLAS**, push the project cleanly to your GitHub repository ([prateekpawar0226/ATLAS---AI](https://github.com/prateekpawar0226/ATLAS---AI)), and deploy the application **100% for FREE** without paying a penny for hosting or AI API tokens.

---

## 1. Quick Testing All Functionalities in the Admin Test Studio

You can test all functionalities directly in the interactive **Admin & Test Studio** within the ATLAS UI or via backend automated suites:

1. **Launch ATLAS Locally**:
   ```bash
   # Terminal 1 - Backend
   python -m uvicorn app.main:app --reload --port 8000

   # Terminal 2 - Frontend
   cd frontend && npm run dev
   ```
2. Open `http://localhost:5173` in your browser.
3. Click on the **Admin & Test Studio** tab in the sidebar navigation (with the `TEST` badge).
4. You have access to 4 testing modules:
   - **Sample Datasets Seeder**: Click **"1-Click Enterprise Seed"** to instantly generate 6 AI Employees, vectorized knowledge documents, governed tasks, and connector credentials.
   - **Enterprise Connectors Lab**: Select any connector (Google Drive, Slack, Microsoft 365, Calendar, PostgreSQL, Webhook) and run live diagnostic probes with normal or simulated error conditions (401, 429, 504).
   - **Functionality Smoke Suite**: Click **"Run All 10 Smoke Tests (1-Click)"** to run end-to-end verification across the LLM Gateway, Employee Reasoning, AST Tools, RAG Semantic Search, HITL Governance, Visual Workflows, Cron Scheduler, Guardrails, Memory, and Tenant Isolation.
   - **Deployment & Git Hub**: Copy copyable environment configurations, free AI keys, and push scripts.

---

## 2. Zero-Cost AI LLM Providers (No Credit Card Required)

You do **not** need a paid OpenAI subscription to run ATLAS with full functionality. Choose any of these 100% free options:

### Option A: Google Gemini 1.5 Flash (Recommended — Free Forever)
- **Limit**: 15 Requests/min, 1,500 Requests/day free forever.
- **Get Free Key**: [Google AI Studio](https://aistudio.google.com/) -> Create API Key.
- **Add to your `.env`**:
  ```env
  AI_PROVIDER="openai_compatible"
  AI_API_BASE="https://generativelanguage.googleapis.com/v1beta/openai"
  AI_MODEL="gemini-1.5-flash"
  AI_API_KEY="AIzaSyYourGeminiFreeKeyHere"
  ```

### Option B: Groq Cloud (Ultra Fast & Free)
- **Limit**: Free tier with ultra-fast sub-100ms response times.
- **Get Free Key**: [Groq Console](https://console.groq.com/) -> API Keys.
- **Add to your `.env`**:
  ```env
  AI_PROVIDER="openai_compatible"
  AI_API_BASE="https://api.groq.com/openai/v1"
  AI_MODEL="llama-3.3-70b-versatile"
  AI_API_KEY="gsk_YourGroqFreeKeyHere"
  ```

### Option C: Built-in Deterministic Mock AI Gateway (Zero Keys Needed)
- Ideal for automated testing, CI/CD, and offline demonstration.
- **Add to your `.env`**:
  ```env
  AI_PROVIDER="openai_compatible"
  AI_API_KEY="mock-atlas-key-2026"
  AI_MODEL="gpt-4o-mini"
  ```

---

## 3. Step-by-Step Instructions to Push to GitHub

To push your project into your GitHub repository ([prateekpawar0226/ATLAS---AI](https://github.com/prateekpawar0226/ATLAS---AI)):

```bash
# 1. Run full test suite to guarantee 100% test pass rate
python -m pytest tests/test_admin_testing_api.py -v
python -m pytest tests/test_connectors_api.py -v
python -m pytest tests/test_health.py -v

# 2. Stage all files (including new Admin Studio, blueprints, and tests)
git add .

# 3. Commit with semantic message
git commit -m "feat: integrate admin test studio, sample datasets, connector diagnostics, and free deployment blueprints"

# 4. If remote is not yet set (or to verify remote URL):
git remote set-url origin https://github.com/prateekpawar0226/ATLAS---AI.git

# 5. Push to GitHub
git push -u origin main
```

---

## 4. 1-Click Free Cloud Server Deployment Options

### Platform 1: Render.com (100% Free Blueprint or 1-Click Docker)

#### Method A: 1-Click Blueprint (Recommended — Zero Configuration)
1. Sign up for a free account at [render.com](https://render.com/).
2. In the Render Dashboard, click **New +** -> **Blueprint**.
3. Select your repository `prateekpawar0226/ATLAS---AI`.
4. Render reads [`render.yaml`](./render.yaml) automatically:
   - Deploys `atlas-backend` on the **Free Web Service** tier (Python/FastAPI).
   - Deploys `atlas-frontend` on the **Free Static Site** tier (React/Vite).
   - Links the backend API URL to the frontend automatically.
5. Click **Apply**. Your app will be live on `https://atlas-ai-vie1.onrender.com` in ~3 minutes!

#### Method B: Single-Container Unified Web Service (Docker)
1. Click **New +** -> **Web Service** -> select `prateekpawar0226/ATLAS---AI`.
2. Choose **Docker** runtime.
3. Render will automatically build the unified multi-stage [`Dockerfile`](./Dockerfile) at root (which packages both the React SPA frontend and FastAPI backend into a single container).
4. Set Environment Variables:
   - `ENVIRONMENT` = `production`
   - `ALLOW_SQLITE_IN_PROD` = `true`
   - `ALLOW_WILDCARD_CORS` = `true`
   - `CORS_ORIGINS` = `["*"]`
   - `JWT_SECRET_KEY` = `atlas-production-jwt-key-2026-super-secure-32chars`
   - `CONNECTOR_ENCRYPTION_KEY` = `c3VwZXItc2VjdXJlLWZlcm5ldC1rZXktMzJieXRlcyEh`
   - `AI_PROVIDER` = `openai_compatible`
   - `AI_API_KEY` = `mock-atlas-key-2026`
   - `AI_MODEL` = `gpt-4o-mini`
5. Click **Create Web Service**. Your app is live at `https://atlas-ai-vie1.onrender.com`!

> [!TIP]
> If you create a manual backend-only service on Render, make sure to set **Root Directory** to `backend` or **Dockerfile Path** to `backend/Dockerfile` in **Settings > Build & Deploy**.

---

### Platform 2: Railway.app (Free Starter / Trial)

1. Sign up on [railway.app](https://railway.app/).
2. Click **New Project** -> **Deploy from GitHub repo** -> select `prateekpawar0226/ATLAS---AI`.
3. Railway detects [`railway.json`](./railway.json) and [`backend/Dockerfile`](./backend/Dockerfile).
4. Set the environment variables (e.g. `JWT_SECRET_KEY`, `AI_API_KEY`).
5. Click **Deploy**.

---

### Platform 3: Vercel (Frontend) + Render/Fly.io (Backend)

1. Deploy Backend on Render (free) or Fly.io (free).
2. Go to [vercel.com](https://vercel.com/) -> **Add New Project** -> import `ATLAS---AI`.
3. Set Root Directory to `frontend`.
4. Add Environment Variable:
   - `VITE_API_URL` = `https://your-backend.onrender.com`
5. Click **Deploy**. Vercel will deploy your React app globally on edge CDN for free with zero bandwidth charges.

---

### Platform 4: Oracle Cloud Always Free VM (Free Forever VPS)

Oracle Cloud provides **4 ARM Ampere cores + 24 GB RAM + 200 GB Storage** free forever:
```bash
# On your free VM:
git clone https://github.com/prateekpawar0226/ATLAS---AI.git
cd ATLAS---AI
docker compose -f docker-compose.prod.yml up -d --build
```
Your full ATLAS instance will run securely 24/7 with zero recurring bills.

---

## 5. Summary of Built-in Features Ready for Testing

| Feature Area | Description | Test Location |
|---|---|---|
| **AI Employees** | 6 Departmental Specialists with Persona & Tools | `AI Employees` Tab & Admin Studio |
| **Enterprise Connectors** | Google Drive, Slack, MS Graph, Calendar, PostgreSQL, Webhooks | `Enterprise Connectors` & Admin Test Lab |
| **Tasks & Governance** | Multi-Step Tasks with Human-in-the-Loop Approvals | `Tasks & Governance` Tab |
| **Visual Workflows** | Drag-and-Drop Directed Graph Workflow Builder | `Visual Workflows` Tab |
| **Autonomous Schedules** | Cron-triggered background agent runs | `Autonomous Schedules` Tab |
| **Company Knowledge (RAG)** | Multi-tenant vectorized document search with citations | `Company Knowledge` Tab |
| **Safety & Guardrails** | Prompt injection defense, PII masking, secret protection | `Safety & Guardrails` Tab |
| **Admin & Test Studio** | 1-Click Seeder, Live Connector Tester, 10-point Smoke Suite | `Admin & Test Studio` Tab |
