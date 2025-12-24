# MintMine

**Tagline:** Mine the internet. Mint your next product.

**Concept:** The "IDE" for Market Research.

MintMine is a specialized SaaS tool for builders that aggregates user pain points from across the web (Reddit, GitHub, App Stores) and uses AI to filter noise, cluster opportunities, and push actionable feature requests directly to GitHub Issues.

---

## 📂 Repository Structure

This is a monorepo containing the full stack application.

```
/mintmine-monorepo
│
├── /frontend               # Vue.js 3 + Vite (The User Interface)
│   ├── /src/components     # KanbanBoard, IssueCard
│   └── /src/stores         # Pinia State Management
│
├── /backend-api            # ASP.NET Core Web API (The Orchestrator)
│   ├── /Controllers        # API Endpoints
│   └── /Services           # Stripe, Supabase, Auth logic
│
├── /backend-worker         # Python Data Pipeline (The Heavy Lifter)
│   ├── /scrapers           # PRAW (Reddit), GitHub GraphQL, App Store scrapers
│   └── /filters            # Semantic filtering (MiniLM), Trash filtering logic
│
├── /shared                 # Shared resources/docs
└── docker-compose.yml      # Orchestration for local dev
```

---

## 🛠 Tech Stack

| Component     | Technology                            | Role                                                  |
| ------------- | ------------------------------------- | ----------------------------------------------------- |
| **Frontend**  | Vue.js 3, Vite, Tailwind CSS, Pinia   | Reactive UI, Kanban Board, Smart Input                |
| **API**       | ASP.NET Core 8, Entity Framework Core | User Auth, Project Management, API Gateway            |
| **Worker**    | Python 3.11, PyTorch, LangChain       | Scraping, Embedding generation, Vector Logic          |
| **Database**  | Supabase (PostgreSQL + pgvector)      | Relational data & Vector storage for context matching |
| **AI Models** | all-MiniLM-L6-v2 (Local), GPT-4o-mini | Filtering & Clustering                                |

---

## 🚀 Getting Started

### Prerequisites

- Docker & Docker Compose
- .NET 8.0 SDK
- Node.js 20+
- Python 3.11+

### Local Development (Docker)

The easiest way to spin up the entire stack (Frontend + API + Worker + DB):

```bash
# From root directory
docker-compose up --build
```

### Manual Startup

If developing specific services individually:

**Frontend:**

```bash
cd frontend
npm install && npm run dev
```

**Backend API:**

```bash
cd backend-api
dotnet restore
dotnet run
```

**Worker:**

```bash
cd backend-worker
pip install -r requirements.txt
python main.py
```

---

## ✅ Development Roadmap & Progress

### Phase 1: Foundation & Auth

- [ ] Infrastructure: Set up Monorepo, Docker Compose, and Supabase instance
- [ ] Backend API: Implement Authentication (Supabase Auth integration)
- [ ] Backend API: Project CRUD (Create, Read, Update, Delete Projects)
- [ ] Frontend: Landing page and Auth flows
- [ ] Frontend: "Smart Plan" Input UI (transforming user context into keywords)

### Phase 2: The Data Pipeline (Worker)

- [ ] Worker: Redis Queue implementation for job management
- [ ] Scraper: Reddit (PRAW) integration
- [ ] Scraper: GitHub Issues (GraphQL) integration
- [ ] Scraper: YouTube Comments integration
- [ ] Scraper: App Stores (Apple/Google) integration
- [ ] Filter Logic: Implement "Trash Filter" (Heuristic regex checks)
- [ ] Filter Logic: Implement Local Embedding Model (all-MiniLM-L6-v2)
- [ ] Filter Logic: Context Matching (User Project Description vs. Comment Vector)

### Phase 3: Intelligence & UI

- [ ] Worker: AI Clustering Logic (Grouping similar pain points)
- [ ] Frontend: Kanban Board Component (Missing Features / Pricing / UX Bugs)
- [ ] Frontend: Issue Card Detail View (Evidence feed + AI Summary)
- [ ] Backend API: Aggregation endpoints for the dashboard

### Phase 4: Integrations ("Close the Loop")

- [ ] Backend API: GitHub OAuth App setup
- [ ] Backend API: GitHub Issue Creation Logic (Formatting body with evidence)
- [ ] Frontend: "Create Issue" Modal & Workflow
- [ ] Payment: Stripe Integration (Subscription Tiers)

---

## 🔌 Core Integrations Status

| Platform         | Type   | Status  | Notes                              |
| ---------------- | ------ | ------- | ---------------------------------- |
| Reddit           | Input  | 🔴 Todo | Focus on r/SaaS, r/Entrepreneur    |
| GitHub           | Input  | 🔴 Todo | "wontfix" issues, feature requests |
| YouTube          | Input  | 🔴 Todo | Comments on competitor reviews     |
| App Stores       | Input  | 🔴 Todo | 1-3 star reviews only              |
| Product Hunt     | Input  | 🔴 Todo | Launch day objections              |
| Chrome Web Store | Input  | 🔴 Todo | Extension reviews                  |
| GitHub           | Output | 🔴 Todo | Create Issues from findings        |

---

## 🔑 Environment Variables

Create a `.env` file in the root directory based on `.env.example`:

```env
# Core
SUPABASE_URL=
SUPABASE_KEY=
OPENAI_API_KEY=

# Worker / Scraping
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
GITHUB_TOKEN=

# Backend API
STRIPE_SECRET_KEY=
JWT_SECRET=
```

---

## 📝 Developer Notes

- **Database Migrations:** Managed via EF Core in `/backend-api`. Run `dotnet ef database update` after model changes.
- **Vector Search:** Remember to enable the vector extension in Supabase before running the worker.
- **Trash Filter:** Adjust thresholds in `/backend-worker/filters/trash_filter.py` if too many false positives occur.
