"""
Meeting Integration Router
Handles endpoints for automatic meeting connection and live transcription.
"""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingStatus
from app.utils.auth import get_current_user
from app.routers.meetings import check_meeting_access
from app.services.meeting_integration import start_meeting_transcription, get_meeting_integration_service
from app.services.live_transcription import transcription_manager

router = APIRouter()


@router.post("/{meeting_id}/start-transcription", status_code=status.HTTP_202_ACCEPTED)
async def start_meeting_transcription_endpoint(
    meeting_id: UUID,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Start automatic transcription for a meeting.
    This will:
    1. Connect to the meeting using the meeting link
    2. Start capturing live transcription
    3. Save transcripts to the database in real-time
    
    Note: This requires platform-specific OAuth/API credentials to be configured.
    """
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
    
    if not meeting.meeting_link:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Meeting link is required to start transcription"
        )
    
    # Check if transcription is already active
    if transcription_manager.is_session_active(meeting_id):
        return {
            "message": "Transcription already active for this meeting",
            "meeting_id": str(meeting_id)
        }
    
    # Update meeting status
    meeting.status = MeetingStatus.IN_PROGRESS
    db.commit()
    
    # Start transcription in background
    # Note: We pass the session factory, not the session itself
    from app.database import SessionLocal
    background_tasks.add_task(
        start_meeting_transcription_task,
        meeting_id,
        meeting.meeting_link,
        meeting.platform,
        SessionLocal
    )
    
    return {
        "message": "Transcription started",
        "meeting_id": str(meeting_id),
        "status": "processing"
    }


@router.post("/{meeting_id}/stop-transcription", status_code=status.HTTP_200_OK)
async def stop_meeting_transcription_endpoint(
    meeting_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Stop live transcription for a meeting."""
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
    
    # Stop transcription session
    await transcription_manager.stop_session(meeting_id)
    
    # Update meeting status
    meeting.status = MeetingStatus.COMPLETED
    db.commit()
    
    return {
        "message": "Transcription stopped",
        "meeting_id": str(meeting_id)
    }


@router.get("/{meeting_id}/transcription-status", status_code=status.HTTP_200_OK)
async def get_transcription_status(
    meeting_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the status of live transcription for a meeting."""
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
    
    is_active = transcription_manager.is_session_active(meeting_id)
    
    return {
        "meeting_id": str(meeting_id),
        "transcription_active": is_active,
        "platform": meeting.platform.value,
        "meeting_link": meeting.meeting_link
    }


async def start_meeting_transcription_task(
    meeting_id: UUID,
    meeting_link: str,
    platform,
    db_session_factory
):
    """
    Background task to start meeting transcription.
    This runs asynchronously and handles the connection and transcription.
    """
    try:
        from app.services.meeting_integration import start_meeting_transcription
        from app.database import SessionLocal
        
        # Create a new database session for the background task
        db = SessionLocal()
        try:
            # Start the transcription
            success = await start_meeting_transcription(
                meeting_id=meeting_id,
                meeting_link=meeting_link,
                platform=platform,
                db=db
            )
            
            if success:
                # Start live transcription session
                await transcription_manager.start_session(meeting_id, db)
            else:
                # Log error but don't raise - this is a background task
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to start transcription for meeting {meeting_id}")
        finally:
            db.close()
            
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in transcription task: {str(e)}")

