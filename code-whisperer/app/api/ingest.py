from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from ..services.ingestion import ingest_source

router = APIRouter()

class IngestRequest(BaseModel):
    source: str

class ParsedFile(BaseModel):
    file: str
    ast: Dict[str, Any]

class Vulnerability(BaseModel):
    type: str
    description: str
    snippets: List[str]

class IngestResponse(BaseModel):
    parsed_files: List[ParsedFile]
    count: int
    graph: str
    vulnerabilities: List[Vulnerability]

@router.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest):
    try:
        result = ingest_source(request.source)
        response = IngestResponse(
            parsed_files=result['parsed_files'],
            count=len(result['parsed_files']),
            graph=result['graph'],
            vulnerabilities=result['vulnerabilities']
        )
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import logging
        logging.error(f"Unexpected error in ingest endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")