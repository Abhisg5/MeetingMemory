from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingStatus
from app.models.workspace import WorkspaceMembership
from app.schemas.meeting import MeetingCreate, MeetingUpdate, MeetingResponse
from app.utils.auth import get_current_user

router = APIRouter()


def check_meeting_access(meeting: Meeting, user: User, db: Session) -> bool:
    """Check if user has access to this meeting"""
    if meeting.created_by_user_id == user.id:
        return True
    
    if meeting.workspace_id:
        membership = db.query(WorkspaceMembership).filter(
            WorkspaceMembership.workspace_id == meeting.workspace_id,
            WorkspaceMembership.user_id == user.id
        ).first()
        return membership is not None
    
    return False


@router.post("", response_model=MeetingResponse, status_code=status.HTTP_201_CREATED)
def create_meeting(
    meeting_data: MeetingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # If workspace_id is provided, verify membership
    if meeting_data.workspace_id:
        membership = db.query(WorkspaceMembership).filter(
            WorkspaceMembership.workspace_id == meeting_data.workspace_id,
            WorkspaceMembership.user_id == current_user.id
        ).first()
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this workspace"
            )
    
    meeting = Meeting(
        workspace_id=meeting_data.workspace_id,
        created_by_user_id=current_user.id,
        title=meeting_data.title,
        meeting_link=meeting_data.meeting_link,
        start_time=meeting_data.start_time,
        end_time=meeting_data.end_time,
        platform=meeting_data.platform,
        status=MeetingStatus.SCHEDULED
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    
    return meeting


@router.get("", response_model=List[MeetingResponse])
def list_meetings(
    search: Optional[str] = Query(None),
    status: Optional[MeetingStatus] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get user's workspaces
    memberships = db.query(WorkspaceMembership).filter(
        WorkspaceMembership.user_id == current_user.id
    ).all()
    workspace_ids = [m.workspace_id for m in memberships]
    
    # Base query: meetings created by user or in user's workspaces
    query = db.query(Meeting).filter(
        or_(
            Meeting.created_by_user_id == current_user.id,
            Meeting.workspace_id.in_(workspace_ids) if workspace_ids else False
        )
    )
    
    # Apply filters
    if status:
        query = query.filter(Meeting.status == status)
    
    if date_from:
        query = query.filter(Meeting.start_time >= date_from)
    
    if date_to:
        query = query.filter(Meeting.start_time <= date_to)
    
    if search:
        query = query.filter(Meeting.title.ilike(f"%{search}%"))
    
    meetings = query.order_by(Meeting.created_at.desc()).all()
    return meetings


@router.get("/{meeting_id}", response_model=MeetingResponse)
def get_meeting(
    meeting_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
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
    
    return meeting


@router.patch("/{meeting_id}", response_model=MeetingResponse)
def update_meeting(
    meeting_id: UUID,
    meeting_data: MeetingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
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
    
    # Update fields
    update_data = meeting_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(meeting, field, value)
    
    db.commit()
    db.refresh(meeting)
    
    return meeting

