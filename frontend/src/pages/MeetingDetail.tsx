import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { format } from 'date-fns';
import { meetingsService } from '../services/meetings';
import RichTextEditor from '../components/RichTextEditor';
import { ActionItem } from '../types';

type Tab = 'summary' | 'notes' | 'transcript';

export default function MeetingDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<Tab>('summary');
  const [notesContent, setNotesContent] = useState('');
  const [transcriptText, setTranscriptText] = useState('');
  const [showTranscriptModal, setShowTranscriptModal] = useState(false);
  const [showFileUpload, setShowFileUpload] = useState(false);
  const [autoSaveTimeout, setAutoSaveTimeout] = useState<NodeJS.Timeout | null>(null);

  const { data: meeting, isLoading: meetingLoading } = useQuery({
    queryKey: ['meeting', id],
    queryFn: () => meetingsService.getMeeting(id!),
    enabled: !!id,
  });

  const { data: notes = [] } = useQuery({
    queryKey: ['meeting-notes', id],
    queryFn: () => meetingsService.getNotes(id!),
    enabled: !!id,
  });

  const { data: transcripts = [] } = useQuery({
    queryKey: ['meeting-transcripts', id],
    queryFn: () => meetingsService.getTranscripts(id!),
    enabled: !!id,
  });

  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['meeting-summary', id],
    queryFn: () => meetingsService.getSummary(id!),
    enabled: !!id,
    retry: false,
  });

  const { data: transcriptionStatus } = useQuery({
    queryKey: ['transcription-status', id],
    queryFn: () => meetingsService.getTranscriptionStatus(id!),
    enabled: !!id && !!meeting?.meeting_link,
    refetchInterval: 5000, // Poll every 5 seconds
  });

  useEffect(() => {
    if (notes.length > 0) {
      setNotesContent(notes[0].content);
    }
  }, [notes]);

  const saveNotesMutation = useMutation({
    mutationFn: (content: string) => meetingsService.createOrUpdateNote(id!, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['meeting-notes', id] });
    },
  });

  const handleNotesChange = useCallback((content: string) => {
    setNotesContent(content);
    
    // Auto-save after 2 seconds of no typing
    if (autoSaveTimeout) {
      clearTimeout(autoSaveTimeout);
    }
    
    const timeout = setTimeout(() => {
      saveNotesMutation.mutate(content);
    }, 2000);
    
    setAutoSaveTimeout(timeout);
  }, [autoSaveTimeout, saveNotesMutation]);

  const createTranscriptMutation = useMutation({
    mutationFn: (text: string) => meetingsService.createTranscriptFromText(id!, text),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['meeting-transcripts', id] });
      setShowTranscriptModal(false);
      setTranscriptText('');
    },
  });

  const uploadFileMutation = useMutation({
    mutationFn: (file: File) => meetingsService.uploadTranscriptFile(id!, file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['meeting-transcripts', id] });
      setShowFileUpload(false);
    },
  });

  const generateSummaryMutation = useMutation({
    mutationFn: () => meetingsService.generateSummary(id!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['meeting-summary', id] });
    },
  });

  const startTranscriptionMutation = useMutation({
    mutationFn: () => meetingsService.startTranscription(id!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transcription-status', id] });
      queryClient.invalidateQueries({ queryKey: ['meeting-transcripts', id] });
    },
  });

  const stopTranscriptionMutation = useMutation({
    mutationFn: () => meetingsService.stopTranscription(id!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transcription-status', id] });
      queryClient.invalidateQueries({ queryKey: ['meeting-transcripts', id] });
    },
  });

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      uploadFileMutation.mutate(file);
    }
  };

  if (meetingLoading) {
    return <div className="text-center py-12">Loading meeting...</div>;
  }

  if (!meeting) {
    return <div className="text-center py-12">Meeting not found</div>;
  }

  return (
    <div>
      <div className="mb-6">
        <button
          onClick={() => navigate('/dashboard')}
          className="text-primary-600 hover:text-primary-700 mb-4"
        >
          ← Back to Dashboard
        </button>
        <h1 className="text-3xl font-bold text-gray-900">{meeting.title}</h1>
        <div className="mt-2 text-sm text-gray-600">
          {meeting.start_time && (
            <span>📅 {format(new Date(meeting.start_time), 'PPp')}</span>
          )}
          {meeting.meeting_link && (
            <span className="ml-4">
              <a
                href={meeting.meeting_link}
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary-600 hover:text-primary-700"
              >
                🔗 Open Meeting Link
              </a>
            </span>
          )}
        </div>
        {meeting.meeting_link && (
          <div className="mt-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-gray-900">Automatic Transcription</h3>
                <p className="text-sm text-gray-600 mt-1">
                  {transcriptionStatus?.transcription_active
                    ? '🟢 Live transcription is active'
                    : 'Connect to the meeting and start automatic transcription'}
                </p>
              </div>
              <div className="flex space-x-2">
                {transcriptionStatus?.transcription_active ? (
                  <button
                    onClick={() => stopTranscriptionMutation.mutate()}
                    disabled={stopTranscriptionMutation.isPending}
                    className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50 text-sm font-medium"
                  >
                    {stopTranscriptionMutation.isPending ? 'Stopping...' : 'Stop Transcription'}
                  </button>
                ) : (
                  <button
                    onClick={() => startTranscriptionMutation.mutate()}
                    disabled={startTranscriptionMutation.isPending}
                    className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50 text-sm font-medium"
                  >
                    {startTranscriptionMutation.isPending ? 'Starting...' : '🎤 Start Live Transcription'}
                  </button>
                )}
              </div>
            </div>
            {!transcriptionStatus?.transcription_active && (
              <div className="mt-3 text-xs text-gray-500">
                <p>Note: Automatic transcription requires platform API credentials to be configured.</p>
                <p className="mt-1">See documentation for setup instructions.</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="-mb-px flex space-x-8">
          {(['summary', 'notes', 'transcript'] as Tab[]).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`${
                activeTab === tab
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm capitalize`}
            >
              {tab}
            </button>
          ))}
        </nav>
      </div>

      {/* Summary Tab */}
      {activeTab === 'summary' && (
        <div className="bg-white rounded-lg shadow p-6">
          {summaryLoading && generateSummaryMutation.isPending ? (
            <div className="text-center py-8">Generating summary...</div>
          ) : summary ? (
            <div className="space-y-6">
              <div>
                <h2 className="text-xl font-semibold mb-3">Summary</h2>
                <div className="prose max-w-none">
                  <RichTextEditor
                    value={summary.summary_text}
                    onChange={() => {}}
                    readOnly
                  />
                </div>
              </div>

              {summary.decisions_json.length > 0 && (
                <div>
                  <h3 className="text-lg font-semibold mb-2">Decisions</h3>
                  <ul className="list-disc list-inside space-y-1">
                    {summary.decisions_json.map((decision: string, idx: number) => (
                      <li key={idx}>{decision}</li>
                    ))}
                  </ul>
                </div>
              )}

              {summary.tradeoffs_json.length > 0 && (
                <div>
                  <h3 className="text-lg font-semibold mb-2">Trade-offs</h3>
                  <ul className="list-disc list-inside space-y-1">
                    {summary.tradeoffs_json.map((tradeoff: string, idx: number) => (
                      <li key={idx}>{tradeoff}</li>
                    ))}
                  </ul>
                </div>
              )}

              {summary.action_items_json.length > 0 && (
                <div>
                  <h3 className="text-lg font-semibold mb-2">Action Items</h3>
                  <ul className="space-y-2">
                    {summary.action_items_json.map((item: ActionItem, idx: number) => (
                      <li key={idx} className="flex items-start space-x-3">
                        <input
                          type="checkbox"
                          checked={item.status === 'completed'}
                          className="mt-1"
                          readOnly
                        />
                        <div className="flex-1">
                          <span>{item.description}</span>
                          <div className="text-sm text-gray-600 mt-1">
                            Owner: {item.owner}
                            {item.due_date && ` • Due: ${format(new Date(item.due_date), 'PP')}`}
                          </div>
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {summary.risks_json.length > 0 && (
                <div>
                  <h3 className="text-lg font-semibold mb-2">Risks</h3>
                  <ul className="list-disc list-inside space-y-1">
                    {summary.risks_json.map((risk: string, idx: number) => (
                      <li key={idx}>{risk}</li>
                    ))}
                  </ul>
                </div>
              )}

              {summary.open_questions_json.length > 0 && (
                <div>
                  <h3 className="text-lg font-semibold mb-2">Open Questions</h3>
                  <ul className="list-disc list-inside space-y-1">
                    {summary.open_questions_json.map((question: string, idx: number) => (
                      <li key={idx}>{question}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ) : (
            <div className="text-center py-8">
              <p className="text-gray-600 mb-4">
                No summary available yet. Upload a transcript first, then generate a summary.
              </p>
              <button
                onClick={() => generateSummaryMutation.mutate()}
                disabled={transcripts.length === 0 || generateSummaryMutation.isPending}
                className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
              >
                {generateSummaryMutation.isPending
                  ? 'Generating...'
                  : 'Generate AI Summary'}
              </button>
              {transcripts.length === 0 && (
                <p className="text-sm text-gray-500 mt-2">
                  You need to add a transcript first
                </p>
              )}
            </div>
          )}
        </div>
      )}

      {/* Notes Tab */}
      {activeTab === 'notes' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="mb-4">
            <h2 className="text-xl font-semibold mb-2">Meeting Notes</h2>
            {saveNotesMutation.isSuccess && (
              <p className="text-sm text-green-600">Saved</p>
            )}
          </div>
          <RichTextEditor
            value={notesContent}
            onChange={handleNotesChange}
            placeholder="Take notes during the meeting..."
          />
        </div>
      )}

      {/* Transcript Tab */}
      {activeTab === 'transcript' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold">Transcripts</h2>
            <div className="space-x-2">
              <button
                onClick={() => setShowTranscriptModal(true)}
                className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
              >
                Paste Transcript
              </button>
              <button
                onClick={() => setShowFileUpload(true)}
                className="px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-primary-600 hover:bg-primary-700"
              >
                Upload File
              </button>
            </div>
          </div>

          {transcripts.length === 0 ? (
            <div className="text-center py-8 text-gray-600">
              No transcripts yet. Paste a transcript or upload an audio file.
            </div>
          ) : (
            <div className="space-y-4">
              {transcripts.map((transcript) => (
                <div key={transcript.id} className="border rounded-lg p-4">
                  <div className="text-sm text-gray-500 mb-2">
                    {format(new Date(transcript.created_at), 'PPp')} • {transcript.source_type.replace('_', ' ')}
                  </div>
                  <div className="whitespace-pre-wrap text-gray-900">{transcript.text}</div>
                </div>
              ))}
            </div>
          )}

          {/* Paste Transcript Modal */}
          {showTranscriptModal && (
            <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
              <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4">
                <h3 className="text-lg font-semibold mb-4">Paste Transcript</h3>
                <textarea
                  className="w-full h-64 border border-gray-300 rounded-md p-3"
                  value={transcriptText}
                  onChange={(e) => setTranscriptText(e.target.value)}
                  placeholder="Paste transcript here..."
                />
                <div className="flex justify-end space-x-2 mt-4">
                  <button
                    onClick={() => {
                      setShowTranscriptModal(false);
                      setTranscriptText('');
                    }}
                    className="px-4 py-2 border border-gray-300 rounded-md"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={() => createTranscriptMutation.mutate(transcriptText)}
                    disabled={!transcriptText || createTranscriptMutation.isPending}
                    className="px-4 py-2 bg-primary-600 text-white rounded-md disabled:opacity-50"
                  >
                    {createTranscriptMutation.isPending ? 'Saving...' : 'Save'}
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* File Upload */}
          {showFileUpload && (
            <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
              <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
                <h3 className="text-lg font-semibold mb-4">Upload Audio/Transcript File</h3>
                <input
                  type="file"
                  accept="audio/*,.txt,.doc,.docx"
                  onChange={handleFileUpload}
                  className="w-full mb-4"
                />
                {uploadFileMutation.isPending && (
                  <p className="text-sm text-gray-600">Uploading and processing...</p>
                )}
                <div className="flex justify-end">
                  <button
                    onClick={() => setShowFileUpload(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md"
                  >
                    Close
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

