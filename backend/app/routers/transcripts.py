from uuid import UUID
import os
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingTranscript, TranscriptSourceType
from app.schemas.meeting import MeetingTranscriptCreate, MeetingTranscriptResponse
from app.utils.auth import get_current_user
from app.services.transcription_service import TranscriptionService
from app.routers.meetings import check_meeting_access

router = APIRouter()


@router.post("/{meeting_id}/transcripts/text", response_model=MeetingTranscriptResponse, status_code=status.HTTP_201_CREATED)
def create_transcript_from_text(
    meeting_id: UUID,
    transcript_data: MeetingTranscriptCreate,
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
    
    transcript = MeetingTranscript(
        meeting_id=meeting_id,
        source_type=transcript_data.source_type,
        text=transcript_data.text
    )
    db.add(transcript)
    db.commit()
    db.refresh(transcript)
    
    return transcript


@router.post("/{meeting_id}/transcripts/file", response_model=MeetingTranscriptResponse, status_code=status.HTTP_201_CREATED)
async def create_transcript_from_file(
    meeting_id: UUID,
    file: UploadFile = File(...),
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
    
    # Create uploads directory if it doesn't exist
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save file
    file_path = os.path.join(upload_dir, f"{meeting_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Determine source type
    source_type = TranscriptSourceType.UPLOADED_FILE
    
    # Try to transcribe if it's an audio file
    # For now, we'll try transcription service
    try:
        transcript_text = TranscriptionService.transcribe_audio_file(file_path)
    except Exception as e:
        # If transcription fails, store placeholder
        transcript_text = f"[File uploaded: {file.filename}] Transcription failed: {str(e)}"
    
    transcript = MeetingTranscript(
        meeting_id=meeting_id,
        source_type=source_type,
        text=transcript_text,
        original_file_path=file_path
    )
    db.add(transcript)
    db.commit()
    db.refresh(transcript)
    
    return transcript


@router.get("/{meeting_id}/transcripts", response_model=List[MeetingTranscriptResponse])
def get_transcripts(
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
    
    transcripts = db.query(MeetingTranscript).filter(
        MeetingTranscript.meeting_id == meeting_id
    ).order_by(MeetingTranscript.created_at.desc()).all()
    
    return transcripts

