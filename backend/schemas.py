from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any

class DocumentBase(BaseModel):
    filename: str

class DocumentCreate(DocumentBase):
    filepath: str

class DocumentUpdate(BaseModel):
    raw_text: Optional[str] = None
    structured_json: Optional[str] = None
    reconstructed_html: Optional[str] = None

class DocumentResponse(DocumentBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    preview_path: Optional[str] = None

class DocumentDetail(DocumentResponse):
    raw_text: Optional[str] = None
    structured_json: Optional[Any] = None
    reconstructed_html: Optional[str] = None
    filepath: str
