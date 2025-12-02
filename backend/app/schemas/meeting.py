from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional, List
from uuid import UUID
from app.models.meeting import MeetingPlatform, MeetingStatus, TranscriptSourceType


class ActionItem(BaseModel):
    description: str
    owner: str
    due_date: Optional[date] = None
    status: str = "pending"


class MeetingCreate(BaseModel):
    title: str
    meeting_link: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    platform: MeetingPlatform = MeetingPlatform.OTHER
    workspace_id: Optional[UUID] = None


class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    meeting_link: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    platform: Optional[MeetingPlatform] = None
    status: Optional[MeetingStatus] = None


class MeetingResponse(BaseModel):
    id: UUID
    workspace_id: Optional[UUID]
    created_by_user_id: UUID
    title: str
    meeting_link: Optional[str]
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    platform: MeetingPlatform
    status: MeetingStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MeetingNoteCreate(BaseModel):
    content: str


class MeetingNoteUpdate(BaseModel):
    content: str


class MeetingNoteResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    author_user_id: UUID
    content: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MeetingTranscriptCreate(BaseModel):
    text: str
    source_type: TranscriptSourceType = TranscriptSourceType.PASTED_TEXT


class MeetingTranscriptResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    source_type: TranscriptSourceType
    text: str
    original_file_path: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class MeetingSummaryCreate(BaseModel):
    summary_text: str
    decisions: List[str]
    tradeoffs: List[str]
    action_items: List[ActionItem]
    risks: List[str]
    open_questions: List[str]


class MeetingSummaryResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    summary_text: str
    decisions_json: List[str]
    tradeoffs_json: List[str]
    action_items_json: List[dict]
    risks_json: List[str]
    open_questions_json: List[str]
    created_at: datetime

    class Config:
        from_attributes = True

