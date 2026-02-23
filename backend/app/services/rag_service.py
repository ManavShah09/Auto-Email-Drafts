"""RAG service — document embedding, storage, and retrieval via pgvector."""

from typing import List, Optional

from google import genai
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.config import settings
from app.models import Document

client = genai.Client(api_key=settings.google_api_key)
EMBEDDING_MODEL = "text-embedding-004"


def embed_text(content: str) -> Optional[List[float]]:
    """Generate a 768-dim embedding vector using text-embedding-004."""
    try:
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=content[:8000],
        )
        return result.embeddings[0].values
    except Exception as e:
        print(f"Embedding error: {e}")
        return None


def add_document(
    db: Session,
    title: str,
    content: str,
    file_name: Optional[str] = None,
    file_type: Optional[str] = None,
) -> Document:
    """Add a document to the RAG store with its embedding."""
    embedding = embed_text(content)
    doc = Document(
        title=title,
        content=content,
        file_name=file_name,
        file_type=file_type,
        embedding=embedding,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def update_document(
    db: Session,
    doc_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
) -> Optional[Document]:
    """Update a document's content and re-embed if content changed."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return None
    if title:
        doc.title = title
    if content:
        doc.content = content
        doc.embedding = embed_text(content)
    db.commit()
    db.refresh(doc)
    return doc


def delete_document(db: Session, doc_id: int) -> bool:
    """Delete a document from the RAG store."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return False
    db.delete(doc)
    db.commit()
    return True


def search_similar(
    db: Session, query: str, top_k: int = 3
) -> List[Document]:
    """Find the most similar documents to a query using cosine similarity."""
    query_embedding = embed_text(query)
    if not query_embedding:
        return []

    embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"
    sql = text(
        f"""
        SELECT id, title, content, file_name, file_type, created_at, updated_at,
               1 - (embedding <=> :embedding::vector) AS similarity
        FROM documents
        WHERE embedding IS NOT NULL
        ORDER BY embedding <=> :embedding::vector
        LIMIT :top_k
        """
    )
    results = db.execute(sql, {"embedding": embedding_str, "top_k": top_k}).fetchall()

    docs = []
    for row in results:
        doc = Document(
            id=row.id,
            title=row.title,
            content=row.content,
            file_name=row.file_name,
            file_type=row.file_type,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )
        docs.append(doc)
    return docs
