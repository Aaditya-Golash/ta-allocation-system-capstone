import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
const mockRequests = [
  { id: 5, instructor: 'Ramon Lawrence', course: 'Computer Science 304: Intro to Databases' },
  { id: 12, instructor: 'Shan Du', course: 'Computer Science 101: Intro to Programming' },
  { id: 37, instructor: 'Bowen Hui', course: 'Computer Science 222: Data Structures' },
  { id: 59, instructor: 'Mostafa Mohamed', course: 'Computer Science 301: Intro to Data Analytics' },
];
export default function Requests() {
  const [filter, setFilter] = useState('');
  const filteredRequests = mockRequests.filter(req => req.instructor.toLowerCase().includes(filter.toLowerCase()));
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h2 className="text-2xl font-bold mb-4">Requests</h2>
      <div className="flex justify-end mb-2">
        <input
          type="text"
          placeholder="Search by instructor name"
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
              <th className="p-2 border">Instructor Name</th>
              <th className="p-2 border">Course</th>
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {filteredRequests.map((req, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border">{req.id}</td>
                <td className="p-2 border">{req.instructor}</td>
                <td className="p-2 border">{req.course}</td>
                <td className="p-2 border"><Button size="sm" onClick={() => alert('Edit request')}>Edit</Button></td>
                <td className="p-2 border"><Button size="sm" variant="destructive" onClick={() => alert('Delete request')}>Delete</Button></td>
              </tr>
            ))}
            {filteredRequests.length === 0 && (
              <tr><td colSpan={5} className="p-4 text-gray-500">No requests found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 