import logging
from fastapi import FastAPI
from .api.ingest import router as ingest_router

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

app = FastAPI(
    title="Code Whisperer",
    description="Enterprise-grade AI tool for code security analysis",
    version="0.1.0"
)

app.include_router(ingest_router)