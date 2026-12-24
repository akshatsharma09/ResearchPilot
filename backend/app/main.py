from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

app=FastAPI(
    title="ResearchPilot API",
    description="An AI-powered autonomous research asssistant",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    router,
    prefix="/api/v1",
    tags=["Research Papers"]
)

@app.get("/")
def root():
    return{
        "message":"Welcome to ResearchPilot",
        "status":"running",
        "version":"0.1.0"
    }

@app.get("/health")
def health_check():
    return{
        "status":"healthy",
        "service":"ResearchPilot Backend"
    }