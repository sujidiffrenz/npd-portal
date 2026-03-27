from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database.database import engine, Base
from app.routers import user_router, master_router, concept_router, workflow_router, stage_router, sync_router
from app.scheduler import start_scheduler, stop_scheduler

# Import models to ensure they are registered with SQLAlchemy Base before create_all
from app.models import user_model, master_model, workflow_model, stage_model, sync_model

# Create Tables (for dev)
try:
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")
except Exception as e:
    print(f"Warning: Could not connect to database or create tables: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    start_scheduler()
    yield
    # Shutdown
    stop_scheduler()

app = FastAPI(title="Pittie NPD Backend", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router.router)
app.include_router(master_router.router)
app.include_router(concept_router.router)
app.include_router(workflow_router.router)
app.include_router(stage_router.router)
app.include_router(sync_router.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Pittie NPD Backend API"}
