from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class SourceAttribution(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: str
    filename: str
    page_number: Optional[int] = None
    chunk_id: str
    similarity: float


class KnowledgeSearchResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    chunk_id: str
    document_id: str
    filename: str
    content: str
    page_number: Optional[int] = None
    similarity: float


class KnowledgeSearchResponse(BaseModel):
    query: str
    results: List[KnowledgeSearchResult]
    total_results: int
