"""Intent CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Intent
from app.schemas import IntentCreate, IntentUpdate, IntentResponse

router = APIRouter(prefix="/api/intents", tags=["Intents"])


@router.get("", response_model=List[IntentResponse])
def list_intents(db: Session = Depends(get_db)):
    """List all intents."""
    return db.query(Intent).order_by(Intent.created_at).all()


@router.post("", response_model=IntentResponse)
def create_intent(data: IntentCreate, db: Session = Depends(get_db)):
    """Create a new intent."""
    existing = db.query(Intent).filter(Intent.name == data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Intent with this name already exists")
    intent = Intent(**data.model_dump())
    db.add(intent)
    db.commit()
    db.refresh(intent)
    return intent


@router.get("/{intent_id}", response_model=IntentResponse)
def get_intent(intent_id: int, db: Session = Depends(get_db)):
    """Get a single intent."""
    intent = db.query(Intent).filter(Intent.id == intent_id).first()
    if not intent:
        raise HTTPException(status_code=404, detail="Intent not found")
    return intent


@router.put("/{intent_id}", response_model=IntentResponse)
def update_intent(intent_id: int, data: IntentUpdate, db: Session = Depends(get_db)):
    """Update an intent."""
    intent = db.query(Intent).filter(Intent.id == intent_id).first()
    if not intent:
        raise HTTPException(status_code=404, detail="Intent not found")
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(intent, key, value)
    db.commit()
    db.refresh(intent)
    return intent


@router.delete("/{intent_id}")
def delete_intent(intent_id: int, db: Session = Depends(get_db)):
    """Delete an intent."""
    intent = db.query(Intent).filter(Intent.id == intent_id).first()
    if not intent:
        raise HTTPException(status_code=404, detail="Intent not found")
    db.delete(intent)
    db.commit()
    return {"message": "Intent deleted"}
