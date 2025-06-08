import React, { useState } from 'react';
import { Button } from '../../components/ui/button';

const mockActivities = [
  { timestamp: '2025-06-03 14:12', action: 'Application Submitted', user: 'Abby Smith' },
  { timestamp: '2025-06-01 09:45', action: 'TA Request Submitted', user: 'Alex Apple' },
  { timestamp: '2025-05-30 16:40', action: 'TA Allocated', user: 'Sophie Nguyen' },
  { timestamp: '2025-05-28 11:34', action: 'Application Submitted', user: 'New York' },
  { timestamp: '2025-05-27 08:55', action: 'TA Request Submitted', user: 'Kilo Meters' },
  { timestamp: '2025-05-20 13:18', action: 'TA Allocated', user: 'Talia Romero' },
];

const actionTypes = [
  'Application Submitted',
  'TA Request Submitted',
  'TA Allocated',
];

export default function AdminDashboard() {
  const [filters, setFilters] = useState({
    user: '',
    action: '',
    startDate: '',
    endDate: '',
  });
  const [appPeriod, setAppPeriod] = useState({
    enabled: true,
    start: '',
    end: '',
  });

  const filteredActivities = mockActivities.filter(act => {
    const matchesUser = filters.user === '' || act.user.toLowerCase().includes(filters.user.toLowerCase());
    const matchesAction = filters.action === '' || act.action === filters.action;
    const matchesStart = !filters.startDate || act.timestamp >= filters.startDate;
    const matchesEnd = !filters.endDate || act.timestamp <= filters.endDate;
    return matchesUser && matchesAction && matchesStart && matchesEnd;
  });

  const handlePeriodChange = (e) => {
    const { name, value, type, checked } = e.target;
    setAppPeriod(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  return (
    <div className="max-w-5xl mx-auto space-y-10">
      <h2 className="text-2xl font-bold mb-4">Recent Activities</h2>
      <div className="bg-white rounded shadow p-6 mb-8">
        <div className="flex flex-wrap gap-4 mb-4 items-end">
          <input
            type="text"
            placeholder="Filter by user"
            className="border rounded p-2"
            value={filters.user}
            onChange={e => setFilters(f => ({ ...f, user: e.target.value }))}
          />
          <select
            className="border rounded p-2"
            value={filters.action}
            onChange={e => setFilters(f => ({ ...f, action: e.target.value }))}
          >
            <option value="">All Actions</option>
            {actionTypes.map(type => (
              <option key={type} value={type}>{type}</option>
            ))}
          </select>
          <input
            type="date"
            className="border rounded p-2"
            value={filters.startDate}
            onChange={e => setFilters(f => ({ ...f, startDate: e.target.value }))}
          />
          <input
            type="date"
            className="border rounded p-2"
            value={filters.endDate}
            onChange={e => setFilters(f => ({ ...f, endDate: e.target.value }))}
          />
          <Button onClick={() => setFilters({ user: '', action: '', startDate: '', endDate: '' })} variant="outline">Clear</Button>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full border text-sm mb-4">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-2 border">Timestamp</th>
                <th className="p-2 border">Action Type</th>
                <th className="p-2 border">Performed By</th>
              </tr>
            </thead>
            <tbody>
              {filteredActivities.map((act, i) => (
                <tr key={i} className="text-center">
                  <td className="p-2 border">{act.timestamp}</td>
                  <td className="p-2 border">{act.action}</td>
                  <td className="p-2 border">{act.user}</td>
                </tr>
              ))}
              {filteredActivities.length === 0 && (
                <tr><td colSpan={3} className="p-4 text-gray-500">No activities found.</td></tr>
              )}
            </tbody>
          </table>
        </div>
        <div className="flex justify-end">
          <Button variant="outline" onClick={() => alert('Download logs')}>Download</Button>
        </div>
      </div>
      <div className="bg-white rounded shadow p-6">
        <h3 className="text-lg font-semibold mb-4">Application Period</h3>
        <div className="flex flex-wrap gap-4 items-center mb-4">
          <label className="flex flex-col text-sm font-medium">Application Start Date
            <input
              type="date"
              name="start"
              className="border rounded p-2 mt-1"
              value={appPeriod.start}
              onChange={handlePeriodChange}
              disabled={!appPeriod.enabled}
            />
          </label>
          <label className="flex flex-col text-sm font-medium">Application End Date
            <input
              type="date"
              name="end"
              className="border rounded p-2 mt-1"
              value={appPeriod.end}
              onChange={handlePeriodChange}
              disabled={!appPeriod.enabled}
            />
          </label>
          <label className="flex items-center gap-2 text-sm font-medium mt-6">
            <input
              type="checkbox"
              name="enabled"
              checked={appPeriod.enabled}
              onChange={handlePeriodChange}
            />
            Application Period Enabled
          </label>
          <Button className="mt-6" onClick={() => alert('Application period updated!')}>Save Changes</Button>
        </div>
      </div>
    </div>
  );
} 