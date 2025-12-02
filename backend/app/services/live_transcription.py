"""
Live Transcription Service
Handles real-time transcription capture and storage.
Works with meeting integration services to capture and save transcripts as they come in.
"""
import asyncio
import logging
from typing import Optional, Callable
from datetime import datetime
from uuid import UUID
from sqlalchemy.orm import Session

from app.models.meeting import Meeting, MeetingTranscript, TranscriptSourceType
from app.database import get_db

logger = logging.getLogger(__name__)


class LiveTranscriptionManager:
    """
    Manages live transcription sessions for meetings.
    Handles real-time transcript chunks and saves them to the database.
    """
    
    def __init__(self):
        self.active_sessions: dict[UUID, 'TranscriptionSession'] = {}
    
    async def start_session(
        self,
        meeting_id: UUID,
        db: Session,
        transcription_callback: Optional[Callable[[str], None]] = None
    ) -> bool:
        """Start a live transcription session for a meeting."""
        try:
            if meeting_id in self.active_sessions:
                logger.warning(f"Transcription session already active for meeting {meeting_id}")
                return True
            
            session = TranscriptionSession(meeting_id, db, transcription_callback)
            self.active_sessions[meeting_id] = session
            await session.start()
            
            logger.info(f"Started live transcription session for meeting {meeting_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start transcription session: {str(e)}")
            return False
    
    async def stop_session(self, meeting_id: UUID):
        """Stop a live transcription session."""
        if meeting_id in self.active_sessions:
            await self.active_sessions[meeting_id].stop()
            del self.active_sessions[meeting_id]
            logger.info(f"Stopped transcription session for meeting {meeting_id}")
    
    async def add_transcript_chunk(self, meeting_id: UUID, text: str, speaker: Optional[str] = None):
        """Add a transcript chunk to an active session."""
        if meeting_id in self.active_sessions:
            await self.active_sessions[meeting_id].add_chunk(text, speaker)
        else:
            logger.warning(f"No active session for meeting {meeting_id}")
    
    def is_session_active(self, meeting_id: UUID) -> bool:
        """Check if a transcription session is active."""
        return meeting_id in self.active_sessions


class TranscriptionSession:
    """
    Represents an active transcription session for a single meeting.
    Accumulates transcript chunks and periodically saves them to the database.
    """
    
    def __init__(
        self,
        meeting_id: UUID,
        db: Session,
        callback: Optional[Callable[[str], None]] = None
    ):
        self.meeting_id = meeting_id
        self.db = db
        self.callback = callback
        self.transcript_chunks: list[dict] = []  # List of {text, speaker, timestamp}
        self.full_transcript = ""
        self.is_running = False
        self.save_interval = 30  # Save to DB every 30 seconds
        self.save_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start the transcription session."""
        self.is_running = True
        # Start periodic save task
        self.save_task = asyncio.create_task(self._periodic_save())
        logger.info(f"Transcription session started for meeting {self.meeting_id}")
    
    async def stop(self):
        """Stop the transcription session and save final transcript."""
        self.is_running = False
        if self.save_task:
            self.save_task.cancel()
            try:
                await self.save_task
            except asyncio.CancelledError:
                pass
        
        # Save final transcript
        await self._save_to_database()
        logger.info(f"Transcription session stopped for meeting {self.meeting_id}")
    
    async def add_chunk(self, text: str, speaker: Optional[str] = None):
        """Add a transcript chunk."""
        chunk = {
            "text": text,
            "speaker": speaker or "Unknown",
            "timestamp": datetime.utcnow().isoformat()
        }
        self.transcript_chunks.append(chunk)
        self.full_transcript += f"\n{text}"
        
        # Call callback if provided
        if self.callback:
            try:
                self.callback(text)
            except Exception as e:
                logger.error(f"Error in transcription callback: {str(e)}")
    
    async def _periodic_save(self):
        """Periodically save transcript to database."""
        while self.is_running:
            try:
                await asyncio.sleep(self.save_interval)
                if self.is_running:
                    await self._save_to_database()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in periodic save: {str(e)}")
    
    async def _save_to_database(self):
        """Save current transcript to database."""
        if not self.full_transcript.strip():
            return
        
        try:
            # Check if transcript already exists for this meeting
            existing_transcript = self.db.query(MeetingTranscript).filter(
                MeetingTranscript.meeting_id == self.meeting_id,
                MeetingTranscript.source_type == TranscriptSourceType.EXTERNAL_API
            ).first()
            
            if existing_transcript:
                # Update existing transcript
                existing_transcript.text = self.full_transcript
            else:
                # Create new transcript
                new_transcript = MeetingTranscript(
                    meeting_id=self.meeting_id,
                    source_type=TranscriptSourceType.EXTERNAL_API,
                    text=self.full_transcript
                )
                self.db.add(new_transcript)
            
            self.db.commit()
            logger.debug(f"Saved transcript chunk for meeting {self.meeting_id}")
            
        except Exception as e:
            logger.error(f"Failed to save transcript to database: {str(e)}")
            self.db.rollback()


# Global manager instance
transcription_manager = LiveTranscriptionManager()

