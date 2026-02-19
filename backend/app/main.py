from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api_v1.api import api_router
from app.core import config
from app.core.database import Base, engine

# Create tables on startup (for development simplicity)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=config.settings.PROJECT_NAME, 
    openapi_url=f"{config.settings.API_V1_STR}/openapi.json"
)

# CORS cofiguration
origins = [
    "http://localhost:3000",
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=config.settings.API_V1_STR)

@app.get("/")
def read_root():
    return {"message": "ProtoStruc API is running"}
