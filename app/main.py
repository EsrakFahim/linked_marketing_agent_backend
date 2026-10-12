from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.agents.agui import register_agents
from app.api.v1.router import router as api_v1_router
from app.db.base import Base
from app.db.session import engine
from app.middleware.agui_auth import agui_auth_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await engine.dispose()


app = FastAPI(
    title="LinkedIn Marketing API",
    description="API for LinkedIn Marketing",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_v1_router)
app.middleware("http")(agui_auth_middleware)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Request: {request.method} {request.url}")

    try:
        response = await call_next(request)
        print(f"Response: {response.status_code} {request.url}")
        return response
    except Exception as e:
        print(f"Error ---> {e} " f"Request: {request.method} {request.url}")
        raise


@app.on_event("startup")
async def startup_event():
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Register agents
register_agents(app)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}


@app.get("/")
async def root():
    return {"message": "Welcome to the LinkedIn Marketing API!"}
