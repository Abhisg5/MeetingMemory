from uuid import UUID
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingNote
from app.schemas.meeting import MeetingNoteCreate, MeetingNoteUpdate, MeetingNoteResponse
from app.utils.auth import get_current_user
from app.routers.meetings import check_meeting_access

router = APIRouter()


@router.post("/{meeting_id}/notes", response_model=MeetingNoteResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_note(
    meeting_id: UUID,
    note_data: MeetingNoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify meeting exists and user has access
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not check_meeting_access(meeting, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Check if note already exists for this user and meeting
    existing_note = db.query(MeetingNote).filter(
        MeetingNote.meeting_id == meeting_id,
        MeetingNote.author_user_id == current_user.id
    ).first()
    
    if existing_note:
        # Update existing note
        existing_note.content = note_data.content
        db.commit()
        db.refresh(existing_note)
        return existing_note
    else:
        # Create new note
        note = MeetingNote(
            meeting_id=meeting_id,
            author_user_id=current_user.id,
            content=note_data.content
        )
        db.add(note)
        db.commit()
        db.refresh(note)
        return note


@router.get("/{meeting_id}/notes", response_model=List[MeetingNoteResponse])
def get_notes(
    meeting_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify meeting exists and user has access
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    if not check_meeting_access(meeting, current_user, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    notes = db.query(MeetingNote).filter(
        MeetingNote.meeting_id == meeting_id
    ).order_by(MeetingNote.created_at.desc()).all()
    
    return notes

