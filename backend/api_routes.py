from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import os
import shutil
import uuid
from .database import get_db
from .models import Document
from .schemas import DocumentResponse, DocumentDetail
from .config import settings
from .document_processor import document_processor

router = APIRouter()

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate file type
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".pdf", ".jpg", ".png", ".jpeg"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Supported: PDF, JPG, PNG")

    # Save file
    file_id = str(uuid.uuid4())
    filename = f"{file_id}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create document record
    db_document = Document(
        filename=file.filename,
        filepath=file_path
    )
    db.add(db_document)
    db.commit()
    db.refresh(db_document)

    # Trigger processing in background (though Surya is heavy, we'll do it here)
    # Ideally use a worker, but for this project we'll process synchronously or in background task
    def process_task(doc_id: int, path: str):
        with SessionLocal() as session:
            doc = session.query(Document).filter(Document.id == doc_id).first()
            if doc:
                try:
                    raw_text, structured_json, html = document_processor.process(path)
                    doc.raw_text = raw_text
                    doc.structured_json = structured_json
                    doc.reconstructed_html = html
                    session.commit()
                except Exception as e:
                    print(f"Error processing document {doc_id}: {e}")

    background_tasks.add_task(process_task, db_document.id, file_path)

    return db_document

@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    # Add preview path logic if needed
    return docs

@router.get("/documents/{doc_id}", response_model=DocumentDetail)
def get_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

# Helper for background task session
from .database import SessionLocal
