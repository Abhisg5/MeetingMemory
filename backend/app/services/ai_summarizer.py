import json
from typing import Optional
from app.schemas.meeting import ActionItem, MeetingSummaryCreate
from app.config import settings

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def summarize_meeting(transcript_text: str, notes_text: Optional[str] = None) -> MeetingSummaryCreate:
    """
    Summarize a meeting using AI and extract structured information.
    Returns a MeetingSummaryCreate object with all extracted data.
    """
    if not settings.ai_api_key:
        # Return a placeholder summary if no API key is configured
        return MeetingSummaryCreate(
            summary_text="AI summarization is not configured. Please set AI_API_KEY environment variable.",
            decisions=[],
            tradeoffs=[],
            action_items=[],
            risks=[],
            open_questions=[],
        )
    
    if not OPENAI_AVAILABLE:
        raise RuntimeError("OpenAI library is not installed")
    
    # Combine transcript and notes
    combined_text = transcript_text
    if notes_text:
        combined_text = f"{transcript_text}\n\nAdditional Notes:\n{notes_text}"
    
    client = OpenAI(api_key=settings.ai_api_key)
    
    system_prompt = """You are an assistant that summarizes business meetings for remote teams. 
You must analyze the meeting transcript and extract structured information. 
Return ONLY valid JSON with the following structure:
{
    "summary_text": "A high-level narrative summary of the meeting (2-4 paragraphs)",
    "decisions": ["List of decisions made", "Each decision as a string"],
    "tradeoffs": ["List of trade-offs discussed", "Each trade-off as a string"],
    "action_items": [
        {
            "description": "Action item description",
            "owner": "Name or 'Unassigned'",
            "due_date": "YYYY-MM-DD or null",
            "status": "pending"
        }
    ],
    "risks": ["List of risks identified", "Each risk as a string"],
    "open_questions": ["List of open questions", "Each question as a string"]
}

Be concise but thorough. Extract actual decisions, action items with owners if mentioned, and genuine risks/questions."""
    
    user_prompt = f"""Please summarize this meeting transcript and extract key information:

{combined_text}

Return the JSON structure as specified."""
    
    try:
        response = client.chat.completions.create(
            model=settings.ai_model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        result = json.loads(content)
        
        # Parse action items
        action_items = []
        for item in result.get("action_items", []):
            action_items.append(ActionItem(**item))
        
        return MeetingSummaryCreate(
            summary_text=result.get("summary_text", ""),
            decisions=result.get("decisions", []),
            tradeoffs=result.get("tradeoffs", []),
            action_items=action_items,
            risks=result.get("risks", []),
            open_questions=result.get("open_questions", []),
        )
    
    except json.JSONDecodeError as e:
        # Fallback if JSON parsing fails
        return MeetingSummaryCreate(
            summary_text=f"Error parsing AI response: {str(e)}. Raw transcript available.",
            decisions=[],
            tradeoffs=[],
            action_items=[],
            risks=[],
            open_questions=[],
        )
    except Exception as e:
        raise RuntimeError(f"AI summarization failed: {str(e)}")

