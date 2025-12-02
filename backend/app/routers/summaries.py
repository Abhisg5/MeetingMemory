from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingSummary, MeetingTranscript, MeetingNote
from app.schemas.meeting import MeetingSummaryResponse
from app.utils.auth import get_current_user
from app.services.ai_summarizer import summarize_meeting
from app.routers.meetings import check_meeting_access

router = APIRouter()


@router.post("/{meeting_id}/summarize", response_model=MeetingSummaryResponse, status_code=status.HTTP_201_CREATED)
def generate_summary(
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
    
    # Check if summary already exists
    existing_summary = db.query(MeetingSummary).filter(
        MeetingSummary.meeting_id == meeting_id
    ).first()
    
    # Get transcripts
    transcripts = db.query(MeetingTranscript).filter(
        MeetingTranscript.meeting_id == meeting_id
    ).all()
    
    if not transcripts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No transcript found. Please upload a transcript first."
        )
    
    # Combine all transcripts
    transcript_text = "\n\n".join([t.text for t in transcripts])
    
    # Get notes
    notes = db.query(MeetingNote).filter(
        MeetingNote.meeting_id == meeting_id
    ).all()
    notes_text = "\n\n".join([n.content for n in notes]) if notes else None
    
    # Generate summary using AI
    try:
        summary_data = summarize_meeting(transcript_text, notes_text)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate summary: {str(e)}"
        )
    
    # Convert action items to dict for JSON storage
    action_items_dict = [
        {
            "description": item.description,
            "owner": item.owner,
            "due_date": item.due_date.isoformat() if item.due_date else None,
            "status": item.status
        }
        for item in summary_data.action_items
    ]
    
    if existing_summary:
        # Update existing summary
        existing_summary.summary_text = summary_data.summary_text
        existing_summary.decisions_json = summary_data.decisions
        existing_summary.tradeoffs_json = summary_data.tradeoffs
        existing_summary.action_items_json = action_items_dict
        existing_summary.risks_json = summary_data.risks
        existing_summary.open_questions_json = summary_data.open_questions
        db.commit()
        db.refresh(existing_summary)
        return existing_summary
    else:
        # Create new summary
        summary = MeetingSummary(
            meeting_id=meeting_id,
            summary_text=summary_data.summary_text,
            decisions_json=summary_data.decisions,
            tradeoffs_json=summary_data.tradeoffs,
            action_items_json=action_items_dict,
            risks_json=summary_data.risks,
            open_questions_json=summary_data.open_questions
        )
        db.add(summary)
        db.commit()
        db.refresh(summary)
        return summary


@router.get("/{meeting_id}/summaries", response_model=MeetingSummaryResponse)
def get_summary(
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
    
    summary = db.query(MeetingSummary).filter(
        MeetingSummary.meeting_id == meeting_id
    ).first()
    
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Summary not found. Generate one first."
        )
    
    return summary

