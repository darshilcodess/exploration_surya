from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from .database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    filepath = Column(String)
    raw_text = Column(Text, nullable=True)
    structured_json = Column(Text, nullable=True)  # Store as JSON string
    reconstructed_html = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
