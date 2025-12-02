import { api } from './api';
import { Meeting, MeetingCreate, MeetingNote, MeetingTranscript, MeetingSummary } from '../types';

export const meetingsService = {
  async createMeeting(data: MeetingCreate): Promise<Meeting> {
    const response = await api.post('/meetings', data);
    return response.data;
  },

  async getMeetings(params?: {
    search?: string;
    status?: string;
    date_from?: string;
    date_to?: string;
  }): Promise<Meeting[]> {
    const response = await api.get('/meetings', { params });
    return response.data;
  },

  async getMeeting(id: string): Promise<Meeting> {
    const response = await api.get(`/meetings/${id}`);
    return response.data;
  },

  async updateMeeting(id: string, data: Partial<MeetingCreate>): Promise<Meeting> {
    const response = await api.patch(`/meetings/${id}`, data);
    return response.data;
  },

  async getNotes(meetingId: string): Promise<MeetingNote[]> {
    const response = await api.get(`/meetings/${meetingId}/notes`);
    return response.data;
  },

  async createOrUpdateNote(meetingId: string, content: string): Promise<MeetingNote> {
    const response = await api.post(`/meetings/${meetingId}/notes`, { content });
    return response.data;
  },

  async getTranscripts(meetingId: string): Promise<MeetingTranscript[]> {
    const response = await api.get(`/meetings/${meetingId}/transcripts`);
    return response.data;
  },

  async createTranscriptFromText(meetingId: string, text: string): Promise<MeetingTranscript> {
    const response = await api.post(`/meetings/${meetingId}/transcripts/text`, {
      text,
      source_type: 'pasted_text',
    });
    return response.data;
  },

  async uploadTranscriptFile(meetingId: string, file: File): Promise<MeetingTranscript> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post(`/meetings/${meetingId}/transcripts/file`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async generateSummary(meetingId: string): Promise<MeetingSummary> {
    const response = await api.post(`/meetings/${meetingId}/summarize`);
    return response.data;
  },

  async getSummary(meetingId: string): Promise<MeetingSummary> {
    const response = await api.get(`/meetings/${meetingId}/summaries`);
    return response.data;
  },

  async searchMeetings(query: string, dateFrom?: string, dateTo?: string): Promise<Meeting[]> {
    const response = await api.get('/search/meetings', {
      params: { q: query, date_from: dateFrom, date_to: dateTo },
    });
    return response.data;
  },

  async startTranscription(meetingId: string): Promise<{ message: string; meeting_id: string; status: string }> {
    const response = await api.post(`/meetings/${meetingId}/start-transcription`);
    return response.data;
  },

  async stopTranscription(meetingId: string): Promise<{ message: string; meeting_id: string }> {
    const response = await api.post(`/meetings/${meetingId}/stop-transcription`);
    return response.data;
  },

  async getTranscriptionStatus(meetingId: string): Promise<{
    meeting_id: string;
    transcription_active: boolean;
    platform: string;
    meeting_link?: string;
  }> {
    const response = await api.get(`/meetings/${meetingId}/transcription-status`);
    return response.data;
  },
};

