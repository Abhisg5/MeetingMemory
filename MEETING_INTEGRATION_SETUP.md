# Meeting Integration Setup Guide

This guide explains how to set up automatic meeting connection and live transcription for Zoom, Google Meet, and Microsoft Teams.

## Overview

The automatic transcription feature allows MeetingMemory to:
1. Connect to meetings using the meeting link
2. Capture live transcription in real-time
3. Automatically save transcripts to the database
4. Generate AI summaries from the captured transcripts

## Platform-Specific Setup

### Zoom Integration

#### Requirements
- Zoom account with admin access
- Zoom OAuth app credentials
- Zoom API access

#### Setup Steps

1. **Create a Zoom OAuth App**
   - Go to https://marketplace.zoom.us/develop/create
   - Create a Server-to-Server OAuth app
   - Note your Account ID, Client ID, and Client Secret

2. **Required Permissions**
   - `meeting:read` - Read meeting information
   - `recording:read` - Access meeting recordings
   - `meeting:write` - Join meetings (if needed)

3. **Configure Environment Variables**
   ```env
   ZOOM_ACCOUNT_ID=your_account_id
   ZOOM_CLIENT_ID=your_client_id
   ZOOM_CLIENT_SECRET=your_client_secret
   ```

4. **Enable Transcription in Zoom**
   - Go to Zoom Settings → Recording
   - Enable "Audio transcript" for cloud recordings
   - Enable "Save chat with transcript"

#### Implementation Notes
- Zoom provides transcription via:
  - Real-time transcription API (if enabled in meeting)
  - Meeting recording transcripts (after meeting ends)
  - Webhook events for transcription updates

### Google Meet Integration

#### Requirements
- Google Cloud Platform account
- Google Calendar API enabled
- Google Meet API access (if available)
- OAuth 2.0 credentials

#### Setup Steps

1. **Create Google Cloud Project**
   - Go to https://console.cloud.google.com/
   - Create a new project or select existing

2. **Enable APIs**
   - Enable Google Calendar API
   - Enable Google Meet API (if available)
   - Enable Google Cloud Speech-to-Text API (for transcription)

3. **Create OAuth Credentials**
   - Go to APIs & Services → Credentials
   - Create OAuth 2.0 Client ID
   - Configure consent screen
   - Download credentials JSON

4. **Configure Environment Variables**
   ```env
   GOOGLE_CLIENT_ID=your_client_id
   GOOGLE_CLIENT_SECRET=your_client_secret
   GOOGLE_PROJECT_ID=your_project_id
   GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json
   ```

#### Implementation Notes
- Google Meet doesn't have a public API for joining meetings
- Can access meeting details via Calendar API
- Can access transcripts if recording is enabled
- Can use Google Cloud Speech-to-Text for audio processing

### Microsoft Teams Integration

#### Requirements
- Microsoft Azure account
- Azure AD app registration
- Microsoft Graph API permissions

#### Setup Steps

1. **Register Azure AD App**
   - Go to https://portal.azure.com/
   - Azure Active Directory → App registrations
   - Create new registration
   - Note Application (client) ID and Directory (tenant) ID

2. **Configure API Permissions**
   - Add Microsoft Graph permissions:
     - `OnlineMeetings.ReadWrite` - Read and write online meetings
     - `Calendars.Read` - Read calendars
     - `User.Read` - Read user profile

3. **Create Client Secret**
   - Certificates & secrets → New client secret
   - Save the secret value (only shown once)

4. **Configure Environment Variables**
   ```env
   MICROSOFT_TENANT_ID=your_tenant_id
   MICROSOFT_CLIENT_ID=your_client_id
   MICROSOFT_CLIENT_SECRET=your_client_secret
   ```

#### Implementation Notes
- Teams provides transcription via Microsoft Graph API
- Can access meeting transcripts and recordings
- Requires proper OAuth flow for authentication

## Current Implementation Status

### ✅ Completed
- Framework for meeting integration services
- Platform-specific service classes (Zoom, Google Meet, Teams)
- Live transcription manager
- API endpoints for starting/stopping transcription
- Frontend UI for transcription controls

### 🚧 In Progress / TODO
- OAuth authentication flows for each platform
- Actual API integration implementations
- Webhook handlers for meeting events
- Real-time transcript chunk processing
- Error handling and retry logic
- Background task processing (consider Celery or similar)

## Usage

### Starting Automatic Transcription

1. Create a meeting with a meeting link
2. Go to the meeting detail page
3. Click "🎤 Start Live Transcription"
4. The system will:
   - Connect to the meeting
   - Start capturing transcription
   - Save transcripts in real-time

### Stopping Transcription

- Click "Stop Transcription" button
- Transcription will stop and final transcript will be saved

## API Endpoints

### Start Transcription
```http
POST /api/meetings/{meeting_id}/start-transcription
```

### Stop Transcription
```http
POST /api/meetings/{meeting_id}/stop-transcription
```

### Get Transcription Status
```http
GET /api/meetings/{meeting_id}/transcription-status
```

## Development Notes

### Testing Without Full Integration

The current implementation includes stub methods that:
- Extract meeting IDs/codes from URLs
- Log integration attempts
- Return success (for testing UI flow)

To test the full flow, you'll need to:
1. Set up OAuth credentials for your chosen platform
2. Implement the actual API calls in the integration services
3. Configure webhooks (if using event-based transcription)

### Next Steps for Full Implementation

1. **OAuth Implementation**
   - Add OAuth token storage (database table)
   - Implement token refresh logic
   - Add OAuth callback endpoints

2. **API Integration**
   - Implement actual API calls for each platform
   - Handle rate limiting and errors
   - Add retry logic

3. **Webhook Handlers**
   - Create webhook endpoints for each platform
   - Handle meeting start/end events
   - Process transcription updates

4. **Background Processing**
   - Consider using Celery or similar for async tasks
   - Implement task queues for transcription processing
   - Add monitoring and logging

## Troubleshooting

### "Transcription not fully implemented" warnings
- This is expected until OAuth credentials are configured
- The framework is ready, but needs platform-specific setup

### Connection failures
- Verify OAuth credentials are correct
- Check API permissions are granted
- Ensure meeting link format is correct

### No transcripts appearing
- Check transcription is enabled in meeting settings
- Verify API access and permissions
- Check backend logs for errors

## Security Considerations

- Store OAuth credentials securely (use environment variables)
- Never commit credentials to version control
- Use HTTPS for all API communications
- Implement proper token refresh and expiration handling
- Follow platform-specific security best practices

