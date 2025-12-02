from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingSummary
from app.models.workspace import WorkspaceMembership
from app.schemas.meeting import MeetingResponse
from app.utils.auth import get_current_user

router = APIRouter()


@router.get("/meetings", response_model=List[MeetingResponse])
def search_meetings(
    q: str = Query(..., description="Search query"),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Search meetings by query string (searches in titles, summaries, and action items).
    """
    # Get user's workspaces
    memberships = db.query(WorkspaceMembership).filter(
        WorkspaceMembership.user_id == current_user.id
    ).all()
    workspace_ids = [m.workspace_id for m in memberships]
    
    # Base query: meetings accessible to user
    base_query = db.query(Meeting).filter(
        or_(
            Meeting.created_by_user_id == current_user.id,
            Meeting.workspace_id.in_(workspace_ids) if workspace_ids else False
        )
    )
    
    # Get meeting IDs that match in title
    title_matches = base_query.filter(
        Meeting.title.ilike(f"%{q}%")
    ).with_entities(Meeting.id).all()
    title_match_ids = [m[0] for m in title_matches]
    
    # Get meeting IDs that match in summaries
    summary_matches = db.query(MeetingSummary).filter(
        or_(
            MeetingSummary.summary_text.ilike(f"%{q}%"),
            MeetingSummary.decisions_json.astext.ilike(f"%{q}%"),
            MeetingSummary.action_items_json.astext.ilike(f"%{q}%"),
            MeetingSummary.risks_json.astext.ilike(f"%{q}%"),
            MeetingSummary.open_questions_json.astext.ilike(f"%{q}%")
        )
    ).with_entities(MeetingSummary.meeting_id).all()
    summary_match_ids = [m[0] for m in summary_matches]
    
    # Combine all matching IDs
    all_match_ids = list(set(title_match_ids + summary_match_ids))
    
    if not all_match_ids:
        return []
    
    # Build final query
    query = base_query.filter(Meeting.id.in_(all_match_ids))
    
    # Apply date filters
    if date_from:
        query = query.filter(Meeting.start_time >= date_from)
    
    if date_to:
        query = query.filter(Meeting.start_time <= date_to)
    
    meetings = query.order_by(Meeting.created_at.desc()).all()
    return meetings

