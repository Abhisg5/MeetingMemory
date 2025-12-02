from fastapi import APIRouter

from app.routers import auth, meetings, notes, transcripts, summaries, workspaces, search, meeting_integration

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(workspaces.router, prefix="/workspaces", tags=["workspaces"])
api_router.include_router(meetings.router, prefix="/meetings", tags=["meetings"])
api_router.include_router(notes.router, prefix="/meetings", tags=["notes"])
api_router.include_router(transcripts.router, prefix="/meetings", tags=["transcripts"])
api_router.include_router(summaries.router, prefix="/meetings", tags=["summaries"])
api_router.include_router(meeting_integration.router, prefix="/meetings", tags=["meeting-integration"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
