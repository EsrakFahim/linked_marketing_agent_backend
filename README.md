# LinkedIn Marketing Agent — Backend

> FastAPI API, authenticated LinkedIn integration, professional-profile storage, and a Google ADK multi-agent marketing assistant.

**Purpose:** Help a professional connect their LinkedIn identity, record their professional background, receive profile improvement suggestions, plan LinkedIn content, and draft posts through a conversational AI assistant.

**Companion repository:** [Frontend](https://github.com/EsrakFahim/frontend)  
**Production API:** https://linked-marketing-agent-backend.vercel.app  
**Swagger:** https://linked-marketing-agent-backend.vercel.app/docs

## 1. Client-friendly overview

The system has two applications. The **Next.js frontend** handles the user experience and securely forwards authenticated AI requests. This **FastAPI backend** owns accounts, database records, LinkedIn OAuth, and AI-agent orchestration. **Neon PostgreSQL** stores account and profile data. **Google ADK** coordinates specialist agents; **LiteLLM** calls the configured OpenAI model.

The product is an **AI-assisted LinkedIn marketing workspace**, not an autonomous LinkedIn posting bot. The reviewed endpoints support connection, profile context, analysis, strategy, and writing; automatic publishing and scheduled posting are **not established by the reviewed implementation**.

## 2. Architecture

```mermaid
flowchart TD
    U[User / browser] --> FE[Next.js frontend]
    FE -->|Account/profile HTTP requests| API[FastAPI REST API]
    FE -->|/api/copilotkit + server-side cookie| CK[Next.js CopilotKit runtime]
    CK -->|Bearer JWT / AG-UI| AG[FastAPI /ag-ui]
    API --> DB[(Neon PostgreSQL)]
    AG --> AUTH[JWT validation + user lookup]
    AUTH --> DB
    AG --> CO[Google ADK coordinator]
    CO --> PA[Profile analyst]
    CO --> CS[Content strategist]
    CO --> CW[Content writer]
    CO --> CTX[Professional context + LinkedIn tools]
    CTX --> DB
    CO --> LLM[LiteLLM / OpenAI GPT-4o-mini]
    PA --> LLM
    CS --> LLM
    CW --> LLM
    API -->|OAuth authorization / token exchange / userinfo| LI[LinkedIn]
```

### Responsibilities

| Component | Responsibility |
| --- | --- |
| FastAPI | REST endpoints, request validation, JWT authentication, LinkedIn OAuth, AG-UI endpoint |
| SQLAlchemy async + asyncpg | Database access to PostgreSQL |
| Alembic | Versioned database migrations |
| Neon PostgreSQL | Users, refresh sessions, LinkedIn connections/OAuth state, professional profiles |
| Google ADK | Coordinator and specialist-agent tools |
| LiteLLM | Model adapter; reviewed agents use `openai/gpt-4o-mini` |
| AG-UI adapter | Connects Google ADK agent to the frontend's streaming agent protocol |
| Vercel | Serverless deployment of the API |

## 3. Primary user workflow

1. **Register:** `POST /api/v1/auth/signup` creates an account.
2. **Log in:** `POST /api/v1/auth/login` validates credentials and returns an access token and refresh token.
3. **Complete professional profile:** `PATCH /api/v1/professional-profile/me` creates or updates headline, about, profession, skills, experience, target audience, and marketing goals.
4. **Connect LinkedIn:** An authenticated request to `GET /api/v1/linkedin/connect/` returns an authorization URL. User grants access at LinkedIn; the callback exchanges the code and saves the connection.
5. **Open AI workspace:** The frontend uses its authenticated CopilotKit runtime, which forwards the user token to `/ag-ui`.
6. **Ask for assistance:** The coordinator can retrieve professional context and LinkedIn identity, then invoke profile analyst, content strategist, or content writer as specialist tools.
7. **Review results:** The frontend presents the AI output to the user, who can refine it conversationally. The reviewed code does not establish direct LinkedIn post publishing.

### AI request sequence

```mermaid
sequenceDiagram
    participant User
    participant Next as Next.js / CopilotKit
    participant Fast as FastAPI /ag-ui
    participant DB as Neon
    participant ADK as ADK Coordinator
    participant Model as OpenAI
    User->>Next: Ask for profile review / content plan / post
    Next->>Next: Read HttpOnly access-token cookie (server)
    Next->>Fast: AG-UI request + Bearer JWT
    Fast->>DB: Validate user exists
    Fast->>ADK: Authenticated user context + request
    ADK->>DB: Read professional / LinkedIn context as needed
    ADK->>Model: Generate or delegate specialist work
    Model-->>ADK: AI response
    ADK-->>Fast: Agent output/events
    Fast-->>Next: AG-UI response
    Next-->>User: Chat output
```

## 4. Agent architecture

The coordinator is defined in `app/agents/coordinator.py` as a Google ADK `LlmAgent` named `marketing_coordinator`. It has direct access to `get_connected_linkedin_profile` and `get_professional_context` and delegates through `AgentTool` to:

| Agent | Source | Role |
| --- | --- | --- |
| Profile analyst | `app/agents/specialists/profile_analyst.py` | Profile analysis and improvement recommendations |
| Content strategist | `app/agents/specialists/contant_stategist.py` | LinkedIn content strategy |
| Content writer | `app/agents/specialists/content_writter.py` | Draft LinkedIn content |

All reviewed agents use LiteLLM's `openai/gpt-4o-mini`. Tool access varies by specialist. The strategist uses `create_content_strategy`; the analyst uses `analyze_linkedin_profile`. Agent instructions live in `app/instructions/instructions.py`.

**Implementation distinction:** Agent responses and suggested plans are not equivalent to persisted publishing schedules or completed LinkedIn posts.

## 5. API map

Base URL: `/api/v1`

| Method | Route | Purpose |
| --- | --- | --- |
| POST | `/auth/signup` | Create account |
| POST | `/auth/login` | Get JWT access and refresh tokens |
| GET | `/auth/me` | Read authenticated user |
| POST | `/auth/refresh-token` | Rotate refresh token |
| POST | `/auth/logout` | Revoke refresh token |
| POST | `/auth/change-password` | Change authenticated user's password |
| GET | `/linkedin/connect/` | Get LinkedIn OAuth authorization URL |
| GET | `/linkedin/callback` | Handle OAuth callback and persist connection |
| GET | `/linkedin/connect/status` | Connection status, without exposing credentials |
| GET | `/linkedin/connect/me` | Retrieve connected LinkedIn identity |
| GET | `/professional-profile/me` | Read saved professional profile |
| PATCH | `/professional-profile/me` | Create or partially update profile |
| GET | `/health` | Basic process health (not a DB health check) |
| AG-UI | `/ag-ui` | Authenticated conversational agent endpoint |

### Professional profile data

The update schema supports `headline`, `about`, `profession`, `skills` (string array), `experience` (array of objects), `target_audience`, and `marketing_goals` (string array). `PATCH` upserts the profile for the authenticated user. The three list fields cannot be explicitly set to null.

## 6. Authentication and data security

- REST protected routes use `HTTPBearer` and `get_current_user`, which verifies JWT type and checks that the user still exists.
- The AG-UI middleware checks bearer JWTs and resolves the authenticated user before agent execution; authenticated identity is injected into the agent request state.
- Login stores a refresh-session record. Refresh revokes the previous session and issues a new one. Logout revokes the supplied refresh token.
- LinkedIn OAuth uses a random, time-limited state record to bind the callback to the initiating user.
- LinkedIn access tokens are stored on the backend; the connection-status endpoint intentionally omits credentials.
- **Security follow-up:** Review token-at-rest protection, retention policies, log redaction, rate limiting, and production observability before claiming a full security audit. The reviewed LinkedIn service currently logs the user-info response; avoid logging personal data in production.

## 7. Database and migrations

The schema is managed through Alembic and SQLAlchemy models in `app/models/`. Migration history observed during setup:

```text
63414a6a95a8  create users tables
149dc053be0a  actually create user tables
1001f0c46805  add linkedin connections
713273a92141  add linkedin oauth state
502133ac4318  add linkedin oauth state
3c9ab33096fd  add professional profiles (head)
```

Use an **unpooled/direct Neon connection** when running migrations, with a correctly normalized `postgresql+asyncpg` URL. The local Alembic migration was reported as completed at head; verify the configured URL matches the target production Neon database.

```powershell
python -m alembic current
python -m alembic upgrade head
```

Run migrations as an explicit deployment operation, **not on every serverless request**. `app/main.py` currently defines a FastAPI lifespan and a legacy `@app.on_event("startup")` table-creation handler; with a custom lifespan the legacy handler is not run. Alembic is the intended schema-management path.

## 8. Local setup

1. Create a Python virtual environment and install project dependencies from the repository's dependency manifest.
2. Provide a private `.env` with the required settings.
3. Apply migrations to the selected database.
4. Start FastAPI and open Swagger at `/docs`.
5. Start the companion Next.js frontend separately.

Relevant environment variable **names** (never commit real values):

```dotenv
DATABASE_URL=
JWT_SECRET_KEY=
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=
LINKEDIN_REDIRECT_URI=
LINKEDIN_SCOPES="openid profile email"
GOOGLE_API_KEY=
GROQ_API_KEY=
OPENAI_API_KEY=
```

The model configuration reviewed here uses OpenAI via LiteLLM; the presence of other API keys does not establish that those providers are actively used by the current agents.

## 9. Production deployment

- Deploy FastAPI to Vercel with the required backend environment variables.
- Configure Neon PostgreSQL and apply Alembic migrations against the same database.
- Register the **exact production callback URL** in the LinkedIn developer application.
- Set the frontend server-side `BACKEND_API_URL` and `ADK_AG_UI_URL` to this deployment.
- Test signup, login, refresh, profile update, LinkedIn OAuth, and agent chat end-to-end.

**Current architecture caveat:** `app/agents/agui.py` uses `use_in_memory_services=True`; agent session state is therefore not durable across serverless instance changes. The frontend runtime also uses an in-memory runner. Do not promise durable conversation history without adding persistent session storage.

## 10. Demo script for a client

> “The user signs up and enters their professional background and goals. They can securely connect their LinkedIn identity. In the AI workspace, a coordinator agent understands the request and calls specialist agents for profile feedback, a content strategy, or post drafts. The frontend communicates through a secure Next.js runtime, while FastAPI handles business logic and Neon stores account and professional context. This is an AI-assisted content workflow; automated posting is a future extension.”

### Scope / roadmap distinction

**Implemented in reviewed source:** JWT account flows, professional profile upsert, LinkedIn OAuth connection/status/identity, ADK coordinator and three specialist agents, authenticated AG-UI integration.

**Not established as implemented:** Automatic LinkedIn publishing, content approval workflow, scheduled post delivery, engagement analytics, persistent cross-instance agent conversations, or background job processing.

---

**Engineering reference:** [Frontend README](https://github.com/EsrakFahim/frontend/blob/master/README.md) · [Backend Swagger](https://linked-marketing-agent-backend.vercel.app/docs)
