export interface User {
  id: string;
  email: string;
  full_name: string;
  created_at: string;
}

export type MeetingPlatform = 'zoom' | 'google_meet' | 'teams' | 'other';
export type MeetingStatus = 'scheduled' | 'in_progress' | 'completed';
export type TranscriptSourceType = 'pasted_text' | 'uploaded_file' | 'external_api';

export interface Meeting {
  id: string;
  workspace_id?: string;
  created_by_user_id: string;
  title: string;
  meeting_link?: string;
  start_time?: string;
  end_time?: string;
  platform: MeetingPlatform;
  status: MeetingStatus;
  created_at: string;
  updated_at: string;
}

export interface MeetingNote {
  id: string;
  meeting_id: string;
  author_user_id: string;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface MeetingTranscript {
  id: string;
  meeting_id: string;
  source_type: TranscriptSourceType;
  text: string;
  original_file_path?: string;
  created_at: string;
}

export interface ActionItem {
  description: string;
  owner: string;
  due_date?: string;
  status: string;
}

export interface MeetingSummary {
  id: string;
  meeting_id: string;
  summary_text: string;
  decisions_json: string[];
  tradeoffs_json: string[];
  action_items_json: ActionItem[];
  risks_json: string[];
  open_questions_json: string[];
  created_at: string;
}

export interface MeetingCreate {
  title: string;
  meeting_link?: string;
  start_time?: string;
  end_time?: string;
  platform: MeetingPlatform;
  workspace_id?: string;
}

export interface Workspace {
  id: string;
  name: string;
  created_at: string;
  updated_at: string;
}

