"""RAG Document management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Document
from app.schemas import DocumentCreate, DocumentUpdate, DocumentResponse
from app.services.rag_service import add_document, update_document, delete_document
from app.utils.helpers import parse_document

router = APIRouter(prefix="/api/documents", tags=["Documents"])


@router.get("", response_model=List[DocumentResponse])
def list_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all RAG documents."""
    return (
        db.query(Document)
        .order_by(Document.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.post("", response_model=DocumentResponse)
def create_document(data: DocumentCreate, db: Session = Depends(get_db)):
    """Create a document from direct text input."""
    doc = add_document(
        db,
        title=data.title,
        content=data.content,
        file_name=data.file_name,
        file_type=data.file_type or "text",
    )
    return doc


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """Upload a file (TXT, PDF, DOCX) to the RAG pipeline."""
    file_bytes = await file.read()
    file_name = file.filename or "uploaded_file"

    # Parse content
    try:
        content = parse_document(file_bytes, file_name)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    if not content.strip():
        raise HTTPException(status_code=400, detail="No text content could be extracted from the file")

    # Determine file type
    ext = file_name.lower().rsplit(".", 1)[-1] if "." in file_name else "text"

    doc = add_document(
        db,
        title=title or file_name,
        content=content,
        file_name=file_name,
        file_type=ext,
    )
    return doc


@router.get("/{doc_id}", response_model=DocumentResponse)
def get_document(doc_id: int, db: Session = Depends(get_db)):
    """Get a single document."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.put("/{doc_id}", response_model=DocumentResponse)
def update_doc(doc_id: int, data: DocumentUpdate, db: Session = Depends(get_db)):
    """Update a document's title or content (re-embeds if content changes)."""
    doc = update_document(db, doc_id, title=data.title, content=data.content)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{doc_id}")
def delete_doc(doc_id: int, db: Session = Depends(get_db)):
    """Delete a document from the RAG store."""
    if not delete_document(db, doc_id):
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted"}
