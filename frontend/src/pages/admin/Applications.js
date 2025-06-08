import React, { useState } from 'react';
import { Button } from '../../components/ui/button';

const mockApplications = [
  { id: 3, student: 'Abby Smith', course: 'Computer Science 304: Intro to Databases' },
  { id: 16, student: 'Kilo Meters', course: 'Computer Science 101: Intro to Programming' },
  { id: 40, student: 'Alex Apple', course: 'Computer Science 222: Data Structures' },
];
export default function Applications() {
  const [filter, setFilter] = useState('');
  const filteredApps = mockApplications.filter(app => app.student.toLowerCase().includes(filter.toLowerCase()));
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h2 className="text-2xl font-bold mb-4">Applications</h2>
      <div className="flex justify-end mb-2">
        <input
          type="text"
          placeholder="Search by student name"
          className="border rounded p-2 w-64"
          value={filter}
          onChange={e => setFilter(e.target.value)}
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full border text-sm mb-4">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">ID</th>
              <th className="p-2 border">Student Name</th>
              <th className="p-2 border">Course</th>
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {filteredApps.map((app, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border">{app.id}</td>
                <td className="p-2 border">{app.student}</td>
                <td className="p-2 border">{app.course}</td>
                <td className="p-2 border"><Button size="sm" onClick={() => alert('Edit application')}>Edit</Button></td>
                <td className="p-2 border"><Button size="sm" variant="destructive" onClick={() => alert('Delete application')}>Delete</Button></td>
              </tr>
            ))}
            {filteredApps.length === 0 && (
              <tr><td colSpan={5} className="p-4 text-gray-500">No applications found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 