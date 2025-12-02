import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { format } from 'date-fns';
import { meetingsService } from '../services/meetings';
import { Meeting, MeetingStatus } from '../types';

export default function Dashboard() {
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<MeetingStatus | 'all'>('all');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');

  const { data: meetings = [], isLoading, error } = useQuery({
    queryKey: ['meetings', search, statusFilter, dateFrom, dateTo],
    queryFn: () => {
      const params: any = {};
      if (search) params.search = search;
      if (statusFilter !== 'all') params.status = statusFilter;
      if (dateFrom) params.date_from = dateFrom;
      if (dateTo) params.date_to = dateTo;
      return meetingsService.getMeetings(params);
    },
  });

  const getStatusBadgeColor = (status: MeetingStatus) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'in_progress':
        return 'bg-blue-100 text-blue-800';
      case 'scheduled':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getPlatformIcon = (platform: string) => {
    switch (platform) {
      case 'zoom':
        return '🔷';
      case 'google_meet':
        return '💚';
      case 'teams':
        return '🔵';
      default:
        return '📹';
    }
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Meetings</h1>
        <Link
          to="/meetings/new"
          className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          + New Meeting
        </Link>
      </div>

      {/* Filters */}
      <div className="bg-white p-4 rounded-lg shadow mb-6 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <input
              type="text"
              placeholder="Search meetings..."
              className="block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <div>
            <select
              className="block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as MeetingStatus | 'all')}
            >
              <option value="all">All Status</option>
              <option value="scheduled">Scheduled</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
            </select>
          </div>
          <div>
            <input
              type="date"
              placeholder="From"
              className="block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
            />
          </div>
          <div>
            <input
              type="date"
              placeholder="To"
              className="block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
              value={dateTo}
              onChange={(e) => setDateTo(e.target.value)}
            />
          </div>
        </div>
      </div>

      {/* Meetings List */}
      {isLoading && (
        <div className="text-center py-12">
          <div className="text-gray-600">Loading meetings...</div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-sm text-red-800">Failed to load meetings. Please try again.</p>
        </div>
      )}

      {!isLoading && !error && meetings.length === 0 && (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <h3 className="text-lg font-medium text-gray-900 mb-2">No meetings found</h3>
          <p className="text-gray-600 mb-6">
            {search || statusFilter !== 'all' || dateFrom || dateTo
              ? 'Try adjusting your filters'
              : "Get started by creating your first meeting"}
          </p>
          {!search && statusFilter === 'all' && !dateFrom && !dateTo && (
            <Link
              to="/meetings/new"
              className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700"
            >
              + Create your first meeting
            </Link>
          )}
        </div>
      )}

      {!isLoading && !error && meetings.length > 0 && (
        <div className="grid gap-4">
          {meetings.map((meeting: Meeting) => (
            <Link
              key={meeting.id}
              to={`/meetings/${meeting.id}`}
              className="bg-white rounded-lg shadow hover:shadow-md transition-shadow p-6"
            >
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <span className="text-2xl">{getPlatformIcon(meeting.platform)}</span>
                    <h3 className="text-xl font-semibold text-gray-900">{meeting.title}</h3>
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusBadgeColor(
                        meeting.status
                      )}`}
                    >
                      {meeting.status.replace('_', ' ')}
                    </span>
                  </div>
                  <div className="text-sm text-gray-600 space-y-1">
                    {meeting.start_time && (
                      <div>
                        📅 {format(new Date(meeting.start_time), 'PPp')}
                      </div>
                    )}
                    {meeting.meeting_link && (
                      <div className="truncate max-w-md">🔗 {meeting.meeting_link}</div>
                    )}
                  </div>
                </div>
                <div className="text-sm text-gray-500">
                  {format(new Date(meeting.created_at), 'MMM d, yyyy')}
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

